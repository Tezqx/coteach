"""Sample lessons, export, comparison, coach chat and schema migration."""
from __future__ import annotations

import io
import secrets
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from contextlib import closing
from pathlib import Path

from docx import Document
from fastapi.testclient import TestClient
from pypdf import PdfReader

from app import compare, db, exports, lesson_chat, samples
from test_accounts import lesson, make_client
from test_audio import app


KAZAKH = "ә і ң ғ ү ұ қ ө һ"


def _analysis_row(username: str, score: float, text: str, extra_scores: dict | None = None, audio: dict | None = None):
    from app import db as database
    with database.connect() as conn:
        account = dict(conn.execute("SELECT * FROM accounts WHERE username=?", (username,)).fetchone())
        teacher_id = account["teacher_id"]
        mid = conn.insert(
            """INSERT INTO materials (teacher_id, material_type, subject, grade, language, text, filename, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (teacher_id, "lesson_plan", "Математика", "8", "ru", text, None, "2026-11-20T10:00:00+00:00"),
        )
        scores = {
            "objectives": 3,
            "structure_pacing": 3,
            "explanation_practice": 3,
            "differentiation": 3,
            "engagement": 3,
            "language_clarity": 3,
        }
        if extra_scores:
            scores.update(extra_scores)
        feedback = {
            "summary": f"Қысқаша шолу: {KAZAKH}. Разбор урока.",
            "rubric": [{"id": cid, "label": cid, "score": val, "evidence": "дәлел"} for cid, val in scores.items()],
            "strengths": [{"text": "Ясная цель", "evidence": "в плане"}],
            "improvements": [{"text": "Больше практики", "evidence": "мало времени"}],
            "micro_actions": ["Дать 3 минуты парной работы"],
            "development_plan": {"week1": {"focus": "Вовлечение", "actions": ["Открытый вопрос"]}, "week2": {"focus": "Темп", "actions": ["Таймер"]}},
            "progress_note": "Рост заметен",
            "audio_analysis": audio,
        }
        import json
        aid = conn.insert(
            """INSERT INTO analyses (teacher_id, material_id, language, result_json, scores_json, average_score, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (teacher_id, mid, "ru", json.dumps(feedback, ensure_ascii=False), json.dumps(scores), float(score), "2026-11-20T10:00:00+00:00"),
        )
    return aid


class SampleLessonTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_samples_are_public_and_localized(self):
        response = self.client.get("/api/samples?language=ru")
        self.assertEqual(response.status_code, 200)
        items = response.json()["samples"]
        self.assertEqual([item["id"] for item in items], ["school", "university", "online_courses"])
        self.assertEqual(items[0]["teaching_context"], "school")
        self.assertEqual(items[0]["grade"], "8")
        self.assertEqual(items[0]["material_type"], "lesson_plan")
        self.assertIn("Линейные функции", items[0]["title"])
        self.assertIn("y = kx + b", items[0]["text"])
        self.assertEqual(items[1]["grade"], "year-2")
        self.assertEqual(items[1]["material_type"], "lecture")
        self.assertEqual(items[2]["grade"], "beginner")
        self.assertEqual(items[2]["material_type"], "webinar")
        self.assertIn("Подключение и разминка (7 мин)", items[2]["text"])
        self.assertNotIn("и лёд", items[2]["text"])
        kk = self.client.get("/api/samples?language=kk").json()["samples"]
        self.assertIn("Сызықтық", kk[0]["title"])
        self.assertTrue(any(letter in kk[0]["text"] for letter in "әіңғүұқөһ"))
        self.assertIn("Қосылу және жылыну (7 мин)", kk[2]["text"])
        en = self.client.get("/api/samples?language=en").json()["samples"]
        self.assertIn("Linear functions", en[0]["title"])
        self.assertIn("Arrival and warm-up (7 min)", en[2]["text"])
        self.assertNotIn("icebreaker", en[2]["text"])
        self.assertEqual(len(samples.SAMPLES), 3)


class ExportTests(unittest.TestCase):
    def test_pdf_and_docx_export_and_ownership(self):
        client, fields, _ = make_client(display_name="Алия")
        analysis_id = _analysis_row(fields["username"], 3.5, "Цель урока: линейные функции. Практика и рефлексия.")
        pdf = client.get(f"/api/lessons/{analysis_id}/export?format=pdf&language=kk")
        self.assertEqual(pdf.status_code, 200, pdf.text[:200])
        self.assertEqual(pdf.headers["content-type"], "application/pdf")
        self.assertTrue(pdf.content.startswith(b"%PDF"))
        self.assertGreater(len(pdf.content), 1000)
        reader = PdfReader(io.BytesIO(pdf.content))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        self.assertIn("CoTeach", text)
        for letter in "әіңғүұқөһ":
            self.assertIn(letter, text, f"missing {letter} in PDF")
        self.assertIn("Қазақстан", text)

        docx = client.get(f"/api/lessons/{analysis_id}/export?format=docx&language=ru")
        self.assertEqual(docx.status_code, 200)
        document = Document(io.BytesIO(docx.content))
        joined = "\n".join(p.text for p in document.paragraphs)
        self.assertIn("CoTeach", joined)
        self.assertIn("/ 5", joined)
        self.assertNotIn("из 4", joined)
        self.assertIn("Ясная цель", joined)
        self.assertIn(KAZAKH.split()[0], joined)

        guest = TestClient(app)
        self.assertEqual(guest.get(f"/api/lessons/{analysis_id}/export?format=pdf").status_code, 401)
        other, _, _ = make_client(display_name="Бакыт")
        self.assertEqual(other.get(f"/api/lessons/{analysis_id}/export?format=pdf").status_code, 404)
        self.assertEqual(client.get(f"/api/lessons/{analysis_id}/export?format=txt").status_code, 400)

    def test_direct_pdf_builder_embeds_kazakh(self):
        payload = {
            "id": 1,
            "subject": "Алгебра",
            "grade": "8",
            "material_type": "lesson_plan",
            "language": "kk",
            "created_at": "2026-11-30T10:00:00+00:00",
            "teacher_name": "Айгерим",
            "average_score": 3.68,
            "scores": {"objectives": 4},
            "feedback": {"summary": f"Сабақ талдауы: {KAZAKH}", "rubric": [], "strengths": [], "improvements": [], "micro_actions": []},
        }
        raw = exports.build_pdf(payload, "kk")
        text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(raw)).pages)
        self.assertTrue(raw.startswith(b"%PDF"))
        self.assertIn("CoTeach", text)
        for letter in "әіңғүұқөһ":
            self.assertIn(letter, text)


