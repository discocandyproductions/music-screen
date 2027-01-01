"""Tests van de plugin, in een echte Music Assistant server."""

import asyncio
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import aiohttp
import pytest
from music_assistant_models.enums import EventType, ProviderTier
from music_assistant_models.player_queue import PlayerQueue
from zeroconf import ServiceStateChange

from music_assistant.mass import MusicAssistant
from music_assistant.models.plugin import PluginProvider
from tests import DOMAIN, REPOSITORY

TV_ID = "11111111-2222-3333-4444-555555555555"


@pytest.fixture
async def plugin(mass: MusicAssistant) -> PluginProvider:
    """Zet de plugin aan, zoals een gebruiker dat in de instellingen doet."""
    stap = await mass.config.setup_provider(DOMAIN)
    assert stap.result is not None
    gevonden = mass.get_provider(stap.result["instance_id"])
    assert isinstance(gevonden, PluginProvider)

    # Music Assistant start de pagina net iets later dan de plugin zelf
    async with asyncio.timeout(10), aiohttp.ClientSession() as browser:
        while (await browser.get(f"{_server(mass)}/screen")).status == 404:  # noqa: ASYNC110
            await asyncio.sleep(0.05)
    return gevonden


def _server(mass: MusicAssistant) -> str:
    return mass.webserver.internal_base_url


async def _vraag(verbinding: Any, opdracht: str, **gegevens: Any) -> dict[str, Any]:
    """Stel een vraag zoals de pagina dat doet, en geef het antwoord."""
    await verbinding.send_json({"message_id": "1", "command": opdracht, "args": gegevens})
    async with asyncio.timeout(5):
        while True:
            bericht: dict[str, Any] = await verbinding.receive_json()
            if bericht.get("message_id") == "1":
                return bericht


