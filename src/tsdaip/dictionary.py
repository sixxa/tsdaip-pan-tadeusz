"""Streaming reader and statistics for sjp.pl-style dictionary files.

A dictionary line has the form::

    base, form1, form2, ...

A trailing empty token is possible if a line ends with ", ". Tokens are
case-folded when added to the known-forms set, but kept in their original
casing inside the per-line word counter (the dictionary lists "A" and "a"
as distinct entries and we preserve that distinction).
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from .language import Language


@dataclass
class DictStats:
    lines: int = 0
    total_words: int = 0
    unique_words: int = 0
    word_counts: Counter = field(default_factory=Counter)
    letter_counts: Counter = field(default_factory=Counter)
    other_char_counts: Counter = field(default_factory=Counter)


def _split_line(line: str) -> list[str]:
    line = line.rstrip("\n").rstrip("\r")
    if not line:
        return []
    return [tok for tok in line.split(", ") if tok]


def iter_dictionary_tokens(path: str | Path) -> Iterable[str]:
    """Yield every word form from the dictionary file, one at a time."""
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            for token in _split_line(line):
                yield token


def load_dictionary_set(path: str | Path) -> frozenset:
    """Return the set of all known word forms, case-folded.

    Used by ``--no-words`` membership checks. Streams the file rather than
    materialising every token in a pandas Series.
    """
    known: set[str] = set()
    add = known.add
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            for token in _split_line(line):
                add(token.casefold())
    return frozenset(known)


def dictionary_stats(path: str | Path, lang: Language) -> DictStats:
    """Walk the dictionary file once, accumulating every required statistic."""
    stats = DictStats()
    word_counts = stats.word_counts
    letter_counts = stats.letter_counts
    other_counts = stats.other_char_counts
    is_letter = lang.is_letter

    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            stats.lines += 1
            tokens = _split_line(line)
            stats.total_words += len(tokens)
            word_counts.update(tokens)
            for token in tokens:
                for char in token:
                    if is_letter(char):
                        letter_counts[char.casefold()] += 1
                    else:
                        other_counts[char] += 1

    stats.unique_words = len(word_counts)
    return stats
