"""Tests for sample-dependent fusion and class-probability consistency."""

from __future__ import annotations

import unittest

import numpy as np
from scipy.sparse import csr_matrix

from backend.app.ml.dynamic_fusion import ConfidenceWeightedFusionClassifier
from backend.app.ml.feature_extraction import (
    FEATURE_BLOCKS,
    new_vectorizers,
    statistical_features,
)


class FeatureExtractionTests(unittest.TestCase):
    def test_word_tfidf_tokenizes_and_removes_english_stop_words(self) -> None:
        vectorizer = new_vectorizers()["word"]
        vectorizer.fit(["the farmer applies fertilizer to the soil"])

        self.assertIn("fertilizer", vectorizer.vocabulary_)
        self.assertIn("farmer applies", vectorizer.vocabulary_)
        self.assertNotIn("the", vectorizer.vocabulary_)
        self.assertNotIn("to", vectorizer.vocabulary_)

    def test_statistics_retain_numeric_punctuation_and_case_signals(self) -> None:
        features = statistical_features(["Tomato 12, leaves!"]).toarray()[0]

        self.assertEqual(features[1], len("Tomato 12, leaves!"))
        self.assertEqual(features[3], 2)
        self.assertEqual(features[4], 2)
        self.assertEqual(features[5], 1)


class ConfidenceWeightedFusionTests(unittest.TestCase):
    def test_probabilities_are_aligned_and_weights_depend_on_each_sample(self) -> None:
        labels = np.asarray(["A", "A", "A", "A", "B", "B", "B", "B"])
        block_values = np.asarray(
            [
                [2.0, 0.0],
                [1.8, 0.2],
                [1.5, 0.5],
                [1.0, 1.0],
                [1.0, 1.0],
                [0.5, 1.5],
                [0.2, 1.8],
                [0.0, 2.0],
            ]
        )
        feature_blocks = {
            "word": csr_matrix(block_values),
            "character": csr_matrix(np.ones((len(labels), 2))),
            "statistics": csr_matrix(block_values * 2),
        }
        model = ConfidenceWeightedFusionClassifier(
            "Logistic Regression",
            {"word": 0.6, "character": 0.3, "statistics": 0.1},
        ).fit(feature_blocks, labels)

        probabilities = model.predict_proba(feature_blocks)

        self.assertEqual(model.classes_.tolist(), ["A", "B"])
        np.testing.assert_allclose(probabilities.sum(axis=1), np.ones(len(labels)))
        self.assertEqual(model.sample_weights_.shape, (len(labels), len(FEATURE_BLOCKS)))
        self.assertFalse(
            np.allclose(model.sample_weights_[0], model.sample_weights_[3])
        )
        self.assertTrue(np.all(model.sample_weights_ >= 0))
        np.testing.assert_allclose(model.sample_weights_.sum(axis=1), np.ones(len(labels)))


if __name__ == "__main__":
    unittest.main()
