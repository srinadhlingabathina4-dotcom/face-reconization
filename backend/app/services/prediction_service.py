"""Shared access to the saved classifier and prediction metadata."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import joblib

from agricultural_classifier import MODEL_PATH, predict_full_details_from_bundle


@lru_cache(maxsize=1)
def load_model_bundle() -> dict[str, Any]:
    """Load and lightly validate the trusted local model artifact once."""
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Trained model not found at {MODEL_PATH}. Run python run_project.py first."
        )
    bundle = joblib.load(MODEL_PATH)
    required = {"fusion", "model", "model_name", "feature_weights"}
    if not isinstance(bundle, dict) or not required.issubset(bundle):
        raise RuntimeError("The saved classifier artifact is incomplete.")
    return bundle


def classify_text(text: str) -> dict[str, Any]:
    """Return a model prediction and the fusion metadata used to produce it."""
    bundle = load_model_bundle()
    category, confidence, per_sample_weights, probabilities = (
        predict_full_details_from_bundle(text, bundle)
    )
    return {
        "predicted_category": category,
        "confidence_score": confidence,
        "model_name": bundle["model_name"],
        "feature_weights": per_sample_weights,
        "base_feature_weights": bundle["feature_weights"],
        "probability_distribution": probabilities,
    }
