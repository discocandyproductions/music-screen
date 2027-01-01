# Je eigen afbeeldingen en songteksten

[Terug naar de README](../README.nl.md) · [English](images-and-lyrics.md)

Je hoeft niets te doen: Music Assistant zoekt ontbrekende afbeeldingen en songteksten op internet.
Heb je eigen bestanden bij je muziek staan? Dan toont het scherm die als eerste.

```text
Muziek/
  Naam van de artiest/
    logo.png             logo van de artiest, doorzichtig
    fanart.jpg           grote achtergrondfoto
    fanart1.jpg          meer achtergrondfoto's: fanart1, fanart2, fanart3 ...
    landscape.jpg        nog een achtergrondfoto
    artist.jpg           kleine artiestfoto
    artist.nfo           verhaal over de artiest
    Naam van het album/
      cover.jpg          hoes van het album
      discart.png        de draaiende cd, doorzichtig
      01 Nummer.flac
      01 Nummer.lrc      songtekst met tijden, zelfde naam als het nummer
```

- **Gebruik precies deze namen, met kleine letters.** `Logo.png` werkt niet.
- `folder.jpg` werkt ook, voor de hoes en voor de kleine artiestfoto.
- Een afbeelding mag `jpg`, `jpeg`, `png` of `gif` zijn. Neem `png` voor het logo en de cd, want
  die hebben doorzichtige delen.
- De map van de artiest moet de naam van de artiest hebben, met de albums erin.

**Kom je van Kodi?** Dan heten sommige bestanden anders. Kopieer ze in plaats van ze te hernoemen,
dan blijft Kodi ook werken:

| Kodi | Music Assistant |
|---|---|
| `clearlogo.png` | `logo.png` |
| `cdart.png` | `discart.png` |

**Meer achtergrondfoto's?** Het scherm toont er hooguit 8 per artiest, je eigen foto's eerst, en
wisselt elke 20 seconden. Die tijd kun je aanpassen in de instellingen van de plugin. De genummerde
foto's (vanaf versie 0.1.1) zoekt de plugin zelf op, in eigen mappen en op een NAS. Dat werkt ook
als je ze later toevoegt.

**Later een afbeelding toegevoegd?** Andere nieuwe afbeeldingen merkt Music Assistant niet vanzelf op. Open het menu van de
artiest of het album en kies **Metadata bijwerken**.

Dit werkt voor muziek in je eigen mappen of op een NAS. Bij streamingdiensten gebruikt Music
Assistant alleen de afbeeldingen die het op internet vindt.

## Songteksten

Het scherm toont songteksten die meelopen met de muziek. Dat kan alleen met een tekst **met
tijden**, waarin staat wanneer elke regel wordt gezongen. Een tekst zonder tijden wordt niet getoond.

De songtekst komt van een van deze plekken:

1. **Een `.lrc`-bestand naast het nummer**, met precies dezelfde naam: `01 Nummer.flac` en
   `01 Nummer.lrc`.
2. **Een songtekst met tijden in het muziekbestand** zelf.
3. **Internet**, via LRCLIB. Dat doet Music Assistant vanzelf als er in je eigen bestanden niets
   staat.

Een `.lrc`-bestand is gewone tekst, met voor elke regel de tijd in minuten en seconden:

```text
[00:12.50]Eerste regel van het lied
[00:16.00]Tweede regel van het lied
```

Je hoeft dat niet zelf te typen. Het gratis programma
[LRCGET](https://github.com/tranxuanthang/lrcget) zoekt songteksten voor een hele muziekmap en
bewaart ze als `.lrc`-bestanden.

**Later een `.lrc`-bestand toegevoegd?** Music Assistant vindt het bij de volgende synchronisatie
van je muziekmap.

**Geen songtekst in beeld?** Kijk in de instellingen van de plugin of **Weergave** niet op **Zonder
songtekst** staat. Staat er in een muziekbestand een tekst zonder tijden, dan gebruikt Music Assistant die en zoekt het niet
op internet. Een `.lrc`-bestand naast het nummer lost dat op.
