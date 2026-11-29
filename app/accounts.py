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
    show_in_leaderboard: bool | None = None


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
            teaching_context TEXT, experience_years TEXT, primary_subject TEXT, growth_goal TEXT,
            show_in_leaderboard INTEGER NOT NULL DEFAULT 1)""",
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
    flag = _row_get(row, "show_in_leaderboard", 1)
    try:
        data["show_in_leaderboard"] = bool(int(flag)) if flag is not None else True
    except (TypeError, ValueError):
        data["show_in_leaderboard"] = bool(flag)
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
    assignments = [
        "teaching_context=?",
        "experience_years=?",
        "primary_subject=?",
        "growth_goal=?",
    ]
    values: list = [
        practice["teaching_context"],
        practice["experience_years"],
        practice["primary_subject"],
        practice["growth_goal"],
    ]
    if payload.show_in_leaderboard is not None:
        assignments.append("show_in_leaderboard=?")
        values.append(1 if payload.show_in_leaderboard else 0)
    values.append(account["id"])
    with db.connect() as conn:
        conn.execute(f"UPDATE accounts SET {', '.join(assignments)} WHERE id=?", tuple(values))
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



# Calibrated gamification ranks. rating = 25 × average_on_4 × experience coefficient.
# Keep this table and rank_for_score() in lockstep — landing, leaderboard and profiles all use them.
STORED_SCORE_MAX = 4.0
DISPLAY_SCORE_MAX = 5.0
RATING_PER_POINT = 25
EXPERIENCE_CAP = 20
CALIBRATION_LESSONS = 5
RANK_MAX_RATING = 100
RANK_THRESHOLDS = (0, 25, 40, 50, 65, 80, 95)
RANK_IDS = ("beginner", "practitioner", "docent", "teacher", "professor", "academic", "legend")
RANK_ICONS = ("sprout", "notebook-pen", "book-open", "sun", "graduation-cap", "flame", "star")
RANK_COLORS = ("#648149", "#A47C49", "#5B7C4A", "#0F625B", "#0B6E4F", "#0A4F48", "#C9A227")
RANK_TITLES = {
    "ru": ["Начинающий", "Практикант", "Доцент", "Учитель", "Профессор", "Академик", "Легенда CoTeach"],
    "kk": ["Бастаушы", "Практикант", "Доцент", "Мұғалім", "Профессор", "Академик", "CoTeach аңызы"],
    "en": ["Beginner", "Trainee", "Docent", "Teacher", "Professor", "Academician", "CoTeach Legend"],
}
RANK_DESCRIPTIONS = {
    "ru": [
        "Старт пути: вы уже в игре, как только выходите из калибровки.",
        "Первые устойчивые привычки и заметный рост в практике.",
        "Уверенный преподаватель, который держит структуру занятия.",
        "Сильная, стабильная практика и ясная обратная связь ученикам.",
        "Мастерство: глубокая вовлечённость и продуманный темп.",
        "Ориентир для коллег — почти эталонный разбор урока.",
        "Вершина рейтинга CoTeach: стабильно выдающиеся уроки.",
    ],
    "kk": [
        "Жолдың басы: калибрлеуден шыққаннан сіз ойынды бастайсыз.",
        "Алғашқы тұрақты әдеттер және тәжірибедегі айқын өсу.",
        "Сабақ құрылымын ұстайтын сенімді оқытушы.",
        "Мықты, тұрақты тәжірибе және айқын кері байланыс.",
        "Шеберлік: терең тартқыштық және ойластырылған қарқын.",
        "Әріптестерге бағдар — сабақ талдауының үлгісі.",
        "CoTeach рейтингінің шыңы: тұрақты үздік сабақтар.",
    ],
    "en": [
        "The starting rank, unlocked once calibration is complete.",
        "Early, steady habits and visible growth in your practice.",
        "A confident teacher who holds the structure of a session.",
        "Strong, consistent practice and clear feedback to learners.",
        "Mastery: deep engagement and carefully judged pacing.",
        "A reference for colleagues — nearly exemplary reviews.",
        "The top of the CoTeach rating: consistently outstanding lessons.",
    ],
}
RANK_CRITERIA = {
    "ru": ["Рейтинг 0–25", "Рейтинг выше 25 и ниже 40", "Рейтинг 40–49", "Рейтинг 50–64", "Рейтинг 65–79", "Рейтинг 80–94", "Рейтинг 95–100"],
    "kk": ["Рейтинг 0–25", "Рейтинг 25-тен жоғары және 40-тан төмен", "Рейтинг 40–49", "Рейтинг 50–64", "Рейтинг 65–79", "Рейтинг 80–94", "Рейтинг 95–100"],
    "en": ["Rating 0–25", "Rating above 25 and below 40", "Rating 40–49", "Rating 50–64", "Rating 65–79", "Rating 80–94", "Rating 95–100"],
}
RANK_FORMULA = {
    "ru": "Рейтинг = 25 × средний балл (из 4) × (0,6 + 0,4 × min(число уникальных уроков / 20; 1)). Первые 5 уникальных уроков — калибровка: звание ещё не присваивается. Повторный разбор того же материала обновляет оценку, но не добавляет опыт. В таблице лидеров средний балл показывается по шкале 5 (4,0 из 4 = 5,0 из 5).",
    "kk": "Рейтинг = 25 × орташа ұпай (4-тен) × (0,6 + 0,4 × min(бірегей сабақ саны / 20; 1)). Алғашқы 5 бірегей сабақ — калибрлеу: атақ әлі берілмейді. Бір материалды қайта талдау ұпайды жаңартады, тәжірибені арттырмайды. Көшбасшылар кестесінде орташа ұпай 5 балдық шкаламен көрсетіледі (4,0 / 4 = 5,0 / 5).",
    "en": "Rating = 25 × average score (out of 4) × (0.6 + 0.4 × min(unique lessons / 20; 1)). The first 5 unique lessons are calibration: a rank is not assigned yet. Re-reviewing the same material updates its score without adding experience. The leaderboard shows averages on a 5-point scale (4.0 / 4 = 5.0 / 5).",
}


def display_score(average: float | None) -> float | None:
    """Convert a stored rubric average (max 4) to the public 5-point scale."""
    if average is None:
        return None
    return round(float(average) * DISPLAY_SCORE_MAX / STORED_SCORE_MAX, 2)


def rank_public(rank: dict, language: str = "ru") -> dict:
    lang = language if language in RANK_TITLES else "ru"
    level = rank.get("level")
    payload = {
        **rank,
        "id": RANK_IDS[level] if isinstance(level, int) and 0 <= level < len(RANK_IDS) else None,
        "title": RANK_TITLES[lang][level] if isinstance(level, int) and 0 <= level < len(RANK_TITLES[lang]) else None,
        "titles": {code: titles[level] for code, titles in RANK_TITLES.items()} if isinstance(level, int) and 0 <= level < 7 else None,
        "icon": RANK_ICONS[level] if isinstance(level, int) and 0 <= level < len(RANK_ICONS) else "hourglass",
        "color": RANK_COLORS[level] if isinstance(level, int) and 0 <= level < len(RANK_COLORS) else "#94A3B8",
    }
    return payload


def ranks_catalog() -> dict:
    """Full progression table used by the landing page, /app, and profiles."""
    levels = []
    thresholds = list(RANK_THRESHOLDS) + [RANK_MAX_RATING]
    for level, rank_id in enumerate(RANK_IDS):
        levels.append({
            "level": level,
            "id": rank_id,
            "icon": RANK_ICONS[level],
            "color": RANK_COLORS[level],
            "min_rating": thresholds[level] if level != 1 else thresholds[level],  # documented in criteria
            "threshold": thresholds[level],
            "next_threshold": thresholds[level + 1] if level < 6 else None,
            "title": {code: titles[level] for code, titles in RANK_TITLES.items()},
            "description": {code: texts[level] for code, texts in RANK_DESCRIPTIONS.items()},
            "criteria": {code: texts[level] for code, texts in RANK_CRITERIA.items()},
        })
    return {
        "calibration_lessons": CALIBRATION_LESSONS,
        "stored_score_max": STORED_SCORE_MAX,
        "display_score_max": DISPLAY_SCORE_MAX,
        "rating_max": RANK_MAX_RATING,
        "experience_cap": EXPERIENCE_CAP,
        "formula": dict(RANK_FORMULA),
        "levels": levels,
    }


def _events_by_teacher() -> tuple[list[dict], dict[int, list[dict]]]:
    with db.connect() as conn:
        teachers = [dict(r) for r in conn.execute(
            """SELECT id, teacher_id, display_name, teaching_context, experience_years, primary_subject,
                      COALESCE(show_in_leaderboard, 1) AS show_in_leaderboard
               FROM accounts"""
        ).fetchall()]
        lessons = [dict(r) for r in conn.execute(
            """SELECT a.teacher_id, a.id, a.created_at, a.average_score, m.text, m.subject, m.grade
               FROM analyses a JOIN materials m ON m.id = a.material_id
               ORDER BY a.created_at, a.id"""
        ).fetchall()]
        weeks = [dict(r) for r in conn.execute(
            """SELECT p.teacher_id, w.id, w.created_at, w.average_score, w.material_text AS text, p.subject, p.grade
               FROM program_weeks w JOIN programs p ON p.id = w.program_id
               ORDER BY w.created_at, w.id"""
        ).fetchall()]
    grouped: dict[int, list[dict]] = {}
    for row in lessons + weeks:
        grouped.setdefault(row["teacher_id"], []).append(row)
    return teachers, grouped


def leaderboard(context: str | None = None, limit: int = 20, current_account: dict | None = None, language: str = "ru") -> dict:
    if context in (None, "", "all"):
        context = None
    elif context not in teacher_profile.TEACHING_CONTEXTS:
        raise HTTPException(status_code=400, detail="leaderboard_context")
    limit = max(1, min(100, int(limit or 20)))
    teachers, grouped = _events_by_teacher()
    scored = []
    for account in teachers:
        events = grouped.get(account["teacher_id"], [])
        if not events:
            continue
        progression = derive_progression(events)
        if not progression["unique_lessons"]:
            continue
        visible = bool(int(account.get("show_in_leaderboard") or 0))
        scored.append({
            "account_id": account["id"],
            "teacher_id": account["teacher_id"],
            "display_name": account["display_name"],
            "teaching_context": account.get("teaching_context"),
            "experience_years": account.get("experience_years"),
            "primary_subject": account.get("primary_subject"),
            "avg_score": display_score(progression["average_score"]),
            "avg_score_raw": progression["average_score"],
            "lessons_count": progression["unique_lessons"],
            "rank": rank_public(progression["rank"], language),
            "visible": visible,
        })
    scored.sort(key=lambda row: (-(row["avg_score"] or 0), -row["lessons_count"], row["display_name"].casefold(), row["account_id"]))
    if context:
        filtered = [row for row in scored if row["teaching_context"] == context]
    else:
        filtered = scored
    visible_rows = [row for row in filtered if row["visible"]]
    position = None
    if current_account:
        current_id = current_account["id"]
        for index, row in enumerate(visible_rows, start=1):
            if row["account_id"] == current_id:
                position = index
                break
    entries = []
    for index, row in enumerate(visible_rows[:limit], start=1):
        entry = {key: row[key] for key in (
            "display_name", "teaching_context", "experience_years", "primary_subject",
            "avg_score", "lessons_count", "rank",
        )}
        entry["position"] = index
        entry["is_current"] = bool(current_account and row["account_id"] == current_account["id"])
        entries.append(entry)
    return {
        "entries": entries,
        "total": len(visible_rows),
        "context": context or "all",
        "limit": limit,
        "scale": DISPLAY_SCORE_MAX,
        "current_user_position": position,
        "live": True,
    }


def rank_for_score(average: float | None, count: int) -> dict:
    coefficient = 0.6 + 0.4 * min(count / EXPERIENCE_CAP, 1)
    rating = round(RATING_PER_POINT * (average or 0) * coefficient, 8)
    calibration = max(0, CALIBRATION_LESSONS - count)
    if calibration:
        return {"level": None, "rating": round(rating, 2), "coefficient": round(coefficient, 2), "calibration_remaining": calibration,
            "next_rating": None, "progress": round(100 * count / CALIBRATION_LESSONS)}
    thresholds = list(RANK_THRESHOLDS)
    level = 0
    for n, threshold in enumerate(thresholds[1:], 1):
        if (rating > threshold if n == 1 else rating >= threshold):
            level = n
    next_rating = thresholds[level + 1] if level < len(thresholds) - 1 else None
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
