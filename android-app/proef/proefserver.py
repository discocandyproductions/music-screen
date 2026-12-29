# ruff: noqa: INP001
"""
Start een echte Music Assistant met deze plugin en een zelfgemaakt nummer dat speelt.

Alleen voor de tests van de app. Zo praat de app met een echte server en niet met iets
nagebootsts, en komt er geen muziek van iemand anders in deze map.
"""

import asyncio
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from PIL import Image, ImageDraw, ImageFont

import music_assistant.providers
from music_assistant.testing import full_mass_context

if TYPE_CHECKING:
    from music_assistant.mass import MusicAssistant

PROJECT = Path(__file__).parents[2]
AANTAL_REGELS = 100
SECONDEN = 300


def maak_muziek(map_: Path) -> None:
    """Maak een artiest met foto, logo, hoes, cd, songtekst en een nummer."""
    artiest = map_ / "Proefband"
    album = artiest / "Eerste Plaat"
    album.mkdir(parents=True)

    verloop = Image.linear_gradient("L").resize((1920, 1080))
    blauw = Image.new("L", verloop.size, 90)
    Image.merge("RGB", (verloop, verloop.transpose(Image.Transpose.ROTATE_180), blauw)).save(
        artiest / "fanart.jpg"
    )

    logo = Image.new("RGBA", (800, 310))
    letter = ImageFont.load_default(120)
    ImageDraw.Draw(logo).text((20, 60), "PROEFBAND", fill="white", font=letter)
    logo.save(artiest / "logo.png")

    hoes = Image.new("RGB", (1000, 1000), "darkred")
    ImageDraw.Draw(hoes).text((80, 400), "EERSTE PLAAT", fill="white", font=letter)
    hoes.save(album / "cover.jpg")

    schijf = Image.new("RGBA", (1000, 1000))
    teken = ImageDraw.Draw(schijf)
    teken.ellipse((0, 0, 999, 999), fill="gold")
    teken.ellipse((420, 420, 580, 580), fill=(0, 0, 0, 0))
    schijf.save(album / "discart.png")

    regels = [
        f"[{i * 3 // 60:02d}:{i * 3 % 60:02d}.00]Dit is regel nummer {i} van het lied"
        for i in range(1, AANTAL_REGELS)
    ]
    (album / "01 Lied.lrc").write_text("\n".join(regels), encoding="utf-8")

    labels = {
        "title": "Lied",
        "artist": "Proefband",
        "album_artist": "Proefband",
        "album": "Eerste Plaat",
        "track": "1",
    }
    opdracht = ["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f=300:d={SECONDEN}"]
    for naam, waarde in labels.items():
        opdracht += ["-metadata", f"{naam}={waarde}"]
    subprocess.run([*opdracht, str(album / "01 Lied.mp3")], check=True)  # noqa: S603


def maak_speler(map_: Path) -> None:
    """Zet de proefspeler van Music Assistant klaar. Die speelt zonder geluid."""
    bron = Path(music_assistant.providers.__file__).parent / "_demo_player_provider"
    doel = map_ / "demo_player"
    shutil.copytree(bron, doel)

    gegevens = json.loads((doel / "manifest.json").read_text(encoding="utf-8"))
    gegevens["domain"] = "demo_player"
    (doel / "manifest.json").write_text(json.dumps(gegevens), encoding="utf-8")
    for bestand in doel.glob("*.py"):
        tekst = bestand.read_text(encoding="utf-8")
        bestand.write_text(tekst.replace("_demo_player_provider", "demo_player"), encoding="utf-8")


async def wacht_op_code(mass: MusicAssistant, vraagbestand: Path) -> None:
    """Zet de geheime code aan zodra de proef daar met een bestand om vraagt."""
    while not vraagbestand.exists():  # noqa: ASYNC110
        await asyncio.sleep(1)

    plugin = next(p for p in mass.providers if p.domain == "music_screen")
    await mass.config.save_provider_config("music_screen", {"use_code": True}, plugin.instance_id)

    naam = plugin.instance_id
    while not (code := mass.config.get_raw_provider_config_value(naam, "code", "")):  # noqa: ASYNC110
        await asyncio.sleep(0.5)
    vraagbestand.write_text(str(code), encoding="utf-8")


async def draai(adresbestand: Path) -> None:
    """Start de server, speel het nummer en blijf draaien tot de test klaar is."""
    werkmap = Path(tempfile.mkdtemp())
    muziek = werkmap / "muziek"
    spelers = werkmap / "spelers"
    gegevens = werkmap / "gegevens"
    gegevens.mkdir()
    maak_muziek(muziek)
    maak_speler(spelers)

    async with full_mass_context(gegevens, dev_providers_paths=(PROJECT, spelers)) as mass:
        await mass.config.setup_provider("demo_player")
        await mass.config.setup_provider("music_screen")

        await mass.storage.add_local_folder(str(muziek))
        stap = await mass.config.setup_provider("filesystem_local")
        await mass.config.submit_setup_flow(
            stap.flow_id, {"path": str(muziek), "content_type": "music"}
        )
        await mass.music.start_sync()

        while not (nummers := await mass.music.tracks.library_items()):  # noqa: ASYNC110
            await asyncio.sleep(1)
        speler = next(s for s in mass.players.all_players() if "Demo" in s.name)

        # Pas als alles klaar is het adres opschrijven. Daar wacht de test op.
        adresbestand.write_text(mass.webserver.internal_base_url, encoding="utf-8")

        # De taak vasthouden, anders kan Python hem halverwege opruimen
        code_taak = asyncio.create_task(wacht_op_code(mass, adresbestand.with_name("code.txt")))
        code_taak.add_done_callback(lambda taak: taak.result())

        while True:
            await mass.player_queues.play_media(speler.player_id, nummers[0])
            await asyncio.sleep(SECONDEN - 10)


if __name__ == "__main__":
    asyncio.run(draai(Path(sys.argv[1])))
