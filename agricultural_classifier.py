"""Compatibility facade for the modular agricultural text classifier."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd

from backend.app.ml.dynamic_fusion import (
    ConfidenceWeightedFusionClassifier,
    DynamicFeatureFusion,
)
from backend.app.ml.feature_extraction import (
    new_vectorizers as _new_vectorizers,
    statistical_features as _statistical_features,
)
from backend.app.ml.paths import DATASET_PATH, MODEL_PATH, PROJECT_DIR, RESULTS_DIR
from backend.app.ml.preprocessing import load_dataset, preprocess_text
from backend.app.ml.train_model import train_and_evaluate


def predict_from_bundle(text: str, bundle: dict) -> tuple[str, float]:
    """Predict from a model bundle already loaded by a long-running API process."""
    category, confidence, _ = predict_details_from_bundle(text, bundle)
    return category, confidence


def predict_details_from_bundle(
    text: str, bundle: dict
) -> tuple[str, float, dict[str, float]]:
    """Return a prediction and its per-input feature fusion weights."""
    category, confidence, weights, _ = predict_full_details_from_bundle(text, bundle)
    return category, confidence, weights


def predict_full_details_from_bundle(
    text: str, bundle: dict
) -> tuple[str, float, dict[str, float], dict[str, float]]:
    """Return prediction, per-input weights, and probabilities for every class."""
    cleaned = preprocess_text(text)
    if not cleaned:
        raise ValueError("Please enter a non-empty agricultural sentence.")
    if len(cleaned) > 5000:
        raise ValueError("Input must be 5,000 characters or fewer.")
    source_text = text.strip()
    model = bundle["model"]
    if bundle.get("feature_block") is None:
        feature_blocks = bundle["fusion"].transform_blocks([source_text])
        predictions, all_probabilities, sample_weights = model.predict_with_details(
            feature_blocks
        )
        probabilities = all_probabilities[0]
        class_labels = model.classes_
        category = str(predictions[0])
        per_sample_weights = dict(
            zip(
                ("word", "character", "statistics"),
                sample_weights[0].tolist(),
            )
        )
    else:
        feature_blocks = bundle["fusion"].transform_blocks([source_text])
        probabilities = model.predict_proba(
            feature_blocks[bundle["feature_block"]]
        )[0]
        class_labels = model.classes_
        per_sample_weights = {bundle["feature_block"]: 1.0}
    predicted_index = int(probabilities.argmax())
    if bundle.get("feature_block") is not None:
        category = str(class_labels[predicted_index])
    distribution = dict(zip(class_labels.tolist(), probabilities.tolist()))
    return (
        category,
        float(probabilities[predicted_index]),
        per_sample_weights,
        distribution,
    )


def predict_text(text: str, model_path: Path | str = MODEL_PATH) -> tuple[str, float]:
    """Predict a category and its probability-based confidence for one sentence."""
    model_path = Path(model_path)
    if not model_path.is_file():
        raise FileNotFoundError(
            f"Trained model not found at {model_path}. Run run_project.py first."
        )
    return predict_from_bundle(text, joblib.load(model_path))


def data_summary(dataset_path: Path | str = DATASET_PATH) -> pd.DataFrame:
    """Return an informative count by category for notebook exploration."""
    return (
        load_dataset(dataset_path)["label"]
        .value_counts()
        .rename_axis("category")
        .reset_index(name="examples")
    )
