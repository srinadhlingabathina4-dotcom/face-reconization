"""Train-only feature weighting and per-sample confidence-based probability fusion."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.sparse import hstack
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import MaxAbsScaler

from .classifier import aligned_probabilities, make_classifier
from .feature_extraction import FEATURE_BLOCKS, new_vectorizers, statistical_features
from .preprocessing import preprocess_text


def _softmax_weights(scores: dict[str, float], temperature: float) -> dict[str, float]:
    values = np.asarray(list(scores.values()), dtype=np.float64)
    logits = (values - values.max()) / temperature
    probabilities = np.exp(logits - logits.max())
    probabilities /= probabilities.sum()
    return dict(zip(scores, probabilities.tolist()))


class DynamicFeatureFusion:
    """Fit leakage-safe feature blocks and validation-trained global block weights."""

    def __init__(self, temperature: float = 0.15, random_state: int = 42):
        if temperature <= 0:
            raise ValueError("Temperature must be greater than zero.")
        self.temperature = temperature
        self.random_state = random_state
        self.vectorizers_ = {}
        self.scaler_: MaxAbsScaler | None = None
        self.weights_: dict[str, float] = {}
        self.cv_scores_: dict[str, float] = {}
        self.n_features_in_: int | None = None

    def fit(self, texts: list[str] | np.ndarray, labels: list[str] | np.ndarray):
        texts = np.asarray(texts, dtype=object)
        labels = np.asarray(labels, dtype=object)
        if len(texts) != len(labels) or len(texts) == 0:
            raise ValueError("Texts and labels must have the same non-zero length.")
        counts = pd.Series(labels).value_counts()
        if len(counts) < 2 or counts.min() < 3:
            raise ValueError("Each class needs at least three examples for fusion CV.")
        cleaned_texts = np.asarray([preprocess_text(text) for text in texts], dtype=object)

        splitter = StratifiedKFold(
            n_splits=min(3, int(counts.min())),
            shuffle=True,
            random_state=self.random_state,
        )
        self.vectorizers_ = new_vectorizers()
        scores: dict[str, float] = {}
        for block_name in FEATURE_BLOCKS:
            fold_scores = []
            for train_indices, validation_indices in splitter.split(texts, labels):
                train_text = cleaned_texts[train_indices]
                validation_text = cleaned_texts[validation_indices]
                if block_name == "statistics":
                    train_matrix = statistical_features(texts[train_indices])
                    validation_matrix = statistical_features(texts[validation_indices])
                    fold_scaler = MaxAbsScaler().fit(train_matrix)
                    train_matrix = fold_scaler.transform(train_matrix)
                    validation_matrix = fold_scaler.transform(validation_matrix)
                else:
                    vectorizer = clone(self.vectorizers_[block_name])
                    train_matrix = vectorizer.fit_transform(train_text)
                    validation_matrix = vectorizer.transform(validation_text)
                scorer = LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=self.random_state,
                )
                scorer.fit(train_matrix, labels[train_indices])
                fold_scores.append(
                    f1_score(
                        labels[validation_indices],
                        scorer.predict(validation_matrix),
                        average="macro",
                        zero_division=0,
                    )
                )
            scores[block_name] = float(np.mean(fold_scores))

        self.cv_scores_ = scores
        self.weights_ = _softmax_weights(scores, self.temperature)
        for vectorizer in self.vectorizers_.values():
            vectorizer.fit(cleaned_texts)
        self.scaler_ = MaxAbsScaler().fit(statistical_features(texts))
        self.n_features_in_ = len(texts)
        return self

    def transform_blocks(self, texts: list[str] | np.ndarray) -> dict[str, Any]:
        if self.scaler_ is None or not self.weights_:
            raise RuntimeError("DynamicFeatureFusion must be fitted before transform.")
        texts = np.asarray(texts, dtype=object)
        if texts.ndim != 1 or any(not isinstance(text, str) for text in texts):
            raise ValueError("Feature extraction expects a one-dimensional sequence of strings.")
        cleaned_texts = [preprocess_text(text) for text in texts]
        return {
            "word": self.vectorizers_["word"].transform(cleaned_texts),
            "character": self.vectorizers_["character"].transform(cleaned_texts),
            "statistics": self.scaler_.transform(statistical_features(texts)),
        }

    def transform(self, texts: list[str] | np.ndarray):
        blocks = self.transform_blocks(texts)
        if set(blocks) != set(self.weights_):
            raise RuntimeError("Fitted feature blocks and fusion weights do not match.")
        weighted_blocks = [
            blocks[name].multiply(np.sqrt(self.weights_[name]))
            for name in FEATURE_BLOCKS
        ]
        return hstack(weighted_blocks, format="csr")

    def fit_transform(self, texts: list[str] | np.ndarray, labels: list[str] | np.ndarray):
        return self.fit(texts, labels).transform(texts)


class ConfidenceWeightedFusionClassifier:
    """Fuse each view's class probabilities with per-sample confidence weights.

    For sample i and view k, the unnormalized weight is
    ``validation_weight[k] * max_class_probability[i, k]``. Normalizing these
    weights across views makes both validation performance and each sample's
    view-specific confidence affect its final probability vector.
    """

    def __init__(
        self,
        classifier_name: str,
        validation_weights: dict[str, float],
        random_state: int = 42,
    ):
        self.classifier_name = classifier_name
        self.validation_weights = dict(validation_weights)
        self.random_state = random_state
        self.classes_: np.ndarray | None = None
        self.estimators_: dict[str, Any] = {}
        self.sample_weights_: np.ndarray | None = None

    def fit(self, feature_blocks: dict[str, Any], labels: list[str] | np.ndarray):
        labels = np.asarray(labels, dtype=object)
        if set(feature_blocks) != set(FEATURE_BLOCKS):
            raise ValueError(f"Feature blocks must be exactly {FEATURE_BLOCKS}.")
        if len(labels) == 0 or any(features.shape[0] != len(labels) for features in feature_blocks.values()):
            raise ValueError("All feature blocks must contain one row per label.")
        if set(self.validation_weights) != set(FEATURE_BLOCKS):
            raise ValueError(f"Validation weights must be defined for {FEATURE_BLOCKS}.")
        if any(weight < 0 for weight in self.validation_weights.values()):
            raise ValueError("Validation weights cannot be negative.")
        if sum(self.validation_weights.values()) <= 0:
            raise ValueError("At least one validation weight must be positive.")

        self.classes_ = np.asarray(sorted(np.unique(labels).tolist()), dtype=object)
        self.estimators_ = {}
        for block_name in FEATURE_BLOCKS:
            estimator = make_classifier(self.classifier_name, self.random_state)
            estimator.fit(feature_blocks[block_name], labels)
            self.estimators_[block_name] = estimator
        return self

    def predict_with_details(
        self, feature_blocks: dict[str, Any]
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        if self.classes_ is None or set(self.estimators_) != set(FEATURE_BLOCKS):
            raise RuntimeError("ConfidenceWeightedFusionClassifier must be fitted first.")
        if set(feature_blocks) != set(FEATURE_BLOCKS):
            raise ValueError(f"Feature blocks must be exactly {FEATURE_BLOCKS}.")
        row_counts = {matrix.shape[0] for matrix in feature_blocks.values()}
        if len(row_counts) != 1:
            raise ValueError("All feature blocks must contain the same number of rows.")

        block_probabilities = {
            name: aligned_probabilities(
                self.estimators_[name], feature_blocks[name], self.classes_
            )
            for name in FEATURE_BLOCKS
        }
        confidence = np.column_stack(
            [block_probabilities[name].max(axis=1) for name in FEATURE_BLOCKS]
        )
        base_weights = np.asarray(
            [self.validation_weights[name] for name in FEATURE_BLOCKS], dtype=np.float64
        )
        sample_weights = confidence * base_weights[np.newaxis, :]
        denominators = sample_weights.sum(axis=1, keepdims=True)
        if np.any(denominators <= 0):
            raise RuntimeError("Confidence fusion produced a zero total sample weight.")
        sample_weights /= denominators
        probabilities = sum(
            sample_weights[:, index, np.newaxis] * block_probabilities[name]
            for index, name in enumerate(FEATURE_BLOCKS)
        )
        self.sample_weights_ = sample_weights.copy()
        predictions = self.classes_[probabilities.argmax(axis=1)]
        return predictions, probabilities, sample_weights

    def predict_proba(self, feature_blocks: dict[str, Any]) -> np.ndarray:
        _, probabilities, _ = self.predict_with_details(feature_blocks)
        return probabilities

    def predict(self, feature_blocks: dict[str, Any]) -> np.ndarray:
        predictions, _, _ = self.predict_with_details(feature_blocks)
        return predictions
