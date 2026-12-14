"""API integration tests using an isolated SQLite database."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.main import app
from backend.app.ml.preprocessing import AGRICULTURAL_CATEGORIES
from backend.app.models import Base
from backend.app.services.prediction_service import load_model_bundle


class ApiIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.previous_environment = {
            key: os.environ.get(key)
            for key in ("DATABASE_URL", "JWT_SECRET_KEY", "JWT_ALGORITHM")
        }
        database_path = Path(self.temporary_directory.name) / "api.sqlite"
        os.environ["DATABASE_URL"] = f"sqlite:///{database_path.as_posix()}"
        os.environ["JWT_SECRET_KEY"] = "test-only-signing-key-with-at-least-32-characters"
        os.environ["JWT_ALGORITHM"] = "HS256"
        self.engine = create_engine(
            os.environ["DATABASE_URL"],
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(self.engine)

        def override_database():
            with Session(self.engine, expire_on_commit=False) as session:
                yield session

        app.dependency_overrides[get_db_session] = override_database
        load_model_bundle.cache_clear()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        app.dependency_overrides.clear()
        load_model_bundle.cache_clear()
        self.engine.dispose()
        for key, previous_value in self.previous_environment.items():
            if previous_value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = previous_value
        self.temporary_directory.cleanup()

    def _register_and_get_token(self) -> str:
        response = self.client.post(
            "/api/auth/register",
            json={
                "name": "  Green Valley Farmer ",
                "email": "farmer@agri-demo.com",
                "password": "test-password-123",
                "confirm_password": "test-password-123",
            },
        )
        self.assertEqual(response.status_code, 201, response.text)
        payload = response.json()
        self.assertNotIn("hashed_password", payload["user"])
        self.assertNotIn("password", payload["user"])
        return payload["access_token"]

    def test_auth_prediction_history_dashboard_and_health(self) -> None:
        token = self._register_and_get_token()
        headers = {"Authorization": f"Bearer {token}"}

        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200, health.text)
        self.assertEqual(health.json()["database"], "ok")
        self.assertTrue(health.json()["model_loaded"])

        prediction = self.client.post(
            "/api/predict",
            headers=headers,
            json={"text": "Tomato leaves show yellow spots spreading after rain."},
        )
        self.assertEqual(prediction.status_code, 201, prediction.text)
        prediction_data = prediction.json()
        self.assertIn(prediction_data["predicted_category"], AGRICULTURAL_CATEGORIES)
        self.assertGreaterEqual(prediction_data["confidence_score"], 0)
        self.assertLessEqual(prediction_data["confidence_score"], 1)
        self.assertAlmostEqual(sum(prediction_data["feature_weights"].values()), 1)
        self.assertAlmostEqual(
            sum(prediction_data["base_feature_weights"].values()), 1
        )

        history = self.client.get("/api/predictions?limit=10", headers=headers)
        self.assertEqual(history.status_code, 200, history.text)
        self.assertEqual(history.json()["total"], 1)
        self.assertEqual(history.json()["items"][0]["id"], prediction_data["id"])
        self.assertTrue(history.json()["items"][0]["model_name"])

        dashboard = self.client.get("/api/dashboard/stats", headers=headers)
        self.assertEqual(dashboard.status_code, 200, dashboard.text)
        self.assertEqual(dashboard.json()["total_predictions"], 1)
        self.assertEqual(
            sum(dashboard.json()["category_counts"].values()),
            1,
        )

    def test_login_duplicates_validation_and_authentication(self) -> None:
        token = self._register_and_get_token()
        self.assertTrue(token)

        duplicate = self.client.post(
            "/api/auth/register",
            json={
                "name": "Farmer Two",
                "email": "FARMER@AGRI-DEMO.COM",
                "password": "another-password-123",
                "confirm_password": "another-password-123",
            },
        )
        self.assertEqual(duplicate.status_code, 409)

        login = self.client.post(
            "/api/auth/login",
            json={"email": "FARMER@AGRI-DEMO.COM", "password": "test-password-123"},
        )
        self.assertEqual(login.status_code, 200, login.text)
        self.assertTrue(login.json()["access_token"])

        wrong_password = self.client.post(
            "/api/auth/login",
            json={"email": "farmer@agri-demo.com", "password": "not-the-password"},
        )
        self.assertEqual(wrong_password.status_code, 401)

        invalid_request = self.client.post(
            "/api/predict",
            headers={"Authorization": f"Bearer {token}"},
            json={"text": "  "},
        )
        self.assertEqual(invalid_request.status_code, 422)

        unauthenticated_history = self.client.get("/api/predictions")
        self.assertEqual(unauthenticated_history.status_code, 401)


if __name__ == "__main__":
    unittest.main()
