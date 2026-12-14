"""Validate the bundled CSV and idempotently import it into PostgreSQL."""

from __future__ import annotations

import argparse
from pathlib import Path

from sqlalchemy import select

from agricultural_classifier import DATASET_PATH, load_dataset
from backend.app.database import get_session_factory
from backend.app.models import AgriculturalDataset


def seed_dataset(dataset_path: Path = DATASET_PATH) -> int:
    """Insert valid labeled rows that are not already present; return insert count."""
    frame = load_dataset(dataset_path)
    inserted = 0
    with get_session_factory()() as session:
        for row in frame.itertuples(index=False):
            exists = session.scalar(
                select(AgriculturalDataset.id).where(
                    AgriculturalDataset.text == row.text,
                    AgriculturalDataset.category == row.label,
                )
            )
            if exists is None:
                session.add(
                    AgriculturalDataset(
                        text=row.text,
                        category=row.label,
                        source="curated-synthetic-demo",
                    )
                )
                inserted += 1
        session.commit()
    return inserted


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DATASET_PATH,
        help="Path to a CSV containing text and label columns.",
    )
    args = parser.parse_args()
    count = seed_dataset(args.dataset)
    print(f"Inserted {count} new dataset rows from {args.dataset}.")


if __name__ == "__main__":
    main()
