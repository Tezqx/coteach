"""Deterministic before/after comparison of two lesson reviews. No LLM calls."""
from __future__ import annotations

from .accounts import display_score
from .schemas import CRITERION_IDS, CRITERION_LABELS

FLAT_SCORE = 0.15
FLAT_PERCENT = 2.0

COPY = {
    "ru": {
        "improved": "Что улучшилось",
        "dipped": "Что снизилось",
        "flat": "Без заметных изменений",
        "next": "Следующий фокус",
        "overall_up": "Средняя оценка выросла на {delta} из 5.",
        "overall_down": "Средняя оценка снизилась на {delta} из 5.",
        "overall_flat": "Средняя оценка почти не изменилась.",
        "criterion_up": "{label}: +{delta} из 4",
        "criterion_down": "{label}: {delta} из 4",
        "audio_up": "{label}: {delta}",
        "audio_student": "Доля речи обучающихся",
        "audio_teacher": "Доля речи преподавателя",
        "audio_silence": "Доля пауз",
        "focus": "В следующем уроке стоит удержать внимание на критерии «{label}».",
        "focus_hold": "Сильные стороны стоит закрепить, а самый слабый критерий — «{label}» — сделать фокусом следующей практики.",
        "no_audio": "Аудиоаналитика есть не в обоих разборах, поэтому сравнение речи недоступно.",
    },
    "kk": {
        "improved": "Не жақсарды",
        "dipped": "Не төмендеді",
        "flat": "Айтарлықтай өзгеріс жоқ",
        "next": "Келесі фокус",
        "overall_up": "Орташа баға 5 балдық шкалада {delta} өсті.",
        "overall_down": "Орташа баға 5 балдық шкалада {delta} төмендеді.",
        "overall_flat": "Орташа баға почти өзгерген жоқ.",
        "criterion_up": "{label}: +{delta} (4-тен)",
        "criterion_down": "{label}: {delta} (4-тен)",
        "audio_up": "{label}: {delta}",
        "audio_student": "Білім алушылар сөзінің үлесі",
        "audio_teacher": "Оқытушы сөзінің үлесі",
        "audio_silence": "Кідіріс үлесі",
        "focus": "Келесі сабақта «{label}» критерийіне назар аударған жөн.",
        "focus_hold": "Күшті тұстарды бекітіп, ең әлсіз критерий — «{label}» — келесі практиканың фокусы болсын.",
        "no_audio": "Аудиоаналитика екі талдауда да жоқ, сондықтан сөйлеуді салыстыру мүмкін емес.",
    },
    "en": {
        "improved": "What improved",
        "dipped": "What dipped",
        "flat": "Little or no change",
        "next": "Next focus",
        "overall_up": "The average score rose by {delta} out of 5.",
        "overall_down": "The average score fell by {delta} out of 5.",
        "overall_flat": "The average score barely changed.",
        "criterion_up": "{label}: +{delta} out of 4",
        "criterion_down": "{label}: {delta} out of 4",
        "audio_up": "{label}: {delta}",
        "audio_student": "Learner talk share",
        "audio_teacher": "Teacher talk share",
        "audio_silence": "Pause share",
        "focus": "The next lesson should keep attention on “{label}”.",
        "focus_hold": "Hold on to what is already strong, and make the weakest criterion — “{label}” — the focus of the next practice.",
        "no_audio": "Audio analytics are not present in both reviews, so talk-time comparison is unavailable.",
    },
}

# Fix typo in KK overall_flat
COPY["kk"]["overall_flat"] = "Орташа бағада айтарлықтай өзгеріс жоқ."


def _metrics(analysis: dict) -> dict:
    feedback = analysis.get("feedback") or {}
    audio = feedback.get("audio_analysis") or analysis.get("audio_analysis") or {}
    return audio.get("metrics") or {}


def _talk(metrics: dict, key: str) -> float | None:
    percent = (metrics or {}).get("talk_percent") or {}
    value = percent.get(key)
    if value is None and key == "silence":
        value = percent.get("unclassified")
    if value is None:
        return None
    return float(value)


def _round(value: float | None, digits: int = 2) -> float | None:
    if value is None:
        return None
    return round(float(value), digits)


def _signed(value: float, digits: int = 2, suffix: str = "") -> str:
    number = f"{value:+.{digits}f}".replace("+", "+").rstrip("0").rstrip(".")
    if "." not in number and digits:
        # keep one decimal for scores like +0.8
        pass
    if suffix:
        return f"{number}{suffix}"
    return number


