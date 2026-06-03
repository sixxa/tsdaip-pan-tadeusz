"""Profile a full ``tsdaip`` run with cProfile.

Usage::

    python profiling/profile_run.py --dictionary task/odm.txt \
        --works "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt" \
        --output out/report.txt \
        --all-stats --no-words --frequencies 20
"""

from __future__ import annotations

import cProfile
import pstats
import sys
from pathlib import Path

from tsdaip.cli import main

HERE = Path(__file__).parent
BINARY = HERE / "pan_tadeusz.prof"
TEXT = HERE / "pan_tadeusz_top.txt"
DEFAULT_ARGS = [
    "--dictionary",
    "task/odm.txt",
    "--works",
    "task/Pan Tadeusz text.txt,task/Pan Tadeusz Gutenberg.txt",
    "--output",
    "out/report.txt",
    "--all-stats",
    "--no-words",
    "--frequencies",
    "20",
]


def run(argv: list[str]) -> None:
    prof = cProfile.Profile()
    prof.enable()
    main(argv)
    prof.disable()

    BINARY.parent.mkdir(parents=True, exist_ok=True)
    prof.dump_stats(BINARY)

    with TEXT.open("w", encoding="utf-8") as handle:
        stats = pstats.Stats(prof, stream=handle).sort_stats("cumulative")
        stats.print_stats(30)
    print(f"binary profile : {BINARY}")
    print(f"top-30 dump    : {TEXT}")


if __name__ == "__main__":
    argv = sys.argv[1:] or DEFAULT_ARGS
    if not sys.argv[1:]:
        print("No CLI args provided; using profiling defaults.")
    run(argv)
