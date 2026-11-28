"""Run: python -m unittest discover -s tests -v (no keys or external API calls)."""
import io
import os
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

_test_root = tempfile.TemporaryDirectory()
os.environ["DB_PATH"] = str(Path(_test_root.name) / "test.db")
os.environ["DATABASE_URL"] = ""
os.environ["GEMINI_API_KEY"] = ""
os.environ["OPENAI_API_KEY"] = ""
os.environ["LLM_PROVIDER"] = "gemini"

from fastapi.testclient import TestClient
from pydantic import ValidationError
from app.audio import Observation, Segment, Practice, compute_metrics, inspect_audio
from app.main import app


def wav_bytes(seconds=10):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(8000)
        output.writeframes(b"\0\0" * int(8000 * seconds))
    return buf.getvalue()


def segment(start, end, role="teacher", question="none"):
    return Segment(start=start, end=end, role=role, question=question, text="Почему график изменился?")


class MetricsTests(unittest.TestCase):
    def test_shares_use_speech_not_recording_duration(self):
        metrics = compute_metrics(Observation(segments=[segment(0, 4), segment(5, 7, "student")]), 10)
        self.assertEqual(metrics["talk_seconds"], {"teacher": 4, "student": 2, "unknown": 0})
        self.assertEqual(metrics["talk_percent"]["teacher"], 66.7)
        self.assertEqual(metrics["unclassified_seconds"], 4)

    def test_overlapping_roles_are_counted_once_as_unknown(self):
        metrics = compute_metrics(Observation(segments=[segment(0, 6), segment(4, 8, "student")]), 10)
        self.assertEqual(metrics["talk_seconds"], {"teacher": 4, "student": 2, "unknown": 2})
        self.assertEqual(metrics["speech_seconds"], 8)

    def test_overlapping_same_role_does_not_double_count(self):
        metrics = compute_metrics(Observation(segments=[segment(0, 6), segment(4, 8)]), 10)
        self.assertEqual(metrics["talk_seconds"]["teacher"], 8)

    def test_silence_does_not_become_independent_work(self):
        metrics = compute_metrics(Observation(segments=[]), 10)
        self.assertIsNone(metrics["independent_work_seconds"])
        self.assertIsNone(metrics["talk_percent"]["teacher"])

    def test_practice_intervals_are_merged(self):
        observation = Observation(segments=[], independent_work=[Practice(start=1, end=5, evidence="Начало и конец задания"), Practice(start=4, end=8, evidence="Переход к ответам")])
        self.assertEqual(compute_metrics(observation, 10)["independent_work_seconds"], 7)

    def test_only_teacher_questions_count(self):
        observation = Observation(segments=[segment(0, 2, question="open"), segment(2, 4, question="closed"), segment(4, 5, "student", "open")])
        metrics = compute_metrics(observation, 10)
        self.assertEqual((metrics["open_questions"], metrics["closed_questions"]), (1, 1))

    def test_invalid_and_nonfinite_intervals_are_rejected(self):
        for start, end in [(2, 1), (0, float("nan")), (0, float("inf")), (-1, 4)]:
            with self.assertRaises(ValidationError):
                segment(start, end)

    def test_timestamps_outside_recording_are_rejected(self):
        with self.assertRaises(ValueError):
            compute_metrics(Observation(segments=[segment(0, 50)]), 10)

    def test_audio_header_determines_duration(self):
        mime, duration = inspect_audio("lesson.wav", wav_bytes())
        self.assertEqual(mime, "audio/wav")
        self.assertAlmostEqual(duration, 10)

    def test_non_audio_and_video_extensions_rejected(self):
        for filename, data in [("lesson.mp4", wav_bytes()), ("lesson.mp3", b"not audio"), ("lesson.wav", b"")]:
            with self.assertRaises(ValueError):
                inspect_audio(filename, data)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app, headers={"X-CoTeach-Request": "1"})
        import secrets
        login = "audio_" + secrets.token_hex(5)
        with patch("app.accounts.throttle"):
            response = self.client.post("/api/auth/register", json={"username": login, "email": login+"@example.com", "display_name": "Audio Test", "password": "Test-only-password-123"})
        self.assertEqual(response.status_code, 200, response.text)
        self.fields = {"teacher_name": "Audio Test", "subject": "Математика", "grade": "7", "language": "ru", "audio_consent": "true"}

    def post_audio(self, fields=None):
        return self.client.post("/api/analyze-audio", data=fields or self.fields, files={"file": ("lesson.wav", wav_bytes(), "audio/wav")})

    def test_audio_requires_explicit_consent(self):
        fields = {**self.fields, "audio_consent": "false"}
        self.assertEqual(self.post_audio(fields).json()["detail"], "audio_consent")

    def test_demo_does_not_invent_audio_metrics(self):
        response = self.post_audio()
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["detail"], "audio_key_required")

    def test_audio_analysis_round_trip_and_history(self):
        observation = Observation(segments=[segment(0, 3, question="open"), segment(4, 6, "student")])
        from app import coach
        feedback = coach.analyze_material(teacher_name="test", language="ru", subject="Математика", grade="7", material_type="transcript", text="Тест урока", history=[])
        with patch("app.audio.observe_audio", return_value=observation), patch("app.coach.is_demo_mode", return_value=False), patch("app.coach.analyze_material", return_value=feedback):
            response = self.post_audio()
        self.assertEqual(response.status_code, 200, response.text)
        item = response.json()
        self.assertEqual(item["feedback"]["audio_analysis"]["metrics"]["open_questions"], 1)
        saved = self.client.get(f"/api/analyses/{item['id']}").json()
        self.assertEqual(saved["feedback"]["audio_analysis"], item["feedback"]["audio_analysis"])
        history = self.client.get("/api/progress", params={"teacher_name": self.fields["teacher_name"]}).json()
        self.assertIn(item["id"], [row["id"] for row in history["analyses"]])

    def test_provider_failure_does_not_leak_credentials(self):
        with patch("app.coach.is_demo_mode", return_value=False), patch("app.audio.observe_audio", side_effect=RuntimeError("secret-token")):
            response = self.post_audio()
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("secret-token", response.text)

    def test_silent_recording_is_not_saved_as_success(self):
        with patch("app.coach.is_demo_mode", return_value=False), patch("app.audio.observe_audio", return_value=Observation(segments=[])):
            response = self.post_audio()
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["detail"], "audio_no_speech")

    def test_text_analysis_and_program_still_work(self):
        fields = {key: value for key, value in self.fields.items() if key != "audio_consent"}
        response = self.client.post("/api/analyze", json={**fields, "material_type": "lesson_plan", "text": "Цель урока: построить график. Работа в парах и самостоятельная практика."})
        self.assertEqual(response.status_code, 200, response.text)
        program = self.client.post("/api/programs", json={**fields, "weeks": 2, "focus_criteria": ["engagement"]})
        self.assertEqual(program.status_code, 200, program.text)
        self.assertEqual(program.json()["current_week"], 1)
        program_id = program.json()["id"]
        for week in (1, 2):
            response = self.client.post(f"/api/programs/{program_id}/weeks", data={"text": "Ученики работали в парах и объясняли свои ответы.", "reflection": "Попробовал открытые вопросы и парную практику."})
            self.assertEqual(response.status_code, 200, response.text)
        final = self.client.get(f"/api/programs/{program_id}").json()
        self.assertEqual(final["status"], "completed")
        self.assertEqual(final["submitted"], 2)


if __name__ == "__main__":
    unittest.main()
