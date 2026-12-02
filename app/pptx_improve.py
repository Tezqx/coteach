"""«Improved presentation» (v1, .pptx only).

Flow:
1. When a review is made from an uploaded .pptx, the original bytes are kept
   in ``lesson_files`` (keyed by analysis id; ownership is checked by routes).
2. ``build_plan`` makes ONE LLM call (JSON mode + response schema) that turns
   the slide text and the coach's own review into a short list of targeted,
   explained edits. Demo mode builds a deterministic plan from the real deck.
3. ``apply_plan`` is deterministic python-pptx code (no LLM). It edits a COPY:
   only text frames of title/body shapes are rewritten (first-run formatting
   kept), new slides reuse the deck's own title+content layout, edited/new
   slides get a small green «CoTeach» tag, and coaching hints are appended to
   speaker notes. Pictures, charts, tables, SmartArt, groups and animations are
   never touched.

Slide numbers in plans are 1-based (as teachers see them). For
``add_slide_after`` the value 0 means "before the first slide".
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import re
import zipfile
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError, field_validator

from . import db
from .schemas import CRITERION_IDS, CRITERION_LABELS
from .scoring import numeric, to_five

MAX_PPTX_BYTES = 20 * 1024 * 1024
MAX_UNZIPPED_BYTES = 300 * 1024 * 1024
MAX_EDITS = 8
MAX_REGENERATIONS = 5
PPTX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
TAG_TEXT = "CoTeach"
TAG_NAME = "CoTeach tag"
NOTES_PREFIX = "CoTeach:"
EDIT_TYPES = ("rewrite_text", "add_slide_after", "add_speaker_notes", "trim_text")
LANGS = ("ru", "kk", "en")

SCHEMA = """
CREATE TABLE IF NOT EXISTS lesson_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL UNIQUE REFERENCES analyses(id),
    teacher_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    sha256 TEXT NOT NULL,
    data BLOB NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pptx_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL UNIQUE REFERENCES analyses(id),
    file_sha256 TEXT NOT NULL,
    plan_json TEXT NOT NULL,
    generations INTEGER NOT NULL DEFAULT 1,
    downloads INTEGER NOT NULL DEFAULT 0,
    is_demo INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)
"""


class PptxError(ValueError):
    """User-facing problem with the deck (code is an i18n key for the UI)."""


# ---------------------------------------------------------------------------
# Storage (SQLite BLOB / PostgreSQL BYTEA)
# ---------------------------------------------------------------------------


def ensure_tables(conn) -> None:
    statements = [part.strip() for part in SCHEMA.split(";") if part.strip()]
    for statement in statements:
        sql = statement
        if getattr(conn, "pg", False):
            sql = sql.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
            sql = sql.replace("data BLOB NOT NULL", "data BYTEA NOT NULL")
        conn.execute(sql)
    if getattr(conn, "pg", False):
        for table in ("lesson_files", "pptx_plans"):
            conn.execute(f'ALTER TABLE "{table}" ENABLE ROW LEVEL SECURITY')


def is_pptx_name(filename: str | None) -> bool:
    return bool(filename) and str(filename).lower().endswith(".pptx")


def validate_pptx_bytes(data: bytes) -> None:
    """Magic bytes + zip structure check (a renamed .docx/.zip is rejected)."""
    if not data:
        raise PptxError("pptx_empty")
    if len(data) > MAX_PPTX_BYTES:
        raise PptxError("pptx_too_large")
    if not data.startswith(b"PK\x03\x04"):
        raise PptxError("pptx_not_pptx")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = set(archive.namelist())
            total = sum(info.file_size for info in archive.infolist())
    except (zipfile.BadZipFile, ValueError) as exc:
        raise PptxError("pptx_not_pptx") from exc
    if "[Content_Types].xml" not in names or "ppt/presentation.xml" not in names:
        raise PptxError("pptx_not_pptx")
    if total > MAX_UNZIPPED_BYTES:
        raise PptxError("pptx_too_large")


def store_file(analysis_id: int, teacher_id: int, filename: str, data: bytes) -> str:
    validate_pptx_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    safe_name = (filename or "presentation.pptx").replace("\\", "/").split("/")[-1][:200]
    with db.connect() as conn:
        conn.execute("DELETE FROM pptx_plans WHERE analysis_id = ?", (analysis_id,))
        conn.execute("DELETE FROM lesson_files WHERE analysis_id = ?", (analysis_id,))
        conn.execute(
            """INSERT INTO lesson_files (analysis_id, teacher_id, filename, content_type, size_bytes, sha256, data, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (analysis_id, teacher_id, safe_name, PPTX_MEDIA_TYPE, len(data), digest, data, db.utcnow()),
        )
    return digest


def get_file(analysis_id: int) -> dict | None:
    with db.connect() as conn:
        row = conn.execute(
            "SELECT filename, size_bytes, sha256, data FROM lesson_files WHERE analysis_id = ?",
            (analysis_id,),
        ).fetchone()
    if not row:
        return None
    out = dict(row)
    out["data"] = bytes(out["data"])
    return out


def file_info(analysis_id: int) -> dict | None:
    with db.connect() as conn:
        row = conn.execute(
            "SELECT filename, size_bytes, sha256 FROM lesson_files WHERE analysis_id = ?", (analysis_id,)
        ).fetchone()
    return dict(row) if row else None


