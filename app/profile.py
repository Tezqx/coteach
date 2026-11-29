"""Teacher practice profile: settings, validation and coaching context."""
from __future__ import annotations

from typing import Any

from fastapi import HTTPException

TEACHING_CONTEXTS = ("school", "university", "online_courses")
EXPERIENCE_YEARS = ("<1", "1-3", "3-7", "7+")
GROWTH_GOAL_KEYS = (
    "engagement",
    "structure",
    "feedback",
    "online_interaction",
    "discussion_depth",
)
PROFILE_COLUMNS = (
    ("teaching_context", "TEXT"),
    ("experience_years", "TEXT"),
    ("primary_subject", "TEXT"),
    ("growth_goal", "TEXT"),
)
PROFILE_FIELDS = tuple(name for name, _typ in PROFILE_COLUMNS)
# Integer 1/0 so the same SQL works on SQLite and PostgreSQL.
ACCOUNT_FLAG_COLUMNS = (
    ("show_in_leaderboard", "INTEGER DEFAULT 1"),
)

CONTEXT_COACHING = {
    "school": (
        "The teacher works in a school classroom (typically grades 1–11). "
        "Interpret the rubric with age-appropriate pedagogy, classroom management, "
        "national curriculum expectations (including Kazakhstan's updated curriculum "
        "жаңартылған білім мазмұны and criteria-based assessment where relevant), "
        "and bilingual Kazakh/Russian support when it helps learners."
    ),
    "university": (
        "The teacher works in higher education (bachelor's, master's, or doctoral level). "
        "Interpret the rubric for lectures, seminars and practicals: academic depth, "
        "argumentation, student autonomy, discussion quality, and links between theory "
        "and practice. Do not assume school-grade classroom management or child-development framing."
    ),
    "online_courses": (
        "The teacher works in an online school or course (live webinars or facilitated "
        "remote sessions). Interpret the rubric for screen-based attention, chat and "
        "interactive tools, pacing for remote learners, community-building and retention. "
        "Do not assume a physical classroom."
    ),
}

CONTEXT_LABELS = {
    "school": "school classroom",
    "university": "university / higher education",
    "online_courses": "online school or courses",
}

EXPERIENCE_LABELS = {
    "<1": "less than 1 year of teaching experience",
    "1-3": "1–3 years of teaching experience",
    "3-7": "3–7 years of teaching experience",
    "7+": "more than 7 years of teaching experience",
}

GROWTH_GOAL_PROMPTS = {
    "engagement": "engagement and dialogue with learners (more learner talk, open questions, interaction)",
    "structure": "structure and timing (a clear session arc, pacing, time for practice)",
    "feedback": "feedback to learners (timely, specific, actionable comments)",
    "online_interaction": "online interaction (chat, polls, attention on screen, community and retention)",
    "discussion_depth": "discussion depth and academic argumentation (seminar dialogue, theory-to-practice links)",
}

AUDIENCE_LABELS = {
    "year-1": "1st-year undergraduate",
    "year-2": "2nd-year undergraduate",
    "year-3": "3rd-year undergraduate",
    "year-4": "4th-year undergraduate / specialist year",
    "masters": "master's level",
    "doctoral": "doctoral / PhD level",
    "beginner": "beginner learners",
    "intermediate": "intermediate learners",
    "advanced": "advanced learners",
    "adults": "adult learners",
    "mixed": "a mixed-level group",
}

MATERIAL_TYPE_LABELS = {
    "lesson_plan": "lesson / session plan",
    "presentation_text": "presentation",
    "transcript": "session transcript",
    "student_work": "learner work (pupil or student)",
    "lecture": "lecture",
    "seminar": "seminar",
    "webinar": "webinar",
}


def _clean(value: Any, limit: int) -> str:
    return str(value or "").strip()[:limit]


def normalize_teaching_context(value: Any, *, required: bool = False) -> str | None:
    text = _clean(value, 40).lower().replace(" ", "_")
    aliases = {
        "online": "online_courses",
        "online_school": "online_courses",
        "online-courses": "online_courses",
        "university_courses": "university",
        "vu": "university",
        "vuz": "university",
    }
    text = aliases.get(text, text)
    if not text:
        if required:
            raise HTTPException(status_code=400, detail="auth_profile")
        return None
    if text not in TEACHING_CONTEXTS:
        raise HTTPException(status_code=400, detail="auth_profile")
    return text


