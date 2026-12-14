"""Tests for database-backed dataset preparation."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from sqlalchemy import func, select

from backend.app.database import get_engine, get_session_factory
from backend.app.models import AgriculturalDataset, Base, Prediction, User
from backend.app.seed_dataset import seed_dataset


class DatasetSeedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.previous_database_url = os.environ.get("DATABASE_URL")
        database_path = Path(self.temporary_directory.name) / "test.sqlite"
        get_session_factory.cache_clear()
        get_engine.cache_clear()
        os.environ["DATABASE_URL"] = f"sqlite:///{database_path.as_posix()}"
        Base.metadata.create_all(get_engine())

    def tearDown(self) -> None:
        get_session_factory.cache_clear()
        get_engine().dispose()
        get_engine.cache_clear()
        if self.previous_database_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = self.previous_database_url
        self.temporary_directory.cleanup()

    def test_seed_validates_and_is_idempotent(self) -> None:
        first_insert_count = seed_dataset()
        second_insert_count = seed_dataset()

        with get_session_factory()() as session:
            row_count = session.scalar(
                select(func.count()).select_from(AgriculturalDataset)
            )
            category_count = session.scalar(
                select(func.count(func.distinct(AgriculturalDataset.category)))
            )

        self.assertEqual(first_insert_count, 98)
        self.assertEqual(second_insert_count, 0)
        self.assertEqual(row_count, 98)
        self.assertEqual(category_count, 7)

    def test_prediction_records_belong_to_a_user(self) -> None:
        with get_session_factory()() as session:
            user = User(
                name="Example User",
                email="example@example.test",
                hashed_password="argon2-hash",
            )
            user.predictions.append(
                Prediction(
                    input_text="Tomato leaves have spots.",
                    predicted_category="Crop Disease",
                    confidence_score=0.8,
                )
            )
            session.add(user)
            session.commit()
            self.assertEqual(len(user.predictions), 1)


if __name__ == "__main__":
    unittest.main()
