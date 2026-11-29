"""Password accounts, revocable server sessions and private teacher ownership."""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import time
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, Request
from pydantic import BaseModel, Field

from . import db
from . import profile as teacher_profile

COOKIE = "coteach_session"
ITERATIONS = 600_000
SESSION_SECONDS = 12 * 3600
REMEMBER_SECONDS = 30 * 86400


class Register(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    email: str = Field(min_length=3, max_length=254)
    display_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    remember: bool = False
    teaching_context: str | None = Field(default=None, max_length=40)
    experience_years: str | None = Field(default=None, max_length=20)
    primary_subject: str | None = Field(default=None, max_length=200)
    growth_goal: str | None = Field(default=None, max_length=500)


class ProfileUpdate(BaseModel):
    teaching_context: str | None = Field(default=None, max_length=40)
    experience_years: str | None = Field(default=None, max_length=20)
    primary_subject: str | None = Field(default=None, max_length=200)
    growth_goal: str | None = Field(default=None, max_length=500)


class Login(BaseModel):
    identifier: str = Field(min_length=1, max_length=254)
    password: str = Field(min_length=1, max_length=128)
    remember: bool = False


def init_db():
    identity = "SERIAL PRIMARY KEY" if db.using_postgres() else "INTEGER PRIMARY KEY AUTOINCREMENT"
    statements = [
        f"""CREATE TABLE IF NOT EXISTS accounts (
            id {identity}, teacher_id INTEGER NOT NULL UNIQUE REFERENCES teachers(id),
            username TEXT NOT NULL UNIQUE, email TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL, password_hash TEXT NOT NULL, created_at TEXT NOT NULL,
            teaching_context TEXT, experience_years TEXT, primary_subject TEXT, growth_goal TEXT)""",
        """CREATE TABLE IF NOT EXISTS account_sessions (
            token_hash TEXT PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES accounts(id),
            expires_at BIGINT NOT NULL, created_at TEXT NOT NULL)""",
        "CREATE INDEX IF NOT EXISTS idx_sessions_account ON account_sessions(account_id)",
        """CREATE TABLE IF NOT EXISTS account_throttle (
            throttle_key TEXT PRIMARY KEY, attempts INTEGER NOT NULL, expires_at BIGINT NOT NULL)""",
    ]
    with db.connect() as conn:
        for statement in statements:
            conn.execute(statement)
        teacher_profile.ensure_account_profile_columns(conn)
        if conn.pg:
            for table in ("accounts", "account_sessions", "account_throttle"):
                conn.execute(f'ALTER TABLE "{table}" ENABLE ROW LEVEL SECURITY')


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations, salt, digest = encoded.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        computed = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(iterations))
        return hmac.compare_digest(computed.hex(), digest)
    except (ValueError, TypeError):
        return False


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _row_get(row, key, default=None):
    if isinstance(row, dict):
        return row.get(key, default)
    try:
        return row[key]
    except (KeyError, IndexError):
        return default


def public_account(row: dict) -> dict:
    data = {key: _row_get(row, key) for key in ("id", "username", "email", "display_name", "created_at")}
    for key in teacher_profile.PROFILE_FIELDS:
        data[key] = _row_get(row, key)
    data["needs_onboarding"] = not bool(data.get("teaching_context"))
    return data


def resolve_session(token: str | None) -> dict | None:
    if not token or len(token) > 128:
        return None
    with db.connect() as conn:
        row = conn.execute("""SELECT a.*, t.name AS teacher_key FROM account_sessions s
            JOIN accounts a ON a.id=s.account_id JOIN teachers t ON t.id=a.teacher_id
            WHERE s.token_hash=? AND s.expires_at>?""", (token_hash(token), int(time.time()))).fetchone()
    return dict(row) if row else None


def current(request: Request) -> dict:
    account = getattr(request.state, "account", None)
    if account is None:
        raise HTTPException(status_code=401, detail="auth_required")
    return account


def teacher(request: Request) -> dict:
    account = current(request)
    return {"id": account["teacher_id"], "name": account["display_name"]}


def teacher_key(request: Request) -> str:
    return current(request)["teacher_key"]


def own(request: Request, row: dict | None) -> dict:
    if row is None or row.get("teacher_id") != current(request)["teacher_id"]:
        raise HTTPException(status_code=404, detail="Not found.")
    return row


def owned_analysis(request: Request, analysis_id: int):
    with db.connect() as conn:
        row = conn.execute("SELECT teacher_id FROM analyses WHERE id=?", (analysis_id,)).fetchone()
    own(request, dict(row) if row else None)


