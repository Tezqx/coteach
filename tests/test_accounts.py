"""Session security, account isolation and profile regression tests."""
import secrets
import time
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from test_audio import app
from app import accounts, db


def make_client(remember=False, display_name="Учитель"):
    client = TestClient(app, headers={"X-CoTeach-Request": "1"})
    username = "test_" + secrets.token_hex(6)
    fields = {"username": username, "email": username + "@example.com", "display_name": display_name,
        "password": "Test-only-password-123", "remember": remember}
    with patch("app.accounts.throttle"):
        response = client.post("/api/auth/register", json=fields)
    if response.status_code != 200:
        raise AssertionError(response.text)
    return client, fields, response


def lesson(client, text="Цель урока: построить график. Практика и рефлексия."):
    return client.post("/api/analyze", json={"teacher_name": "forged name", "subject": "Математика", "grade": "7", "language": "ru", "material_type": "lesson_plan", "text": text})


class SessionTests(unittest.TestCase):
    def test_registration_cookie_and_no_password_leak(self):
        client, fields, response = make_client(remember=True)
        cookie = response.headers["set-cookie"].lower()
        self.assertIn("httponly", cookie)
        self.assertIn("samesite=lax", cookie)
        self.assertIn("max-age=2592000", cookie)
        self.assertNotIn(fields["password"], response.text)
        self.assertNotIn("password_hash", response.text)
        self.assertEqual(client.get("/api/auth/me").status_code, 200)

    def test_regular_session_cookie_is_not_persistent(self):
        _, _, response = make_client()
        self.assertNotIn("max-age", response.headers["set-cookie"].lower())

    def test_https_session_uses_secure_cookie(self):
        client, fields, _ = make_client()
        https = TestClient(app, base_url="https://testserver", headers={"X-CoTeach-Request": "1"})
        with patch("app.accounts.throttle"):
            response = https.post("/api/auth/login", json={"identifier": fields["email"], "password": fields["password"]})
        self.assertIn("secure", response.headers["set-cookie"].lower())

    def test_login_by_email_and_username_case_insensitive(self):
        client, fields, _ = make_client()
        for identifier in [fields["username"].upper(), fields["email"].upper()]:
            client.post("/api/auth/logout")
            response = client.post("/api/auth/login", json={"identifier": identifier, "password": fields["password"]})
            self.assertEqual(response.status_code, 200, response.text)

    def test_wrong_password_and_unknown_user_share_error(self):
        client, fields, _ = make_client()
        errors = []
        for identifier in [fields["email"], "missing_" + secrets.token_hex(5)]:
            response = client.post("/api/auth/login", json={"identifier": identifier, "password": "incorrect"})
            self.assertEqual(response.status_code, 401)
            errors.append(response.json())
        self.assertEqual(errors[0], errors[1])

    def test_logout_revokes_stolen_cookie(self):
        client, _, _ = make_client()
        old = client.cookies.get(accounts.COOKIE)
        self.assertEqual(client.post("/api/auth/logout").status_code, 200)
        stranger = TestClient(app, cookies={accounts.COOKIE: old})
        self.assertEqual(stranger.get("/api/auth/me").status_code, 401)

    def test_expired_session_rejected(self):
        client, _, _ = make_client()
        with db.connect() as conn:
            conn.execute("UPDATE account_sessions SET expires_at=? WHERE token_hash=?", (int(time.time())-1, accounts.token_hash(client.cookies.get(accounts.COOKIE))))
        self.assertEqual(client.get("/api/profile").status_code, 401)

    def test_new_login_rotates_and_revokes_old_session(self):
        client, fields, _ = make_client()
        old = client.cookies.get(accounts.COOKIE)
        client.post("/api/auth/login", json={"identifier": fields["username"], "password": fields["password"]})
        self.assertNotEqual(old, client.cookies.get(accounts.COOKIE))
        self.assertIsNone(accounts.resolve_session(old))

    def test_password_is_salted_and_hashed(self):
        client, fields, _ = make_client()
        with db.connect() as conn:
            row = conn.execute("SELECT password_hash FROM accounts WHERE username=?", (fields["username"],)).fetchone()
        self.assertTrue(accounts.verify_password(fields["password"], row["password_hash"]))
        self.assertNotIn(fields["password"], row["password_hash"])
        self.assertNotEqual(accounts.hash_password("same password"), accounts.hash_password("same password"))

    def test_cross_origin_and_missing_request_header_rejected(self):
        client, fields, _ = make_client()
        response = client.post("/api/auth/logout", headers={"Origin": "https://evil.example"})
        self.assertEqual(response.status_code, 403)
        bare = TestClient(app)
        self.assertEqual(bare.post("/api/auth/login", json={"identifier": fields["username"], "password": fields["password"]}).status_code, 403)
        self.assertEqual(client.get("/api/auth/me").status_code, 200)

    def test_auth_validation_does_not_echo_password(self):
        client = TestClient(app, headers={"X-CoTeach-Request": "1"})
        response = client.post("/api/auth/register", json={"password": "secret"})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn("secret", response.text)

    def test_duplicate_username_or_email_rejected(self):
        client, fields, _ = make_client()
        with patch("app.accounts.throttle"):
            self.assertEqual(client.post("/api/auth/register", json=fields).status_code, 409)

    def test_login_throttling(self):
        identity = "throttle-test:" + secrets.token_hex(8)
        accounts.throttle(identity, 1)
        from fastapi import HTTPException
        with self.assertRaises(HTTPException) as context:
            accounts.throttle(identity, 1)
        self.assertEqual(context.exception.status_code, 429)


