from pathlib import Path

import pytest

from tsdaip.cli import main

DATA = Path(__file__).parent / "data"
DICT = str(DATA / "mini_dict.txt")
WORK_A = str(DATA / "mini_work_a.txt")
WORK_B = str(DATA / "mini_work_b.txt")


def _run(tmp_path: Path, *extra: str) -> str:
    out = tmp_path / "report.txt"
    rc = main([
        "--dictionary", DICT,
        "--works", f"{WORK_A},{WORK_B}",
        "--output", str(out),
        *extra,
    ])
    assert rc == 0
    return out.read_text(encoding="utf-8")


def test_no_flags_emits_empty_report(tmp_path):
    text = _run(tmp_path)
    assert "Dictionary statistics" not in text
    assert "Works statistics" not in text
    assert "not in dictionary" not in text
    assert "Frequencies per file" not in text


def test_dictionary_stats_only(tmp_path):
    text = _run(tmp_path, "--dictionary-stats")
    assert "Dictionary statistics" in text
    assert "Works statistics" not in text


def test_works_stats_only(tmp_path):
    text = _run(tmp_path, "--works-stats")
    assert "Works statistics" in text
    assert "Dictionary statistics" not in text


def test_all_stats_includes_both(tmp_path):
    text = _run(tmp_path, "--all-stats")
    assert text.count("Dictionary statistics") == 1
    assert text.count("Works statistics") == 1


def test_dictionary_and_works_combine_to_all_stats(tmp_path):
    text = _run(tmp_path, "--dictionary-stats", "--works-stats")
    assert "Dictionary statistics" in text
    assert "Works statistics" in text


def test_no_words_block(tmp_path):
    text = _run(tmp_path, "--no-words")
    assert "Words not in dictionary" in text
    assert "mruczek" in text.lower()


def test_frequencies_writes_block_and_chart(tmp_path):
    text = _run(tmp_path, "--frequencies", "5")
    assert "Frequencies per file" in text
    assert "Pairwise similarity" in text
    assert (tmp_path / "report.txt.freq.png").exists()
    assert (tmp_path / "report.txt.similarity_matrix.png").exists()
    # one-vs-rest charts for both files
    vs_charts = list(tmp_path.glob("report.vs_*.png"))
    assert len(vs_charts) == 2


def test_works_validates_non_empty(tmp_path):
    with pytest.raises(SystemExit):
        main([
            "--dictionary", DICT,
            "--works", "",
            "--output", str(tmp_path / "out.txt"),
        ])


def test_single_file_no_duplicate_total(tmp_path):
    out = tmp_path / "single.txt"
    rc = main([
        "--dictionary", DICT,
        "--works", WORK_A,
        "--output", str(out),
        "--works-stats",
    ])
    assert rc == 0
    text = out.read_text(encoding="utf-8")
    # For a single file, the "TOTAL across all files" block must not appear
    assert "TOTAL across all files" not in text
