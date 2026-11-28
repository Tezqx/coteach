"""Offline checks for JSON extraction, repair, and user-facing errors."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import coach
from app.schemas import Feedback


VALID = {
    "summary": "Урок понятный и логичный.",
    "rubric": [
        {"id": "objectives", "label": "", "score": 3, "evidence": "Цель: вероятность события"},
        {"id": "structure_pacing", "label": "", "score": 3, "evidence": "Есть этапы урока"},
        {"id": "explanation_practice", "label": "", "score": 2, "evidence": "Практика короче объяснения"},
        {"id": "differentiation", "label": "", "score": 2, "evidence": "Задания одинаковые"},
        {"id": "engagement", "label": "", "score": 3, "evidence": "Есть вопросы классу"},
        {"id": "language_clarity", "label": "", "score": 3, "evidence": "Формулировки понятные"},
    ],
    "strengths": [{"text": "Цели видны", "evidence": "вероятность события"}],
    "improvements": [
        {"text": "Добавьте проверку понимания", "priority": "high", "evidence": ""}
    ],
    "micro_actions": ["Подготовить exit ticket на 3 вопроса."],
    "development_plan": {
        "week1": {"focus": "Критерии успеха", "actions": ["Показать цель класса"]},
        "week2": {"focus": "Дифференциация", "actions": ["Два уровня задания"]},
    },
    "progress_note": "Это первый разбор.",
}


class ExtractJsonTests(unittest.TestCase):
    def test_valid_object(self):
        raw = json.dumps(VALID, ensure_ascii=False)
        parsed = json.loads(coach.extract_json_object(raw))
        self.assertEqual(parsed["summary"], VALID["summary"])

    def test_strips_code_fences(self):
        raw = "```json\n" + json.dumps(VALID, ensure_ascii=False) + "\n```"
        parsed = json.loads(coach.extract_json_object(raw))
        self.assertIn("rubric", parsed)

    def test_repairs_unescaped_quotes(self):
        # Typical Gemini slip: a quote inside evidence without escaping.
        broken = (
            '{"summary": "ok", "rubric": [], "note": "например: "цель урока" на слайде"}'
        )
        repaired = coach.extract_json_object(broken)
        data = json.loads(repaired)
        self.assertIsInstance(data, dict)
        self.assertIn("цель урока", json.dumps(data, ensure_ascii=False))

    def test_repairs_missing_comma(self):
        broken = '{"summary": "ok" "progress_note": "start"}'
        data = json.loads(coach.extract_json_object(broken))
        self.assertEqual(data["summary"], "ok")
        self.assertEqual(data["progress_note"], "start")

    def test_trailing_text_after_object(self):
        raw = json.dumps({"summary": "ok", "progress_note": "x"}) + "\nThanks!"
        data = json.loads(coach.extract_json_object(raw))
        self.assertEqual(data["summary"], "ok")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            coach.extract_json_object("   ")

    def test_feedback_roundtrip(self):
        raw = json.dumps(VALID, ensure_ascii=False)
        feedback = coach._parse_feedback(raw)
        self.assertIsInstance(feedback, Feedback)
        self.assertEqual(len(feedback.rubric), 6)

    def test_material_limit(self):
        self.assertLessEqual(coach.MAX_MATERIAL_CHARS, 20000)
        self.assertGreaterEqual(coach.MAX_MATERIAL_CHARS, 15000)


class PublicErrorTests(unittest.TestCase):
    def test_hides_raw_json_error(self):
        exc = json.JSONDecodeError("Expecting ',' delimiter", "{", 87)
        message = coach.public_llm_error(exc, "ru")
        self.assertNotIn("Expecting", message)
        self.assertNotIn("delimiter", message)
        self.assertIn("Попробуйте ещё раз", message)

    def test_demo_mode_analyze_works(self):
        # Force demo path without touching secrets.
        original = coach.api_key
        coach.api_key = lambda: ""
        try:
            self.assertTrue(coach.is_demo_mode())
            feedback = coach.analyze_material(
                teacher_name="Тест",
                language="ru",
                subject="Вероятность",
                grade="11",
                material_type="lesson_plan",
                text="Цель урока: классическая вероятность. Разбор примеров.",
                history=[],
            )
            self.assertTrue(feedback.summary)
            self.assertEqual(len(feedback.rubric), 6)
        finally:
            coach.api_key = original


if __name__ == "__main__":
    unittest.main()
