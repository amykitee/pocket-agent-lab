from __future__ import annotations

import json
from pathlib import Path
import sys
from unittest import TestCase


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from learning_tools import get_topic_resources, make_practice_plan  # noqa: E402


class LearningToolTests(TestCase):
    def test_topic_resources_shape(self) -> None:
        payload = json.loads(get_topic_resources("Responses API", "beginner"))
        self.assertEqual(payload["topic"], "Responses API")
        self.assertEqual(payload["level"], "beginner")
        self.assertIn("practice_tasks", payload)
        self.assertTrue(payload["practice_tasks"])

    def test_practice_plan_limits(self) -> None:
        payload = json.loads(make_practice_plan("function calling", 99, 3))
        self.assertEqual(payload["days"], 14)
        self.assertEqual(payload["daily_minutes"], 15)
        self.assertEqual(len(payload["plan"]), 14)