class CompareTests(unittest.TestCase):
    def test_compare_deltas_and_auth(self):
        client, fields, _ = make_client(display_name="Камила")
        before = _analysis_row(fields["username"], 2.8, "Unique early lesson A " + secrets.token_hex(3), {
            "objectives": 2, "engagement": 2, "structure_pacing": 3,
            "explanation_practice": 3, "differentiation": 3, "language_clarity": 3,
        }, audio={"metrics": {"talk_percent": {"teacher": 70, "student": 20, "silence": 10}}})
        after = _analysis_row(fields["username"], 3.6, "Unique later lesson B " + secrets.token_hex(3), {
            "objectives": 3, "engagement": 4, "structure_pacing": 3,
            "explanation_practice": 3, "differentiation": 3, "language_clarity": 3,
        }, audio={"metrics": {"talk_percent": {"teacher": 58, "student": 32, "silence": 10}}})
        response = client.post("/api/lessons/compare", json={"before_id": before, "after_id": after, "language": "ru"})
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload["deltas"]["avg_score_scale"], 5)
        self.assertAlmostEqual(payload["deltas"]["avg_score"], round((3.6-2.8)*4/3, 2))
        self.assertEqual(payload["deltas"]["criteria"]["engagement"], 2.0)
        self.assertEqual(payload["deltas"]["audio"]["student"], 12.0)
        self.assertTrue(any(item["id"] == "engagement" for item in payload["improved"]))
        self.assertTrue(payload["summary"])
        same = client.post("/api/lessons/compare", json={"before_id": before, "after_id": before})
        self.assertEqual(same.status_code, 400)

        # Direct math unit check
        left = {"average_score": 2.0, "scores": {cid: 2 for cid in compare.CRITERION_IDS if False}}
        # use module function with minimal rows already covered above

    def test_compare_direct_math(self):
        from app.schemas import CRITERION_IDS
        before = {"id": 1, "average_score": 2.4, "scores": {cid: 2 for cid in CRITERION_IDS}, "feedback": {}, "created_at": "a", "subject": "A", "grade": "7"}
        after = {"id": 2, "average_score": 3.2, "scores": {cid: (4 if cid == "engagement" else 2) for cid in CRITERION_IDS}, "feedback": {}, "created_at": "b", "subject": "A", "grade": "7"}
        result = compare.compare_lessons(before, after, "en")
        self.assertEqual(result["deltas"]["avg_score"], round((3.2-2.4)*4/3, 2))
        self.assertEqual(result["deltas"]["criteria"]["engagement"], 2.0)
        self.assertTrue(any(item["id"] == "engagement" for item in result["improved"]))