def get_saved_plan(analysis_id: int, file_sha: str | None = None) -> dict | None:
    with db.connect() as conn:
        row = conn.execute(
            "SELECT file_sha256, plan_json, generations, downloads, is_demo FROM pptx_plans WHERE analysis_id = ?",
            (analysis_id,),
        ).fetchone()
    if not row:
        return None
    data = dict(row)
    if file_sha and data["file_sha256"] != file_sha:
        return None
    plan = json.loads(data["plan_json"])
    plan["generations"] = int(data["generations"] or 0)
    plan["downloads"] = int(data["downloads"] or 0)
    plan["is_demo"] = bool(int(data["is_demo"] or 0))
    return plan


def save_plan(analysis_id: int, file_sha: str, plan: dict, is_demo: bool) -> int:
    now = db.utcnow()
    payload = json.dumps(plan, ensure_ascii=False)
    with db.connect() as conn:
        row = conn.execute("SELECT generations FROM pptx_plans WHERE analysis_id = ?", (analysis_id,)).fetchone()
        if row:
            generations = int(dict(row)["generations"] or 0) + 1
            conn.execute(
                """UPDATE pptx_plans SET file_sha256 = ?, plan_json = ?, generations = ?, is_demo = ?, updated_at = ?
                   WHERE analysis_id = ?""",
                (file_sha, payload, generations, 1 if is_demo else 0, now, analysis_id),
            )
            return generations
        conn.execute(
            """INSERT INTO pptx_plans (analysis_id, file_sha256, plan_json, generations, downloads, is_demo, created_at, updated_at)
               VALUES (?, ?, ?, 1, 0, ?, ?, ?)""",
            (analysis_id, file_sha, payload, 1 if is_demo else 0, now, now),
        )
    return 1


def count_download(analysis_id: int) -> None:
    with db.connect() as conn:
        conn.execute("UPDATE pptx_plans SET downloads = downloads + 1 WHERE analysis_id = ?", (analysis_id,))


# ---------------------------------------------------------------------------
# Reading slides
# ---------------------------------------------------------------------------


def _open(data: bytes):
    from pptx import Presentation

    try:
        return Presentation(io.BytesIO(data))
    except Exception as exc:  # corrupt or unsupported package
        raise PptxError("pptx_unreadable") from exc


def _is_text_shape(shape) -> bool:
    """Plain text containers only: never pictures, charts, tables, SmartArt or groups."""
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    if getattr(shape, "has_chart", False) or getattr(shape, "has_table", False):
        return False
    try:
        kind = shape.shape_type
    except Exception:
        kind = None
    if kind in (MSO_SHAPE_TYPE.GROUP, MSO_SHAPE_TYPE.PICTURE, MSO_SHAPE_TYPE.CHART, MSO_SHAPE_TYPE.TABLE,
                MSO_SHAPE_TYPE.MEDIA, MSO_SHAPE_TYPE.EMBEDDED_OLE_OBJECT, MSO_SHAPE_TYPE.LINKED_OLE_OBJECT):
        return False
    if shape.name == TAG_NAME:
        return False
    return bool(getattr(shape, "has_text_frame", False) and shape.has_text_frame)


def _area(shape) -> int:
    try:
        return int(shape.width or 0) * int(shape.height or 0)
    except Exception:
        return 0


def _top_left(shape) -> tuple[int, int]:
    try:
        return int(shape.top or 0), int(shape.left or 0)
    except Exception:
        return 0, 0


def _placeholder_kind(shape) -> str | None:
    from pptx.enum.shapes import PP_PLACEHOLDER

    if not getattr(shape, "is_placeholder", False):
        return None
    try:
        kind = shape.placeholder_format.type
    except Exception:
        return None
    if kind in (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE, PP_PLACEHOLDER.VERTICAL_TITLE):
        return "title"
    if kind in (PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT, PP_PLACEHOLDER.SUBTITLE, PP_PLACEHOLDER.VERTICAL_BODY,
                PP_PLACEHOLDER.VERTICAL_OBJECT):
        return "body"
    return "other"  # date, footer, slide number, picture…


def find_targets(slide) -> tuple[Any | None, Any | None]:
    """(title_shape, body_shape) with fallbacks for decks without placeholders."""
    text_shapes = [s for s in slide.shapes if _is_text_shape(s)]
    title = next((s for s in text_shapes if _placeholder_kind(s) == "title"), None)
    bodies = [s for s in text_shapes if _placeholder_kind(s) == "body"]
    body = max(bodies, key=_area) if bodies else None
    loose = [s for s in text_shapes if _placeholder_kind(s) is None and s is not title]
    if title is None:
        # Fallback: the top-most loose text box that has text is treated as the title.
        with_text = sorted((s for s in loose if s.text_frame.text.strip()), key=_top_left)
        if with_text and (len(with_text) > 1 or body is not None):
            title = with_text[0]
    if body is None:
        candidates = [s for s in loose if s is not title]
        if candidates:
            body = max(candidates, key=_area)
    return title, body


