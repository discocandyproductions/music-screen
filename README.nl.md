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

De app werkt op Android 6 en nieuwer en houdt het scherm aan.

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

## Instellingen

Je vindt ze in Music Assistant onder **Instellingen**, **Plugins**, **Music Screen**. Ze gelden voor al
je schermen.

| Instelling | Wat het doet |
| --- | --- |
| Speler om te tonen | Vanzelf volgt het scherm de speler die muziek afspeelt. Of kies een vaste. |
| Weergave | **Normaal**, **Meezingen** of **Zonder songtekst**. |
| Rustig beeld | De cd staat stil en de songtekst beweegt niet. Voor een trage tablet. |
| Een geheime code gebruiken | Alleen een scherm met de code kan de pagina openen. |

Bij de geavanceerde instellingen kies je hoe vaak de cd over de hoes rolt en hoe lang een foto blijft.

**Meezingen** toont vier rustige regels songtekst in plaats van de hoes, met de regel van nu in een
kleur. Drie stippen tellen af tot het zingen begint. Heeft een nummer geen
[songtekst met tijden](docs/images-and-lyrics.nl.md#songteksten), dan zie je gewoon de hoes.

**Bijwerken:** Music Assistant zoekt één keer per dag naar updates. Wil je een nieuwe versie meteen?
Open het menu van de **Marketplace** en kies **Controleren op updates**. Open schermen laden hem
vanzelf.

## Je eigen afbeeldingen en songteksten

Je hoeft niets te doen: Music Assistant zoekt ontbrekende afbeeldingen en songteksten op internet.
Heb je eigen bestanden bij je muziek staan? Dan toont het scherm die als eerste.
[Bekijk de namen en mappen](docs/images-and-lyrics.nl.md).

## Goed om te weten

- Iedereen op je thuisnetwerk kan de pagina openen en zien wat er speelt.
- Niemand kan er iets mee bedienen of aanpassen. Je sleutel verlaat de server niet.
- Verzoeken van buiten je netwerk worden geweigerd. Gebruik je een reverse proxy, dan hangt dat van
  je proxy af. Zie hieronder.
- Op de tv loopt de pagina via DashCast, een openbare Cast-app van iemand anders. Die krijgt
  alleen het lokale adres van de pagina te horen.

### Is je Music Assistant vanaf internet te bereiken?

Zet dan **Een geheime code gebruiken** aan in de instellingen van de plugin. **Zonder code kan de pagina
open staan voor iedereen op internet**, afhankelijk van je reverse proxy. Ze zien dan wat er speelt,
maar kunnen niets bedienen. [Lees hoe het werkt en hoe je je proxy nakijkt](docs/internet.nl.md).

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
