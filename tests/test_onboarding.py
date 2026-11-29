"""Onboarding profile fields, schema migration, and context-aware coaching prompts."""
import secrets
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from pydantic import ValidationError

from test_audio import app
from app import accounts, coach, db, profile
from app.schemas import AnalyzeRequest


def client():
    return TestClient(app, headers={"X-CoTeach-Request": "1"})


def register(payload=None, **extra):
    http = client()
    username = "test_" + secrets.token_hex(6)
    fields = {
        "username": username,
        "email": username + "@example.com",
        "display_name": "Аида",
        "password": "Test-only-password-123",
        **extra,
    }
    if payload:
        fields.update(payload)
    with patch("app.accounts.throttle"):
        response = http.post("/api/auth/register", json=fields)
    return http, fields, response


class RegistrationProfileTests(unittest.TestCase):
    def test_register_without_profile_needs_onboarding(self):
        http, _, response = register()
        self.assertEqual(response.status_code, 200, response.text)
        account = response.json()["account"]
        self.assertTrue(account["needs_onboarding"])
        self.assertIsNone(account["teaching_context"])
        self.assertNotIn("password_hash", response.text)
        me = http.get("/api/auth/me")
        self.assertEqual(me.status_code, 200)
        self.assertTrue(me.json()["account"]["needs_onboarding"])

    def test_register_with_onboarding_fields(self):
        http, _, response = register(
            teaching_context="university",
            experience_years="3-7",
            primary_subject="Теория вероятностей",
            growth_goal="discussion_depth",
        )
        self.assertEqual(response.status_code, 200, response.text)
        account = response.json()["account"]
        self.assertFalse(account["needs_onboarding"])
        self.assertEqual(account["teaching_context"], "university")
        self.assertEqual(account["experience_years"], "3-7")
        self.assertEqual(account["primary_subject"], "Теория вероятностей")
        self.assertEqual(account["growth_goal"], "discussion_depth")
        me = http.get("/api/auth/me").json()["account"]
        self.assertEqual(me["teaching_context"], "university")
        self.assertEqual(me["primary_subject"], "Теория вероятностей")

    def test_invalid_teaching_context_is_rejected(self):
        _, _, response = register(teaching_context="kindergarten")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "auth_profile")

    def test_profile_update_and_me(self):
        http, _, response = register(teaching_context="school", experience_years="<1", primary_subject="Математика", growth_goal="engagement")
        self.assertEqual(response.status_code, 200, response.text)
        updated = http.patch("/api/auth/profile", json={
            "teaching_context": "online_courses",
            "experience_years": "7+",
            "primary_subject": "Python",
            "growth_goal": "online_interaction",
        })
        self.assertEqual(updated.status_code, 200, updated.text)
        account = updated.json()["account"]
        self.assertEqual(account["teaching_context"], "online_courses")
        self.assertEqual(account["experience_years"], "7+")
        self.assertEqual(account["primary_subject"], "Python")
        self.assertEqual(account["growth_goal"], "online_interaction")
        self.assertFalse(account["needs_onboarding"])
        me = http.get("/api/auth/me").json()["account"]
        self.assertEqual(me["teaching_context"], "online_courses")
        self.assertEqual(me["primary_subject"], "Python")

    def test_profile_update_requires_auth(self):
        response = client().patch("/api/auth/profile", json={"teaching_context": "school"})
        self.assertEqual(response.status_code, 401)