async def test_plugin_wordt_geladen(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """Music Assistant ziet de plugin als een plugin van een gebruiker."""
    assert mass.get_provider_manifest(DOMAIN).tier == ProviderTier.COMMUNITY
    assert (await plugin.get_config_entries())[0].key == "address"


async def test_pagina_zonder_inloggen(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """De pagina opent zonder sleutel, met de instellingen erin."""
    async with (
        aiohttp.ClientSession() as browser,
        browser.get(f"{_server(mass)}/screen") as antwoord,
    ):
        tekst = await antwoord.text()
    assert antwoord.status == 200
    assert '"FOTO_WISSELT_NA": 20' in tekst
    assert '"CD_ROLT_ELKE": 40' in tekst
    # Wie de plugin al heeft, houdt na een update de gewone weergave
    assert '"MEEZINGEN": false' in tekst
    assert "/*INSTELLINGEN*/" not in tekst


@pytest.mark.parametrize(
    "kop",
    [{"X-Forwarded-For": "8.8.8.8"}, {"X-Forwarded-For": "onzin"}, {"Via": "1.1 ergens"}],
)
async def test_niet_via_internet(
    mass: MusicAssistant, plugin: PluginProvider, kop: dict[str, str]
) -> None:
    """Wie via een tussenstation van buiten komt, krijgt de pagina niet."""
    async with (
        aiohttp.ClientSession() as browser,
        browser.get(f"{_server(mass)}/screen", headers=kop) as antwoord,
    ):
        assert antwoord.status == 403


async def test_icoon_voor_de_ipad(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """De pagina wijst naar een icoon dat bestaat, en dat blijft net als de pagina in huis."""
    icoon = f"{_server(mass)}/screen/icon.png"
    async with aiohttp.ClientSession() as browser:
        pagina = await (await browser.get(f"{_server(mass)}/screen")).text()
        assert 'rel="apple-touch-icon" href="/screen/icon.png"' in pagina

        antwoord = await browser.get(icoon)
        assert antwoord.status == 200
        assert antwoord.content_type == "image/png"
        assert (await antwoord.read()).startswith(b"\x89PNG")

        van_buiten = await browser.get(icoon, headers={"X-Forwarded-For": "8.8.8.8"})
        assert van_buiten.status == 403


async def test_andere_website_kijkt_niet_mee(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """Een vreemde website in je browser kan de verbinding niet gebruiken."""
    async with aiohttp.ClientSession() as browser:
        with pytest.raises(aiohttp.WSServerHandshakeError):
            await browser.ws_connect(f"{_server(mass)}/screen/ws", origin="https://vreemd.example")


@pytest.mark.parametrize(
    "opdracht",
    ["players/cmd/volume_set", "player_queues/pause", "config/providers", "auth/users", "auth"],
)
async def test_bedienen_kan_niet(
    mass: MusicAssistant, plugin: PluginProvider, opdracht: str
) -> None:
    """Een scherm kan alleen kijken."""
    async with (
        aiohttp.ClientSession() as browser,
        browser.ws_connect(f"{_server(mass)}/screen/ws", origin=_server(mass)) as verbinding,
    ):
        assert "error_code" in await _vraag(verbinding, opdracht)


async def test_alleen_items_die_spelen(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """Een scherm kan niet door de hele muziekbibliotheek bladeren."""
    async with (
        aiohttp.ClientSession() as browser,
        browser.ws_connect(f"{_server(mass)}/screen/ws", origin=_server(mass)) as verbinding,
    ):
        assert (await _vraag(verbinding, "player_queues/all"))["result"] == []
        antwoord = await _vraag(
            verbinding,
            "music/item",
            media_type="artist",
            item_id="1",
            provider_instance_id_or_domain="library",
        )
        assert "error_code" in antwoord


async def test_melding_komt_op_het_scherm(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """Een verandering in de muziek gaat meteen naar het scherm."""
    async with (
        aiohttp.ClientSession() as browser,
        browser.ws_connect(f"{_server(mass)}/screen/ws", origin=_server(mass)) as verbinding,
    ):
        await _vraag(verbinding, "time")
        rij = PlayerQueue(
            queue_id="keuken", active=True, display_name="Keuken", available=True, items=0
        )
        mass.signal_event(EventType.QUEUE_UPDATED, object_id="keuken", data=rij)
        async with asyncio.timeout(5):
            bericht = await verbinding.receive_json()
    assert bericht["event"] == "queue_updated"
    assert bericht["data"]["display_name"] == "Keuken"


async def test_trage_vraag_houdt_niets_op(
    mass: MusicAssistant, plugin: PluginProvider, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Een songtekst die lang op zich laat wachten, houdt de hoes en foto's niet tegen."""
    scherm_klasse = sys.modules[f"{type(plugin).__module__.rpartition('.')[0]}.pagina"].Scherm
    echt_antwoord = scherm_klasse._zoek_antwoord  # noqa: SLF001
    songtekst_gevonden = asyncio.Event()

    async def nep_antwoord(scherm: Any, opdracht: Any, gegevens: dict[str, Any]) -> Any:
        if opdracht == "metadata/get_track_lyrics":
            await songtekst_gevonden.wait()
            return ["tekst", None]
        return await echt_antwoord(scherm, opdracht, gegevens)

    monkeypatch.setattr(scherm_klasse, "_zoek_antwoord", nep_antwoord)

    async with (
        aiohttp.ClientSession() as browser,
        browser.ws_connect(f"{_server(mass)}/screen/ws", origin=_server(mass)) as verbinding,
        asyncio.timeout(5),
    ):
        await verbinding.send_json(
            {"message_id": "traag", "command": "metadata/get_track_lyrics", "args": {}}
        )
        await verbinding.send_json({"message_id": "snel", "command": "time", "args": {}})
        assert (await verbinding.receive_json())["message_id"] == "snel"

        songtekst_gevonden.set()
        assert (await verbinding.receive_json())["message_id"] == "traag"


@pytest.mark.parametrize(
    ("bestanden", "gevonden"),
    [
        (["fanart1.jpg", "fanart2.png"], ["fanart1.jpg", "fanart2.png"]),
        # Sommige verzamelingen beginnen bij 2
        (["fanart2.jpg", "fanart3.jpg"], ["fanart2.jpg", "fanart3.jpg"]),
        (["fanart.jpg"], []),
        # Na twee lege nummers houdt het zoeken op
        (["fanart1.jpg", "fanart4.jpg"], ["fanart1.jpg"]),
        (
            [f"fanart{nummer}.jpg" for nummer in range(1, 21)],
            [f"fanart{n}.jpg" for n in range(1, 9)],
        ),
    ],
)
async def test_genummerde_fanarts(
    plugin: PluginProvider, bestanden: list[str], gevonden: list[str]
) -> None:
    """Genummerde foto's uit Kodi doen mee, en het zoeken houdt altijd op."""
    fotos = sys.modules[f"{type(plugin).__module__.rpartition('.')[0]}.fotos"]

    async def bestaat(pad: str) -> bool:
        return pad.removeprefix("Artiest/") in bestanden

    mass = SimpleNamespace(get_provider=lambda _bron: SimpleNamespace(exists=bestaat))
    koppeling = SimpleNamespace(
        provider_domain="filesystem_local", provider_instance="nas", item_id="Artiest"
    )
    artiest = SimpleNamespace(provider_mappings=[koppeling])
    antwoord = await fotos.zoek_genummerde_fotos(mass, artiest)
    assert [foto.path for foto in antwoord] == [f"Artiest/{naam}" for naam in gevonden]


async def test_geen_fanarts_zoeken_in_de_cloud(plugin: PluginProvider) -> None:
    """Bij een clouddienst zou elke controle een verzoek over internet zijn."""
    fotos = sys.modules[f"{type(plugin).__module__.rpartition('.')[0]}.fotos"]
    koppeling = SimpleNamespace(
        provider_domain="filesystem_onedrive", provider_instance="wolk", item_id="Artiest"
    )
    artiest = SimpleNamespace(provider_mappings=[koppeling])
    # Zonder mass: elke vraag aan de bron zou hier een fout geven
    assert await fotos.zoek_genummerde_fotos(None, artiest) == []


def _apparaat(kan: str) -> Any:
    """Maak een melding zoals een Google Cast-apparaat die op het netwerk zet."""
    return SimpleNamespace(
        decoded_properties={"id": TV_ID, "fn": "Tv in woonkamer", "md": "BRAVIA", "ca": kan},
        parsed_addresses=lambda: ["192.0.2.10"],
        port=8009,
    )


async def test_tv_komt_in_het_menu(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """Een tv verschijnt bij het tv-icoon en verdwijnt weer."""
    await plugin.on_mdns_service_state_change("tv", ServiceStateChange.Added, _apparaat("5"))
    namen = [apparaat.name for apparaat in await mass.dashboard.get_dashboards()]
    assert any(naam.startswith("Tv in woonkamer (") for naam in namen)

    await plugin.on_mdns_service_state_change("tv", ServiceStateChange.Removed, None)
    assert not await mass.dashboard.get_dashboards()


async def test_luidspreker_komt_niet_in_het_menu(
    mass: MusicAssistant, plugin: PluginProvider
) -> None:
    """Een luidspreker zonder scherm hoort niet in de lijst."""
    await plugin.on_mdns_service_state_change("box", ServiceStateChange.Added, _apparaat("4"))
    assert not await mass.dashboard.get_dashboards()


async def test_uitzetten_ruimt_op(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """Na uitzetten is de pagina weg en staat er geen tv meer in het menu."""
    await plugin.on_mdns_service_state_change("tv", ServiceStateChange.Added, _apparaat("5"))
    await mass.config.remove_provider_config(plugin.instance_id)
    assert not await mass.dashboard.get_dashboards()
    async with (
        aiohttp.ClientSession() as browser,
        browser.get(f"{_server(mass)}/screen") as antwoord,
    ):
        assert "MUZIEKSCHERM" not in await antwoord.text()


def test_pagina_is_bijgewerkt() -> None:
    """pagina.html hoort bij de huidige bron. Zo niet: voer scripts/bouw_pagina.py uit."""
    ruimte: dict[str, Any] = {
        "__file__": str(REPOSITORY / "scripts" / "bouw_pagina.py"),
        "__name__": "x",
    }
    exec(Path(ruimte["__file__"]).read_text(encoding="utf-8"), ruimte)  # noqa: S102
    assert (REPOSITORY / DOMAIN / "pagina.html").read_text(encoding="utf-8") == ruimte["bouw"]()


def test_geen_eigen_gegevens_in_de_pagina() -> None:
    """Er mag niets van het huis van de maker in de plugin zitten."""
    for bestand in (REPOSITORY / DOMAIN).rglob("*"):
        if bestand.suffix in {".py", ".html", ".json"}:
            tekst = bestand.read_text(encoding="utf-8")
            assert "192.168." not in tekst, bestand.name
            assert "Denon" not in tekst, bestand.name


def test_vertaling_is_compleet() -> None:
    """Elke tekst staat ook in het Nederlands."""
    engels = json.loads((REPOSITORY / DOMAIN / "strings.json").read_text(encoding="utf-8"))
    nederlands = json.loads(
        (REPOSITORY / DOMAIN / "translations" / "nl.json").read_text(encoding="utf-8")
    )
    assert engels["config_entries"].keys() == nederlands["config_entries"].keys()


def test_schermteksten_zijn_compleet() -> None:
    """Elke taal van het scherm heeft dezelfde teksten, anders blijft er ergens een plek leeg."""
    pagina = (REPOSITORY / DOMAIN / "pagina.html").read_text(encoding="utf-8")
    blok = pagina.split("var ALLE_TEKSTEN = {", 1)[1].split("\n  };", 1)[0]

    # Een taal begint met vier spaties, de teksten daarin met zes of meer
    delen = re.split(r"^ {4}(\w+): \{$", blok, flags=re.MULTILINE)[1:]
    talen = {
        taal: re.findall(r"^ {6,8}(\w+):", teksten, flags=re.MULTILINE)
        for taal, teksten in zip(delen[::2], delen[1::2], strict=True)
    }

    assert {"nl", "en"} <= talen.keys()
    assert talen["en"]
    assert all(teksten == talen["en"] for teksten in talen.values())


async def test_verouderde_pagina_laadt_opnieuw(
    mass: MusicAssistant, plugin: PluginProvider
) -> None:
    """Na een update laadt een open pagina opnieuw, in plaats van de oude versie te tonen."""
    adres = f"{_server(mass)}/screen"
    async with aiohttp.ClientSession() as browser:
        pagina = await (await browser.get(adres)).text()
        gevonden = re.search(r'"VERSIE": "(\w+)"', pagina)
        assert gevonden

        oud = await browser.ws_connect(
            f"{adres}/ws?version=oud", origin=_server(mass), autoclose=False
        )
        await oud.receive(timeout=5)
        assert oud.close_code == 4401

        # De huidige pagina werkt, en ook een pagina van voor deze controle
        for goed in (f"?version={gevonden[1]}", ""):
            async with browser.ws_connect(f"{adres}/ws{goed}", origin=_server(mass)) as huidig:
                assert "result" in await _vraag(huidig, "time")


async def _zet_code(mass: MusicAssistant, plugin: PluginProvider, aan: bool) -> Any:
    """Zet de code aan of uit zoals een gebruiker dat doet, en geef de herladen plugin."""
    await mass.config.save_provider_config(DOMAIN, {"use_code": aan}, plugin.instance_id)
    verwacht = 401 if aan else 200
    async with asyncio.timeout(10), aiohttp.ClientSession() as browser:
        while (await browser.get(f"{_server(mass)}/screen")).status != verwacht:  # noqa: ASYNC110
            await asyncio.sleep(0.05)
    return mass.get_provider(plugin.instance_id)


async def test_geheime_code(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """Met de code aan komt alleen wie de code heeft bij de pagina en de verbinding."""
    met_code = await _zet_code(mass, plugin, aan=True)
    code = met_code.code
    pagina = f"{_server(mass)}/screen"
    assert met_code.paginaadres.endswith(f"/screen?code={code}")
    assert met_code.maak_paginaadres("a b").endswith(f"/screen?player=a+b&code={code}")

    async with aiohttp.ClientSession() as browser:
        for fout in ("", "?code=", "?code=fout", "?code=é"):
            antwoord = await browser.get(pagina + fout)
            tekst = await antwoord.text()
            assert antwoord.status == 401
            assert code not in tekst
            assert "MUZIEKSCHERM" not in tekst

            verbinding = await browser.ws_connect(
                f"{pagina}/ws{fout}", origin=_server(mass), autoclose=False
            )
            await verbinding.receive(timeout=5)
            assert verbinding.close_code == 4401

        # Hoofdletters en een vergeten streepje maken niet uit
        for goed in (code, code.replace("-", "").upper()):
            assert (await browser.get(f"{pagina}?code={goed}")).status == 200

        async with browser.ws_connect(
            f"{pagina}/ws?code={code}", origin=_server(mass)
        ) as verbinding:
            assert "result" in await _vraag(verbinding, "time")

        # De code vervangt de controle op het thuisnetwerk niet
        van_buiten = await browser.get(
            f"{pagina}?code={code}", headers={"X-Forwarded-For": "8.8.8.8"}
        )
        assert van_buiten.status == 403


async def test_code_blijft_en_vernieuwt(mass: MusicAssistant, plugin: PluginProvider) -> None:
    """Een andere instelling laat de code staan. Uit en weer aan geeft een nieuwe."""
    eerste = (await _zet_code(mass, plugin, aan=True)).code
    await mass.config.save_provider_config(DOMAIN, {"spinning_cd": False}, plugin.instance_id)
    await asyncio.sleep(1)
    assert (await _zet_code(mass, plugin, aan=True)).code == eerste

    zonder = await _zet_code(mass, plugin, aan=False)
    assert zonder.paginaadres.endswith("/screen")
    assert (await _zet_code(mass, plugin, aan=True)).code != eerste


@pytest.mark.parametrize(
    ("oud", "weergave", "rustig"),
    [
        ({}, "normal", False),
        ({"show_lyrics": False}, "no_lyrics", False),
        ({"moving_words": False}, "normal", True),
        ({"view": "sing_along", "spinning_cd": False}, "sing_along", True),
        ({"show_lyrics": True, "moving_words": True}, "normal", False),
    ],
)
async def test_oude_keuzes_blijven_bewaard(
    mass: MusicAssistant, plugin: PluginProvider, oud: dict[str, Any], weergave: str, rustig: bool
) -> None:
    """Wie iets had uitgezet, houdt dat na een update. En daarna telt alleen de nieuwe keuze."""
    plek = f"providers/{plugin.instance_id}/values"
    for naam, waarde in oud.items():
        mass.config.set(f"{plek}/{naam}", waarde)

    await mass.load_provider(plugin.instance_id)
    nieuw: Any = mass.get_provider(plugin.instance_id)
    assert nieuw is not plugin
    async with asyncio.timeout(10):
        while "show_lyrics" in (mass.config.get(plek) or {}):  # noqa: ASYNC110
            await asyncio.sleep(0.05)

    keuzes = nieuw.pagina_instellingen
    assert nieuw.get_config_value("view") == weergave
    assert keuzes["MEEZINGEN"] is (weergave == "sing_along")
    assert keuzes["SONGTEKST_TONEN"] is (weergave != "no_lyrics")
    assert keuzes["WOORDEN_BEWEGEN"] is keuzes["CD_DRAAIT"] is not rustig
    assert not {"show_lyrics", "moving_words", "spinning_cd"} & set(mass.config.get(plek) or {})

    # Een keuze van na de update blijft staan, ook na opnieuw opstarten
    await mass.config.save_provider_config(
        DOMAIN, {"view": "normal", "calm": False}, plugin.instance_id
    )
    await mass.load_provider(plugin.instance_id)
    nieuw = mass.get_provider(plugin.instance_id)
    assert nieuw.pagina_instellingen["SONGTEKST_TONEN"] is True
    assert nieuw.pagina_instellingen["CD_DRAAIT"] is True
