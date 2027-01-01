"""
Maakt de pagina voor de plugin uit de gewone muziekpagina.

Waarom zo? Er blijft dan maar een muziekpagina om te onderhouden: bron/muziekpagina.html.
Verander je daar iets, voer dan dit script opnieuw uit. Bewerk pagina.html nooit zelf.
"""

import re
from pathlib import Path

PROJECT = Path(__file__).parents[1]
BRON = PROJECT / "bron" / "muziekpagina.html"
DOEL = PROJECT / "music_screen" / "pagina.html"

# Vaste waarden die in de plugin altijd gelden
VASTE_INSTELLINGEN = {
    "MUSIC_ASSISTANT_ADRES": "window.location.host",
    # De plugin vraagt geen sleutel, maar de pagina verwacht dat er iets staat
    "TOEGANGSSLEUTEL": "'geen-sleutel-nodig'",
    # De plugin kiest zelf welke speler het scherm krijgt
    "VASTE_SPELER": "''",
    # Een scherm mag niets aanpassen in Music Assistant
    "OUD_PAD_AUTOMATISCH_HERSTELLEN": "false",
    "TESTVAK_TONEN": "false",
}

# Deze waarden kiest de gebruiker in Music Assistant
KEUZES = [
    "MEEZINGEN",
    "SONGTEKST_TONEN",
    "WOORDEN_BEWEGEN",
    "CD_DRAAIT",
    "CD_ROLT_ELKE",
    "FOTO_WISSELT_NA",
]


# Praat met de plugin, en vertel erbij welke versie van de pagina hier open staat.
# Klopt de code in het adres niet meer, of is de plugin bijgewerkt? Dan sluit de plugin met
# nummer 4401 en laadt de pagina opnieuw, in plaats van stil of verouderd te blijven staan.
VERBINDING_MAKEN = """<script>
window.maakVerbinding = function () {
  var begin = window.location.origin.replace(/^http/, 'ws');
  var vragen = window.location.search ? window.location.search + '&' : '?';
  var adres = begin + '/screen/ws' + vragen + 'version=' + window.MUZIEKSCHERM.VERSIE;
  var verbinding = new WebSocket(adres);

  verbinding.addEventListener('close', function (melding) {
    if (melding.code === 4401) window.location.reload();
  });
  return verbinding;
};
</script>
"""


# Voor de iPad, als iemand de pagina op het beginscherm zet: een eigen icoon, en openen zonder
# de balken van Safari. Vanaf iPadOS 26 gaat dat laatste vanzelf, oudere versies vragen erom.
# Andere apparaten slaan deze regels over en halen het icoon niet op.
VOOR_DE_IPAD = """<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<link rel="apple-touch-icon" href="/screen/icon.png">
"""


def vervang_een_keer(tekst: str, oud: str, nieuw: str) -> str:
    """Vervang tekst, en stop als de bron is veranderd en het dus niet meer past."""
    if tekst.count(oud) != 1:
        msg = f"Dit staat {tekst.count(oud)} keer in de bron, verwacht was 1 keer: {oud}"
        raise SystemExit(msg)
    return tekst.replace(oud, nieuw)


def zet_instelling(tekst: str, naam: str, waarde: str) -> str:
    """Geef een instelling bovenin de pagina een andere waarde."""
    tekst, aantal = re.subn(
        rf"^(\s*var {naam} = )[^;]*;.*$",
        lambda deel: f"{deel[1]}{waarde};",
        tekst,
        flags=re.MULTILINE,
    )
    if aantal != 1:
        msg = f"De instelling {naam} staat {aantal} keer in de bron"
        raise SystemExit(msg)
    return tekst


def bouw() -> str:
    """Geef de pagina zoals de plugin die nodig heeft."""
    tekst = BRON.read_text(encoding="utf-8")

    for naam, waarde in VASTE_INSTELLINGEN.items():
        tekst = zet_instelling(tekst, naam, waarde)
    for naam in KEUZES:
        tekst = zet_instelling(tekst, naam, f"window.MUZIEKSCHERM.{naam}")

    # Praat met de plugin in plaats van rechtstreeks met Music Assistant
    tekst = vervang_een_keer(
        tekst,
        "new WebSocket('ws://' + MUSIC_ASSISTANT_ADRES + '/ws')",
        "window.maakVerbinding()",
    )
    tekst = tekst.replace("'http://' + MUSIC_ASSISTANT_ADRES", "window.location.origin")

    # Aanmelden is niet nodig, dus meteen beginnen
    tekst = vervang_een_keer(
        tekst,
        "vraag('auth', { token: TOEGANGSSLEUTEL }, function () {",
        "vraag('time', {}, function () {",
    )

    # De plugin zet hier straks de gekozen instellingen neer
    tekst = vervang_een_keer(
        tekst,
        '<meta charset="utf-8">\n',
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>Music Screen</title>\n"
        + VOOR_DE_IPAD
        + "<script>window.MUZIEKSCHERM = /*INSTELLINGEN*/{};</script>\n"
        + VERBINDING_MAKEN,
    )

    extra = (PROJECT / "bron" / "extra-voor-schermen.html").read_text(encoding="utf-8")
    return f"{tekst.rstrip()}\n\n\n{extra}"


if __name__ == "__main__":
    DOEL.write_text(bouw(), encoding="utf-8")
    print(f"Klaar: {DOEL.relative_to(PROJECT)}")