def extract_slides(data: bytes) -> list[dict]:
    deck = _open(data)
    slides: list[dict] = []
    for number, slide in enumerate(deck.slides, start=1):
        title, body = find_targets(slide)
        others = []
        for shape in slide.shapes:
            if shape is title or shape is body or not _is_text_shape(shape):
                continue
            if _placeholder_kind(shape) == "other":
                continue
            text = shape.text_frame.text.strip()
            if text:
                others.append(text)
        notes = ""
        if slide.has_notes_slide:
            frame = slide.notes_slide.notes_text_frame
            notes = (frame.text if frame is not None else "").strip()
        slides.append({
            "slide_index": number,
            "title": title.text_frame.text.strip() if title is not None else "",
            "body": body.text_frame.text.strip() if body is not None else "",
            "other_text": others,
            "notes": notes,
            "has_title": title is not None,
            "has_body": body is not None,
            "pictures": sum(1 for s in slide.shapes if not _is_text_shape(s)),
        })
    if not slides:
        raise PptxError("pptx_no_slides")
    return slides


# ---------------------------------------------------------------------------
# Plan models and validation
# ---------------------------------------------------------------------------


class NewSlide(BaseModel):
    title: str = Field(default="", max_length=200)
    bullets: list[str] = Field(default_factory=list)

    @field_validator("bullets", mode="before")
    @classmethod
    def clean_bullets(cls, value):
        if isinstance(value, str):
            value = [line for line in value.splitlines()]
        out = [str(v).strip().lstrip("•-– ").strip()[:300] for v in (value or []) if str(v).strip()]
        return out[:7]


class Edit(BaseModel):
    edit_id: str = Field(min_length=1, max_length=40)
    type: Literal["rewrite_text", "add_slide_after", "add_speaker_notes", "trim_text"]
    slide_index: int = Field(ge=0, le=10000)
    target: Literal["title", "body"] | None = None
    new_text: str = Field(default="", max_length=1500)
    new_slide: NewSlide | None = None
    notes_hint: str = Field(default="", max_length=800)
    criterion_id: str = ""
    why: str = Field(default="", max_length=600)
    default_checked: bool = True

    @field_validator("criterion_id", mode="before")
    @classmethod
    def known_criterion(cls, value):
        value = str(value or "").strip()
        return value if value in CRITERION_IDS else ""

    @field_validator("target", mode="before")
    @classmethod
    def norm_target(cls, value):
        value = str(value or "").strip().lower()
        return value if value in {"title", "body"} else None

    @field_validator("new_text", "notes_hint", "why", mode="before")
    @classmethod
    def strip_text(cls, value):
        return str(value or "").strip()