def normalize_experience(value: Any, *, required: bool = False) -> str | None:
    text = _clean(value, 20)
    aliases = {"0-1": "<1", "1–3": "1-3", "3–7": "3-7", "7 plus": "7+", "7plus": "7+"}
    text = aliases.get(text, text)
    if not text:
        if required:
            raise HTTPException(status_code=400, detail="auth_profile")
        return None
    if text not in EXPERIENCE_YEARS:
        raise HTTPException(status_code=400, detail="auth_profile")
    return text


def normalize_subject(value: Any) -> str | None:
    text = _clean(value, 200)
    return text or None


def normalize_growth_goal(value: Any) -> str | None:
    text = _clean(value, 500)
    return text or None


def normalize_profile(
    teaching_context: Any = None,
    experience_years: Any = None,
    primary_subject: Any = None,
    growth_goal: Any = None,
    *,
    required: bool = False,
) -> dict[str, str | None]:
    return {
        "teaching_context": normalize_teaching_context(teaching_context, required=required),
        "experience_years": normalize_experience(experience_years, required=required),
        "primary_subject": normalize_subject(primary_subject),
        "growth_goal": normalize_growth_goal(growth_goal),
    }


def audience_label(grade: str | None, teaching_context: str | None = None) -> str:
    raw = _clean(grade, 40)
    if not raw:
        return ""
    if raw in AUDIENCE_LABELS:
        return AUDIENCE_LABELS[raw]
    if raw.isdigit() and teaching_context in (None, "", "school"):
        return f"school grade {raw}"
    return raw


def growth_goal_label(value: str | None) -> str:
    text = _clean(value, 500)
    return GROWTH_GOAL_PROMPTS.get(text, text)


def format_coach_context(
    *,
    teaching_context: str | None = None,
    experience_years: str | None = None,
    primary_subject: str | None = None,
    growth_goal: str | None = None,
    grade: str | None = None,
    material_type: str | None = None,
) -> str:
    """Plain-text block injected into coaching prompts. Safe for tests with no LLM."""
    context = (teaching_context or "").strip()
    lines = ["Teacher practice profile:"]
    if context in CONTEXT_LABELS:
        lines.append(f"- Teaching setting: {CONTEXT_LABELS[context]}")
    else:
        lines.append("- Teaching setting: not specified (could be school, university or online courses)")
    if experience_years:
        lines.append(f"- Experience: {EXPERIENCE_LABELS.get(experience_years, experience_years)}")
    if primary_subject:
        lines.append(f"- Primary subject / field: {primary_subject}")
    audience = audience_label(grade, context or None)
    if audience:
        lines.append(f"- Audience / level for this session: {audience}")
    if material_type:
        lines.append(f"- Material type: {MATERIAL_TYPE_LABELS.get(material_type, material_type)}")
    goal = growth_goal_label(growth_goal)
    if goal:
        lines.append(f"- Stated growth goal: {goal}")
        lines.append(
            "Address this growth goal directly in improvements, micro_actions and the development plan."
        )
    lines.append("")
    if context in CONTEXT_COACHING:
        lines.append(CONTEXT_COACHING[context])
    else:
        lines.append(
            "Coach in a way that works across schools, universities and online courses "
            "unless the audience or material makes the setting obvious."
        )
    return "\n".join(lines)


def from_account(account: dict | None, override_context: str | None = None) -> dict[str, str | None]:
    account = account or {}
    context = (override_context or "").strip() or account.get("teaching_context")
    try:
        context = normalize_teaching_context(context) if context else None
    except HTTPException:
        context = account.get("teaching_context")
    return {
        "teaching_context": context,
        "experience_years": account.get("experience_years"),
        "primary_subject": account.get("primary_subject"),
        "growth_goal": account.get("growth_goal"),
    }


def ensure_account_profile_columns(conn) -> None:
    """Idempotent schema upgrade for existing SQLite and PostgreSQL databases."""
    columns = PROFILE_COLUMNS + ACCOUNT_FLAG_COLUMNS
    if getattr(conn, "pg", False):
        for name, typ in columns:
            conn.execute(f'ALTER TABLE accounts ADD COLUMN IF NOT EXISTS {name} {typ}')
        return
    rows = conn.execute("PRAGMA table_info(accounts)").fetchall()
    existing: set[str] = set()
    for row in rows:
        try:
            existing.add(row["name"])
        except (KeyError, IndexError, TypeError):
            existing.add(row[1])
    for name, typ in columns:
        if name not in existing:
            conn.execute(f"ALTER TABLE accounts ADD COLUMN {name} {typ}")