class ChatTests(unittest.TestCase):
    def test_demo_chat_persists_and_is_private(self):
        client, fields, _ = make_client(display_name="Ерлан")
        analysis_id = _analysis_row(fields["username"], 3.2, "Chat lesson " + secrets.token_hex(3))
        empty = client.get(f"/api/lessons/{analysis_id}/chat")
        self.assertEqual(empty.status_code, 200)
        self.assertEqual(empty.json()["messages"], [])
        posted = client.post(f"/api/lessons/{analysis_id}/chat", json={"content": "Как усилить вовлечённость?", "language": "ru"})
        self.assertEqual(posted.status_code, 200, posted.text)
        body = posted.json()
        self.assertTrue(body["demo_mode"])
        self.assertEqual(body["user"]["role"], "user")
        self.assertEqual(body["coach"]["role"], "coach")
        self.assertIn("вовлеч", body["coach"]["content"].lower())
        listed = client.get(f"/api/lessons/{analysis_id}/chat").json()["messages"]
        self.assertEqual(len(listed), 2)
        self.assertEqual(listed[0]["content"], "Как усилить вовлечённость?")
        other, _, _ = make_client(display_name="Нурлан")
        self.assertEqual(other.get(f"/api/lessons/{analysis_id}/chat").status_code, 404)
        self.assertEqual(client.post(f"/api/lessons/{analysis_id}/chat", json={"content": ""}).status_code, 422)


