"""Consistent text cleanup and labeled CSV validation."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from .paths import DATASET_PATH


AGRICULTURAL_CATEGORIES = (
    "Crop Disease",
    "Fertilizer",
    "Crop Management",
    "Weather",
    "Soil",
    "Irrigation",
    "Pest Management",
)


def preprocess_text(text: str) -> str:
    """Lowercase text, remove punctuation/symbols, and normalize whitespace."""
    if not isinstance(text, str):
        raise TypeError("Text must be a string.")
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"_+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def load_dataset(path: Path | str = DATASET_PATH) -> pd.DataFrame:
    """Load, validate, clean, and deduplicate labeled agricultural sentences."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")
    frame = pd.read_csv(path)
    required = {"text", "label"}
    if not required.issubset(frame.columns):
        raise ValueError(f"Dataset must contain columns: {sorted(required)}")
    frame = frame.loc[:, ["text", "label"]].dropna()
    frame["raw_text"] = frame["text"].astype(str).map(
        lambda value: re.sub(r"\s+", " ", value).strip()
    )
    frame["text"] = frame["raw_text"].map(preprocess_text)
    frame["label"] = frame["label"].astype(str).str.strip()
    frame = frame[(frame["text"] != "") & (frame["label"] != "")]
    frame = frame.drop_duplicates(subset=["text", "label"]).reset_index(drop=True)
    if frame["label"].nunique() < 2:
        raise ValueError("The dataset must contain at least two categories.")
    if frame["label"].value_counts().min() < 5:
        raise ValueError("Each category needs at least five examples for the split and CV.")
    return frame
