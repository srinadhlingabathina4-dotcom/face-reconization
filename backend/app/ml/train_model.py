"""Train, compare, evaluate, and persist the agricultural classifier."""

from __future__ import annotations

from pathlib import Path
from time import perf_counter
from typing import Any

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

from .classifier import CLASSIFIER_NAMES, aligned_probabilities, make_classifier
from .dynamic_fusion import ConfidenceWeightedFusionClassifier, DynamicFeatureFusion
from .paths import DATASET_PATH, MODEL_PATH, RESULTS_DIR
from .preprocessing import load_dataset


def _metrics(
    name: str,
    expected: np.ndarray,
    predicted: np.ndarray,
    training_time_seconds: float,
) -> dict[str, Any]:
    return {
        "model": name,
        "accuracy": accuracy_score(expected, predicted),
        "precision_macro": precision_score(
            expected, predicted, average="macro", zero_division=0
        ),
        "recall_macro": recall_score(expected, predicted, average="macro", zero_division=0),
        "f1_macro": f1_score(expected, predicted, average="macro", zero_division=0),
        "training_time_seconds": training_time_seconds,
    }


def train_and_evaluate(
    dataset_path: Path | str = DATASET_PATH,
    model_path: Path | str = MODEL_PATH,
    results_dir: Path | str = RESULTS_DIR,
    random_state: int = 42,
) -> tuple[pd.DataFrame, str]:
    """Select by validation macro-F1 and evaluate once on the held-out test data."""
    frame = load_dataset(dataset_path)
    texts = frame["raw_text"].to_numpy()
    labels = frame["label"].to_numpy()
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        texts,
        labels,
        test_size=0.2,
        random_state=random_state,
        stratify=labels,
    )
    fit_texts, validation_texts, fit_labels, validation_labels = train_test_split(
        train_texts,
        train_labels,
        test_size=0.2,
        random_state=random_state,
        stratify=train_labels,
    )

    validation_fusion = DynamicFeatureFusion(random_state=random_state).fit(
        fit_texts, fit_labels
    )
    fit_blocks = validation_fusion.transform_blocks(fit_texts)
    validation_blocks = validation_fusion.transform_blocks(validation_texts)
    fit_combined = validation_fusion.transform(fit_texts)
    validation_combined = validation_fusion.transform(validation_texts)
    validation_scores: dict[str, float] = {}
    validation_classes = np.asarray(sorted(np.unique(fit_labels).tolist()), dtype=object)
    for name in CLASSIFIER_NAMES:
        candidate = ConfidenceWeightedFusionClassifier(
            name, validation_fusion.weights_, random_state=random_state
        ).fit(fit_blocks, fit_labels)
        dynamic_key = f"Dynamic Fusion — {name}"
        validation_scores[dynamic_key] = f1_score(
            validation_labels,
            candidate.predict(validation_blocks),
            average="macro",
            zero_division=0,
        )
        for block_name in ("word", "character", "statistics"):
            individual = make_classifier(name, random_state)
            individual.fit(fit_blocks[block_name], fit_labels)
            probabilities = aligned_probabilities(
                individual, validation_blocks[block_name], validation_classes
            )
            validation_scores[f"{block_name.title()} — {name}"] = f1_score(
                validation_labels,
                validation_classes[probabilities.argmax(axis=1)],
                average="macro",
                zero_division=0,
            )
        concatenated = make_classifier(name, random_state)
        concatenated.fit(fit_combined, fit_labels)
        validation_scores[f"Feature Concatenation — {name}"] = f1_score(
            validation_labels,
            concatenated.predict(validation_combined),
            average="macro",
            zero_division=0,
        )
    fused_configurations = [
        name for name in validation_scores if name.startswith("Dynamic Fusion")
    ]
    selected_name = max(
        fused_configurations,
        key=lambda name: (
            validation_scores[name],
            name.startswith("Dynamic Fusion"),
            name,
        ),
    )

    final_fusion = DynamicFeatureFusion(random_state=random_state).fit(
        train_texts, train_labels
    )
    train_blocks = final_fusion.transform_blocks(train_texts)
    test_blocks = final_fusion.transform_blocks(test_texts)
    combined_train = final_fusion.transform(train_texts)
    combined_test = final_fusion.transform(test_texts)
    comparison: list[dict[str, Any]] = []
    final_fusion_models: dict[str, ConfidenceWeightedFusionClassifier] = {}
    final_candidates: dict[str, Any] = {}

    for name in CLASSIFIER_NAMES:
        started = perf_counter()
        fused_model = ConfidenceWeightedFusionClassifier(
            name, final_fusion.weights_, random_state=random_state
        ).fit(train_blocks, train_labels)
        fused_training_time = perf_counter() - started
        final_fusion_models[name] = fused_model
        dynamic_key = f"Dynamic Fusion — {name}"
        final_candidates[dynamic_key] = fused_model
        fused_predictions = fused_model.predict(test_blocks)
        row = _metrics(
            dynamic_key, test_labels, fused_predictions, fused_training_time
        )
        row["validation_f1_macro"] = validation_scores[dynamic_key]
        comparison.append(row)

        for block_name in ("word", "character", "statistics"):
            individual_model = make_classifier(name, random_state)
            started = perf_counter()
            individual_model.fit(train_blocks[block_name], train_labels)
            individual_training_time = perf_counter() - started
            individual_key = f"{block_name.title()} — {name}"
            final_candidates[individual_key] = (individual_model, block_name)
            probabilities = aligned_probabilities(
                individual_model, test_blocks[block_name], final_fusion_models[name].classes_
            )
            individual_predictions = final_fusion_models[name].classes_[
                probabilities.argmax(axis=1)
            ]
            individual_row = _metrics(
                f"{block_name.title()} — {name}",
                test_labels,
                individual_predictions,
                individual_training_time,
            )
            individual_row["validation_f1_macro"] = validation_scores[individual_key]
            comparison.append(individual_row)

        concatenated_model = make_classifier(name, random_state)
        started = perf_counter()
        concatenated_model.fit(combined_train, train_labels)
        concatenation_training_time = perf_counter() - started
        concatenation_predictions = concatenated_model.predict(combined_test)
        concatenation_row = _metrics(
            f"Feature Concatenation — {name}",
            test_labels,
            concatenation_predictions,
            concatenation_training_time,
        )
        concatenation_row["validation_f1_macro"] = validation_scores[
            f"Feature Concatenation — {name}"
        ]
        comparison.append(concatenation_row)

    selected_candidate = final_candidates[selected_name]
    if isinstance(selected_candidate, ConfidenceWeightedFusionClassifier):
        selected_model = selected_candidate
        selected_predictions = selected_model.predict(test_blocks)
        feature_block = None
        selected_classifier = selected_name.split(" — ", maxsplit=1)[1]
    else:
        selected_model, feature_block = selected_candidate
        selected_classifier = selected_name.split(" — ", maxsplit=1)[1]
        selected_probabilities = aligned_probabilities(
            selected_model, test_blocks[feature_block], selected_model.classes_
        )
        selected_predictions = selected_model.classes_[
            selected_probabilities.argmax(axis=1)
        ]
    comparison_frame = pd.DataFrame(comparison).sort_values(
        ["f1_macro", "model"], ascending=[False, True]
    ).reset_index(drop=True)

    model_path = Path(model_path)
    results_dir = Path(results_dir)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)
    bundle = {
        "fusion": final_fusion,
        "model": selected_model,
        "model_name": selected_classifier,
        "selected_configuration": selected_name,
        "feature_block": feature_block,
        "class_labels": sorted(np.unique(train_labels).tolist()),
        "feature_weights": final_fusion.weights_,
        "feature_cv_macro_f1": final_fusion.cv_scores_,
        "fusion_method": (
            "validation_weight_times_sample_max_probability"
            if feature_block is None
            else "single_feature_block_baseline"
        ),
        "random_state": random_state,
    }
    joblib.dump(bundle, model_path)
    comparison_frame.to_csv(results_dir / "performance_report.csv", index=False)
    report = classification_report(
        test_labels,
        selected_predictions,
        labels=bundle["class_labels"],
        output_dict=True,
        zero_division=0,
    )
    pd.DataFrame(report).transpose().to_csv(
        results_dir / "classification_report.csv", index=True, index_label="class"
    )

    matrix = confusion_matrix(
        test_labels, selected_predictions, labels=bundle["class_labels"]
    )
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="YlGn",
        xticklabels=bundle["class_labels"],
        yticklabels=bundle["class_labels"],
    )
    plt.xlabel("Predicted category")
    plt.ylabel("Actual category")
    plt.title(f"Confusion Matrix — {selected_name}")
    plt.xticks(rotation=35, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(results_dir / "confusion_matrix.png", dpi=160)
    plt.close()

    plot_data = comparison_frame.groupby(comparison_frame["model"].str.split(" — ").str[0])[
        ["accuracy", "precision_macro", "recall_macro", "f1_macro"]
    ].mean()
    axis = plot_data.plot(kind="bar", figsize=(11, 6), ylim=(0, 1), rot=20)
    axis.set_ylabel("Mean score")
    axis.set_title("Individual feature blocks vs. dynamic fusion (held-out test)")
    axis.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(results_dir / "model_comparison.png", dpi=160)
    plt.close()
    return comparison_frame, selected_name
