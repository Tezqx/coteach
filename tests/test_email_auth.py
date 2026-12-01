"""Email verification and password reset. The mailer is replaced by an in-memory
backend, so no request ever reaches Brevo (or Gemini)."""
import re
import secrets
import time
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from test_audio import app
from app import accounts, db, email_auth, mailer


class Outbox:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)
        return True

    def link(self, path):
        match = re.search(rf"https?://[^\s\"<]+{path}\?token=([A-Za-z0-9_\-]+)", self.messages[-1].text)
        return match.group(1)


def register(client, email=None):
    username = "mail_" + secrets.token_hex(5)
    fields = {"username": username, "email": email or username + "@example.com", "display_name": "Айгерим",
        "password": "Old-password-123", "remember": False}
    with patch("app.accounts.throttle"):
        response = client.post("/api/auth/register", json=fields)
    assert response.status_code == 200, response.text
    return fields, response.json()["account"]


def client():
    return TestClient(app, headers={"X-CoTeach-Request": "1"})


class MailEnabledTests(unittest.TestCase):
    def setUp(self):
        self.outbox = Outbox()
        mailer.set_backend(self.outbox)
        with db.connect() as conn:
            conn.execute("DELETE FROM account_throttle")

    def tearDown(self):
        mailer.set_backend(None)

    def test_registration_sends_verification_and_link_verifies_once(self):
        c = client()
        fields, account = register(c)
        self.assertFalse(account["email_verified"])
        self.assertTrue(account["mail_enabled"])
        self.assertEqual(len(self.outbox.messages), 1)
        message = self.outbox.messages[0]
        self.assertEqual(message.to, fields["email"])
        self.assertNotIn("—", message.html + message.text + message.subject)
        token = self.outbox.link("/verify-email")
        with db.connect() as conn:
            stored = conn.execute("SELECT token_hash FROM email_tokens WHERE account_id=?", (account["id"],)).fetchall()
        self.assertNotIn(token, [row["token_hash"] for row in stored])
        page = c.get(f"/verify-email?token={token}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Почта подтверждена", page.text)
        self.assertTrue(c.get("/api/auth/me").json()["account"]["email_verified"])
        again = c.get(f"/verify-email?token={token}")
        self.assertIn("Ссылка недействительна", again.text)

    def test_verification_token_expires(self):
        c = client()
        _, account = register(c)
        token = email_auth.create_token(account["id"], email_auth.VERIFY, email_auth.VERIFY_TTL, now=int(time.time()) - 25 * 3600)
        self.assertFalse(email_auth.verify_email(token))
        self.assertFalse(email_auth.verify_email("not-a-real-token-value"))
        self.assertFalse(c.get("/api/auth/me").json()["account"]["email_verified"])

    def test_resend_rate_limit(self):
        c = client()
        register(c)
        first = c.post("/api/auth/verify/resend")
        self.assertEqual(first.status_code, 429)  # registration mail was just sent
        self.assertEqual(first.json()["detail"], "verify_rate_limit")
        self.assertTrue(0 < int(first.headers["Retry-After"]) <= 60)
        later = int(time.time()) + 61
        with patch("app.email_auth.time.time", return_value=later):
            self.assertEqual(c.post("/api/auth/verify/resend").status_code, 200)
            self.assertEqual(c.post("/api/auth/verify/resend").status_code, 429)
        self.assertEqual(len(self.outbox.messages), 2)

    def test_resend_hourly_cap(self):
        c = client()
        register(c)
        start = int(time.time())
        sent = []
        for step in range(1, 7):
            with patch("app.email_auth.time.time", return_value=start + step * 61):
                sent.append(c.post("/api/auth/verify/resend").status_code)
        self.assertEqual(sent, [200, 200, 200, 200, 429, 429])  # 5 per hour including the registration mail

    def test_resend_requires_session(self):
        self.assertEqual(client().post("/api/auth/verify/resend").status_code, 401)

    def test_reset_response_is_neutral(self):
        c = client()
        fields, _ = register(c)
        self.outbox.messages.clear()
        known = client().post("/api/auth/password-reset/request", json={"email": fields["email"].upper()})
        unknown = client().post("/api/auth/password-reset/request", json={"email": "nobody_" + secrets.token_hex(4) + "@example.com"})
        self.assertEqual(known.status_code, unknown.status_code)
        self.assertEqual(known.json(), unknown.json())
        self.assertEqual(len(self.outbox.messages), 1)
        self.assertEqual(self.outbox.messages[0].to, fields["email"])

    def test_reset_flow_single_use_and_logs_out_everywhere(self):
        c = client()
        fields, account = register(c)
        self.assertEqual(c.get("/api/auth/me").status_code, 200)
        client().post("/api/auth/password-reset/request", json={"email": fields["email"]})
        token = self.outbox.link("/reset-password")
        self.assertIn("Новый пароль", client().get(f"/reset-password?token={token}").text)
        short = client().post("/api/auth/password-reset/confirm", json={"token": token, "password": "short"})
        self.assertEqual(short.status_code, 422)
        ok = client().post("/api/auth/password-reset/confirm", json={"token": token, "password": "New-password-456"})
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertEqual(c.get("/api/auth/me").status_code, 401)  # old session revoked
        reused = client().post("/api/auth/password-reset/confirm", json={"token": token, "password": "Another-pass-789"})
        self.assertEqual(reused.json()["detail"], "reset_invalid")
        self.assertIn("Ссылка недействительна", client().get(f"/reset-password?token={token}").text)
        with patch("app.accounts.throttle"):
            old = client().post("/api/auth/login", json={"identifier": fields["username"], "password": fields["password"]})
            new = client().post("/api/auth/login", json={"identifier": fields["username"], "password": "New-password-456"})
        self.assertEqual(old.status_code, 401)
        self.assertEqual(new.status_code, 200)
        self.assertTrue(new.json()["account"]["email_verified"])

    def test_new_reset_link_invalidates_previous_and_expires(self):
        _, account = register(client())
        first = email_auth.create_token(account["id"], email_auth.RESET, email_auth.RESET_TTL)
        second = email_auth.create_token(account["id"], email_auth.RESET, email_auth.RESET_TTL)
        self.assertIsNone(email_auth.peek_token(first, email_auth.RESET))
        self.assertEqual(email_auth.peek_token(second, email_auth.RESET), account["id"])
        old = email_auth.create_token(account["id"], email_auth.RESET, email_auth.RESET_TTL, now=int(time.time()) - 3601)
        self.assertIsNone(email_auth.peek_token(old, email_auth.RESET))
        # A verify token is not a reset token.
        verify = email_auth.create_token(account["id"], email_auth.VERIFY, email_auth.VERIFY_TTL)
        self.assertIsNone(email_auth.peek_token(verify, email_auth.RESET))

    def test_reset_per_email_cooldown_is_silent(self):
        fields, _ = register(client())
        self.outbox.messages.clear()
        for _ in range(3):
            response = client().post("/api/auth/password-reset/request", json={"email": fields["email"]})
            self.assertEqual(response.json(), {"ok": True, "mail_enabled": True})
        self.assertEqual(len(self.outbox.messages), 1)

    def test_reset_per_ip_rate_limit(self):
        c = client()
        codes = [c.post("/api/auth/password-reset/request", json={"email": f"ip{n}_{secrets.token_hex(3)}@example.com"}).status_code
            for n in range(12)]
        self.assertIn(429, codes)
        with db.connect() as conn:
            conn.execute("DELETE FROM account_throttle")

    def test_mail_failure_never_breaks_registration(self):
        class Broken:
            def send(self, message):
                raise RuntimeError("provider down")
        mailer.set_backend(Broken())
        _, account = register(client())
        self.assertFalse(account["email_verified"])


