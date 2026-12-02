"""Public ranks catalog and live teacher leaderboard."""
from __future__ import annotations

import secrets
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from contextlib import closing
from pathlib import Path

from fastapi.testclient import TestClient

from test_accounts import lesson, make_client
from test_audio import app
from app import accounts, db, profile


def _account_row(username: str) -> dict:
    with db.connect() as conn:
        row = conn.execute("SELECT * FROM accounts WHERE username=?", (username,)).fetchone()
    return dict(row)


def _seed_lessons(username: str, scores: list[float]) -> None:
    account = _account_row(username)
    teacher_id = account["teacher_id"]
    created = "2026-11-01T10:00:00+00:00"
    with db.connect() as conn:
        for index, score in enumerate(scores):
            material_id = conn.insert(
                """INSERT INTO materials (
                    teacher_id, material_type, subject, grade, language, text, filename, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    teacher_id,
                    "lesson_plan",
                    "Математика",
                    str(7 + index),
                    "ru",
                    f"Unique lesson plan {index} for {username}: goals, practice and reflection {secrets.token_hex(4)}",
                    None,
                    created,
                ),
            )
            conn.execute(
                """INSERT INTO analyses (
                    teacher_id, material_id, language, result_json, scores_json, average_score, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (teacher_id, material_id, "ru", "{}", "{}", float(score), created),
            )


def _set_profile(client: TestClient, **fields) -> dict:
    response = client.patch("/api/auth/profile", json=fields)
    if response.status_code != 200:
        raise AssertionError(response.text)
    return response.json()["account"]


class RanksApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_ranks_endpoint_is_public_and_matches_rank_logic(self):
        response = self.client.get("/api/ranks")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["calibration_lessons"], accounts.CALIBRATION_LESSONS)
        self.assertEqual(payload["stored_score_max"], 4.0)
        self.assertEqual(payload["display_score_max"], 5.0)
        self.assertEqual(len(payload["levels"]), 7)
        titles = [level["title"]["ru"] for level in payload["levels"]]
        self.assertEqual(titles, accounts.RANK_TITLES["ru"])
        self.assertEqual(payload["levels"][0]["title"]["kk"], "Бастаушы")
        self.assertEqual(payload["levels"][-1]["title"]["en"], "CoTeach Legend")
        self.assertEqual([level["threshold"] for level in payload["levels"]], list(accounts.RANK_THRESHOLDS))
        self.assertIn("ru", payload["formula"])
        # The catalog thresholds are the same numbers rank_for_score uses.
        calibrated = accounts.rank_for_score(4.0, 20)
        self.assertEqual(calibrated["level"], 6)
        self.assertEqual(payload["levels"][calibrated["level"]]["id"], "legend")

    def test_display_score_converts_four_point_average_to_five(self):
        self.assertEqual(accounts.display_score(3.68), 4.6)
        self.assertEqual(accounts.display_score(4.0), 5.0)
        self.assertIsNone(accounts.display_score(None))


