from pathlib import Path

from tsdaip.language import PL
from tsdaip.works import tokenize, works_stats, load_works

DATA = Path(__file__).parent / "data"


def test_tokenize_basic():
    assert tokenize("Ala ma kota.", PL) == ["ala", "ma", "kota"]


def test_tokenize_hyphen_rule():
    assert tokenize("AA-owiec,", PL) == ["aa-owiec"]
    assert tokenize("czarno-biały", PL) == ["czarno-biały"]
    assert tokenize("--", PL) == []
    assert tokenize("end-", PL) == ["end"]
    # digits invalidate the hyphen-keep rule → segments are split, digits dropped
    assert tokenize("1939-ty", PL) == ["ty"]


def test_tokenize_drops_pure_digits_and_empty():
    assert tokenize("1939 . , ! 42", PL) == []


def test_works_stats_single_file_no_duplicate_total():
    stats = works_stats([DATA / "mini_work_a.txt"], PL)
    assert stats.files == 1
    assert stats.total_words > 0
    assert len(stats.per_file) == 1


def test_works_stats_multi_file_aggregates():
    stats = works_stats([DATA / "mini_work_a.txt", DATA / "mini_work_b.txt"], PL)
    assert stats.files == 2
    assert stats.total_words == sum(f.total_words for f in stats.per_file)
    assert stats.unique_words <= sum(f.unique_words for f in stats.per_file)


def test_load_works_returns_tokens_per_file():
    tokens = load_works([DATA / "mini_work_a.txt"], PL)
    only = next(iter(tokens.values()))
    assert "ala" in only
    assert "kota" in only
