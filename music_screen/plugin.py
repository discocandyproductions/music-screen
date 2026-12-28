"""Het hart van de plugin: opstarten, afsluiten en de instellingen."""

from __future__ import annotations

from typing import TYPE_CHECKING

from music_assistant_models.config_entries import ConfigEntry, ConfigValueOption
from music_assistant_models.enums import ConfigEntryType

from music_assistant.models.plugin import PluginProvider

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

    @property
    def paginaadres(self) -> str:
        """Het volledige adres dat iemand op een tablet of tv kan openen."""
        # Bewust het gewone adres in huis, ook als er een adres voor buitenshuis is ingesteld.
        # Zo werkt het zonder internet en hoeft de pagina nooit naar buiten.
        webserver = self.mass.webserver
        soort = "https" if webserver.base_url.startswith("https://") else "http"
        return f"{soort}://{webserver.publish_ip}:{webserver.publish_port}{PAGINA_ADRES}"

    @property
    def gekozen_speler(self) -> str | None:
        """De speler uit de instellingen, of None om vanzelf te volgen."""
        keuze = str(self.get_config_value("player", AUTOMATISCH) or AUTOMATISCH)
        return None if keuze == AUTOMATISCH else keuze

    @property
    def pagina_instellingen(self) -> dict[str, bool | int]:
        """De keuzes die de pagina zelf nodig heeft. De namen staan ook in de pagina."""
        return {
            "SONGTEKST_TONEN": bool(self.get_config_value("show_lyrics", True)),
            "WOORDEN_BEWEGEN": bool(self.get_config_value("moving_words", True)),
            "CD_DRAAIT": bool(self.get_config_value("spinning_cd", True)),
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
            ConfigEntry(key="show_lyrics", type=ConfigEntryType.BOOLEAN, default_value=True),
            ConfigEntry(key="moving_words", type=ConfigEntryType.BOOLEAN, default_value=True),
            ConfigEntry(key="spinning_cd", type=ConfigEntryType.BOOLEAN, default_value=True),
            ConfigEntry(
                key="photo_seconds",
                type=ConfigEntryType.INTEGER,
                default_value=20,
                range=(0, 300),
            ),
        )