class LeaderboardApiTests(unittest.TestCase):
    def test_empty_leaderboard_returns_no_entries(self):
        # Hide anyone leftover from other tests so this checks a truly empty visible board.
        with db.connect() as conn:
            conn.execute("UPDATE accounts SET show_in_leaderboard=0")
        guest = TestClient(app)
        response = guest.get("/api/leaderboard")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["entries"], [])
        self.assertEqual(payload["total"], 0)
        self.assertIsNone(payload["current_user_position"])
        self.assertEqual(payload["scale"], 5)
        self.assertTrue(payload["live"])
        self.assertNotIn("Демо", response.text)

    def test_ranks_order_context_filter_opt_out_and_position(self):
        aida, aida_fields, _ = make_client(display_name="Аида Нурланова")
        bakyt, bakyt_fields, _ = make_client(display_name="Бакыт Сериков")
        camila, camila_fields, _ = make_client(display_name="Камила Оразова")
        empty, empty_fields, _ = make_client(display_name="Пустой Аккаунт")

        _set_profile(aida, teaching_context="school", experience_years="7+", primary_subject="Математика", growth_goal="engagement")
        _set_profile(bakyt, teaching_context="university", experience_years="3-7", primary_subject="История", growth_goal="discussion_depth")
        _set_profile(camila, teaching_context="school", experience_years="1-3", primary_subject="Биология", growth_goal="structure")
        _set_profile(empty, teaching_context="online_courses", experience_years="<1", primary_subject="Python", growth_goal="online_interaction")

        keep = {aida_fields["username"], bakyt_fields["username"], camila_fields["username"], empty_fields["username"]}
        with db.connect() as conn:
            rows = conn.execute("SELECT id, username FROM accounts").fetchall()
            for row in rows:
                if row["username"] not in keep:
                    conn.execute("UPDATE accounts SET show_in_leaderboard=0 WHERE id=?", (row["id"],))

        # S5 = 1 + 4 × (S − 1) / 3: 3.68/4 → 4.6/5; 3.20/4 → 3.9/5; same 4.6/5 with more lessons ranks higher.
        _seed_lessons(aida_fields["username"], [3.68])
        _seed_lessons(bakyt_fields["username"], [3.20, 3.20])
        _seed_lessons(camila_fields["username"], [3.68, 3.68, 3.68])

        guest = TestClient(app)
        payload = guest.get("/api/leaderboard").json()
        names = [row["display_name"] for row in payload["entries"]]
        self.assertEqual(names, ["Камила Оразова", "Аида Нурланова", "Бакыт Сериков"])
        self.assertNotIn("Пустой Аккаунт", names)
        self.assertEqual(payload["entries"][0]["avg_score"], 4.6)
        self.assertEqual(payload["entries"][0]["lessons_count"], 3)
        self.assertEqual(payload["entries"][1]["avg_score"], 4.6)
        self.assertEqual(payload["entries"][1]["lessons_count"], 1)
        self.assertEqual(payload["entries"][2]["avg_score"], 3.9)
        self.assertEqual(payload["entries"][2]["lessons_count"], 2)
        self.assertEqual(payload["entries"][0]["teaching_context"], "school")
        self.assertEqual(payload["entries"][0]["experience_years"], "1-3")
        self.assertEqual(payload["entries"][1]["experience_years"], "7+")
        self.assertIn("rank", payload["entries"][0])
        self.assertEqual(payload["scale"], 5)
        self.assertIsNone(payload["current_user_position"])

        school = guest.get("/api/leaderboard?context=school").json()
        self.assertEqual([row["display_name"] for row in school["entries"]], ["Камила Оразова", "Аида Нурланова"])
        university = guest.get("/api/leaderboard?context=university").json()
        self.assertEqual([row["display_name"] for row in university["entries"]], ["Бакыт Сериков"])
        online = guest.get("/api/leaderboard?context=online_courses").json()
        self.assertEqual(online["entries"], [])
        self.assertEqual(online["total"], 0)
        bad = guest.get("/api/leaderboard?context=kindergarten")
        self.assertEqual(bad.status_code, 400)

        # Rank on the leaderboard uses the same function as the teacher profile.
        camila_profile = camila.get("/api/profile").json()
        self.assertEqual(payload["entries"][0]["rank"]["level"], camila_profile["rank"]["level"])
        self.assertEqual(payload["entries"][0]["rank"]["rating"], camila_profile["rank"]["rating"])
        self.assertAlmostEqual(payload["entries"][0]["avg_score"], accounts.display_score(camila_profile["average_score"]))

        mine = camila.get("/api/leaderboard").json()
        self.assertEqual(mine["current_user_position"], 1)
        self.assertTrue(mine["entries"][0]["is_current"])
        self.assertFalse(mine["entries"][1]["is_current"])
        bakyt_view = bakyt.get("/api/leaderboard").json()
        self.assertEqual(bakyt_view["current_user_position"], 3)

        hidden = _set_profile(camila, show_in_leaderboard=False)
        self.assertFalse(hidden["show_in_leaderboard"])
        after = guest.get("/api/leaderboard").json()
        self.assertEqual([row["display_name"] for row in after["entries"]], ["Аида Нурланова", "Бакыт Сериков"])
        hidden_view = camila.get("/api/leaderboard").json()
        self.assertIsNone(hidden_view["current_user_position"])
        self.assertTrue(all(not row["is_current"] for row in hidden_view["entries"]))

        restored = _set_profile(camila, show_in_leaderboard=True)
        self.assertTrue(restored["show_in_leaderboard"])
        self.assertEqual(camila.get("/api/leaderboard").json()["current_user_position"], 1)

    def test_unverified_email_hidden_when_mail_enabled(self):
        verified, verified_fields, _ = make_client(display_name="Почта Подтверждена")
        pending, pending_fields, _ = make_client(display_name="Почта Неподтверждена")
        _seed_lessons(verified_fields["username"], [3.5] * 5)
        _seed_lessons(pending_fields["username"], [4.0] * 5)
        keep = {verified_fields["username"], pending_fields["username"]}
        with db.connect() as conn:
            conn.execute("UPDATE accounts SET email_verified=1 WHERE username=?", (verified_fields["username"],))
            conn.execute("UPDATE accounts SET email_verified=0 WHERE username=?", (pending_fields["username"],))
            for row in conn.execute("SELECT id, username FROM accounts").fetchall():
                if row["username"] not in keep:
                    conn.execute("UPDATE accounts SET show_in_leaderboard=0 WHERE id=?", (row["id"],))
        guest = TestClient(app)
        with patch("app.accounts.mailer.enabled", return_value=False):
            names = [row["display_name"] for row in guest.get("/api/leaderboard").json()["entries"]]
            self.assertIn("Почта Подтверждена", names)
            self.assertIn("Почта Неподтверждена", names)
        with patch("app.accounts.mailer.enabled", return_value=True):
            payload = guest.get("/api/leaderboard").json()
            names = [row["display_name"] for row in payload["entries"]]
            self.assertEqual(names, ["Почта Подтверждена"])
            self.assertEqual(payload["total"], 1)
            hidden_view = pending.get("/api/leaderboard").json()
            self.assertIsNone(hidden_view["current_user_position"])

    def test_new_accounts_opt_in_by_default(self):
        _, _, response = make_client(display_name="Новый Учитель")
        self.assertTrue(response.json()["account"]["show_in_leaderboard"])


