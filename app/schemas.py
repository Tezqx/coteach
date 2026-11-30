"""Pydantic models for coach feedback and API payloads."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from .rubric import CRITERIA as RUBRIC_DEFINITIONS, MIN_SCORED_CRITERIA, RUBRIC_VERSION


MaterialType = Literal["lesson_plan", "presentation_text", "transcript", "student_work", "lecture", "seminar", "webinar"]
LanguageCode = Literal["kk", "ru", "en"]
Priority = Literal["high", "medium", "low"]
RubricStatus = Literal["scored", "insufficient_data"]

# Labels come from the single rubric source (app/rubric.py). Ids are fixed since v1.
RUBRIC_CRITERIA: list[dict[str, str]] = [
    {"id": item["id"], "en": item["label"]["en"], "ru": item["label"]["ru"], "kk": item["label"]["kk"]}
    for item in RUBRIC_DEFINITIONS
]

CRITERION_IDS = [c["id"] for c in RUBRIC_CRITERIA]
CRITERION_LABELS = {c["id"]: c for c in RUBRIC_CRITERIA}


def order_rubric(items: list["RubricItem"]) -> list["RubricItem"]:
    """Require each criterion exactly once; return them in canonical order."""
    got = [item.id for item in items]
    missing = [cid for cid in CRITERION_IDS if cid not in got]
    extra = [cid for cid in got if cid not in CRITERION_IDS]
    if missing or extra or len(set(got)) != 6:
        raise ValueError(
            f"Rubric must contain each criterion once. missing={missing} extra={extra}"
        )
    # Keep a stable order and fill labels if the model left them blank.
    by_id = {item.id: item for item in items}
    ordered: list[RubricItem] = []
    for cid in CRITERION_IDS:
        item = by_id[cid]
        if not item.label.strip():
            item.label = CRITERION_LABELS[cid]["en"]
        ordered.append(item)
    return ordered


def clean_criteria(values: list[str] | None, limit: int = 2) -> list[str]:
    """Keep known, unique criterion ids in the given order, up to `limit`."""
    out: list[str] = []
    for value in values or []:
        cid = str(value).strip()
        if cid in CRITERION_IDS and cid not in out:
            out.append(cid)
    return out[:limit]


def _trim(value: list, limit: int) -> list:
    return list(value or [])[:limit]


class RubricItem(BaseModel):
    """One criterion. score=None + status='insufficient_data' means "not observable
    in this material" (never treated as 0 or 1)."""

    id: str
    label: str = ""
    score: int | None = Field(default=None, ge=1, le=4)
    status: RubricStatus = "scored"
    reason: str = ""
    evidence: str = ""

    @field_validator("id")
    @classmethod
    def known_id(cls, value: str) -> str:
        if value not in CRITERION_IDS:
            raise ValueError(f"Unknown rubric criterion: {value}")
        return value

    @model_validator(mode="before")
    @classmethod
    def normalise_na(cls, data):
        if not isinstance(data, dict):
            return data
        data = dict(data)
        status = str(data.get("status") or "").strip().lower()
        observable = data.get("observable")
        score = data.get("score")
        if isinstance(score, str):
            score = score.strip()
            score = int(score) if score.isdigit() else None
        if score in (0, None) or status in {"insufficient_data", "n/a", "na", "not_observable"} or observable is False:
            data["score"] = None
            data["status"] = "insufficient_data"
        else:
            data["score"] = score
            data["status"] = "scored"
        data.pop("observable", None)
        if data.get("reason") is None:
            data["reason"] = ""
        if data.get("evidence") is None:
            data["evidence"] = ""
        return data

    @property
    def is_scored(self) -> bool:
        return self.score is not None


class Strength(BaseModel):
    text: str
    evidence: str = ""


class Improvement(BaseModel):
    text: str
    priority: Priority = "medium"
    evidence: str = ""


class WeekPlan(BaseModel):
    focus: str
    actions: list[str] = Field(min_length=1)


class DevelopmentPlan(BaseModel):
    week1: WeekPlan
    week2: WeekPlan


class AnalysisScope(BaseModel):
    source: str = ""
    visible: list[str] = Field(default_factory=list)
    not_visible: list[str] = Field(default_factory=list)


class MainFocus(BaseModel):
    criterion: str = ""
    why: str = ""
    evidence: str = ""
    goal_link: str = ""

    @field_validator("criterion", mode="before")
    @classmethod
    def known_criterion(cls, value):
        value = str(value or "").strip()
        return value if value in CRITERION_IDS else ""


class MicroAction(BaseModel):
    when: str = ""
    teacher_says_or_does: str = ""
    students_do: str = ""

    def as_text(self) -> str:
        parts = [p.strip().rstrip(".") for p in (self.when, self.teacher_says_or_does, self.students_do) if p and p.strip()]
        return " → ".join(parts)


class SuccessCheck(BaseModel):
    teacher_action_check: str = ""
    student_evidence_check: str = ""


def _scored_dict(rubric: list[RubricItem]) -> dict[str, int | None]:
    return {item.id: item.score for item in rubric}


def _overall(rubric: list[RubricItem]) -> float | None:
    values = [item.score for item in rubric if item.score is not None]
    if len(values) < MIN_SCORED_CRITERIA:
        return None
    return round(sum(values) / len(values), 2)


