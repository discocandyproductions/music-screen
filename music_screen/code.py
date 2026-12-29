"""De geheime code in het adres van het scherm. Standaard staat die uit."""

from __future__ import annotations

import hmac
import secrets

# Zonder tekens die op elkaar lijken, zoals 0 en o, of 1, l en i. Je typt hem soms op een tv.
TEKENS = "abcdefghjkmnpqrstuvwxyz23456789"
DEEL_LENGTE = 5


def maak_code() -> str:
    """Bedenk een nieuwe code, zoals 'k7mfa-2xqpr'. Lang genoeg om nooit te raden."""
    delen = ["".join(secrets.choice(TEKENS) for _ in range(DEEL_LENGTE)) for _ in range(2)]
    return "-".join(delen)


def _kaal(code: str) -> bytes:
    """Laat streepjes, spaties en hoofdletters weg, want daar vergis je je makkelijk in."""
    return "".join(teken for teken in code.lower() if teken.isalnum()).encode()


def is_goede_code(ingevuld: str, code: str) -> bool:
    """Vergelijk zo dat de reactietijd niets over de juiste code verraadt."""
    return hmac.compare_digest(_kaal(ingevuld), _kaal(code))