def throttle(identity: str, limit: int = 15):
    key = token_hash(identity)
    now = int(time.time())
    with db.connect() as conn:
        conn.execute("DELETE FROM account_throttle WHERE expires_at<?", (now,))
        conn.execute("""INSERT INTO account_throttle(throttle_key,attempts,expires_at) VALUES(?,1,?)
            ON CONFLICT(throttle_key) DO UPDATE SET attempts=account_throttle.attempts+1""", (key, now + 900))
        row = conn.execute("SELECT attempts FROM account_throttle WHERE throttle_key=?", (key,)).fetchone()
    if row["attempts"] > limit:
        raise HTTPException(status_code=429, detail="auth_rate_limit", headers={"Retry-After": "900"})


def register(payload: Register, ip: str) -> dict:
    throttle(f"register:{ip}", 10)
    username = payload.username.strip().lower()
    email = payload.email.strip().lower()
    display_name = payload.display_name.strip()
    if not re.fullmatch(r"[a-z0-9_][a-z0-9_.-]{2,31}", username):
        raise HTTPException(status_code=400, detail="auth_username")
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or not display_name:
        raise HTTPException(status_code=400, detail="auth_fields")
    practice = teacher_profile.normalize_profile(
        payload.teaching_context, payload.experience_years, payload.primary_subject, payload.growth_goal
    )
    encoded = hash_password(payload.password)
    try:
        with db.connect() as conn:
            if conn.execute("SELECT id FROM accounts WHERE username=? OR email=?", (username, email)).fetchone():
                raise HTTPException(status_code=409, detail="auth_exists")
            # Display names are not identities. Never claim legacy history by a typed name.
            teacher_id = conn.insert("INSERT INTO teachers(name,created_at) VALUES(?,?)", (f"account:{secrets.token_hex(16)}", db.utcnow()))
            account_id = conn.insert("""INSERT INTO accounts(teacher_id,username,email,display_name,password_hash,created_at,
                teaching_context,experience_years,primary_subject,growth_goal)
                VALUES(?,?,?,?,?,?,?,?,?,?)""", (teacher_id, username, email, display_name, encoded, db.utcnow(),
                practice["teaching_context"], practice["experience_years"], practice["primary_subject"], practice["growth_goal"]))
            row = conn.execute("SELECT * FROM accounts WHERE id=?", (account_id,)).fetchone()
    except HTTPException:
        raise
    except Exception as exc:
        if "unique" in str(exc).lower():
            raise HTTPException(status_code=409, detail="auth_exists") from exc
        raise
    return dict(row)


def login(payload: Login, ip: str) -> dict:
    identifier = payload.identifier.strip().lower()
    throttle(f"login-ip:{ip}", 100)
    throttle(f"login-id:{identifier}", 20)
    with db.connect() as conn:
        row = conn.execute("SELECT * FROM accounts WHERE username=? OR email=?", (identifier, identifier)).fetchone()
    # Equal expensive password work even for an unknown identifier.
    dummy = f"pbkdf2_sha256${ITERATIONS}${'00' * 16}${'00' * 32}"
    if not verify_password(payload.password, row["password_hash"] if row else dummy) or row is None:
        raise HTTPException(status_code=401, detail="auth_invalid")
    with db.connect() as conn:
        conn.execute("DELETE FROM account_throttle WHERE throttle_key=?", (token_hash(f"login-id:{identifier}"),))
    return dict(row)


def create_session(account: dict, remember: bool, previous: str | None) -> str:
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    with db.connect() as conn:
        conn.execute("DELETE FROM account_sessions WHERE expires_at<=?", (now,))
        if previous:
            conn.execute("DELETE FROM account_sessions WHERE token_hash=?", (token_hash(previous),))
        conn.execute("INSERT INTO account_sessions(token_hash,account_id,expires_at,created_at) VALUES(?,?,?,?)",
            (token_hash(token), account["id"], now + (REMEMBER_SECONDS if remember else SESSION_SECONDS), db.utcnow()))
    return token


def logout(token: str | None):
    if token:
        with db.connect() as conn:
            conn.execute("DELETE FROM account_sessions WHERE token_hash=?", (token_hash(token),))


def secure_cookie(request: Request) -> bool:
    return request.url.scheme == "https" or os.environ.get("RENDER", "").lower() == "true"


