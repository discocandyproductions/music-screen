"""Het hart van de plugin: opstarten, afsluiten en de instellingen."""

from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import urlencode

from music_assistant_models.config_entries import ConfigEntry, ConfigValueOption
from music_assistant_models.enums import ConfigEntryType

from music_assistant.models.plugin import PluginProvider

from .code import maak_code
from .pagina import PAGINA_ADRES, Muziekpagina
from .tv import Televisies

if TYPE_CHECKING:
    from music_assistant_models.config_entries import ProviderConfig
    from music_assistant_models.enums import ProviderFeature
    from music_assistant_models.provider import ProviderManifest
    from zeroconf import ServiceStateChange
    from zeroconf.asyncio import AsyncServiceInfo

    from music_assistant.mass import MusicAssistant

# Bij deze keuze volgt de pagina vanzelf de speler die muziek afspeelt
AUTOMATISCH = "__auto__"

# De weergaven van het scherm
GEWOON = "normal"
MEEZINGEN = "sing_along"
ZONDER_SONGTEKST = "no_lyrics"


class MuziekschermPlugin(PluginProvider):
    """Toont wat er speelt op elk scherm in huis."""

    def __init__(
        self,
        mass: MusicAssistant,
        manifest: ProviderManifest,
        config: ProviderConfig,
        supported_features: set[ProviderFeature],
    ) -> None:
        """Maak de onderdelen aan. Er start hier nog niets."""
        super().__init__(mass, manifest, config, supported_features)
        self.pagina = Muziekpagina(self)
        self.televisies = Televisies(self)

    async def loaded_in_mass(self) -> None:
        """Start de pagina, zodra Music Assistant de plugin heeft geladen."""
        await super().loaded_in_mass()
        self._neem_oude_keuzes_over()
        self._werk_code_bij()
        await self.pagina.start()

    async def unload(self, is_removed: bool = False) -> None:
        """Ruim alles op bij uitzetten, bijwerken of verwijderen."""
        await self.televisies.stop()
        await self.pagina.stop()

    async def on_mdns_service_state_change(
        self, name: str, state_change: ServiceStateChange, info: AsyncServiceInfo | None
    ) -> None:
        """Music Assistant meldt hier elk Google Cast-apparaat dat verschijnt of verdwijnt."""
        await self.televisies.verwerk_melding(name, state_change, info)

    def _neem_oude_keuzes_over(self) -> None:
        """Zet keuzes uit versie 0.1.7 en ouder om, zodat een update het scherm niet verandert."""
        instellingen = self.mass.config
        oud = {
            naam: instellingen.get_raw_provider_config_value(self.instance_id, naam)
            for naam in ("show_lyrics", "moving_words", "spinning_cd")
        }

        # Music Assistant bewaart alleen wat iemand zelf heeft veranderd, en standaard stond alles aan
        if oud["show_lyrics"] is False:
            instellingen.set_raw_provider_config_value(self.instance_id, "view", ZONDER_SONGTEKST)
        if oud["moving_words"] is False or oud["spinning_cd"] is False:
            instellingen.set_raw_provider_config_value(self.instance_id, "calm", True)

        # Daarna weg, anders draait een oude keuze bij elke start een nieuwe keuze terug
        for naam, waarde in oud.items():
            if waarde is not None:
                instellingen.remove(f"providers/{self.instance_id}/values/{naam}")

    def _werk_code_bij(self) -> None:
        """Bedenk een code als die nodig is, en vergeet hem als je de code uitzet."""
        # Zo krijg je met uit en weer aan een nieuwe code, als de oude is uitgelekt
        moet_aan = bool(self.get_config_value("use_code", False))
        if moet_aan == bool(self.code):
            return
        self.mass.config.set_raw_provider_config_value(
            self.instance_id, "code", maak_code() if moet_aan else "", immediate=True
        )

    @property
    def code(self) -> str:
        """De geheime code, of leeg als je die niet gebruikt."""
        return str(self.get_config_value("code", "") or "")

    @property
    def paginaadres(self) -> str:
        """Het volledige adres dat iemand op een tablet of tv kan openen."""
        return self.maak_paginaadres()

    def maak_paginaadres(self, speler_id: str | None = None) -> str:
        """
        Maak het volledige adres van de pagina, met de code als die aanstaat.

        :param speler_id: De speler die de pagina moet volgen, of None voor de gewone keuze.
        """
        # Bewust het gewone adres in huis, ook als er een adres voor buitenshuis is ingesteld.
        # Zo werkt het zonder internet en hoeft de pagina nooit naar buiten.
        webserver = self.mass.webserver
        soort = "https" if webserver.base_url.startswith("https://") else "http"
        adres = f"{soort}://{webserver.publish_ip}:{webserver.publish_port}{PAGINA_ADRES}"

        extra = {}
        if speler_id:
            extra["player"] = speler_id
        # De code als laatste, dan is hij in de instellingen makkelijk te vinden
        if self.code:
            extra["code"] = self.code
        return f"{adres}?{urlencode(extra)}" if extra else adres

    @property
    def gekozen_speler(self) -> str | None:
        """De speler uit de instellingen, of None om vanzelf te volgen."""
        keuze = str(self.get_config_value("player", AUTOMATISCH) or AUTOMATISCH)
        return None if keuze == AUTOMATISCH else keuze

    @property
    def pagina_instellingen(self) -> dict[str, bool | int]:
        """De keuzes die de pagina zelf nodig heeft. De namen staan ook in de pagina."""
        weergave = self.get_config_value("view", GEWOON)
        beweegt = not self.get_config_value("calm", False)
        return {
            "MEEZINGEN": weergave == MEEZINGEN,
            "SONGTEKST_TONEN": weergave != ZONDER_SONGTEKST,
            "WOORDEN_BEWEGEN": beweegt,
            "CD_DRAAIT": beweegt,
            "CD_ROLT_ELKE": int(str(self.get_config_value("roll_seconds", 40))),
            "FOTO_WISSELT_NA": int(str(self.get_config_value("photo_seconds", 20))),
        }

    async def get_config_entries(self) -> tuple[ConfigEntry, ...]:
        """Geef de instellingen die Music Assistant op het scherm van de plugin toont."""
        spelers = sorted(self.mass.players.all_players(), key=lambda speler: speler.name.lower())

        return (
            ConfigEntry(
                key="address",
                type=ConfigEntryType.LABEL,
                translation_params=[self.paginaadres],
            ),
            ConfigEntry(
                key="player",
                type=ConfigEntryType.STRING,
                required=False,
                default_value=AUTOMATISCH,
                options=[
                    ConfigValueOption(AUTOMATISCH),
                    *(ConfigValueOption(speler.player_id, title=speler.name) for speler in spelers),
                ],
            ),
            ConfigEntry(
                key="view",
                type=ConfigEntryType.STRING,
                default_value=GEWOON,
                options=[
                    ConfigValueOption(GEWOON),
                    ConfigValueOption(MEEZINGEN),
                    ConfigValueOption(ZONDER_SONGTEKST),
                ],
            ),
            ConfigEntry(key="calm", type=ConfigEntryType.BOOLEAN, default_value=False),
            ConfigEntry(key="use_code", type=ConfigEntryType.BOOLEAN, default_value=False),
            # Bijna niemand verandert deze twee, dus Music Assistant laat ze pas op verzoek zien
            ConfigEntry(
                key="roll_seconds",
                type=ConfigEntryType.INTEGER,
                default_value=40,
                range=(0, 600),
                advanced=True,
            ),
            ConfigEntry(
                key="photo_seconds",
                type=ConfigEntryType.INTEGER,
                default_value=20,
                range=(0, 300),
                advanced=True,
            ),
            # De plugin vult deze zelf in. Je ziet de code in het adres hierboven.
            ConfigEntry(
                key="code",
                type=ConfigEntryType.STRING,
                required=False,
                default_value="",
                hidden=True,
            ),
        )
