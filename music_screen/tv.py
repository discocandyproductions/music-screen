"""
Zet de muziekpagina op een tv met Google Cast.

Elke tv die we vinden, komt in het menu bij het tv-icoon van Music Assistant.
Op de tv start dan DashCast, een bestaande Cast-app die een webpagina kan openen.
"""

from __future__ import annotations

import asyncio
import time
from contextlib import suppress
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode
from uuid import UUID

import pychromecast
from music_assistant_models.dashboard import DashboardDevice
from music_assistant_models.enums import DashboardType
from music_assistant_models.errors import PlayerUnavailableError
from pychromecast.config import APP_DASHCAST
from pychromecast.controllers.dashcast import APP_NAMESPACE as DASHCAST_KANAAL
from zeroconf import ServiceStateChange

if TYPE_CHECKING:
    from collections.abc import Callable

    from pychromecast.controllers.receiver import CastStatus
    from zeroconf.asyncio import AsyncServiceInfo

    from .plugin import MuziekschermPlugin

# Een apparaat meldt met getallen wat het kan. Dit getal betekent: er zit een scherm aan.
HEEFT_SCHERM = 1

WACHT_OP_VERBINDING = 10.0
WACHT_OP_DASHCAST = 30.0


class Televisie:
    """Een tv, en de verbinding ermee zolang onze pagina erop staat."""

    def __init__(self, apparaat_id: UUID, naam: str, model: str, adres: str, poort: int) -> None:
        """Onthoud waar de tv te vinden is. Er wordt nog niet verbonden."""
        self.apparaat_id = apparaat_id
        self.naam = naam
        self.model = model
        self.adres = adres
        self.poort = poort
        self.cast: pychromecast.Chromecast | None = None

    def toon(self, pagina: str) -> None:
        """
        Open de pagina op de tv. Dit wacht op de tv, dus nooit rechtstreeks aanroepen.

        :param pagina: Het volledige adres van de pagina.
        :raises TimeoutError: Als de tv niet op tijd reageert.
        """
        self.verbreek()
        cast = pychromecast.get_chromecast_from_host(
            (self.adres, self.poort, self.apparaat_id, self.model, self.naam)
        )
        self.cast = cast
        cast.wait(timeout=WACHT_OP_VERBINDING)
        if not cast.socket_client.is_connected:
            msg = f"Cannot connect to {self.naam}"
            raise TimeoutError(msg)

        # Altijd opnieuw starten. Een DashCast die al een pagina toont, luistert niet meer.
        cast.socket_client.receiver_controller.launch_app(APP_DASHCAST, force_launch=True)

        uiterlijk = time.monotonic() + WACHT_OP_DASHCAST
        while DASHCAST_KANAAL not in cast.socket_client.app_namespaces:
            if time.monotonic() > uiterlijk:
                msg = f"DashCast does not start on {self.naam}"
                raise TimeoutError(msg)
            time.sleep(0.1)

        # Heel even wachten, zodat de app klaar is om te luisteren
        time.sleep(1)

        # 'force' opent de pagina rechtstreeks. In een kader blokkeert de tv een http-pagina.
        cast.socket_client.send_app_message(
            DASHCAST_KANAAL,
            {
                "url": pagina,
                "force": True,
                "reload": False,
                "reload_time": 0,
                "sessionId": cast.status.session_id if cast.status else None,
            },
        )

    def sluit(self) -> None:
        """Haal de pagina van de tv, maar alleen als die er nog op staat."""
        if self.cast and self.cast.socket_client.is_connected and self.cast.app_id == APP_DASHCAST:
            self.cast.quit_app()
        self.verbreek()

    def verbreek(self) -> None:
        """Verbreek de verbinding. De tv zelf blijft doen wat hij deed."""
        cast, self.cast = self.cast, None
        if cast:
            with suppress(TimeoutError):
                cast.disconnect(timeout=5)


class Meeluisteraar:
    """Merkt het als iemand op de tv iets anders gaat kijken."""

    def __init__(self, bij_andere_app: Callable[[], None]) -> None:
        """Onthoud wat er moet gebeuren als onze pagina weg is."""
        self._bij_andere_app = bij_andere_app

    def new_cast_status(self, status: CastStatus) -> None:
        """Pychromecast roept dit aan bij elke verandering op de tv."""
        if status.app_id != APP_DASHCAST:
            self._bij_andere_app()


