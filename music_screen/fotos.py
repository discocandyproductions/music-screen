"""
Zoekt extra achtergrondfoto's in de map van een artiest.

Kodi nummert ze: fanart1.jpg, fanart2.jpg enzovoort. Music Assistant leest alleen fanart.jpg.
Wie van Kodi komt heeft de rest vaak al staan, dus die zoeken we hier zelf.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from music_assistant_models.enums import ImageType
from music_assistant_models.errors import MusicAssistantError
from music_assistant_models.media_items import MediaItemImage

if TYPE_CHECKING:
    from music_assistant_models.media_items import Artist

    from music_assistant.mass import MusicAssistant

# Alleen mappen in huis. Bij een clouddienst is elke controle een verzoek over internet.
EIGEN_MAPPEN = {"filesystem_local", "filesystem_smb", "filesystem_nfs"}

EXTENSIES = ("jpg", "jpeg", "png")

# Meer foto's toont de pagina niet per artiest
MAXIMUM_FOTOS = 8

# De ene verzameling begint bij 1 en de andere bij 2. Na twee lege nummers stoppen we.
MAXIMUM_GEMIST = 2


async def zoek_genummerde_fotos(mass: MusicAssistant, artiest: Artist) -> list[MediaItemImage]:
    """
    Geef de genummerde fanarts uit de eigen mappen van deze artiest.

    :param artiest: De artiest die nu speelt.
    """
    fotos: list[MediaItemImage] = []
    for koppeling in artiest.provider_mappings:
        if koppeling.provider_domain not in EIGEN_MAPPEN or not koppeling.item_id:
            continue
        fotos += await _zoek_in_map(mass, koppeling.provider_instance, koppeling.item_id)
    return fotos[:MAXIMUM_FOTOS]


async def _zoek_in_map(mass: MusicAssistant, bron_id: str, map_: str) -> list[MediaItemImage]:
    # Bij muziek uit een map is het kenmerk van de artiest meteen zijn map
    bron = mass.get_provider(bron_id)
    bestaat = getattr(bron, "exists", None)
    if bestaat is None:
        return []

    fotos: list[MediaItemImage] = []
    gemist = 0
    nummer = 0
    try:
        while gemist < MAXIMUM_GEMIST and len(fotos) < MAXIMUM_FOTOS:
            nummer += 1
            for extensie in EXTENSIES:
                pad = f"{map_}/fanart{nummer}.{extensie}"
                if await bestaat(pad):
                    fotos.append(
                        MediaItemImage(
                            type=ImageType.FANART,
                            path=pad,
                            provider=bron_id,
                            remotely_accessible=False,
                        )
                    )
                    gemist = 0
                    break
            else:
                gemist += 1
    except MusicAssistantError, OSError:
        # De NAS is even weg, of dit pad mag niet. Dan houden we wat we al hebben.
        return fotos
    return fotos
