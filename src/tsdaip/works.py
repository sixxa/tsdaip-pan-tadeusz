"""Tokenisation and per-file statistics for the Master's works.

The tokeniser intentionally lives in *one* function so that the hyphen rule
(strip surrounding punctuation, but keep an internal hyphen iff both
segments are pure letters of the configured language) is defined in a
single place and exercised by a single set of tests.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from .language import Language


_PUNCT_STRIP = '.,;:!?"\'„”«»()[]{}—–…*_/\\’‘`~^=+<>|@#$%&'


@dataclass
class FileStats:
    path: str
    lines: int = 0
    total_words: int = 0
    unique_words: int = 0
    word_counts: Counter = field(default_factory=Counter)
    letter_counts: Counter = field(default_factory=Counter)
    other_char_counts: Counter = field(default_factory=Counter)


@dataclass
class WorksStats:
    files: int = 0
    lines: int = 0
    total_words: int = 0
    unique_words: int = 0
    word_counts: Counter = field(default_factory=Counter)
    letter_counts: Counter = field(default_factory=Counter)
    other_char_counts: Counter = field(default_factory=Counter)
    per_file: list[FileStats] = field(default_factory=list)


def _is_letter_token(token: str, lang: Language) -> bool:
    return bool(token) and all(lang.is_letter(ch) for ch in token)


def tokenize(text: str, lang: Language) -> list[str]:
    """Split ``text`` into language-aware tokens.

    Rules (deliberate, see test_works.py::test_tokenize_hyphen_rule):

    1. Casefold.
    2. Whitespace-split.
    3. Strip leading/trailing punctuation from each piece.
    4. Hyphens: keep an internal ``-`` only when every hyphen-separated
       segment is non-empty and composed entirely of language letters
       (e.g. ``aa-owiec``, ``czarno-biały``). Otherwise the hyphen is
       treated as a separator, and each hyphen-free segment that is a
       valid letter-only token is emitted independently.
    5. Drop tokens that are empty or contain no letters (pure digits,
       Roman numerals, ``--``, etc.).
    """
    tokens: list[str] = []
    for raw in text.casefold().split():
        piece = raw.strip(_PUNCT_STRIP)
        if not piece:
            continue
        if "-" in piece:
            segments = piece.split("-")
            if all(_is_letter_token(seg, lang) for seg in segments):
                tokens.append(piece)
            else:
                for seg in segments:
                    seg = seg.strip(_PUNCT_STRIP)
                    if _is_letter_token(seg, lang):
                        tokens.append(seg)
        elif any(lang.is_letter(ch) for ch in piece):
            tokens.append(piece)
    return tokens


def _scan_file(path: str | Path, lang: Language) -> tuple[FileStats, list[str]]:
    file_stats = FileStats(path=str(path))
    tokens: list[str] = []
    is_letter = lang.is_letter

    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            file_stats.lines += 1
            line_tokens = tokenize(line, lang)
            tokens.extend(line_tokens)
            file_stats.word_counts.update(line_tokens)
            for token in line_tokens:
                for char in token:
                    if is_letter(char):
                        file_stats.letter_counts[char] += 1
                    else:
                        file_stats.other_char_counts[char] += 1

    file_stats.total_words = sum(file_stats.word_counts.values())
    file_stats.unique_words = len(file_stats.word_counts)
    return file_stats, tokens


def load_works(paths: Iterable[str | Path], lang: Language) -> dict[str, list[str]]:
    """Tokenise each work file. Returns ``{path: tokens}``."""
    result: dict[str, list[str]] = {}
    for path in paths:
        _, tokens = _scan_file(path, lang)
        result[str(path)] = tokens
    return result


def works_stats(paths: Iterable[str | Path], lang: Language) -> WorksStats:
    """Aggregate per-file and total statistics for every work file."""
    aggregate = WorksStats()
    for path in paths:
        file_stats, _ = _scan_file(path, lang)
        aggregate.files += 1
        aggregate.lines += file_stats.lines
        aggregate.word_counts.update(file_stats.word_counts)
        aggregate.letter_counts.update(file_stats.letter_counts)
        aggregate.other_char_counts.update(file_stats.other_char_counts)
        aggregate.per_file.append(file_stats)
    aggregate.total_words = sum(aggregate.word_counts.values())
    aggregate.unique_words = len(aggregate.word_counts)
    return aggregate
