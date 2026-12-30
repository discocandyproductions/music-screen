"""
Levert de muziekpagina en geeft door wat er speelt.

Waarom niet gewoon de verbinding van Music Assistant zelf? Daarvoor heeft elk scherm een
sleutel nodig, en met die sleutel kan iemand ook spelers bedienen. Deze plugin geeft daarom
alleen antwoord op de paar vragen die de pagina nodig heeft. Bedienen kan niet.
"""

from __future__ import annotations

import asyncio
import hashlib
import ipaddress
import json
import time
from contextlib import suppress
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

from aiohttp import WSMsgType, web
from music_assistant_models.enums import EventType, MediaType
from music_assistant_models.errors import MusicAssistantError
from music_assistant_models.media_items import Artist

from music_assistant.controllers.webserver.helpers.api_output import api_output_context
from music_assistant.controllers.webserver.helpers.auth_middleware import system_auth_context
from music_assistant.helpers.json import json_dumps, json_loads

from .code import is_goede_code
from .fotos import zoek_genummerde_fotos

if TYPE_CHECKING:
    from collections.abc import Callable

    from music_assistant_models.event import MassEvent
    from music_assistant_models.player_queue import PlayerQueue

    from .plugin import MuziekschermPlugin

PAGINA_ADRES = "/screen"
VERBINDING_ADRES = "/screen/ws"
ICOON_ADRES = "/screen/icon.png"

# Hiermee weet een open pagina dat hij opnieuw moet laden. Staat ook in scripts/bouw_pagina.py.
SLUITCODE_OPNIEUW_LADEN = 4401

# Op deze plek in de pagina zet de plugin de instellingen
PLEK_VOOR_INSTELLINGEN = "/*INSTELLINGEN*/{}"

# Een scherm mag alleen iets opvragen over wat er speelt, en alleen van deze soorten
TOEGESTANE_SOORTEN = {"track", "album", "artist"}

# Deze gegevens gaan nooit naar een scherm. Er staan mappen en adressen van je bestanden in.
PRIVE_VELDEN = {"path", "url", "provider_mappings"}

# Meer schermen dan dit is in huis niet nodig. Het voorkomt dat een fout apparaat alles vult.
MAXIMUM_SCHERMEN = 30

# Een pagina stelt er hooguit een paar tegelijk. Meer wijst op een fout of misbruik.
MAXIMUM_OPEN_VRAGEN = 10


def is_thuisnetwerk(verzoek: web.Request) -> bool:
    """
    Kijk of een bezoeker uit het eigen netwerk komt.

    Waarom: de pagina vraagt geen wachtwoord. Is Music Assistant ook via internet
    bereikbaar, dan mag de pagina daar niet mee naar buiten.
    """
    adressen = [verzoek.remote or ""]

    # Een tussenstation, zoals Nginx, geeft hier door wie er echt op bezoek komt
    doorgestuurd = ",".join(verzoek.headers.getall("X-Forwarded-For", []))
    adressen += [deel.strip() for deel in doorgestuurd.split(",") if deel.strip()]

    # Zo'n tussenstation dat niet vertelt wie er komt, vertrouwen we niet
    if not doorgestuurd and ("Forwarded" in verzoek.headers or "Via" in verzoek.headers):
        return False

    try:
        return all(ipaddress.ip_address(adres).is_private for adres in adressen)
    except ValueError:
        return False


def is_eigen_pagina(verzoek: web.Request) -> bool:
    """
    Kijk of de verbinding van onze eigen pagina komt.

    Waarom: anders kan een willekeurige website in je browser stiekem meekijken.
    """
    herkomst = verzoek.headers.get("Origin", "")
    return bool(herkomst) and urlsplit(herkomst).netloc == verzoek.host


def zonder_prive(gegevens: Any) -> Any:
    """Maak een kopie zonder de velden die niemand op een scherm hoeft te zien."""
    if isinstance(gegevens, dict):
        return {
            naam: zonder_prive(waarde)
            for naam, waarde in gegevens.items()
            if naam not in PRIVE_VELDEN
        }
    if isinstance(gegevens, list):
        return [zonder_prive(deel) for deel in gegevens]
    return gegevens


