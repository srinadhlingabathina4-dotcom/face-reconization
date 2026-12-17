"""API integration tests using an isolated SQLite database."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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
        performance = self.client.get(
            "/api/dashboard/performance", headers=headers
        )
        self.assertEqual(performance.status_code, 200, performance.text)
        self.assertTrue(any(row["model"].startswith("Feature Concatenation") for row in performance.json()))

        root = self.client.get("/")
        self.assertEqual(root.status_code, 200)
        self.assertEqual(root.json()["health"], "/api/health")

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

    def test_voice_transcription_and_voice_prediction_are_saved_without_audio(self) -> None:
        token = self._register_and_get_token()
        headers = {"Authorization": f"Bearer {token}"}

        with patch(
            "backend.app.routes.voice.transcribe_audio",
            return_value={
                "text": "నా పంటకు నీరు ఎప్పుడు పెట్టాలి?",
                "language": "te",
                "language_probability": 0.97,
            },
        ) as transcribe:
            transcription = self.client.post(
                "/api/voice/transcribe",
                headers=headers,
                files={"audio": ("question.wav", b"test audio", "audio/wav")},
                data={"language": "te"},
            )
        self.assertEqual(transcription.status_code, 200, transcription.text)
        self.assertEqual(transcription.json()["language"], "te")
        transcribe.assert_called_once()

        prediction = self.client.post(
            "/api/predict/voice",
            headers=headers,
            json={"text": transcription.json()["text"]},
        )
        self.assertEqual(prediction.status_code, 201, prediction.text)
        prediction_data = prediction.json()
        self.assertEqual(prediction_data["input_type"], "voice")
        self.assertEqual(prediction_data["input_text"], transcription.json()["text"])
        self.assertEqual(len(prediction_data["probability_distribution"]), 7)
        self.assertAlmostEqual(
            sum(prediction_data["probability_distribution"].values()), 1
        )

        history = self.client.get("/api/predictions", headers=headers)
        self.assertEqual(history.status_code, 200, history.text)
        self.assertEqual(history.json()["items"][0]["input_type"], "voice")
        self.assertIn("probability_distribution", history.json()["items"][0])

        dashboard = self.client.get("/api/dashboard/stats", headers=headers)
        self.assertEqual(dashboard.status_code, 200, dashboard.text)
        self.assertEqual(dashboard.json()["voice_predictions"], 1)
        self.assertEqual(dashboard.json()["text_predictions"], 0)

    def test_chat_history_message_and_clear_are_user_scoped(self) -> None:
        token = self._register_and_get_token()
        headers = {"Authorization": f"Bearer {token}"}

        unauthenticated = self.client.get("/api/chat/history")
        self.assertEqual(unauthenticated.status_code, 401)

        with patch(
            "backend.app.routes.chat.generate_chat_reply",
            return_value="Yellow leaf spots can have several causes; check moisture and inspect leaves for fungal lesions.",
        ) as generate:
            response = self.client.post(
                "/api/chat/message",
                headers=headers,
                json={
                    "message": "What could cause yellow spots on tomato leaves?",
                    "input_type": "text",
                    "language": "en",
                },
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["role"], "assistant")
        generate.assert_called_once()

        history = self.client.get("/api/chat/history", headers=headers)
        self.assertEqual(history.status_code, 200, history.text)
        self.assertEqual(len(history.json()["items"]), 2)
        self.assertEqual(history.json()["items"][0]["role"], "user")
        self.assertEqual(history.json()["items"][1]["role"], "assistant")

        cleared = self.client.delete("/api/chat/history", headers=headers)
        self.assertEqual(cleared.status_code, 204)
        empty = self.client.get("/api/chat/history", headers=headers)
        self.assertEqual(empty.json()["items"], [])

    def test_audio_upload_requires_authentication_and_supported_extension(self) -> None:
        unauthenticated = self.client.post(
            "/api/voice/transcribe",
            files={"audio": ("question.wav", b"test audio", "audio/wav")},
        )
        self.assertEqual(unauthenticated.status_code, 401)

        token = self._register_and_get_token()
        response = self.client.post(
            "/api/voice/transcribe",
            headers={"Authorization": f"Bearer {token}"},
            files={"audio": ("question.txt", b"not audio", "text/plain")},
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
