from pathlib import Path

import numpy as np

from tsdaip.analysis import (
    cosine_similarity,
    frequencies,
    jensen_shannon_divergence,
    no_words,
    pairwise_similarity,
    similarity_score,
    type_token_ratio,
)
from tsdaip.dictionary import load_dictionary_set
from tsdaip.language import PL
from tsdaip.works import load_works

DATA = Path(__file__).parent / "data"


def test_no_words_finds_missing():
    tokens = load_works([DATA / "mini_work_a.txt"], PL)
    known = load_dictionary_set(DATA / "mini_dict.txt")
    missing = no_words(tokens, known)
    words = set(missing["word"])
    assert "mruczek" in words  # not in mini dict
    assert "kota" not in words  # in mini dict


def test_frequencies_top_n():
    tokens = load_works([DATA / "mini_work_a.txt"], PL)
    freqs = frequencies(tokens, top_n=3)
    only = next(iter(freqs.values()))
    assert len(only) == 3
    assert list(only["count"]) == sorted(only["count"], reverse=True)


def test_similarity_score_identical_is_100():
    tokens = ["a", "b", "c", "a", "b"]
    assert similarity_score(tokens, tokens) == 100.0


def test_similarity_score_disjoint_is_low():
    score = similarity_score(["a", "a", "b"], ["x", "y", "z"])
    assert 0.0 <= score < 50.0


def test_cosine_zero_vector():
    assert cosine_similarity(np.array([0.0, 0.0]), np.array([1.0, 1.0])) == 0.0


def test_jsd_identical_is_zero():
    v = np.array([0.5, 0.5])
    assert jensen_shannon_divergence(v, v) < 1e-9


def test_ttr_bounds():
    assert type_token_ratio([]) == 0.0
    assert type_token_ratio(["a", "a"]) == 0.5
    assert type_token_ratio(["a", "b"]) == 1.0


def test_pairwise_similarity_symmetric_and_diag_100():
    tokens = load_works(
        [DATA / "mini_work_a.txt", DATA / "mini_work_b.txt"], PL
    )
    matrix = pairwise_similarity(tokens)
    assert matrix.iloc[0, 0] == 100.0
    assert matrix.iloc[1, 1] == 100.0
    assert matrix.iloc[0, 1] == matrix.iloc[1, 0]
