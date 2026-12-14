"""Classifier factories and consistent class-probability alignment."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC


CLASSIFIER_NAMES = (
    "Logistic Regression",
    "SVM",
    "Random Forest",
    "Multinomial Naive Bayes",
)


def make_classifier(name: str, random_state: int = 42) -> Any:
    """Create one of the four supported probability-producing estimators."""
    if name == "Logistic Regression":
        return LogisticRegression(
            max_iter=1500, class_weight="balanced", random_state=random_state
        )
    if name == "SVM":
        return CalibratedClassifierCV(
            estimator=SVC(
                kernel="linear",
                class_weight="balanced",
                random_state=random_state,
            ),
            method="sigmoid",
            cv=3,
        )
    if name == "Random Forest":
        return RandomForestClassifier(
            n_estimators=250,
            class_weight="balanced",
            random_state=random_state,
            n_jobs=-1,
        )
    if name == "Multinomial Naive Bayes":
        return MultinomialNB(alpha=0.5)
    raise ValueError(f"Unknown classifier: {name}")


def aligned_probabilities(
    estimator: Any, features: Any, class_labels: list[str] | np.ndarray
) -> np.ndarray:
    """Place estimator probabilities into the requested, shared class order."""
    probabilities = estimator.predict_proba(features)
    result = np.zeros((probabilities.shape[0], len(class_labels)), dtype=np.float64)
    label_indices = {label: index for index, label in enumerate(class_labels)}
    for source_index, label in enumerate(estimator.classes_):
        try:
            target_index = label_indices[label]
        except KeyError as error:
            raise ValueError(f"Estimator returned an unexpected class: {label}") from error
        result[:, target_index] = probabilities[:, source_index]
    return result
