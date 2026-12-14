"""Word, character, and interpretable statistical feature extraction."""

from __future__ import annotations

import numpy as np
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer

from .preprocessing import preprocess_text


FEATURE_BLOCKS = ("word", "character", "statistics")


def statistical_features(texts: list[str] | np.ndarray) -> csr_matrix:
    """Extract length, token, numeric, punctuation, and capitalization statistics."""
    rows = []
    for text in texts:
        words = preprocess_text(text).split()
        word_count = len(words)
        rows.append(
            [
                word_count,
                len(text),
                sum(map(len, words)) / word_count if word_count else 0.0,
                sum(character.isdigit() for character in text),
                sum(not character.isalnum() and not character.isspace() for character in text),
                sum(character.isupper() for character in text),
                len(set(words)) / word_count if word_count else 0.0,
                sum(len(word) >= 7 for word in words),
            ]
        )
    return csr_matrix(np.asarray(rows, dtype=np.float64))


def new_vectorizers() -> dict[str, TfidfVectorizer]:
    """Create independent word and character vectorizers for each fitted split."""
    return {
        "word": TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            min_df=1,
            stop_words="english",
            sublinear_tf=True,
        ),
        "character": TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(2, 5),
            min_df=1,
            max_features=40000,
            sublinear_tf=True,
        ),
    }
