# Muziekscherm voor Music Assistant

Toont op je tv of tablet wat er speelt: artiestfoto's, het logo, de hoes met een draaiende cd
en de songtekst die meeloopt. Muziek kies je gewoon op je telefoon of tablet.

**Dit is een eerste proefversie.** Hij is getest met een nagebootste tv, nog niet op een echte.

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

### Op de tablet

1. Open de instellingen van de plugin en zoek het adres op. Het eindigt op `/screen`.
2. Open dat adres in de browser van je tablet.
3. Tik twee keer op het scherm voor schermvullend.

Wil je een vaste speler laten zien? Kies die dan in de instellingen van de plugin.

De pagina probeert het scherm van je tablet aan te houden. Dat lukt niet in elke browser. Gaat het
scherm toch uit, zet dan de schermtijd in de instellingen van je tablet langer.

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

## Licentie

Zie [LICENSE](LICENSE).
