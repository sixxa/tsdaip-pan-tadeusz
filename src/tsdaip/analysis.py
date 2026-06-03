"""Cross-file analyses: missing words, frequencies, similarity score."""

from __future__ import annotations

from collections import Counter
from typing import Iterable, Mapping

import numpy as np
import pandas as pd


def _sort_counts_frame(counter: Counter, count_col: str = "count") -> pd.DataFrame:
    if not counter:
        return pd.DataFrame({"word": pd.Series(dtype=str), count_col: pd.Series(dtype=int)})
    frame = pd.DataFrame(counter.items(), columns=["word", count_col])
    return frame.sort_values([count_col, "word"], ascending=[False, True]).reset_index(drop=True)


def no_words(
    tokens_per_file: Mapping[str, Iterable[str]],
    dictionary_set: frozenset,
) -> pd.DataFrame:
    """Words seen in the works that are absent from the dictionary, with totals."""
    missing: Counter = Counter()
    for tokens in tokens_per_file.values():
        for token in tokens:
            if token.casefold() not in dictionary_set:
                missing[token] += 1
    return _sort_counts_frame(missing, "occurrences")


def frequencies(
    tokens_per_file: Mapping[str, Iterable[str]],
    top_n: int,
) -> dict[str, pd.DataFrame]:
    """Top-``top_n`` words per file as a sorted DataFrame."""
    result: dict[str, pd.DataFrame] = {}
    for path, tokens in tokens_per_file.items():
        counter = Counter(tokens)
        frame = _sort_counts_frame(counter, "count").head(top_n).reset_index(drop=True)
        result[path] = frame
    return result


def _relative_frequency_vectors(
    counter_a: Counter, counter_b: Counter, top_n: int
) -> tuple[np.ndarray, np.ndarray]:
    top_a = {w for w, _ in counter_a.most_common(top_n)}
    top_b = {w for w, _ in counter_b.most_common(top_n)}
    vocab = sorted(top_a | top_b)
    total_a = sum(counter_a.values()) or 1
    total_b = sum(counter_b.values()) or 1
    vec_a = np.array([counter_a.get(w, 0) / total_a for w in vocab], dtype=float)
    vec_b = np.array([counter_b.get(w, 0) / total_b for w in vocab], dtype=float)
    return vec_a, vec_b


def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    norm = np.linalg.norm(vec_a) * np.linalg.norm(vec_b)
    if norm == 0:
        return 0.0
    return float(np.dot(vec_a, vec_b) / norm)


def jensen_shannon_divergence(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """JSD computed in bits (range 0..1)."""
    p = vec_a / vec_a.sum() if vec_a.sum() else vec_a
    q = vec_b / vec_b.sum() if vec_b.sum() else vec_b
    m = 0.5 * (p + q)
    eps = 1e-12

    def _kl(x, y):
        mask = x > 0
        return float(np.sum(x[mask] * np.log2((x[mask] + eps) / (y[mask] + eps))))

    return 0.5 * _kl(p, m) + 0.5 * _kl(q, m)


def type_token_ratio(tokens: Iterable[str]) -> float:
    total = 0
    seen: set[str] = set()
    for token in tokens:
        total += 1
        seen.add(token)
    if total == 0:
        return 0.0
    return len(seen) / total


def similarity_score(
    tokens_a: Iterable[str],
    tokens_b: Iterable[str],
    *,
    top_n: int = 200,
    weights: tuple[float, float, float] = (0.5, 0.3, 0.2),
) -> float:
    """Style-similarity score in ``[0, 100]``.

    Components:

    * cosine similarity of top-N relative-frequency vectors,
    * 1 − Jensen-Shannon divergence of those vectors (clipped to [0, 1]),
    * type-token-ratio similarity (``1 - |TTR_a - TTR_b|``).

    The default weights are ``(0.5, 0.3, 0.2)``.
    """
    list_a = list(tokens_a)
    list_b = list(tokens_b)
    counter_a = Counter(list_a)
    counter_b = Counter(list_b)

    vec_a, vec_b = _relative_frequency_vectors(counter_a, counter_b, top_n)

    cos = max(0.0, min(1.0, cosine_similarity(vec_a, vec_b)))
    jsd = jensen_shannon_divergence(vec_a, vec_b)
    one_minus_jsd = max(0.0, min(1.0, 1.0 - jsd))
    ttr_sim = max(0.0, 1.0 - abs(type_token_ratio(list_a) - type_token_ratio(list_b)))

    """len_a, len_b = mean_word_length(list_a), mean_word_length(list_b)
      denom = max(len_a, len_b) or 1
      len_sim = max(0.0, 1.0 - abs(len_a - len_b) / denom)"""

    w_cos, w_jsd, w_ttr = weights
    score = w_cos * cos + w_jsd * one_minus_jsd + w_ttr * ttr_sim
    return float(round(100.0 * score, 4))

    """w_cos, w_jsd, w_ttr, w_len = weights
      score = w_cos*cos + w_jsd*one_minus_jsd + w_ttr*ttr_sim + w_len*len_sim
      return float(round(100.0 * score, 4))"""


def pairwise_similarity(
    tokens_per_file: Mapping[str, Iterable[str]],
    *,
    top_n: int = 200,
) -> pd.DataFrame:
    """Pairwise similarity matrix as a DataFrame indexed by file path."""
    labels = list(tokens_per_file)
    materialised = {label: list(tokens_per_file[label]) for label in labels}
    matrix = np.zeros((len(labels), len(labels)), dtype=float)
    for i, label_i in enumerate(labels):
        for j, label_j in enumerate(labels):
            if i == j:
                matrix[i, j] = 100.0
            elif j > i:
                matrix[i, j] = similarity_score(
                    materialised[label_i], materialised[label_j], top_n=top_n
                )
                matrix[j, i] = matrix[i, j]
    return pd.DataFrame(matrix, index=labels, columns=labels)
