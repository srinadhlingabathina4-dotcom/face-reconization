"""Shared paths for the data, model, and evaluation artifacts."""

from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[3]
DATASET_PATH = PROJECT_DIR / "dataset" / "agricultural_dataset.csv"
MODEL_PATH = PROJECT_DIR / "models" / "agricultural_model.pkl"
RESULTS_DIR = PROJECT_DIR / "results"