class Scherm:
    """Een open muziekpagina, bijvoorbeeld op een tv of tablet."""

    def __init__(self, plugin: MuziekschermPlugin, speler_id: str | None) -> None:
        """
        Onthoud wat dit scherm volgt.

        :param speler_id: De speler om te volgen, of None voor alles wat speelt.
        """
        self.mass = plugin.mass
        self.logger = plugin.logger
        self.speler_id = speler_id
        self.verbinding = web.WebSocketResponse(heartbeat=25, max_msg_size=512 * 1024)

        # Berichten wachten hier op hun beurt, zodat een traag scherm niemand ophoudt
        self.wachtende_berichten: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=200)

        # Alleen wat we zelf hebben laten zien, mag het scherm verder opvragen
        self.bekende_items: set[tuple[str, str, str]] = set()

        # De wachtrij die dit scherm nu volgt, als er een vaste speler is
        self.gevolgde_wachtrij: str | None = None

        # Vragen waar nog aan gewerkt wordt
        self.open_vragen: set[asyncio.Future[None]] = set()

    # ---------- Versturen ----------

    def stuur(self, bericht: dict[str, Any]) -> None:
        """Zet een bericht klaar voor het scherm."""
        try:
            self.wachtende_berichten.put_nowait(bericht)
        except asyncio.QueueFull:
            # Dit scherm loopt te ver achter. Na opnieuw verbinden klopt alles weer.
            self.mass.create_task(self.sluit())

    async def sluit(self) -> None:
        """Verbreek de verbinding met dit scherm."""
        with suppress(ConnectionError, RuntimeError):
            await self.verbinding.close()

    async def verstuur_berichten(self) -> None:
        """Stuur de wachtende berichten een voor een naar het scherm."""
        while True:
            bericht = await self.wachtende_berichten.get()
            await self.verbinding.send_str(json.dumps(bericht))

    def maak_klaar(self, gegevens: Any) -> Any:
        """Zet gegevens van Music Assistant om, en onthoud welke items het scherm nu kent."""
        # Binnen deze omgeving voegt Music Assistant de adressen van de afbeeldingen toe
        with api_output_context(self.mass, self.mass.metadata.locale):
            gewone_gegevens = json_loads(json_dumps(gegevens))

        self._onthoud_items(gewone_gegevens)
        return zonder_prive(gewone_gegevens)

    def _onthoud_items(self, gegevens: Any) -> None:
        if isinstance(gegevens, list):
            for deel in gegevens:
                self._onthoud_items(deel)
            return
        if not isinstance(gegevens, dict):
            return

        soort = gegevens.get("media_type")
        if soort in TOEGESTANE_SOORTEN and gegevens.get("item_id") and gegevens.get("provider"):
            self.bekende_items.add((soort, str(gegevens["item_id"]), str(gegevens["provider"])))

        for deel in gegevens.values():
            self._onthoud_items(deel)

    # ---------- Welke muziek? ----------

    def wachtrijen(self) -> list[PlayerQueue]:
        """Geef de wachtrijen die dit scherm mag tonen."""
        if self.speler_id is None:
            return list(self.mass.player_queues.all())

        # Speelt de speler mee in een groep, dan is dit de wachtrij van die groep
        wachtrij = self.mass.player_queues.get_active_queue(self.speler_id)
        return [wachtrij] if wachtrij else []

    def _naam_voor_scherm(self, wachtrij_id: str | None) -> str | None:
        """
        Geef het id waaronder een scherm een wachtrij kent.

        Waarom: Music Assistant gebruikt zelf een ander id dan het naar buiten laat zien.
        Buiten heet een wachtrij naar zijn speler.
        """
        return self.mass.player_queues.player_id_for(wachtrij_id) if wachtrij_id else None

    def verwerk_gebeurtenis(self, gebeurtenis: MassEvent) -> None:
        """Geef een melding van Music Assistant door, als die over onze muziek gaat."""
        if gebeurtenis.event == EventType.MEDIA_ITEM_UPDATED:
            self._meld_nieuwe_gegevens(gebeurtenis)
            return

        wachtrij_id = self._naam_voor_scherm(gebeurtenis.object_id)

        if self.speler_id is not None:
            self._volg_speler()
            # Van een vaste speler tellen alleen de meldingen over zijn eigen wachtrij
            if wachtrij_id != self.gevolgde_wachtrij:
                return

        self.stuur(
            {
                "event": gebeurtenis.event.value,
                "object_id": wachtrij_id,
                "data": self.maak_klaar(gebeurtenis.data),
            }
        )

    def _volg_speler(self) -> None:
        """Wissel mee als de speler in een groep komt, of er weer uit gaat."""
        wachtrijen = self.wachtrijen()
        nieuwe_id = self._naam_voor_scherm(wachtrijen[0].queue_id) if wachtrijen else None
        if nieuwe_id == self.gevolgde_wachtrij:
            return

        if self.gevolgde_wachtrij:
            # De pagina haalt een wachtrij weg als hij deze melding krijgt
            self.stuur({"event": "player_removed", "object_id": self.gevolgde_wachtrij})

        self.gevolgde_wachtrij = nieuwe_id
        if wachtrijen:
            self.stuur(
                {
                    "event": "queue_updated",
                    "object_id": nieuwe_id,
                    "data": self.maak_klaar(wachtrijen[0]),
                }
            )

    def _meld_nieuwe_gegevens(self, gebeurtenis: MassEvent) -> None:
        """Vertel dat een artiest of album is bijgewerkt, als het scherm die al kent."""
        item = gebeurtenis.data
        soort = getattr(getattr(item, "media_type", None), "value", None)
        kenmerk = (soort, str(getattr(item, "item_id", "")), str(getattr(item, "provider", "")))
        if kenmerk not in self.bekende_items:
            return

        # Soort en naam zijn genoeg. De pagina vraagt de rest zelf op.
        self.stuur(
            {
                "event": gebeurtenis.event.value,
                "object_id": gebeurtenis.object_id,
                "data": {"media_type": soort, "name": item.name},
            }
        )

    # ---------- Vragen van de pagina ----------

    async def neem_aan(self, vraag: dict[str, Any]) -> None:
        """
        Begin aan een vraag, zonder op het antwoord te wachten.

        Een songtekst zoeken op internet kan seconden duren. De hoes en foto's mogen daar niet
        op hoeven wachten.
        """
        if len(self.open_vragen) >= MAXIMUM_OPEN_VRAGEN:
            await asyncio.wait(self.open_vragen, return_when=asyncio.FIRST_COMPLETED)

        taak = self.mass.create_task(self.beantwoord(vraag))
        self.open_vragen.add(taak)
        taak.add_done_callback(self.open_vragen.discard)

    def stop_vragen(self) -> None:
        """Stop met zoeken voor een scherm dat er niet meer is."""
        for taak in list(self.open_vragen):
            taak.cancel()

    async def beantwoord(self, bericht: dict[str, Any]) -> None:
        """Beantwoord een vraag van de pagina, in dezelfde vorm als Music Assistant dat doet."""
        nummer = str(bericht.get("message_id", ""))
        opdracht = bericht.get("command")
        gegevens = bericht.get("args") or {}

        try:
            # Als server vragen, want op het scherm is niemand ingelogd
            with system_auth_context():
                antwoord = await self._zoek_antwoord(opdracht, gegevens)
        except (MusicAssistantError, ValueError, LookupError, TypeError) as fout:
            self.logger.debug("Request %s from a screen failed: %s", opdracht, fout)
            self.stuur({"message_id": nummer, "error_code": 1, "details": "Not available"})
        else:
            self.stuur({"message_id": nummer, "result": antwoord})

    async def _zoek_antwoord(self, opdracht: Any, gegevens: dict[str, Any]) -> Any:
        # Alles wat hier niet staat, kan een scherm dus niet
        if opdracht == "time":
            return time.time()

        if opdracht == "player_queues/all":
            wachtrijen = self.wachtrijen()
            if self.speler_id is not None:
                eigen_id = wachtrijen[0].queue_id if wachtrijen else None
                self.gevolgde_wachtrij = self._naam_voor_scherm(eigen_id)
            return self.maak_klaar(wachtrijen)

        if opdracht == "music/item":
            soort, item_id, bron = self._controleer_item(
                gegevens["media_type"],
                gegevens["item_id"],
                gegevens["provider_instance_id_or_domain"],
            )
            item = await self.mass.music.get_item(MediaType(soort), item_id, bron)
            antwoord = self.maak_klaar(item)
            if isinstance(item, Artist):
                # Bij het antwoord zetten en niet bij het item zelf. Dat is van Music Assistant.
                fotos = await zoek_genummerde_fotos(self.mass, item)
                bekende_fotos = antwoord["metadata"].get("images") or []
                antwoord["metadata"]["images"] = bekende_fotos + self.maak_klaar(fotos)
            return antwoord

        if opdracht == "metadata/get_track_lyrics":
            nummer = gegevens["track"]
            soort, item_id, bron = self._controleer_item(
                "track", nummer["item_id"], nummer["provider"]
            )
            # Het nummer zelf ophalen, en niet vertrouwen op wat het scherm meestuurt
            volledig_nummer = await self.mass.music.tracks.get(item_id, bron)
            return list(await self.mass.metadata.get_track_lyrics(volledig_nummer))

        msg = f"Unknown request: {opdracht}"
        raise ValueError(msg)

    def _controleer_item(self, soort: Any, item_id: Any, bron: Any) -> tuple[str, str, str]:
        """Weiger alles wat niet hoort bij de muziek die dit scherm heeft gezien."""
        kenmerk = (str(soort), str(item_id), str(bron))
        if kenmerk not in self.bekende_items:
            msg = "This does not belong to what is playing"
            raise ValueError(msg)
        return kenmerk


