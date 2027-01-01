# Music Screen voor Music Assistant

[English](README.md)

Toont op je tv of tablet wat er speelt: artiestfoto's, het logo, de hoes met een draaiende cd
en de songtekst die meeloopt. Muziek kies je gewoon op je telefoon of tablet.

**Dit is een bètaversie.** Er kunnen nog fouten in zitten. Hij werkt op een echte tablet en een echte tv. Het
scherm volgt de taal van het apparaat: Nederlands of Engels.

## Wat je nodig hebt

- Music Assistant 2.12 of nieuwer
- Een tv met Google Cast, of een tablet met een browser

## Installeren

Je hebt de plugin nodig. De Android-app is een extra, en werkt niet zonder de plugin.

### 1. De plugin

Je hebt Music Assistant 2.12 of nieuwer nodig, of een beta daarvan.

1. Open de **Marketplace** in Music Assistant.
2. Schakel de **communitycatalogus** in, als je dat nog niet had gedaan.
3. Zoek op **Music Screen** en voeg hem toe.

Zie je hem nog niet? Kies in de Marketplace **Controleren op updates**.

### 2. De Android-app, voor tablet en tv (extra)

1. Open de [nieuwste uitgave](https://github.com/discocandyproductions/music-screen/releases/latest) op je tablet.
2. Download onder **Assets** het bestand dat eindigt op `.apk`. De broncode heb je niet nodig.
3. Open het bestand en sta de installatie één keer toe, want de app staat niet in de Play Store.
4. Open **Music Screen**. De app vindt Music Assistant zelf.

Voor een tv stuur je hetzelfde bestand door, bijvoorbeeld met de app **Send files to TV**.

## Gebruiken

Deze video laat het zien, met Engelse tekst in beeld:

https://github.com/user-attachments/assets/5812a6d5-0a55-4b73-a7b4-8b652e790adb

Installeer eerst de plugin. Kies daarna **één** manier. Welk scherm heb je?

| Jouw scherm | Wat je gebruikt |
| --- | --- |
| Android-tablet of Android TV | [De app](#android-tablet-of-android-tv-de-app) |
| iPad | [Het beginscherm](#ipad-het-beginscherm) |
| Tv met Google Cast | [De tv-knop](#tv-met-google-cast-de-tv-knop) |
| Computer of iets anders | [De browser](#computer-of-iets-anders-de-browser) |

### Tv met Google Cast: de tv-knop

Op de tv hoef je niets te installeren.

1. Speel muziek af in Music Assistant.
2. Tik onderin op de hoes. De speler vult nu het scherm.
3. Tik bovenin op de tv-knop.
4. Kies je tv. Neem de naam die eindigt op **(Music Screen)**.

Stoppen doe je in hetzelfde menu. Start je een andere app op de tv, dan stopt het vanzelf.

### Android-tablet of Android TV: de app

1. Installeer de [Android-app](#2-de-android-app-voor-tablet-en-tv-extra).
2. Open **Music Screen**.
3. Wacht een paar tellen. De app vindt Music Assistant zelf.

De app **Music Screen** is er voor Android 6 en nieuwer, ook voor Android TV. Hij doet drie dingen
die een browser niet kan:

- Hij houdt het scherm aan.
- Hij zoekt Music Assistant zelf op in je netwerk.
- Hij probeert het vanzelf opnieuw als Music Assistant even weg is.

De app toont de pagina van de plugin. Die moet dus wel geïnstalleerd zijn.

Met de terugknop open je een klein menu. Daar kun je opnieuw zoeken, zelf een adres invullen of de
app sluiten.

### iPad: het beginscherm

Er is geen app voor de iPad, en die heb je ook niet nodig.

1. Open in Music Assistant **Instellingen**, dan **Plugins**, dan **Music Screen**.
2. Onder **Opties** staat een adres. Het eindigt op `/screen`. Open dat in **Safari** op de iPad,
   thuis op hetzelfde netwerk.
3. Tik op de **deelknop** en kies **Zet op beginscherm**.
4. Open **Music Screen** vanaf het beginscherm. Nu opent hij zonder de balken van Safari.

**Het scherm aanhouden:** open op de iPad **Instellingen**, dan **Scherm en helderheid**, dan
**Automatisch slot**, en kies **Nooit**. Dat geldt voor de hele iPad, niet alleen voor Music Screen.
Is de keuze grijs? Zet dan eerst de energiebesparingsmodus uit.

Dit is nog niet op een echte iPad getest. Heb jij het geprobeerd? Laat dan weten hoe het ging.

### Computer of iets anders: de browser

1. Open in Music Assistant **Instellingen**, dan **Plugins**, dan **Music Screen**.
2. Onder **Opties** staat een adres. Het eindigt op `/screen`.
3. Open dat adres in een browser op het scherm dat je wilt gebruiken, thuis op hetzelfde netwerk.
4. Tik twee keer op het scherm voor schermvullend.

Niet elke browser houdt het scherm aan. Gebruik dan liever de app.

### Bijwerken

Music Assistant zoekt één keer per dag naar updates. Wil je een nieuwe versie meteen? Open het menu
van de **Marketplace** en kies **Controleren op updates**.

Een open scherm laadt na een update van de plugin vanzelf de nieuwe versie (vanaf versie 0.1.3).

### De rollende cd

De cd schuift achter de hoes vandaan. Af en toe rolt hij één keer over de hoes (vanaf versie 0.1.3).
Hoe vaak kies je in de instellingen van de plugin. Met 0 rolt hij nooit.

### Meezingen

Kies in de instellingen van de plugin bij **Weergave** voor **Meezingen** (vanaf versie 0.1.7). Je
ziet dan vier rustige regels songtekst in plaats van de hoes, met de regel van nu in een kleur.
Voordat het zingen begint, tellen drie stippen af.

- Dit werkt met een songtekst met tijden, zie [Songteksten](#songteksten). Heeft een nummer die niet,
  dan zie je gewoon de hoes.
- Een hele regel krijgt tegelijk kleur, niet woord voor woord.
- De keuze geldt voor al je schermen.

### Een vaste speler

Het scherm volgt vanzelf de speler die muziek afspeelt. Wil je er altijd dezelfde zien? Kies die
dan in de instellingen van de plugin.

## Je eigen afbeeldingen en songteksten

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

### Songteksten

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

**Geen songtekst in beeld?** Kijk of de songtekst aan staat in de instellingen van de plugin. Staat
er in een muziekbestand een tekst zonder tijden, dan gebruikt Music Assistant die en zoekt het niet
op internet. Een `.lrc`-bestand naast het nummer lost dat op.

## Goed om te weten

- Iedereen op je thuisnetwerk kan de pagina openen en zien wat er speelt.
- Niemand kan er iets mee bedienen of aanpassen. Je sleutel verlaat de server niet.
- Verzoeken van buiten je netwerk worden geweigerd. Gebruik je een reverse proxy, dan hangt dat van
  je proxy af. Zie hieronder.
- Op de tv loopt de pagina via DashCast, een openbare Cast-app van iemand anders. Die krijgt
  alleen het lokale adres van de pagina te horen.

### Is je Music Assistant vanaf internet te bereiken?

Kijk dan je reverse proxy na. De plugin ziet alleen dat iemand van buiten komt als de proxy het adres
van de bezoeker doorgeeft, in de kop `X-Forwarded-For`. Een gewone nginx doet dat niet vanzelf.
**Zonder die kop telt iedereen op internet als iemand op je thuisnetwerk, en staat `/screen` voor
iedereen open.** Ze zien dan wat er speelt, maar kunnen niets bedienen.

**Gebruik een geheime code** (vanaf versie 0.1.2). Zet **Een geheime code gebruiken** aan in de
instellingen van de plugin en sla op. Het adres eindigt dan op een code, en zonder die code kan
niemand de pagina openen:

- Open de instellingen opnieuw om het nieuwe adres te zien, en gebruik dat in een browser.
- De Android-app vraagt één keer om de code. Daarvoor heb je versie 0.1.2 van de app of nieuwer nodig.
- Een tv die je met het tv-icoon kiest, krijgt de code vanzelf. DashCast ziet hem dan ook.
- Is de code uitgelekt? Zet hem uit, sla op, en zet hem weer aan. Je krijgt dan een nieuwe.

Je kunt de pagina ook in de proxy blokkeren. Thuis blijft hij gewoon werken, op het lokale
adres. Voor nginx, in het `server`-blok:

```nginx
location /screen {
    return 403;
}
```

Of geef het adres van de bezoeker door, in het `location`-blok dat naar Music Assistant verwijst:

```nginx
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
```

Controleren doe je met je telefoon op mobiele data: open `/screen` op je openbare adres. Je hoort dan
een foutmelding te krijgen, niet de pagina.

## Zelf aanpassen

De pagina wordt gemaakt uit twee bestanden:

- `bron/muziekpagina.html`: de gewone muziekpagina
- `bron/extra-voor-schermen.html`: de klok en het wakker houden

Voer na een wijziging dit uit. Bewerk `music_screen/pagina.html` nooit zelf, want die wordt
steeds overschreven.

```bash
python scripts/bouw_pagina.py
```

### De app

De code van de app staat in `android-app`. GitHub bouwt en test hem bij elke wijziging, met een echte
Music Assistant en nagebootste apparaten. Verhoog voor een nieuwe versie altijd `versionCode` en
`versionName` in `android-app/app/build.gradle`.

## Licentie

Zie [LICENSE](LICENSE).
