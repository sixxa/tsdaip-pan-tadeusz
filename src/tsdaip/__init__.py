"""tsdaip — analyse a Master's vocabulary against a language dictionary."""

from .language import Language, get_language, PL, EN, ES
from .dictionary import DictStats, dictionary_stats, load_dictionary_set
from .works import FileStats, WorksStats, tokenize, load_works, works_stats
from .analysis import (
    no_words,
    frequencies,
    similarity_score,
    pairwise_similarity,
)

__all__ = [
    "Language",
    "get_language",
    "PL",
    "EN",
    "ES",
    "DictStats",
    "dictionary_stats",
    "load_dictionary_set",
    "FileStats",
    "WorksStats",
    "tokenize",
    "load_works",
    "works_stats",
    "no_words",
    "frequencies",
    "similarity_score",
    "pairwise_similarity",
]
__version__ = "0.1.0"