def update_profile(account: dict, payload: ProfileUpdate) -> dict:
    practice = teacher_profile.normalize_profile(
        payload.teaching_context, payload.experience_years, payload.primary_subject, payload.growth_goal
    )
    with db.connect() as conn:
        conn.execute("""UPDATE accounts SET teaching_context=?, experience_years=?, primary_subject=?, growth_goal=?
            WHERE id=?""", (practice["teaching_context"], practice["experience_years"],
            practice["primary_subject"], practice["growth_goal"], account["id"]))
        row = conn.execute("SELECT * FROM accounts WHERE id=?", (account["id"],)).fetchone()
    return dict(row)


def profile(account: dict, timezone_offset: int = 0) -> dict:
    offset = max(-840, min(840, timezone_offset))
    with db.connect() as conn:
        lessons = [dict(r) for r in conn.execute("SELECT a.id,a.created_at,a.average_score,m.text,m.subject,m.grade FROM analyses a JOIN materials m ON m.id=a.material_id WHERE a.teacher_id=? ORDER BY a.created_at,a.id", (account["teacher_id"],)).fetchall()]
        weeks = [dict(r) for r in conn.execute("SELECT w.id,w.created_at,w.average_score,w.material_text AS text,p.subject,p.grade FROM program_weeks w JOIN programs p ON p.id=w.program_id WHERE p.teacher_id=? ORDER BY w.created_at,w.id", (account["teacher_id"],)).fetchall()]
        completed = conn.execute("SELECT COUNT(*) AS n FROM programs WHERE teacher_id=? AND status='completed'", (account["teacher_id"],)).fetchone()["n"]
    events = lessons + weeks
    zone = timezone(timedelta(minutes=offset))
    today = datetime.now(zone).date()
    counts = {}
    for event in events:
        day = datetime.fromisoformat(event["created_at"].replace("Z", "+00:00")).astimezone(zone).date().isoformat()
        counts[day] = counts.get(day, 0) + 1
    activity = [{"date": (today - timedelta(days=83-n)).isoformat(), "count": counts.get((today - timedelta(days=83-n)).isoformat(), 0)} for n in range(84)]
    streak = 0
    cursor = today if counts.get(today.isoformat()) else today - timedelta(days=1)
    while counts.get(cursor.isoformat()):
        streak += 1
        cursor -= timedelta(days=1)
    progression = derive_progression(events)
    return {"account": public_account(account), "lessons": len(lessons), "weeks": len(weeks), "completed_programs": completed,
        "active_days": len(counts), "streak": streak, "activity": activity,
        "scores": [{"created_at": row["created_at"], "average_score": row["average_score"]} for row in lessons], **progression}


def rank_for_score(average: float | None, count: int) -> dict:
    coefficient = 0.6 + 0.4 * min(count / 20, 1)
    rating = round(25 * (average or 0) * coefficient, 8)
    calibration = max(0, 5 - count)
    if calibration:
        return {"level": None, "rating": round(rating, 2), "coefficient": round(coefficient, 2), "calibration_remaining": calibration,
            "next_rating": None, "progress": round(100 * count / 5)}
    thresholds = [0, 25, 40, 50, 65, 80, 95]
    level = 0
    for n, threshold in enumerate(thresholds[1:], 1):
        if (rating > threshold if n == 1 else rating >= threshold):
            level = n
    next_rating = thresholds[level + 1] if level < 6 else None
    progress = 100 if next_rating is None else round(100 * max(0, rating - thresholds[level]) / (next_rating - thresholds[level]))
    return {"level": level, "rating": round(rating, 2), "coefficient": round(coefficient, 2), "calibration_remaining": 0,
        "next_rating": next_rating, "progress": min(100, progress)}


def derive_progression(events: list[dict]) -> dict:
    # Identical normalized text + subject + grade represents the same lesson.
    # A re-review updates its score; it cannot manufacture more experience.
    scores = {}
    total = 0.0
    unlocked = -1
    for event in sorted(events, key=lambda item: (item["created_at"], item.get("id", 0))):
        text = re.sub(r"^===.*?===\s*", "", event["text"], flags=re.MULTILINE)
        normalized = " ".join(text.casefold().split())
        identity = token_hash(f"{event['subject'].strip().casefold()}\0{event['grade'].strip()}\0{normalized}")
        total -= scores.get(identity, 0)
        scores[identity] = event["average_score"]
        total += event["average_score"]
        rank = rank_for_score(total / len(scores), len(scores))
        if rank["level"] is not None:
            unlocked = max(unlocked, rank["level"])
    average = total / len(scores) if scores else None
    return {"unique_lessons": len(scores), "average_score": round(average, 4) if average is not None else None,
        "rank": rank_for_score(average, len(scores)), "unlocked_levels": list(range(unlocked + 1))}
