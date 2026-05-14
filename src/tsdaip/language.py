"""Language profiles. Each profile defines the alphabet of its language
so that other modules can decide what counts as a "letter" when splitting
character histograms into proper letters vs. other characters.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    code: str
    letters: frozenset

    def is_letter(self, char: str) -> bool:
        return char.casefold() in self.letters


def _alphabet(chars: str) -> frozenset:
    return frozenset(chars.casefold())


PL = Language(code="pl", letters=_alphabet("aąbcćdeęfghijklłmnńoóprsśtuwyzźż"))
EN = Language(code="en", letters=_alphabet("abcdefghijklmnopqrstuvwxyz"))
ES = Language(
    code="es",
    letters=_alphabet("abcdefghijklmnñopqrstuvwxyzáéíóúü"),
)

_PROFILES = {p.code: p for p in (PL, EN, ES)}


def get_language(code: str) -> Language:
    try:
        return _PROFILES[code.lower()]
    except KeyError as exc:
        known = ", ".join(sorted(_PROFILES))
        raise ValueError(f"unknown language {code!r}; known: {known}") from exc