def validate_plan(raw: Any, slides: list[dict]) -> dict:
    """Keep only well-formed, in-range edits (max 8). Never raises on bad edits."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            raw = {}
    if isinstance(raw, list):
        raw = {"edits": raw}
    if not isinstance(raw, dict):
        raw = {}
    count = len(slides)
    by_index = {s["slide_index"]: s for s in slides}
    edits: list[dict] = []
    seen: set[str] = set()
    dropped = 0
    for item in raw.get("edits") or []:
        if len(edits) >= MAX_EDITS:
            dropped += 1
            continue
        try:
            edit = Edit.model_validate(item)
        except (ValidationError, TypeError, ValueError):
            dropped += 1
            continue
        if edit.edit_id in seen:
            edit.edit_id = f"{edit.edit_id}-{len(edits) + 1}"
        if edit.type == "add_slide_after":
            ok = 0 <= edit.slide_index <= count and edit.new_slide is not None and (
                edit.new_slide.title.strip() or edit.new_slide.bullets
            )
        elif edit.type == "add_speaker_notes":
            edit.notes_hint = edit.notes_hint or edit.new_text
            ok = 1 <= edit.slide_index <= count and bool(edit.notes_hint)
        else:  # rewrite_text / trim_text
            if edit.type == "trim_text":
                edit.target = edit.target or "body"
            slide = by_index.get(edit.slide_index)
            ok = bool(slide) and bool(edit.new_text) and edit.target is not None and bool(
                slide["has_title"] if edit.target == "title" else slide["has_body"]
            )
        if not ok:
            dropped += 1
            continue
        if edit.type == "trim_text" and "default_checked" not in (item if isinstance(item, dict) else {}):
            edit.default_checked = False  # trims remove the teacher's own words: opt-in
        seen.add(edit.edit_id)
        edits.append(edit.model_dump())
    intro = str(raw.get("intro") or "").strip()[:600]
    return {"edits": edits, "intro": intro, "dropped": dropped, "slide_count": count}


PLAN_RESPONSE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "intro": {"type": "string"},
        "edits": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "edit_id": {"type": "string"},
                    "type": {"type": "string", "enum": list(EDIT_TYPES)},
                    "slide_index": {"type": "integer"},
                    "target": {"type": "string", "enum": ["title", "body"], "nullable": True},
                    "new_text": {"type": "string"},
                    "new_slide": {
                        "type": "object",
                        "nullable": True,
                        "properties": {"title": {"type": "string"}, "bullets": {"type": "array", "items": {"type": "string"}}},
                    },
                    "notes_hint": {"type": "string"},
                    "criterion_id": {"type": "string", "enum": list(CRITERION_IDS)},
                    "why": {"type": "string"},
                },
                "required": ["edit_id", "type", "slide_index", "criterion_id", "why"],
            },
        },
    },
    "required": ["edits"],
}


def _label(cid: str, lang: str) -> str:
    entry = CRITERION_LABELS.get(cid) or {}
    return entry.get(lang) or entry.get("en") or cid


def _review_brief(analysis: dict, lang: str) -> dict:
    feedback = analysis.get("feedback") or {}
    scores = analysis.get("scores") or {}
    rubric = []
    for item in feedback.get("rubric") or []:
        if not isinstance(item, dict) or item.get("id") not in CRITERION_IDS:
            continue
        rubric.append({
            "criterion_id": item["id"],
            "label": _label(item["id"], lang),
            "score": scores.get(item["id"], item.get("score")),
            "evidence": str(item.get("evidence") or "")[:300],
        })
    return {
        "subject": analysis.get("subject"),
        "audience": analysis.get("grade"),
        "summary": str(feedback.get("summary") or "")[:800],
        "rubric_1_to_4": rubric,
        "main_focus": feedback.get("main_focus"),
        "micro_action": feedback.get("micro_action"),
        "improvements": [
            {"text": i.get("text"), "priority": i.get("priority"), "evidence": i.get("evidence")}
            for i in (feedback.get("improvements") or []) if isinstance(i, dict)
        ][:3],
        "rehearsal": feedback.get("rehearsal") or "",
    }


def build_messages(slides: list[dict], analysis: dict, lang: str) -> list[dict[str, str]]:
    language = {"ru": "Russian", "kk": "Kazakh", "en": "English"}.get(lang, "Russian")
    compact = [
        {k: (v[:900] if isinstance(v, str) else v) for k, v in s.items() if k != "pictures"}
        for s in slides[:60]
    ]
    system = (
        "You are CoTeach, an instructional coach in Kazakhstan. The teacher already received your review of this "
        "presentation. Propose at most 8 small, targeted edits to THEIR deck that put your own review into practice. "
        "Do not redesign the deck and do not invent facts about the topic beyond what the slides support.\n"
        "Edit types:\n"
        "- rewrite_text: replace the text of one slide's title or body (target). Keep the teacher's content and add "
        "what is missing (e.g. a measurable objective 'By the end of the lesson students will be able to …').\n"
        "- trim_text: shorter version of an overloaded body (target body); keep the key ideas.\n"
        "- add_slide_after: insert a new slide after slide_index (0 = before the first slide) with new_slide "
        "{title, bullets (max 6 short bullets)}; e.g. success criteria, a check-for-understanding question after an "
        "explanation, a two-level task (basic / challenge) for differentiation.\n"
        "- add_speaker_notes: a coaching hint for the teacher in the speaker notes (what to say/do at that moment), "
        "e.g. the review's micro-action.\n"
        "Rules: slide_index is the 1-based slide number from the input; only target 'title' when has_title is true and "
        "'body' when has_body is true. Every edit has criterion_id (the rubric criterion it improves) and a short 'why' "
        "(1–2 sentences) that cites that criterion's score from the review (or 'insufficient data') and the evidence. "
        "notes_hint says concretely what the teacher says or does at this slide. Prefer the review's main_focus. "
        f"Write slide text (new_text, new_slide) in the same language as the slides. Write 'why', 'notes_hint' and "
        f"'intro' in {language}. Return only JSON."
    )
    user = json.dumps({"slides": compact, "review": _review_brief(analysis, lang)}, ensure_ascii=False)
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def llm_plan(slides: list[dict], analysis: dict, lang: str) -> dict:
    from . import coach

    def parse(raw: str) -> dict:
        data = json.loads(coach.extract_json_object(raw))
        plan = validate_plan(data, slides)
        if not plan["edits"]:
            raise ValueError("Model output has no valid edits.")
        return plan

    return coach.complete_validated(build_messages(slides, analysis, lang), parse, response_schema=PLAN_RESPONSE_SCHEMA)


# ---------------------------------------------------------------------------
# Demo plan (deterministic, built from the real deck)
# ---------------------------------------------------------------------------

DEMO_TEXT = {
    "ru": {
        "objective": "Цель: к концу урока вы сможете {topic} и объяснить решение своими словами.",
        "sc_title": "Критерии успеха",
        "sc": ["Я могу назвать главное понятие урока", "Я могу решить типовое задание без подсказки",
               "Я могу объяснить, почему выбрал этот способ"],
        "cfu_title": "Проверка понимания",
        "cfu": ["Почему здесь работает именно этот способ?", "Где можно ошибиться? Приведите пример",
                "1 минута: обсудите в паре, затем 2–3 ответа вслух"],
        "diff_title": "Задание двух уровней",
        "diff": ["Базовый уровень: решите задание по образцу", "Повышенный уровень: составьте своё задание и решите его",
                 "Готовы раньше? Проверьте решение соседа по критериям успеха"],
        "notes_cfu": "Задайте вопрос, выдержите паузу 5 секунд, дайте 1 минуту на обсуждение в паре и спросите 2–3 пары — не только тех, кто поднял руку.",
        "notes_obj": "Прочитайте цель вслух и попросите 1–2 учеников пересказать её своими словами.",
        "why_obj": "«{label}» — {score} в разборе. Проверяемая цель («смогу …») показывает ученикам, что именно они должны уметь к концу урока.",
        "why_sc": "«{label}» — {score}: критерии успеха помогают ученикам самим проверить, достигли ли они цели.",
        "why_cfu": "«{label}» — {score}. Короткая проверка сразу после объяснения показывает, кто понял, а кому нужна помощь.",
        "why_diff": "«{label}» — {score}. Два уровня задания дают опору тем, кому трудно, и вызов тем, кто готов идти дальше.",
        "why_trim": "«{label}» — {score}. На слайде много текста: меньше текста — больше внимания к вашему объяснению.",
        "why_notes": "Главный фокус разбора — «{label}» ({score}): подсказка напомнит вам о микродействии прямо на уроке.",
        "intro": "Это демонстрационный план правок, собранный по вашей презентации без ИИ.",
        "insufficient": "недостаточно данных",
        "topic": "применить новый материал по теме «{subject}»",
    },
    "kk": {
        "objective": "Мақсат: сабақ соңында сіз {topic} және шешімді өз сөзіңізбен түсіндіре аласыз.",
        "sc_title": "Табыс критерийлері",
        "sc": ["Сабақтың негізгі ұғымын атай аламын", "Типтік тапсырманы көмексіз шеше аламын",
               "Неге осы тәсілді таңдағанымды түсіндіре аламын"],
        "cfu_title": "Түсінуді тексеру",
        "cfu": ["Неге мұнда дәл осы тәсіл жұмыс істейді?", "Қай жерде қателесуге болады? Мысал келтіріңіз",
                "1 минут: жұпта талқылаңыз, содан кейін 2–3 жауап"],
        "diff_title": "Екі деңгейлі тапсырма",
        "diff": ["Базалық деңгей: үлгі бойынша шешіңіз", "Жоғары деңгей: өз тапсырмаңызды құрып, шешіңіз",
                 "Ерте бітірдіңіз бе? Көршіңіздің шешімін табыс критерийлері бойынша тексеріңіз"],
        "notes_cfu": "Сұрақ қойып, 5 секунд үзіліс жасаңыз, жұпта 1 минут талқылауға беріңіз де, 2–3 жұптан сұраңыз — қол көтергендерден ғана емес.",
        "notes_obj": "Мақсатты дауыстап оқып, 1–2 оқушыдан оны өз сөзімен айтып беруін сұраңыз.",
        "why_obj": "«{label}» — талдауда {score}. Тексерілетін мақсат («... аламын») оқушыларға сабақ соңында нені істей алуы керектігін көрсетеді.",
        "why_sc": "«{label}» — {score}: табыс критерийлері оқушыларға мақсатқа жеткенін өздері тексеруге көмектеседі.",
        "why_cfu": "«{label}» — {score}. Түсіндіруден кейінгі қысқа тексеру кім түсінгенін, кімге көмек керегін көрсетеді.",
        "why_diff": "«{label}» — {score}. Екі деңгейлі тапсырма қиналғандарға тірек, дайындарға сын береді.",
        "why_trim": "«{label}» — {score}. Слайдта мәтін көп: мәтін аз болса, назар түсіндіруіңізге көбірек ауады.",
        "why_notes": "Талдаудың негізгі фокусы — «{label}» ({score}): кеңес сабақ үстінде микроәрекетті еске салады.",
        "intro": "Бұл — презентацияңыз бойынша ЖИ-сіз құрылған демонстрациялық түзетулер жоспары.",
        "insufficient": "дерек жеткіліксіз",
        "topic": "«{subject}» тақырыбы бойынша жаңа материалды қолдана аласыз",
    },
    "en": {
        "objective": "Goal: by the end of the lesson you will be able to {topic} and explain your solution in your own words.",
        "sc_title": "Success criteria",
        "sc": ["I can name the key idea of the lesson", "I can solve a typical task without hints",
               "I can explain why I chose this method"],
        "cfu_title": "Check for understanding",
        "cfu": ["Why does this method work here?", "Where could you make a mistake? Give an example",
                "1 minute: discuss in pairs, then 2–3 answers aloud"],
        "diff_title": "Two-level task",
        "diff": ["Core: solve the task following the model", "Challenge: write your own task and solve it",
                 "Finished early? Check a partner's solution against the success criteria"],
        "notes_cfu": "Ask the question, wait 5 seconds, give 1 minute of pair talk, then call on 2–3 pairs — not only raised hands.",
        "notes_obj": "Read the goal aloud and ask 1–2 learners to restate it in their own words.",
        "why_obj": "“{label}” — {score} in the review. A checkable goal (“I can …”) shows learners exactly what they should be able to do by the end.",
        "why_sc": "“{label}” — {score}: success criteria let learners check for themselves whether they reached the goal.",
        "why_cfu": "“{label}” — {score}. A quick check right after the explanation shows who understood and who needs help.",
        "why_diff": "“{label}” — {score}. Two task levels support learners who struggle and stretch those ready to go further.",
        "why_trim": "“{label}” — {score}. The slide is text-heavy: less text means more attention on your explanation.",
        "why_notes": "The review's main focus is “{label}” ({score}): the hint reminds you of the micro-action during the lesson.",
        "intro": "This is a demo edit plan built from your deck without AI.",
        "insufficient": "insufficient data",
        "topic": "apply the new material on “{subject}”",
    },
}


def _score_text(analysis: dict, cid: str, lang: str) -> str:
    value = numeric((analysis.get("scores") or {}).get(cid))
    if value is None:
        return DEMO_TEXT[lang]["insufficient"]
    return f"{to_five(value):.1f}/5"


def demo_plan(slides: list[dict], analysis: dict, lang: str) -> dict:
    lang = lang if lang in LANGS else "ru"
    t = DEMO_TEXT[lang]
    feedback = analysis.get("feedback") or {}
    subject = (analysis.get("subject") or "").strip() or {"ru": "урока", "kk": "сабақ", "en": "the lesson"}[lang]
    n = len(slides)

    def why(key: str, cid: str) -> str:
        return t[key].format(label=_label(cid, lang), score=_score_text(analysis, cid, lang))

    edits: list[dict] = []
    first = slides[0]
    objective = t["objective"].format(topic=t["topic"].format(subject=subject))
    if first["has_body"]:
        edits.append({"edit_id": "e1", "type": "rewrite_text", "slide_index": 1, "target": "body",
                      "new_text": objective, "notes_hint": t["notes_obj"], "criterion_id": "objectives",
                      "why": why("why_obj", "objectives")})
    else:
        edits.append({"edit_id": "e1", "type": "add_slide_after", "slide_index": 1,
                      "new_slide": {"title": objective.split(":")[0], "bullets": [objective.split(":", 1)[-1].strip()]},
                      "notes_hint": t["notes_obj"], "criterion_id": "objectives", "why": why("why_obj", "objectives")})
    edits.append({"edit_id": "e2", "type": "add_slide_after", "slide_index": 1,
                  "new_slide": {"title": t["sc_title"], "bullets": t["sc"]}, "criterion_id": "objectives",
                  "why": why("why_sc", "objectives")})
    middle = max(1, min(n, (n + 1) // 2))
    edits.append({"edit_id": "e3", "type": "add_slide_after", "slide_index": middle,
                  "new_slide": {"title": t["cfu_title"], "bullets": t["cfu"]}, "notes_hint": t["notes_cfu"],
                  "criterion_id": "engagement", "why": why("why_cfu", "engagement")})
    edits.append({"edit_id": "e4", "type": "add_slide_after", "slide_index": max(middle, n - 1) if n > 1 else 1,
                  "new_slide": {"title": t["diff_title"], "bullets": t["diff"]}, "criterion_id": "differentiation",
                  "why": why("why_diff", "differentiation")})
    heavy = max((s for s in slides if s["has_body"]), key=lambda s: len(s["body"]), default=None)
    if heavy and (len(heavy["body"]) > 280 or heavy["body"].count("\n") >= 5) and heavy["slide_index"] != 1:
        lines = [line.strip() for line in heavy["body"].splitlines() if line.strip()]
        short = [(line[:117] + "…") if len(line) > 120 else line for line in lines[:4]]
        edits.append({"edit_id": "e5", "type": "trim_text", "slide_index": heavy["slide_index"], "target": "body",
                      "new_text": "\n".join(short), "criterion_id": "structure_pacing",
                      "why": why("why_trim", "structure_pacing"), "default_checked": False})
    micro = feedback.get("micro_action") or {}
    focus = (feedback.get("main_focus") or {}).get("criterion") or "engagement"
    hint = " → ".join(str(micro.get(k) or "").strip() for k in ("when", "teacher_says_or_does", "students_do")
                      if isinstance(micro, dict) and str(micro.get(k) or "").strip())
    edits.append({"edit_id": "e6", "type": "add_speaker_notes", "slide_index": middle,
                  "notes_hint": hint or t["notes_cfu"], "criterion_id": focus if focus in CRITERION_IDS else "engagement",
                  "why": why("why_notes", focus if focus in CRITERION_IDS else "engagement")})
    plan = validate_plan({"edits": edits, "intro": t["intro"]}, slides)
    return plan


# ---------------------------------------------------------------------------
# Applying edits (deterministic, no LLM)
# ---------------------------------------------------------------------------

SUMMARY_TEXT = {
    "ru": {"title": "Что изменено и почему", "slide": "Слайд", "new": "новый слайд после слайда",
           "start": "новый слайд в начале", "try": "Попробуйте сами внести похожую правку в следующий урок.",
           "rewrite_text": "переписан текст", "trim_text": "сокращён текст", "add_speaker_notes": "подсказка в заметках",
           "add_slide_after": "добавлен слайд"},
    "kk": {"title": "Не өзгерді және неге", "slide": "Слайд", "new": "жаңа слайд, мына слайдтан кейін:",
           "start": "басындағы жаңа слайд", "try": "Келесі сабақта осындай түзетуді өзіңіз енгізіп көріңіз.",
           "rewrite_text": "мәтін қайта жазылды", "trim_text": "мәтін қысқартылды", "add_speaker_notes": "жазбалардағы кеңес",
           "add_slide_after": "слайд қосылды"},
    "en": {"title": "What changed and why", "slide": "Slide", "new": "new slide after slide",
           "start": "new slide at the start", "try": "Try making a similar edit yourself in your next lesson.",
           "rewrite_text": "text rewritten", "trim_text": "text trimmed", "add_speaker_notes": "hint in speaker notes",
           "add_slide_after": "slide added"},
}


def _clear_breaks(paragraph) -> None:
    for br in paragraph._p.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}br"):
        paragraph._p.remove(br)


def set_text_keep_format(text_frame, new_text: str) -> None:
    """Replace the text, keeping the first paragraph/run formatting for every line."""
    lines = [line.rstrip() for line in str(new_text).replace("\r", "").split("\n")]
    lines = [line for line in lines if line.strip()] or [""]
    paragraphs = list(text_frame.paragraphs)
    first = paragraphs[0]
    for extra in paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    _clear_breaks(first)
    runs = list(first.runs)
    for extra in runs[1:]:
        extra._r.getparent().remove(extra._r)
    if runs:
        runs[0].text = lines[0]
    else:
        first.add_run().text = lines[0]  # empty frame: inherits list/master style
    template = first._p
    anchor = template
    for line in lines[1:]:
        clone = copy.deepcopy(template)
        anchor.addnext(clone)
        anchor = clone
        from pptx.text.text import _Paragraph

        para = _Paragraph(clone, first._parent)
        para.runs[0].text = line


def _move_slide(prs, slide, position: int) -> None:
    """Move ``slide`` to 0-based ``position`` in the deck order."""
    id_list = prs.slides._sldIdLst
    items = list(id_list)
    for element in items:
        if element.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id") == _rid(prs, slide):
            id_list.remove(element)
            id_list.insert(position, element)
            return


def _rid(prs, slide) -> str:
    for rel in prs.part.rels.values():
        if rel.reltype.endswith("/slide") and rel.target_part is slide.part:
            return rel.rId
    return ""


def _content_layout(prs):
    """The deck's own title+content layout (fallbacks keep the theme)."""
    from pptx.enum.shapes import PP_PLACEHOLDER

    best = None
    for layout in prs.slide_layouts:
        kinds = []
        for ph in layout.placeholders:
            try:
                kinds.append(ph.placeholder_format.type)
            except Exception:
                continue
        has_title = any(k in (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE) for k in kinds)
        bodies = sum(1 for k in kinds if k in (PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT))
        if has_title and bodies == 1:
            return layout
        if has_title and bodies and best is None:
            best = layout
    if best is not None:
        return best
    layouts = list(prs.slide_layouts)
    return layouts[1] if len(layouts) > 1 else layouts[0]