class LiveChatTests(unittest.TestCase):
    def test_live_chat_builds_profile_and_returns_model_reply(self):
        client, fields, _ = make_client(display_name="Ерлан")
        analysis_id = _analysis_row(fields["username"], 3.2, "Chat lesson " + secrets.token_hex(3))
        captured: dict = {}

        def fake_complete(messages):
            captured["messages"] = messages
            return "Чтобы усилить вовлечение, дайте минуту парной работы после нового примера."

        with patch("app.lesson_chat.coach.is_demo_mode", return_value=False), patch(
            "app.lesson_chat.coach.complete_text", side_effect=fake_complete
        ):
            posted = client.post(
                f"/api/lessons/{analysis_id}/chat",
                json={"content": "Как усилить вовлечённость?", "language": "ru"},
            )
        self.assertEqual(posted.status_code, 200, posted.text)
        body = posted.json()
        self.assertFalse(body["demo_mode"])
        self.assertIn("парной работы", body["coach"]["content"])
        messages = captured["messages"]
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn("Lesson review:", messages[0]["content"])
        self.assertIn("Математика", messages[0]["content"])
        self.assertEqual(messages[-1]["role"], "user")
        self.assertEqual(messages[-1]["content"], "Как усилить вовлечённость?")
        listed = client.get(f"/api/lessons/{analysis_id}/chat").json()["messages"]
        self.assertEqual(len(listed), 2)

    def test_live_chat_model_overload_returns_friendly_502(self):
        client, fields, _ = make_client(display_name="Ерлан")
        analysis_id = _analysis_row(fields["username"], 3.2, "Chat lesson " + secrets.token_hex(3))
        err = RuntimeError("HTTP 503: The model is currently experiencing high demand. Please try again later.")
        with patch("app.lesson_chat.coach.is_demo_mode", return_value=False), patch(
            "app.lesson_chat.coach.complete_text", side_effect=err
        ):
            posted = client.post(
                f"/api/lessons/{analysis_id}/chat",
                json={"content": "Как усилить вовлечённость?", "language": "ru"},
            )
        self.assertEqual(posted.status_code, 502, posted.text)
        detail = posted.json()["detail"]
        self.assertNotEqual(detail, "Unexpected server error.")
        self.assertIn("перегружена", detail)
        # Failed model calls must not leave an unanswered user turn in history.
        listed = client.get(f"/api/lessons/{analysis_id}/chat").json()["messages"]
        self.assertEqual(listed, [])

    def test_http_exception_is_not_turned_into_generic_500(self):
        client, _, _ = make_client()
        missing = client.get("/api/lessons/999999/chat")
        self.assertEqual(missing.status_code, 404)
        self.assertNotEqual(missing.json().get("detail"), "Unexpected server error.")

    def test_lesson_brief_handles_v11_insufficient_data(self):
        analysis = {
            "subject": "Алгебра",
            "grade": "8",
            "material_type": "lesson_plan",
            "average_score": None,
            "scores": {"objectives": 2, "engagement": None},
            "feedback": {
                "summary": "Мало наблюдаемых критериев.",
                "strengths": {"text": "Есть цель"},
                "improvements": "Добавить практику",
                "micro_actions": [{"text": "Таймер на 5 минут"}],
                "analysis_scope": {"not_visible": ["student talk"]},
                "main_focus": {"criterion": "engagement", "why": "нет диалога"},
                "micro_action": {"when": "после примера", "teacher_says_or_does": "вопрос", "students_do": "пара"},
            },
        }
        brief = lesson_chat._lesson_brief(analysis, "ru")
        self.assertIn("objectives=2", brief)
        self.assertIn("engagement=insufficient data", brief)
        self.assertIn("Есть цель", brief)
        self.assertIn("Добавить практику", brief)
        self.assertIn("Таймер на 5 минут", brief)
        self.assertIn("not given", brief.lower())
        self.assertIn("Main focus: engagement", brief)


class ChatMigrationTests(unittest.TestCase):
    def test_sqlite_creates_chat_table_idempotently(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.db"
            with closing(sqlite3.connect(path)) as raw:
                raw.executescript(
                    """
                    CREATE TABLE analyses (id INTEGER PRIMARY KEY);
                    INSERT INTO analyses(id) VALUES (1);
                    """
                )
                raw.commit()

                class Adapter:
                    pg = False
                    def __init__(self, connection):
                        self.raw = connection
                    def execute(self, sql, params=()):
                        return self.raw.execute(sql, params)
                    def insert(self, sql, params=()):
                        self.raw.execute(sql, params)
                        return self.raw.execute("SELECT last_insert_rowid()").fetchone()[0]

                lesson_chat.ensure_lesson_chat_table(Adapter(raw))
                raw.commit()
                names = {row[0] for row in raw.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                self.assertIn("lesson_chat_messages", names)
                lesson_chat.ensure_lesson_chat_table(Adapter(raw))
                count = raw.execute("SELECT COUNT(*) FROM lesson_chat_messages").fetchone()[0]
                self.assertEqual(count, 0)


class WorkspaceUpgradeCopyTests(unittest.TestCase):
    def test_app_mentions_new_tools(self):
        body = TestClient(app).get("/app").text
        self.assertIn("20261202-polish", body)
        self.assertIn("sample-bar", body)
        self.assertIn("compare-card", body)
        self.assertIn("share-modal", body)
        self.assertIn("upgrades.js", body)


if __name__ == "__main__":
    unittest.main()