class Muziekpagina:
    """Zet de pagina klaar op de webserver van Music Assistant."""

    def __init__(self, plugin: MuziekschermPlugin) -> None:
        """Onthoud bij welke plugin deze pagina hoort."""
        self.plugin = plugin
        self.mass = plugin.mass
        self.logger = plugin.logger
        self.schermen: set[Scherm] = set()
        self._opruimen: list[Callable[[], None]] = []
        self._html = ""
        self._versie = ""
        self._html_code = ""
        self._icoon = b""

    async def start(self) -> None:
        """Maak de pagina bereikbaar en luister mee met Music Assistant."""
        map_ = Path(__file__).parent
        self._html = await asyncio.to_thread((map_ / "pagina.html").read_text, encoding="utf-8")

        # Een korte vingerafdruk van de pagina. Die verandert vanzelf bij elke nieuwe versie.
        self._versie = hashlib.sha256(self._html.encode()).hexdigest()[:12]
        self._html_code = await asyncio.to_thread((map_ / "code.html").read_text, encoding="utf-8")
        self._icoon = await asyncio.to_thread((map_ / "icon-ipad.png").read_bytes)

        webserver = self.mass.webserver
        self._opruimen = [
            webserver.register_dynamic_route(PAGINA_ADRES, self._geef_pagina, "GET"),
            webserver.register_dynamic_route(VERBINDING_ADRES, self._verbind_scherm, "GET"),
            webserver.register_dynamic_route(ICOON_ADRES, self._geef_icoon, "GET"),
            self.mass.subscribe(
                self._verwerk_gebeurtenis,
                (
                    EventType.QUEUE_ADDED,
                    EventType.QUEUE_UPDATED,
                    EventType.QUEUE_TIME_UPDATED,
                    EventType.PLAYER_REMOVED,
                    EventType.MEDIA_ITEM_UPDATED,
                ),
            ),
        ]
        # Zonder de code, want een logboek deel je makkelijk met anderen
        self.logger.info("The music page is at %s", self.plugin.paginaadres.partition("?")[0])

    async def stop(self) -> None:
        """Haal de pagina weg en sluit alle schermen."""
        for ruim_op in self._opruimen:
            ruim_op()
        self._opruimen = []

        for scherm in list(self.schermen):
            await scherm.sluit()

    def _mag_kijken(self, verzoek: web.Request) -> bool:
        """Kijk of de code klopt. Zonder code in de instellingen mag iedereen in huis kijken."""
        code = self.plugin.code
        return not code or is_goede_code(verzoek.query.get("code", ""), code)

    async def _geef_pagina(self, verzoek: web.Request) -> web.Response:
        """Stuur de pagina naar een browser."""
        if not is_thuisnetwerk(verzoek):
            return web.Response(status=403, text="Only available on your home network.")
        if not self._mag_kijken(verzoek):
            return self._antwoord(self._html_code, status=401)

        # Een '<' in een instelling mag de pagina nooit kunnen veranderen
        keuzes = {**self.plugin.pagina_instellingen, "VERSIE": self._versie}
        instellingen = json.dumps(keuzes).replace("<", "\\u003c")
        return self._antwoord(self._html.replace(PLEK_VOOR_INSTELLINGEN, instellingen, 1))

    async def _geef_icoon(self, verzoek: web.Request) -> web.Response:
        """
        Stuur het icoon voor het beginscherm van een iPad.

        Er is geen code voor nodig: het is alleen een plaatje, zonder iets over je muziek.
        """
        if not is_thuisnetwerk(verzoek):
            return web.Response(status=403)
        return web.Response(body=self._icoon, content_type="image/png")

    @staticmethod
    def _antwoord(html: str, status: int = 200) -> web.Response:
        """Maak een antwoord dat een browser niet bewaart en niet doorvertelt."""
        return web.Response(
            text=html,
            status=status,
            content_type="text/html",
            headers={
                # Niet bewaren, zodat een nieuwe instelling meteen werkt na verversen
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "Referrer-Policy": "no-referrer",
            },
        )

    async def _verbind_scherm(self, verzoek: web.Request) -> web.StreamResponse:
        """Houd de verbinding met een open pagina bij, tot die wordt gesloten."""
        if not is_thuisnetwerk(verzoek) or not is_eigen_pagina(verzoek):
            return web.Response(status=403)
        if len(self.schermen) >= MAXIMUM_SCHERMEN:
            return web.Response(status=503)

        # De code is aangezet terwijl deze pagina open stond, of de plugin is bijgewerkt.
        # Laat de pagina dan opnieuw laden, anders blijft een scherm op de oude versie staan.
        # Een pagina van voor 0.1.3 stuurt geen versie mee. Die laten we gewoon doorwerken.
        is_verouderd = verzoek.query.get("version", self._versie) != self._versie
        if is_verouderd or not self._mag_kijken(verzoek):
            weigering = web.WebSocketResponse()
            await weigering.prepare(verzoek)
            await weigering.close(code=SLUITCODE_OPNIEUW_LADEN)
            return weigering

        speler_id = verzoek.query.get("player") or self.plugin.gekozen_speler
        scherm = Scherm(self.plugin, speler_id)
        await scherm.verbinding.prepare(verzoek)

        self.schermen.add(scherm)
        verzender = asyncio.create_task(scherm.verstuur_berichten())
        try:
            async for bericht in scherm.verbinding:
                if bericht.type != WSMsgType.TEXT:
                    continue
                try:
                    vraag = json_loads(bericht.data)
                except ValueError:
                    continue
                if isinstance(vraag, dict):
                    await scherm.neem_aan(vraag)
        finally:
            self.schermen.discard(scherm)
            scherm.stop_vragen()
            verzender.cancel()
            with suppress(asyncio.CancelledError, ConnectionError, RuntimeError):
                await verzender
        return scherm.verbinding

    def _verwerk_gebeurtenis(self, gebeurtenis: MassEvent) -> None:
        """Geef een melding van Music Assistant door aan alle open schermen."""
        for scherm in list(self.schermen):
            scherm.verwerk_gebeurtenis(gebeurtenis)