def _add_tag(prs, slide) -> None:
    from pptx.dml.color import RGBColor
    from pptx.util import Emu, Pt

    if any(shape.name == TAG_NAME for shape in slide.shapes):
        return
    width, height = Emu(int(914400 * 1.05)), Emu(int(914400 * 0.32))
    left = Emu(max(0, int(prs.slide_width) - int(width) - int(914400 * 0.12)))
    box = slide.shapes.add_textbox(left, Emu(int(914400 * 0.1)), width, height)
    box.name = TAG_NAME
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x16, 0xA3, 0x4A)
    frame = box.text_frame
    frame.word_wrap = False
    para = frame.paragraphs[0]
    from pptx.enum.text import PP_ALIGN

    para.alignment = PP_ALIGN.CENTER
    run = para.add_run()
    run.text = TAG_TEXT
    run.font.size = Pt(11)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def _append_notes(slide, hint: str) -> None:
    hint = (hint or "").strip()
    if not hint:
        return
    frame = slide.notes_slide.notes_text_frame
    if frame is None:
        return
    text = f"{NOTES_PREFIX} {hint}"
    if frame.text.strip():
        para = frame.add_paragraph()
        para.text = text
    else:
        frame.text = text


def _fill_new_slide(prs, slide, title: str, bullets: list[str]) -> None:
    from pptx.util import Emu, Pt

    title_shape, body_shape = None, None
    for ph in slide.placeholders:
        kind = _placeholder_kind(ph)
        if kind == "title" and title_shape is None:
            title_shape = ph
        elif kind == "body" and body_shape is None:
            body_shape = ph
    margin = int(914400 * 0.6)
    if title_shape is not None:
        title_shape.text_frame.text = title
    elif title:
        box = slide.shapes.add_textbox(Emu(margin), Emu(int(914400 * 0.5)), Emu(int(prs.slide_width) - 2 * margin), Emu(914400))
        box.text_frame.text = title
        box.text_frame.paragraphs[0].runs[0].font.size = Pt(32)
        box.text_frame.paragraphs[0].runs[0].font.bold = True
    if bullets:
        if body_shape is None:
            body_shape = slide.shapes.add_textbox(
                Emu(margin), Emu(int(914400 * 1.7)), Emu(int(prs.slide_width) - 2 * margin),
                Emu(max(914400, int(prs.slide_height) - int(914400 * 2.3))),
            )
            body_shape.text_frame.word_wrap = True
        frame = body_shape.text_frame
        frame.text = bullets[0]
        for bullet in bullets[1:]:
            frame.add_paragraph().text = bullet
        if len(bullets) > 5 or sum(len(b) for b in bullets) > 420:
            for para in frame.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(16)
    # Remove placeholders we did not fill so no "Click to add text" remains.
    for ph in list(slide.placeholders):
        if ph is title_shape or ph is body_shape or not getattr(ph, "has_text_frame", False):
            continue
        if not ph.text_frame.text.strip():
            ph._element.getparent().remove(ph._element)


