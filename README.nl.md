# Muziekscherm voor Music Assistant

[English](README.md)

Toont op je tv of tablet wat er speelt: artiestfoto's, het logo, de hoes met een draaiende cd
en de songtekst die meeloopt. Muziek kies je gewoon op je telefoon of tablet.

**Dit is een eerste proefversie.** Hij werkt op een echte tablet en een echte tv. Het
scherm volgt de taal van het apparaat: Nederlands of Engels.

## Wat je nodig hebt

- Music Assistant 2.12 of nieuwer
- Een tv met Google Cast, of een tablet met een browser

## Proberen in de ontwikkelversie

De plugin staat nog niet in de catalogus van Music Assistant. Daarom werkt hij nu alleen in de
aparte app **Music Assistant DEV SERVER** voor Home Assistant.

Zet daar bij de configuratie van de app:

```yaml
provider_repo: discocandyproductions/music-screen
```

Die app gebruikt dezelfde poorten als de gewone Music Assistant. Stop de gewone dus eerst.

## Gebruiken

### Op de tv

1. Open in Music Assistant de speler op volledig scherm.
2. Tik op het tv-icoon.
3. Kies je tv. De naam eindigt op **(Music Screen)**.

Stoppen doe je in hetzelfde menu. Start je een andere app op de tv, dan stopt het vanzelf.

### Met de app, op tablet en tv

De app **Muziekscherm** is er voor Android 6 en nieuwer, ook voor Android TV. Hij doet drie dingen
die een browser niet kan:

- Hij houdt het scherm aan.
- Hij zoekt Music Assistant zelf op in je netwerk.
- Hij probeert het vanzelf opnieuw als Music Assistant even weg is.

De app toont de pagina van de plugin. Die moet dus wel geïnstalleerd zijn.

Met de terugknop open je een klein menu. Daar kun je opnieuw zoeken, zelf een adres invullen of de
app sluiten.

### In een browser

1. Open de instellingen van de plugin en zoek het adres op. Het eindigt op `/screen`.
2. Open dat adres in de browser.
3. Tik twee keer op het scherm voor schermvullend.

Niet elke browser houdt het scherm aan. Gebruik dan liever de app.

### Een vaste speler

Het scherm volgt vanzelf de speler die muziek afspeelt. Wil je er altijd dezelfde zien? Kies die
dan in de instellingen van de plugin.

## Goed om te weten

- Iedereen op je thuisnetwerk kan de pagina openen en zien wat er speelt.
- Niemand kan er iets mee bedienen of aanpassen. Je sleutel verlaat de server niet.
- Verzoeken van buiten je netwerk worden geweigerd.
- Op de tv loopt de pagina via DashCast, een openbare Cast-app van iemand anders. Die krijgt
  alleen het lokale adres van de pagina te horen.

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