class Televisies:
    """Houdt bij welke tv's er zijn en zet ze in het menu van Music Assistant."""

    def __init__(self, plugin: MuziekschermPlugin) -> None:
        """Onthoud bij welke plugin de tv's horen."""
        self.plugin = plugin
        self.mass = plugin.mass
        self.logger = plugin.logger
        self.gevonden: dict[str, Televisie] = {}
        self._uit_menu: dict[str, Callable[[], None]] = {}

    async def verwerk_melding(
        self, naam: str, verandering: ServiceStateChange, info: AsyncServiceInfo | None
    ) -> None:
        """Voeg een tv toe, werk zijn adres bij, of haal hem weg."""
        if verandering == ServiceStateChange.Removed:
            await self._verwijder(naam)
            return

        televisie = self._lees_apparaat(info) if info else None
        if televisie is None:
            return

        if bekende := self.gevonden.get(naam):
            # Een tv kan een nieuw adres krijgen van je router. De verbinding laten we staan.
            bekende.adres, bekende.poort = televisie.adres, televisie.poort
            return

        self.gevonden[naam] = televisie
        self._zet_in_menu(naam, televisie)

    def _lees_apparaat(self, info: AsyncServiceInfo) -> Televisie | None:
        """Lees wat een apparaat over zichzelf vertelt. Geeft None als er geen scherm aan zit."""
        eigenschappen = info.decoded_properties
        adressen = info.parsed_addresses()
        try:
            kan = int(eigenschappen.get("ca") or 0)
            apparaat_id = UUID(eigenschappen.get("id") or "")
        except ValueError:
            return None

        if not kan & HEEFT_SCHERM or not adressen:
            return None

        return Televisie(
            apparaat_id=apparaat_id,
            naam=eigenschappen.get("fn") or "TV",
            model=eigenschappen.get("md") or "",
            adres=adressen[0],
            poort=info.port or 8009,
        )

    def _zet_in_menu(self, naam: str, televisie: Televisie) -> None:
        """Voeg de tv toe aan het menu bij het tv-icoon."""

        async def bij_tonen(_soort: DashboardType, speler_id: str | None) -> None:
            await self._toon(televisie, speler_id)

        async def bij_verbergen() -> None:
            await asyncio.to_thread(televisie.sluit)

        self._uit_menu[naam] = self.mass.dashboard.register_dashboard_handler(
            DashboardDevice(
                dashboard_id=self._menu_id(televisie),
                # Music Assistant zet dezelfde tv zelf ook in de lijst. Zo zie je het verschil.
                name=f"{televisie.naam} ({self.plugin.name})",
                supported_types={DashboardType.NOW_PLAYING},
                provider_domain_hint=self.plugin.domain,
            ),
            bij_tonen,
            bij_verbergen,
        )

    async def _toon(self, televisie: Televisie, speler_id: str | None) -> None:
        """Open de pagina op de tv, voor de speler die de gebruiker bekeek."""
        pagina = self.plugin.paginaadres
        if speler_id:
            pagina += "?" + urlencode({"player": speler_id})

        try:
            await asyncio.to_thread(televisie.toon, pagina)
        except (TimeoutError, pychromecast.error.PyChromecastError) as fout:
            await asyncio.to_thread(televisie.verbreek)
            msg = f"{televisie.naam} does not show the page: {fout}"
            raise PlayerUnavailableError(msg) from fout

        cast = televisie.cast
        if cast is None:
            return

        def bij_andere_app() -> None:
            # Dit komt uit een andere draad, dus eerst terug naar Music Assistant
            self.mass.loop.call_soon_threadsafe(self._niet_meer_in_beeld, televisie, cast)

        cast.register_status_listener(Meeluisteraar(bij_andere_app))

    def _niet_meer_in_beeld(self, televisie: Televisie, cast: Any) -> None:
        """Werk het menu bij als de tv iets anders is gaan doen."""
        # Een oude verbinding telt niet meer mee
        if televisie.cast is not cast:
            return
        self.mass.dashboard.end_session(self._menu_id(televisie), "the TV shows something else")
        self.mass.create_task(asyncio.to_thread(televisie.verbreek))

    async def _verwijder(self, naam: str) -> None:
        """Haal een tv uit het menu en verbreek de verbinding."""
        if uit_menu := self._uit_menu.pop(naam, None):
            uit_menu()
        if televisie := self.gevonden.pop(naam, None):
            await asyncio.to_thread(televisie.verbreek)

    async def stop(self) -> None:
        """Sluit onze pagina op elke tv en maak het menu leeg."""
        for naam, televisie in list(self.gevonden.items()):
            with suppress(TimeoutError, pychromecast.error.PyChromecastError):
                await asyncio.to_thread(televisie.sluit)
            await self._verwijder(naam)

    @staticmethod
    def _menu_id(televisie: Televisie) -> str:
        return f"music_screen_{televisie.apparaat_id}"