def apply_plan(data: bytes, plan: dict, edit_ids: list[str] | None, lang: str = "ru",
               include_summary: bool = True) -> tuple[bytes, list[dict]]:
    """Apply selected edits to a copy of the deck. Returns (pptx_bytes, applied_edits)."""
    lang = lang if lang in LANGS else "ru"
    prs = _open(data)
    wanted = set(edit_ids) if edit_ids is not None else {e["edit_id"] for e in plan.get("edits") or []}
    edits = [e for e in plan.get("edits") or [] if e.get("edit_id") in wanted]
    originals = list(prs.slides)
    count = len(originals)
    applied: list[dict] = []

    # 1) In-place edits on original slides (indices stay valid).
    for edit in edits:
        kind = edit["type"]
        idx = int(edit.get("slide_index") or 0)
        if kind == "add_slide_after" or not (1 <= idx <= count):
            continue
        slide = originals[idx - 1]
        if kind in ("rewrite_text", "trim_text"):
            title, body = find_targets(slide)
            shape = title if edit.get("target") == "title" else body
            if shape is None or not edit.get("new_text"):
                continue
            set_text_keep_format(shape.text_frame, edit["new_text"])
            _add_tag(prs, slide)
            _append_notes(slide, edit.get("notes_hint") or "")
        elif kind == "add_speaker_notes":
            _append_notes(slide, edit.get("notes_hint") or edit.get("new_text") or "")
        applied.append(edit)

    # 2) New slides, right-to-left so earlier positions do not shift; same anchor keeps plan order.
    inserts = [e for e in edits if e["type"] == "add_slide_after" and 0 <= int(e.get("slide_index") or 0) <= count]
    layout = _content_layout(prs) if inserts else None
    ordered = sorted(enumerate(inserts), key=lambda pair: (int(pair[1]["slide_index"]), pair[0]), reverse=True)
    inserted: list[dict] = []
    for _, edit in ordered:
        new_slide = edit.get("new_slide") or {}
        slide = prs.slides.add_slide(layout)
        _fill_new_slide(prs, slide, str(new_slide.get("title") or ""), list(new_slide.get("bullets") or []))
        _add_tag(prs, slide)
        _append_notes(slide, edit.get("notes_hint") or "")
        anchor = originals[int(edit["slide_index"]) - 1] if int(edit["slide_index"]) >= 1 else None
        position = (list(prs.slides).index(anchor) + 1) if anchor is not None else 0
        _move_slide(prs, slide, position)
        inserted.append(edit)
    applied.extend(e for e in inserts if e in inserted)

    if include_summary and applied:
        t = SUMMARY_TEXT[lang]
        bullets = []
        ordered_applied = sorted(
            applied, key=lambda e: (int(e["slide_index"]) + (0.5 if e["type"] == "add_slide_after" else 0))
        )
        for edit in ordered_applied:
            idx = int(edit["slide_index"])
            if edit["type"] == "add_slide_after":
                where = f"{t['new']} {idx}" if idx else t["start"]
                where = where[:1].upper() + where[1:]
            else:
                where = f"{t['slide']} {idx}: {t[edit['type']]}"
            why_text = (edit.get("why") or "").strip()
            label = _label(edit.get("criterion_id") or "", lang) if edit.get("criterion_id") else ""
            line = f"{where} — {why_text}" if why_text else (f"{where} — {label}" if label else where)
            bullets.append(line if len(line) <= 180 else line[:177].rstrip() + "…")
        bullets = bullets[:7] + [t["try"]]
        slide = prs.slides.add_slide(layout or _content_layout(prs))
        _fill_new_slide(prs, slide, t["title"], bullets)
        frame_shape = find_targets(slide)[1]
        if frame_shape is not None:
            from pptx.enum.text import MSO_AUTO_SIZE
            from pptx.util import Pt

            frame_shape.text_frame.auto_size = MSO_AUTO_SIZE.NONE
            frame_shape.text_frame.word_wrap = True
            for para in frame_shape.text_frame.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(14 if len(bullets) > 5 else 16)
        _add_tag(prs, slide)

    out = io.BytesIO()
    prs.save(out)
    return out.getvalue(), applied


def download_name(filename: str | None) -> str:
    stem = re.sub(r"\.pptx$", "", (filename or "presentation").replace("\\", "/").split("/")[-1], flags=re.I)
    stem = re.sub(r'[\x00-\x1f"/\\:*?<>|]+', "_", stem).strip() or "presentation"
    return f"{stem[:120]}_CoTeach.pptx"


def content_disposition(filename: str) -> str:
    from urllib.parse import quote

    ascii_name = "".join(ch if ch.isascii() and (ch.isalnum() or ch in "._-") else "_" for ch in filename)
    ascii_name = re.sub(r"_{2,}", "_", ascii_name) or "presentation_CoTeach.pptx"
    return f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(filename)}"
