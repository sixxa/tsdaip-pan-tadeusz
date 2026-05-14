"""argparse entry-point for the ``tsdaip`` command."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .analysis import frequencies as compute_frequencies
from .analysis import no_words as compute_no_words
from .analysis import pairwise_similarity
from .dictionary import dictionary_stats, load_dictionary_set
from .language import get_language
from .plotting import plot_frequencies, plot_one_vs_rest, plot_similarity_matrix
from .reporting import write_report
from .works import load_works, works_stats


def _comma_paths(raw: str) -> list[str]:
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    if not parts:
        raise argparse.ArgumentTypeError("--works requires at least one file path")
    return parts


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tsdaip",
        description=(
            "Analyse a Master of Literature's vocabulary against a language "
            "dictionary. NOTE on flags: the spec PDF reuses "
            "--dictionary-stats for two different blocks; this CLI exposes "
            "--dictionary-stats and --works-stats independently, with "
            "--all-stats as a convenience alias for both."
        ),
    )
    parser.add_argument("--dictionary", required=True, help="path to the dictionary file")
    parser.add_argument(
        "--works",
        required=True,
        type=_comma_paths,
        help="comma-separated list of work files (one or more)",
    )
    parser.add_argument("--output", required=True, help="path to the output report file")
    parser.add_argument("--language", default="pl", help="language code (default: pl)")
    parser.add_argument(
        "--dictionary-stats", action="store_true", help="emit dictionary statistics"
    )
    parser.add_argument(
        "--works-stats", action="store_true", help="emit works statistics"
    )
    parser.add_argument(
        "--all-stats",
        action="store_true",
        help="emit both dictionary and works statistics blocks",
    )
    parser.add_argument(
        "--no-words",
        action="store_true",
        help="list words in the works absent from the dictionary",
    )
    parser.add_argument(
        "--frequencies",
        type=int,
        metavar="N",
        help="top-N most frequent words per file plus pairwise similarity",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    want_dict_stats = args.dictionary_stats or args.all_stats
    want_works_stats = args.works_stats or args.all_stats

    lang = get_language(args.language)

    dict_stats = dictionary_stats(args.dictionary, lang) if want_dict_stats else None

    works_aggregate = works_stats(args.works, lang) if want_works_stats else None

    need_tokens = args.no_words or args.frequencies is not None
    tokens_per_file: dict[str, list[str]] = (
        load_works(args.works, lang) if need_tokens else {}
    )

    missing = None
    if args.no_words:
        dictionary_set = load_dictionary_set(args.dictionary)
        missing = compute_no_words(tokens_per_file, dictionary_set)

    freqs = None
    similarity = None
    if args.frequencies is not None:
        freqs = compute_frequencies(tokens_per_file, args.frequencies)
        if len(tokens_per_file) >= 2:
            similarity = pairwise_similarity(tokens_per_file)

    write_report(
        args.output,
        dict_stats=dict_stats,
        works=works_aggregate,
        missing=missing,
        freqs=freqs,
        similarity=similarity,
    )

    out_path = Path(args.output)
    if freqs is not None:
        plot_frequencies(freqs, out_path.with_suffix(out_path.suffix + ".freq.png"))
    if similarity is not None:
        plot_similarity_matrix(
            similarity,
            out_path.with_suffix(out_path.suffix + ".similarity_matrix.png"),
        )
        for i, label in enumerate(similarity.columns):
            stem = out_path.with_suffix("")
            target = stem.parent / (
                f"{stem.name}.vs_{i}_{Path(label).stem}.png"
            )
            plot_one_vs_rest(similarity, label, target)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
