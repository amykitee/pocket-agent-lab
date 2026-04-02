from __future__ import annotations

from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

import app_server


class FakeAgent:
    def __init__(self) -> None:
        self.model = "fake-model"

    def run_turn(self, user_message: str, history: list[dict[str, str]] | None = None) -> SimpleNamespace:
        return SimpleNamespace(
            reply=f"echo: {user_message}",
            rounds=2,
            tool_events=[
                SimpleNamespace(
                    name="get_topic_resources",
                    arguments={"topic": "Responses API", "level": "beginner"},
                    output='{"topic": "Responses API"}',
                    status="success",
                )
            ],
        )


class AppServerTests(TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app_server.app)

    def test_health_endpoint(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["status"], "ok")
        self.assertIn("model", payload)

    def test_chat_endpoint(self) -> None:
        with patch.object(app_server, "StudyCoachAgent", FakeAgent):
            response = self.client.post(
                "/api/chat",
                json={
                    "message": "hello",
                    "history": [{"role": "user", "content": "earlier"}],
                },
            )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["reply"], "echo: hello")
        self.assertEqual(payload["model"], "fake-model")
        self.assertEqual(len(payload["tool_events"]), 1)

    def test_chat_requires_auth_when_enabled(self) -> None:
        with (
            patch.object(app_server, "is_access_protection_enabled", return_value=True),
            patch.object(app_server, "get_session_secret", return_value="secret"),
        ):
            response = self.client.post(
                "/api/chat",
                json={"message": "hello", "history": []},
            )

        self.assertEqual(response.status_code, 401)
        payload = response.json()
        self.assertEqual(payload["detail"]["code"], "auth_required")

    def test_login_sets_cookie_and_unlocks_chat(self) -> None:
        with (
            patch.object(app_server, "StudyCoachAgent", FakeAgent),
            patch.object(app_server, "is_access_protection_enabled", return_value=True),
            patch.object(app_server, "get_access_password", return_value="letmein"),
            patch.object(app_server, "get_session_secret", return_value="secret"),
            patch.object(app_server, "should_use_secure_cookie", return_value=False),
        ):
            login_response = self.client.post("/api/auth/login", json={"password": "letmein"})
            self.assertEqual(login_response.status_code, 200)
            self.assertTrue(login_response.json()["authenticated"])

            response = self.client.post(
                "/api/chat",
                json={"message": "hello", "history": []},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["reply"], "echo: hello")