def compare_lessons(before: dict, after: dict, language: str = "ru") -> dict:
    lang = language if language in COPY else "ru"
    i = COPY[lang]
    before_avg5 = display_score(before.get("average_score"))
    after_avg5 = display_score(after.get("average_score"))
    overall_delta = _round((after_avg5 or 0) - (before_avg5 or 0))

    before_scores = before.get("scores") or {}
    after_scores = after.get("scores") or {}
    criteria = {}
    for cid in CRITERION_IDS:
        if cid in before_scores and cid in after_scores:
            criteria[cid] = _round(float(after_scores[cid]) - float(before_scores[cid]))

    before_metrics = _metrics(before)
    after_metrics = _metrics(after)
    audio = {}
    for key in ("teacher", "student", "silence"):
        left, right = _talk(before_metrics, key), _talk(after_metrics, key)
        if left is not None and right is not None:
            audio[key] = _round(right - left, 1)

    improved, dipped, flat = [], [], []
    if overall_delta is not None:
        entry = {"id": "average", "label": i["improved"] and "", "delta": overall_delta, "unit": "/5"}
        if overall_delta >= FLAT_SCORE:
            improved.append({**entry, "text": i["overall_up"].format(delta=_signed(overall_delta))})
        elif overall_delta <= -FLAT_SCORE:
            dipped.append({**entry, "text": i["overall_down"].format(delta=_signed(abs(overall_delta)))})
        else:
            flat.append({**entry, "text": i["overall_flat"]})

    for cid, delta in criteria.items():
        label = CRITERION_LABELS[cid][lang]
        item = {"id": cid, "label": label, "delta": delta, "unit": "/4"}
        if delta >= FLAT_SCORE:
            improved.append({**item, "text": i["criterion_up"].format(label=label, delta=f"{delta:.2f}".rstrip("0").rstrip("."))})
        elif delta <= -FLAT_SCORE:
            dipped.append({**item, "text": i["criterion_down"].format(label=label, delta=f"{delta:.2f}".rstrip("0").rstrip("."))})
        else:
            flat.append({**item, "text": f"{label}: { _signed(delta) }"})

    audio_labels = {"student": i["audio_student"], "teacher": i["audio_teacher"], "silence": i["audio_silence"]}
    for key, delta in audio.items():
        label = audio_labels[key]
        item = {"id": f"audio_{key}", "label": label, "delta": delta, "unit": "%"}
        text = i["audio_up"].format(label=label, delta=_signed(delta, 1, "%"))
        if delta >= FLAT_PERCENT and key in {"student"}:
            improved.append({**item, "text": text})
        elif delta <= -FLAT_PERCENT and key in {"student"}:
            dipped.append({**item, "text": text})
        elif key == "teacher" and delta <= -FLAT_PERCENT:
            # Less teacher talk is often an improvement in talk balance
            improved.append({**item, "text": text})
        elif key == "teacher" and delta >= FLAT_PERCENT:
            dipped.append({**item, "text": text})
        elif abs(delta) < FLAT_PERCENT:
            flat.append({**item, "text": text})
        elif delta > 0:
            improved.append({**item, "text": text})
        else:
            dipped.append({**item, "text": text})

    # Next focus: largest drop, else lowest after-score.
    focus_id = None
    if criteria:
        worst_drop = min(criteria.items(), key=lambda kv: kv[1])
        if worst_drop[1] <= -FLAT_SCORE:
            focus_id = worst_drop[0]
        else:
            focus_id = min(CRITERION_IDS, key=lambda cid: float(after_scores.get(cid, 4)))
    focus = None
    if focus_id:
        label = CRITERION_LABELS[focus_id][lang]
        template = i["focus"] if focus_id in {item["id"] for item in dipped} else i["focus_hold"]
        focus = {"id": focus_id, "label": label, "text": template.format(label=label)}

    def _sentence(text: str) -> str:
        text = (text or "").strip()
        return text if text.endswith((".", "!", "?", "»")) else text + "."

    summary_parts = [_sentence(item["text"]) for item in improved[:2] + dipped[:1]]
    if focus:
        summary_parts.append(_sentence(focus["text"]))
    if not audio and (before_metrics or after_metrics):
        summary_parts.append(i["no_audio"])
    elif not audio:
        summary_parts.append(i["no_audio"])

    def snapshot(row: dict) -> dict:
        return {
            "id": row.get("id"),
            "subject": row.get("subject"),
            "grade": row.get("grade"),
            "material_type": row.get("material_type"),
            "created_at": row.get("created_at"),
            "avg_score": display_score(row.get("average_score")),
            "avg_score_raw": row.get("average_score"),
            "scores": row.get("scores") or {},
            "has_audio": bool(_metrics(row)),
        }

    return {
        "before": snapshot(before),
        "after": snapshot(after),
        "deltas": {
            "avg_score": overall_delta,
            "avg_score_scale": 5,
            "criteria": criteria,
            "audio": audio,
        },
        "improved": improved,
        "dipped": dipped,
        "flat": flat,
        "next_focus": focus,
        "summary": " ".join(summary_parts).strip(),
        "labels": {key: i[key] for key in ("improved", "dipped", "flat", "next")},
        "scale": 5,
    }