class MailDisabledTests(unittest.TestCase):
    def setUp(self):
        mailer.set_backend(None)
        self.env = patch.dict("os.environ", {"BREVO_API_KEY": "", "MAIL_FROM": ""})
        self.env.start()

    def tearDown(self):
        self.env.stop()

    def test_disabled_path_is_inert(self):
        self.assertFalse(mailer.enabled())
        with patch("app.mailer.BrevoBackend.send") as send:
            c = client()
            fields, account = register(c)
            self.assertFalse(account["mail_enabled"])
            response = client().post("/api/auth/password-reset/request", json={"email": fields["email"]})
            self.assertEqual(response.json(), {"ok": True, "mail_enabled": False})
            self.assertEqual(c.post("/api/auth/verify/resend").status_code, 503)
            send.assert_not_called()
        page = client().get("/forgot-password")
        self.assertIn("отправка писем на сайте не настроена", page.text)
        self.assertNotIn("forgot-form", page.text)
        with db.connect() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) AS n FROM email_tokens WHERE account_id=?", (account["id"],)).fetchone()["n"], 0)

    def test_brevo_backend_needs_key_and_sender(self):
        with patch.dict("os.environ", {"BREVO_API_KEY": "test-key", "MAIL_FROM": ""}):
            self.assertFalse(mailer.enabled())
        with patch.dict("os.environ", {"BREVO_API_KEY": "test-key", "MAIL_FROM": "hello@example.com"}):
            self.assertTrue(mailer.enabled())
            with patch("httpx.post") as post:
                post.return_value.status_code = 201
                self.assertTrue(mailer.send(mailer.Message(to="a@example.com", subject="s", html="<p>h</p>", text="h")))
                args, kwargs = post.call_args
                self.assertEqual(args[0], "https://api.brevo.com/v3/smtp/email")
                self.assertEqual(kwargs["headers"]["api-key"], "test-key")
                self.assertEqual(kwargs["json"]["sender"], {"email": "hello@example.com", "name": "CoTeach"})


class GrandfatherTests(unittest.TestCase):
    def test_existing_accounts_are_marked_verified_on_migration(self):
        with db.connect() as conn:
            if conn.pg:
                self.skipTest("SQLite-only migration check")
        import sqlite3, tempfile, os
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.db"
            with patch.dict(os.environ, {"DB_PATH": str(path), "DATABASE_URL": ""}), patch.object(db, "DB_PATH", path):
                db.init_db()
                accounts.init_db()
                with db.connect() as conn:
                    teacher = conn.insert("INSERT INTO teachers(name,created_at) VALUES(?,?)", ("account:legacy", db.utcnow()))
                    conn.execute("""INSERT INTO accounts(teacher_id,username,email,display_name,password_hash,created_at)
                        VALUES(?,?,?,?,?,?)""", (teacher, "legacy", "legacy@example.com", "Legacy", "x", db.utcnow()))
                email_auth.init_db()
                email_auth.init_db()  # idempotent
                with db.connect() as conn:
                    row = conn.execute("SELECT email_verified FROM accounts WHERE username='legacy'").fetchone()
                self.assertEqual(row["email_verified"], 1)


class PagesTests(unittest.TestCase):
    def test_login_has_forgot_link_and_banner_slot(self):
        body = client().get("/app").text
        self.assertIn('href="/forgot-password"', body)
        self.assertIn('id="verify-banner"', body)
        self.assertIn("/static/email_auth.js", body)

    def test_user_facing_copy_has_no_em_dash(self):
        js = client().get("/static/email_auth.js").text
        self.assertNotIn("—", js)
        for lang in email_auth.PAGE_COPY.values():
            for text in lang.values():
                self.assertNotIn("—", text)


if __name__ == "__main__":
    unittest.main()
