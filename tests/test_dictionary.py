from pathlib import Path

from tsdaip.dictionary import dictionary_stats, load_dictionary_set
from tsdaip.language import PL
from tsdaip.reporting import top_with_ties

DATA = Path(__file__).parent / "data" / "mini_dict.txt"


def test_dictionary_stats_counts():
    stats = dictionary_stats(DATA, PL)
    assert stats.lines == 6
    assert stats.total_words == 4 + 3 + 3 + 1 + 1 + 1
    assert stats.unique_words == stats.total_words  # no duplicates in fixture


def test_dictionary_letter_split():
    stats = dictionary_stats(DATA, PL)
    assert stats.letter_counts["k"] >= 4  # kot, kota, kotu, koty
    assert all(PL.is_letter(ch) for ch in stats.letter_counts)
    assert all(not PL.is_letter(ch) for ch in stats.other_char_counts)


def test_load_dictionary_set_casefolded():
    known = load_dictionary_set(DATA)
    assert "kot" in known
    assert "KOT".casefold() in known
    assert "obcy" not in known


def test_top_with_ties_extends():
    from collections import Counter
    counter = Counter({"a": 5, "b": 5, "c": 5, "d": 3, "e": 1})
    top = top_with_ties(counter, top_n=2)
    # ties at count=5 extend the top
    assert [w for w, _ in top] == ["a", "b", "c"]
