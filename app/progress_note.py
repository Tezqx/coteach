"""Deterministic progress note, built in code from stored history AFTER scoring.

The scoring prompt never sees prior scores (no anchoring). This note compares
the fresh review with the previous non-demo review using the same 1–5 scale
as the rest of the product.
"""
from __future__ import annotations

import json
from typing import Any

from .rubric import CRITERIA_BY_ID
from .scoring import delta_to_five, effective_average, numeric, parse_scores, to_five

FLAT_FIVE = 0.15

COPY = {
    "ru": {
        "first": "Это первый разбор в CoTeach — он задаёт базовую линию. Следующий урок сравним с ним по тем же шести критериям.",
        "first_na": "Это первый разбор в CoTeach. По этому материалу оценено слишком мало критериев для общей оценки, поэтому базовая линия начнёт складываться со следующего урока.",
        "up": "Общая оценка выросла: {before} → {after} из 5.",
        "down": "Общая оценка снизилась: {before} → {after} из 5. Это нормально для нового формата или сложной темы — смотрите на критерии ниже.",
        "flat": "Общая оценка на уровне прошлого разбора ({after} из 5).",
        "no_overall": "Общую оценку с прошлым разбором сравнить нельзя: в одном из них слишком мало наблюдаемых критериев.",
        "best": "Заметнее всего вырос критерий «{label}» ({before} → {after} из 4).",
        "worst": "Просел критерий «{label}» ({before} → {after} из 4).",
        "focus": "В прошлый раз главным фокусом был критерий «{label}» — проверьте, удалось ли закрепить его на этом уроке.",
        "action": "В прошлый раз вы планировали: «{action}».",
        "types": "Сравнение условное: прошлый материал был другого типа.",
    },
    "kk": {
        "first": "Бұл CoTeach-тағы алғашқы талдау — ол бастапқы деңгейді белгілейді. Келесі сабақты осы алты критерий бойынша салыстырамыз.",
        "first_na": "Бұл CoTeach-тағы алғашқы талдау. Бұл материал бойынша жалпы баға үшін критерийлер тым аз бағаланды, сондықтан бастапқы деңгей келесі сабақтан қалыптасады.",
        "up": "Жалпы баға өсті: {before} → {after} (5-тен).",
        "down": "Жалпы баға төмендеді: {before} → {after} (5-тен). Жаңа формат не күрделі тақырып үшін бұл қалыпты — төмендегі критерийлерге қараңыз.",
        "flat": "Жалпы баға алдыңғы талдау деңгейінде ({after}, 5-тен).",
        "no_overall": "Жалпы бағаны алдыңғы талдаумен салыстыру мүмкін емес: олардың бірінде бақыланатын критерийлер тым аз.",
        "best": "Ең айқын өскен критерий — «{label}» ({before} → {after}, 4-тен).",
        "worst": "Төмендеген критерий — «{label}» ({before} → {after}, 4-тен).",
        "focus": "Өткен жолы басты фокус «{label}» критерийі болды — осы сабақта бекіді ме, тексеріңіз.",
        "action": "Өткен жолы жоспарлағаныңыз: «{action}».",
        "types": "Салыстыру шартты: алдыңғы материал басқа түрде болды.",
    },
    "en": {
        "first": "This is your first CoTeach review, so it sets the baseline. Your next lesson will be compared with it on the same six criteria.",
        "first_na": "This is your first CoTeach review. Too few criteria could be scored from this material for an overall score, so your baseline starts with the next lesson.",
        "up": "Your overall score rose: {before} → {after} out of 5.",
        "down": "Your overall score dipped: {before} → {after} out of 5. That is normal with a new format or a hard topic — look at the criteria below.",
        "flat": "Your overall score is at the level of the previous review ({after} out of 5).",
        "no_overall": "The overall score cannot be compared with the previous review: one of them has too few observable criteria.",
        "best": "The biggest gain is in “{label}” ({before} → {after} out of 4).",
        "worst": "“{label}” dipped ({before} → {after} out of 4).",
        "focus": "Last time the main focus was “{label}” — check whether it held in this lesson.",
        "action": "Last time you planned: “{action}”.",
        "types": "This comparison is approximate: the previous material was a different type.",
    },
}


def _fmt(value: float | None) -> str:
    return "—" if value is None else f"{value:.1f}"


def _result(row: dict[str, Any]) -> dict[str, Any]:
    raw = row.get("result_json") if "result_json" in row else row.get("feedback")
    if isinstance(raw, dict):
        return raw
    try:
        data = json.loads(raw or "{}")
    except (TypeError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def build_progress_note(feedback: Any, history: list[dict[str, Any]], language: str, material_type: str | None = None) -> str:
    lang = language if language in COPY else "en"
    c = COPY[lang]
    current_avg = feedback.average_score()
    if not history:
        return c["first"] if current_avg is not None else c["first_na"]

    prev = history[0]
    prev_scores = parse_scores(prev.get("scores_json") if "scores_json" in prev else prev.get("scores"))
    prev_avg = effective_average(prev.get("average_score"), prev_scores)
    parts: list[str] = []
    if current_avg is not None and prev_avg is not None:
        before, after = to_five(prev_avg), to_five(current_avg)
        delta = delta_to_five(current_avg - prev_avg) or 0.0
        if delta >= FLAT_FIVE:
            parts.append(c["up"].format(before=_fmt(before), after=_fmt(after)))
        elif delta <= -FLAT_FIVE:
            parts.append(c["down"].format(before=_fmt(before), after=_fmt(after)))
        else:
            parts.append(c["flat"].format(after=_fmt(after)))
    else:
        parts.append(c["no_overall"])

    changes = []
    for cid, score in feedback.scores_dict().items():
        old = numeric(prev_scores.get(cid))
        if score is None or old is None:
            continue
        changes.append((score - old, cid, old, score))
    if changes:
        best = max(changes, key=lambda item: item[0])
        worst = min(changes, key=lambda item: item[0])
        if best[0] >= 1:
            parts.append(c["best"].format(label=CRITERIA_BY_ID[best[1]]["label"][lang], before=int(best[2]), after=int(best[3])))
        if worst[0] <= -1:
            parts.append(c["worst"].format(label=CRITERIA_BY_ID[worst[1]]["label"][lang], before=int(worst[2]), after=int(worst[3])))

    prev_result = _result(prev)
    focus = prev_result.get("main_focus") if isinstance(prev_result.get("main_focus"), dict) else None
    if focus and focus.get("criterion") in CRITERIA_BY_ID:
        parts.append(c["focus"].format(label=CRITERIA_BY_ID[focus["criterion"]]["label"][lang]))
    else:
        actions = prev_result.get("micro_actions") or []
        if isinstance(actions, list) and actions:
            parts.append(c["action"].format(action=str(actions[0]).strip().rstrip(".")))
    if material_type and prev.get("material_type") and prev.get("material_type") != material_type:
        parts.append(c["types"])
    return " ".join(parts)