class LeaderboardMigrationTests(unittest.TestCase):
    def test_sqlite_adds_leaderboard_flag_without_data_loss(self):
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
                        created_at TEXT NOT NULL,
                        teaching_context TEXT,
                        experience_years TEXT,
                        primary_subject TEXT,
                        growth_goal TEXT
                    );
                    INSERT INTO teachers(id, name, created_at) VALUES (1, 'legacy-teacher', '2026-11-01T00:00:00+00:00');
                    INSERT INTO accounts(id, teacher_id, username, email, display_name, password_hash, created_at, teaching_context)
                    VALUES (1, 1, 'legacy', 'legacy@example.com', 'Legacy Teacher', 'hash', '2026-11-01T00:00:00+00:00', 'school');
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
                self.assertIn("show_in_leaderboard", columns)
                row = raw.execute("SELECT * FROM accounts WHERE id=1").fetchone()
                self.assertEqual(row["username"], "legacy")
                self.assertEqual(row["display_name"], "Legacy Teacher")
                self.assertEqual(row["teaching_context"], "school")
                self.assertEqual(row["show_in_leaderboard"], 1)
                profile.ensure_account_profile_columns(Adapter(raw))
                again = {row["name"] for row in raw.execute("PRAGMA table_info(accounts)")}
                self.assertEqual(columns, again)
                self.assertEqual(raw.execute("SELECT COUNT(*) FROM accounts").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
