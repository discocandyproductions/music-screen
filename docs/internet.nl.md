# Is je Music Assistant vanaf internet te bereiken?

[Terug naar de README](../README.nl.md) · [English](internet.md)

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