class SchemaMigrationTests(unittest.TestCase):
    def test_sqlite_adds_profile_columns_without_data_loss(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.db"
            with closing(sqlite3.connect(path)) as raw:
                raw.executescript(
                    """
                    CREATE TABLE teachers (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    );
                    CREATE TABLE accounts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        teacher_id INTEGER NOT NULL UNIQUE REFERENCES teachers(id),
                        username TEXT NOT NULL UNIQUE,
                        email TEXT NOT NULL UNIQUE,
                        display_name TEXT NOT NULL,
                        password_hash TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    );
                    INSERT INTO teachers(id, name, created_at) VALUES (1, 'legacy-teacher', '2026-11-01T00:00:00+00:00');
                    INSERT INTO accounts(id, teacher_id, username, email, display_name, password_hash, created_at)
                    VALUES (1, 1, 'legacy', 'legacy@example.com', 'Legacy Teacher', 'hash', '2026-11-01T00:00:00+00:00');
                    """
                )
                raw.commit()
                raw.row_factory = sqlite3.Row

                class Adapter:
                    pg = False

                    def __init__(self, connection):
                        self.raw = connection

                    def execute(self, sql, params=()):
                        return self.raw.execute(sql, params)

                profile.ensure_account_profile_columns(Adapter(raw))
                raw.commit()
                columns = {row["name"] for row in raw.execute("PRAGMA table_info(accounts)")}
                for name in profile.PROFILE_FIELDS:
                    self.assertIn(name, columns)
                row = raw.execute("SELECT * FROM accounts WHERE id=1").fetchone()
                self.assertEqual(row["username"], "legacy")
                self.assertEqual(row["display_name"], "Legacy Teacher")
                self.assertEqual(row["password_hash"], "hash")
                self.assertIsNone(row["teaching_context"])
                # Second run is idempotent.
                profile.ensure_account_profile_columns(Adapter(raw))
                again = {row["name"] for row in raw.execute("PRAGMA table_info(accounts)")}
                self.assertEqual(columns, again)
                self.assertEqual(raw.execute("SELECT COUNT(*) FROM accounts").fetchone()[0], 1)


class PromptContextTests(unittest.TestCase):
    def test_university_prompt_includes_profile_and_goal(self):
        messages = coach._build_messages(
            teacher_name="Алима",
            language="ru",
            subject="Теория вероятностей",
            grade="year-2",
            material_type="seminar",
            text="Семинар: студенты доказывают теорему и обсуждают примеры.",
            history=[],
            teaching_context="university",
            experience_years="3-7",
            primary_subject="Теория вероятностей",
            growth_goal="discussion_depth",
        )
        blob = "\n".join(message["content"] for message in messages)
        self.assertIn("universities", blob)
        self.assertIn("higher education", blob)
        self.assertIn("2nd-year undergraduate", blob)
        self.assertIn("discussion depth", blob)
        self.assertIn("Теория вероятностей", blob)
        self.assertIn("3–7 years", blob)
        self.assertIn("seminar", blob)
        self.assertIn("Do not assume school-grade classroom management", blob)

    def test_school_and_online_prompts_diverge(self):
        school = "\n".join(m["content"] for m in coach._build_messages(
            teacher_name="Aida", language="en", subject="Math", grade="7",
            material_type="lesson_plan", text="Objective: graph a function.", history=[],
            teaching_context="school", experience_years="<1", primary_subject="Math",
            growth_goal="engagement",
        ))
        online = "\n".join(m["content"] for m in coach._build_messages(
            teacher_name="Aida", language="en", subject="Python", grade="beginner",
            material_type="webinar", text="Live coding session for beginners.", history=[],
            teaching_context="online_courses", experience_years="1-3", primary_subject="Python",
            growth_goal="online_interaction",
        ))
        self.assertIn("school classroom", school)
        self.assertIn("жаңартылған білім мазмұны", school)
        self.assertIn("engagement and dialogue", school)
        self.assertIn("online school or courses", online)
        self.assertIn("screen-based attention", online)
        self.assertIn("online interaction", online)
        self.assertIn("beginner learners", online)
        self.assertIn("webinar", online)

    def test_legacy_analyze_payload_still_valid(self):
        payload = AnalyzeRequest.model_validate({
            "teacher_name": "Aida",
            "language": "ru",
            "subject": "Математика",
            "grade": "7",
            "material_type": "lesson_plan",
            "text": "Цель урока: построить график.",
        })
        self.assertIsNone(payload.teaching_context)
        expanded = AnalyzeRequest.model_validate({
            "teacher_name": "Aida",
            "language": "ru",
            "subject": "Теория вероятностей",
            "grade": "year-2",
            "material_type": "lecture",
            "teaching_context": "university",
            "text": "Лекция.",
        })
        self.assertEqual(expanded.material_type, "lecture")
        self.assertEqual(expanded.teaching_context, "university")
        with self.assertRaises(ValidationError):
            AnalyzeRequest.model_validate({
                "teacher_name": "Aida",
                "language": "ru",
                "subject": "Математика",
                "grade": "7",
                "material_type": "unknown_type",
            })


class LandingAndAppCopyTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_landing_mentions_all_audiences(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        body = response.text
        self.assertIn('id="audience"', body)
        self.assertIn("Для кого подходит", body)
        self.assertIn("Школа", body)
        self.assertIn("Университет", body)
        self.assertIn("Онлайн-школа / курсы", body)
        self.assertIn("/static/brand/chalkboard-hero.webp", body)
        self.assertIn("20261129-leaderboard1", body)
        self.assertIn('class="previews bento-grid"', body)

    def test_app_has_onboarding_and_flexible_form(self):
        response = self.client.get("/app")
        self.assertEqual(response.status_code, 200)
        body = response.text
        self.assertIn('id="auth-onboarding"', body)
        self.assertIn('id="onboard-context-choices"', body)
        self.assertIn('id="teaching-context"', body)
        self.assertIn('value="lecture"', body)
        self.assertIn('value="webinar"', body)
        self.assertIn("20261129-leaderboard1", body)


if __name__ == "__main__":
    unittest.main()