class OwnershipTests(unittest.TestCase):
    def test_guest_cannot_read_or_write_lesson_data(self):
        guest = TestClient(app, headers={"X-CoTeach-Request": "1"})
        for endpoint in ["/api/progress", "/api/analyses/1", "/api/programs", "/api/programs/1", "/api/profile"]:
            self.assertEqual(guest.get(endpoint).status_code, 401, endpoint)
        self.assertEqual(lesson(guest).status_code, 401)

    def test_same_display_name_has_separate_history(self):
        owner, _, _ = make_client(display_name="Аида")
        other, _, _ = make_client(display_name="Аида")
        response = lesson(owner)
        self.assertEqual(response.status_code, 200, response.text)
        analysis_id = response.json()["id"]
        self.assertEqual(owner.get(f"/api/analyses/{analysis_id}").status_code, 200)
        self.assertEqual(other.get(f"/api/analyses/{analysis_id}").status_code, 404)
        self.assertEqual(len(owner.get("/api/progress").json()["analyses"]), 1)
        self.assertEqual(len(other.get("/api/progress?teacher_name=Аида").json()["analyses"]), 0)

    def test_program_read_submit_and_report_require_owner(self):
        owner, _, _ = make_client()
        other, _, _ = make_client()
        response = owner.post("/api/programs", json={"teacher_name": "forged", "language": "ru", "subject": "Математика", "grade": "7", "weeks": 2, "focus_criteria": ["engagement"]})
        self.assertEqual(response.status_code, 200, response.text)
        program_id = response.json()["id"]
        self.assertEqual(other.get(f"/api/programs/{program_id}").status_code, 404)
        self.assertEqual(other.post(f"/api/programs/{program_id}/weeks", data={"text": "material"}).status_code, 404)
        self.assertEqual(other.post(f"/api/programs/{program_id}/report").status_code, 404)

    def test_profile_tracks_completed_reviews_and_not_logins(self):
        client, _, _ = make_client()
        empty = client.get("/api/profile").json()
        self.assertEqual(empty["lessons"], 0)
        self.assertEqual(sum(day["count"] for day in empty["activity"]), 0)
        self.assertIsNone(empty["rank"]["level"])
        self.assertEqual(lesson(client).status_code, 200)
        profile = client.get("/api/profile").json()
        self.assertEqual(profile["lessons"], 1)
        self.assertEqual(profile["streak"], 1)
        self.assertEqual(sum(day["count"] for day in profile["activity"]), 1)
        self.assertEqual(len(profile["activity"]), 84)


class ProgressionTests(unittest.TestCase):
    def events(self, scores):
        return [{"id": n, "created_at": f"2026-11-{n%28+1:02d}T12:00:00+00:00", "text": f"Урок номер {n}", "subject": "Математика", "grade": "7", "average_score": score} for n, score in enumerate(scores)]

    def test_first_one_and_four_are_average_two_point_five_in_calibration(self):
        data = accounts.derive_progression(self.events([1, 4]))
        self.assertEqual(data["average_score"], 2.5)
        self.assertEqual(data["rank"]["rating"], 40)
        self.assertIsNone(data["rank"]["level"])
        self.assertEqual(data["rank"]["calibration_remaining"], 3)

    def test_five_perfect_lessons_cannot_unlock_legend(self):
        data = accounts.derive_progression(self.events([4] * 5))
        self.assertEqual(data["rank"]["rating"], 70)
        self.assertEqual(data["rank"]["level"], 4)

    def test_20_lessons_at_3_point_8_unlock_legend(self):
        data = accounts.derive_progression(self.events([3.8] * 20))
        self.assertEqual(data["rank"]["rating"], 95)
        self.assertEqual(data["rank"]["level"], 6)

    def test_count_bonus_caps_and_low_quality_does_not_promote(self):
        self.assertEqual(accounts.rank_for_score(1, 100)["level"], 0)
        self.assertEqual(accounts.rank_for_score(2, 20)["rating"], 50)
        self.assertEqual(accounts.rank_for_score(2, 100)["rating"], 50)

    def test_identical_material_updates_score_without_adding_experience(self):
        events = self.events([1, 4])
        events[1]["text"] = "  УРОК  номер 0  "
        data = accounts.derive_progression(events)
        self.assertEqual(data["unique_lessons"], 1)
        self.assertEqual(data["average_score"], 4)
        self.assertEqual(data["rank"]["calibration_remaining"], 4)

    def test_badges_remain_after_rating_declines(self):
        events = self.events([4] * 20)
        later = self.events([1] * 20)
        for item in later:
            item["created_at"] = item["created_at"].replace("2026-11", "2026-12")
            item["text"] += " новый"
        data = accounts.derive_progression(events + later)
        self.assertLess(data["rank"]["level"], 6)
        self.assertIn(6, data["unlocked_levels"])


if __name__ == "__main__":
    unittest.main()