class Feedback(BaseModel):
    summary: str
    rubric: list[RubricItem] = Field(min_length=6, max_length=6)
    strengths: list[Strength] = Field(min_length=1)
    improvements: list[Improvement] = Field(min_length=1)
    # v1 field. New reviews fill it from micro_action so old UIs still render.
    micro_actions: list[str] = Field(default_factory=list, max_length=2)
    development_plan: DevelopmentPlan
    progress_note: str = ""
    # v1.1 coaching format (optional so stored v1 records still load).
    analysis_scope: AnalysisScope | None = None
    main_focus: MainFocus | None = None
    micro_action: MicroAction | None = None
    rehearsal: str = ""
    success_check: SuccessCheck | None = None
    next_attempt: str = ""
    rubric_version: str | None = None
    audio_analysis: dict | None = None
    model_used: str | None = None

    @field_validator("improvements", mode="before")
    @classmethod
    def cap_improvements(cls, value):
        return _trim(value, 3)

    @field_validator("micro_actions", mode="before")
    @classmethod
    def cap_micro_actions(cls, value):
        return [str(item) for item in _trim(value, 2) if str(item).strip()]

    @model_validator(mode="after")
    def all_criteria_present(self) -> "Feedback":
        self.rubric = order_rubric(self.rubric)
        if not self.micro_actions and self.micro_action is not None:
            text = self.micro_action.as_text()
            if text:
                self.micro_actions = [text]
        if self.main_focus is not None and not self.main_focus.criterion:
            self.main_focus.criterion = self._weakest_scored() or ""
        return self

    def _weakest_scored(self) -> str | None:
        scored = [item for item in self.rubric if item.score is not None]
        if not scored:
            return None
        return min(scored, key=lambda item: (item.score, CRITERION_IDS.index(item.id))).id

    def scores_dict(self) -> dict[str, int | None]:
        return _scored_dict(self.rubric)

    def scored_count(self) -> int:
        return sum(1 for item in self.rubric if item.score is not None)

    def average_score(self) -> float | None:
        """Overall 1–4 score over scored criteria; None if fewer than MIN_SCORED_CRITERIA."""
        return _overall(self.rubric)


class AnalyzeRequest(BaseModel):
    teacher_name: str = Field(min_length=1, max_length=200)
    language: LanguageCode
    subject: str = Field(min_length=1, max_length=200)
    grade: str = Field(min_length=1, max_length=40)
    material_type: MaterialType
    text: str = ""
    teaching_context: str | None = Field(default=None, max_length=40)


# ---------------------------------------------------------------------------
# Growth Program (multi-week coaching)
# ---------------------------------------------------------------------------

TaskStatus = Literal["done", "partial", "not_done"]


class ProgramWeekPlan(BaseModel):
    week: int = Field(ge=1, le=8)
    focus: str
    task: str
    evidence: str


class ProgramPlan(BaseModel):
    title: str
    overview: str
    focus_criteria: list[str] = Field(min_length=1)
    weeks: list[ProgramWeekPlan] = Field(min_length=1, max_length=8)

    @field_validator("focus_criteria")
    @classmethod
    def known_focus(cls, value: list[str]) -> list[str]:
        cleaned = clean_criteria(value)
        if not cleaned:
            raise ValueError("focus_criteria must contain 1-2 known rubric criterion ids")
        return cleaned

    @model_validator(mode="after")
    def renumber(self) -> "ProgramPlan":
        for idx, week in enumerate(self.weeks, start=1):
            week.week = idx
        return self


class TaskCheck(BaseModel):
    status: TaskStatus
    comment: str


class NextTask(BaseModel):
    focus: str
    task: str
    evidence: str


class WeekFeedback(BaseModel):
    summary: str
    task_check: TaskCheck
    rubric: list[RubricItem] = Field(min_length=6, max_length=6)
    strengths: list[Strength] = Field(min_length=1)
    improvements: list[Improvement] = Field(min_length=1)
    micro_actions: list[str] = Field(min_length=1)
    next_task: NextTask | None = None
    progress_note: str

    @field_validator("strengths", mode="before")
    @classmethod
    def cap_strengths(cls, value):
        return _trim(value, 3)

    @field_validator("improvements", mode="before")
    @classmethod
    def cap_improvements(cls, value):
        return _trim(value, 2)

    @field_validator("micro_actions", mode="before")
    @classmethod
    def cap_actions(cls, value):
        return _trim(value, 2)

    @model_validator(mode="after")
    def all_criteria_present(self) -> "WeekFeedback":
        self.rubric = order_rubric(self.rubric)
        return self

    def scores_dict(self) -> dict[str, int | None]:
        return _scored_dict(self.rubric)

    def average_score(self) -> float | None:
        return _overall(self.rubric)


class FocusComparison(BaseModel):
    id: str
    label: str = ""
    before: float | None = None
    after: float | None = None
    comment: str = ""


class FinalReport(BaseModel):
    growth_summary: str
    focus_comparison: list[FocusComparison] = Field(default_factory=list)
    achievements: list[str] = Field(min_length=1)
    recommendations: list[str] = Field(min_length=1)
    next_focus: list[str] = Field(default_factory=list)

    @field_validator("next_focus", mode="before")
    @classmethod
    def known_next(cls, value):
        return clean_criteria(value if isinstance(value, list) else [])


class ProgramStartRequest(BaseModel):
    teacher_name: str = Field(min_length=1, max_length=200)
    language: LanguageCode
    subject: str = Field(min_length=1, max_length=200)
    grade: str = Field(min_length=1, max_length=40)
    weeks: int = Field(default=4, ge=2, le=8)
    focus_criteria: list[str] = Field(default_factory=list)
    goal: str = Field(default="", max_length=1500)

    @field_validator("focus_criteria", mode="before")
    @classmethod
    def known_focus(cls, value):
        return clean_criteria(value if isinstance(value, list) else [])
