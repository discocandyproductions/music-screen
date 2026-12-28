"""
Muziekscherm: een plugin voor Music Assistant.

De plugin deelt een schermvullende muziekpagina op je thuisnetwerk. Een tv of tablet
hoeft daardoor niet in te loggen en krijgt nooit een sleutel in handen.

- plugin.py: start alles op en bevat de instellingen
- pagina.py: levert de pagina en geeft door wat er speelt
- tv.py: zet de pagina op een tv met Google Cast
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .plugin import MuziekschermPlugin

if TYPE_CHECKING:
    from music_assistant_models.config_entries import ProviderConfig
    from music_assistant_models.provider import ProviderManifest

    from music_assistant.mass import MusicAssistant
    from music_assistant.models import ProviderInstanceType


async def setup(
    mass: MusicAssistant, manifest: ProviderManifest, config: ProviderConfig
) -> ProviderInstanceType:
    """Start de plugin. Music Assistant roept dit zelf aan."""
    return MuziekschermPlugin(mass, manifest, config, set())
