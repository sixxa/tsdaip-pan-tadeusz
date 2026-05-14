"""Formatting helpers: turn the structured stats into a human-readable
plain-text report written to a single output file.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Optional

import pandas as pd

from .dictionary import DictStats
from .works import WorksStats, FileStats


def sort_counts(counter: Counter) -> list[tuple[str, int]]:
    """Sort a Counter by count desc, then by item asc — the rule the spec
    repeats on every list."""
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


def top_with_ties(counter: Counter, top_n: int = 10) -> list[tuple[str, int]]:
    """Return the top ``top_n`` items, extended with anything that ties the
    Nth count. Sort order matches :func:`sort_counts`.
    """
    ordered = sort_counts(counter)
    if len(ordered) <= top_n:
        return ordered
    cutoff = ordered[top_n - 1][1]
    return [item for item in ordered if item[1] >= cutoff]


def _format_counts(items: list[tuple[str, int]]) -> str:
    if not items:
        return "    (none)\n"
    width = max(len(str(c)) for _, c in items)
    return "".join(f"    {count:>{width}}  {word}\n" for word, count in items)


def _format_chars(counter: Counter) -> str:
    items = sort_counts(counter)
    return _format_counts([(repr(ch), count) for ch, count in items])


def _format_dict_block(stats: DictStats) -> str:
    parts = [
        "=== Dictionary statistics ===\n",
        f"lines:         {stats.lines}\n",
        f"words (total): {stats.total_words}\n",
        f"unique words:  {stats.unique_words}\n",
        "top words (with ties extended past the 10th):\n",
        _format_counts(top_with_ties(stats.word_counts, 10)),
        "letter counts (alphabet):\n",
        _format_chars(stats.letter_counts),
        "other characters in words:\n",
        _format_chars(stats.other_char_counts),
    ]
    return "".join(parts)


def _format_file_stats(stats: FileStats) -> str:
    parts = [
        f"--- File: {stats.path} ---\n",
        f"lines:         {stats.lines}\n",
        f"words (total): {stats.total_words}\n",
        f"unique words:  {stats.unique_words}\n",
        "top words (with ties extended past the 10th):\n",
        _format_counts(top_with_ties(stats.word_counts, 10)),
        "letter counts (alphabet):\n",
        _format_chars(stats.letter_counts),
        "other characters in words:\n",
        _format_chars(stats.other_char_counts),
    ]
    return "".join(parts)


def _format_works_block(stats: WorksStats) -> str:
    out = ["=== Works statistics ===\n", f"files:         {stats.files}\n"]
    if stats.files > 1:
        out += [
            "TOTAL across all files:\n",
            f"  lines:         {stats.lines}\n",
            f"  words (total): {stats.total_words}\n",
            f"  unique words:  {stats.unique_words}\n",
            "  top words (with ties extended past the 10th):\n",
            _format_counts(top_with_ties(stats.word_counts, 10)),
            "  letter counts (alphabet):\n",
            _format_chars(stats.letter_counts),
            "  other characters in works:\n",
            _format_chars(stats.other_char_counts),
        ]
    for file_stats in stats.per_file:
        out.append(_format_file_stats(file_stats))
    return "".join(out)


def _format_no_words(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "=== Words not in dictionary ===\n    (none)\n"
    width = max(len(str(c)) for c in frame["occurrences"])
    lines = ["=== Words not in dictionary ===\n"]
    for _, row in frame.iterrows():
        lines.append(f"    {int(row['occurrences']):>{width}}  {row['word']}\n")
    return "".join(lines)


def _format_frequencies(freqs: dict[str, pd.DataFrame]) -> str:
    out = ["=== Frequencies per file ===\n"]
    for path, frame in freqs.items():
        out.append(f"--- {path} ---\n")
        if frame.empty:
            out.append("    (no tokens)\n")
            continue
        width = max(len(str(c)) for c in frame["count"])
        for _, row in frame.iterrows():
            out.append(f"    {int(row['count']):>{width}}  {row['word']}\n")
    return "".join(out)


def _format_similarity(matrix: pd.DataFrame) -> str:
    out = ["=== Pairwise similarity (0..100) ===\n"]
    labels = list(matrix.columns)
    name_w = max(len(p) for p in labels) if labels else 0
    out.append(" " * (name_w + 2) + "  ".join(f"{i:>7}" for i in range(len(labels))) + "\n")
    for i, label in enumerate(labels):
        row = "  ".join(f"{matrix.iloc[i, j]:>7.2f}" for j in range(len(labels)))
        out.append(f"{label:<{name_w}}  {row}\n")
    out.append("\nLegend:\n")
    for i, label in enumerate(labels):
        out.append(f"  [{i}] {label}\n")
    return "".join(out)


def write_report(
    out_path: str | Path,
    *,
    dict_stats: Optional[DictStats] = None,
    works: Optional[WorksStats] = None,
    missing: Optional[pd.DataFrame] = None,
    freqs: Optional[dict[str, pd.DataFrame]] = None,
    similarity: Optional[pd.DataFrame] = None,
) -> None:
    """Compose a single text report file."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sections: list[str] = []
    if dict_stats is not None:
        sections.append(_format_dict_block(dict_stats))
    if works is not None:
        sections.append(_format_works_block(works))
    if missing is not None:
        sections.append(_format_no_words(missing))
    if freqs is not None:
        sections.append(_format_frequencies(freqs))
    if similarity is not None:
        sections.append(_format_similarity(similarity))
    out_path.write_text("\n".join(sections), encoding="utf-8")
