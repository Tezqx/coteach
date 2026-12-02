"""Follow-up coach chat for a saved lesson review."""
from __future__ import annotations

from fastapi import HTTPException

from . import coach, db
from .profile import format_coach_context
from .scoring import effective_average, to_five

CHAT_SCHEMA = """
CREATE TABLE IF NOT EXISTS lesson_chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id INTEGER NOT NULL REFERENCES analyses(id),
    account_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_lesson_chat_lesson
    ON lesson_chat_messages(lesson_id, id);
"""

DEMO_REPLIES = {
    "ru": {
        "engagement": "Чтобы усилить вовлечение, дайте ученикам 60–90 секунд парного обсуждения сразу после нового примера и соберите 2 ответа в общий чат или на доску. Задайте один открытый вопрос («Почему этот способ здесь подходит лучше?») вместо трёх закрытых. В конце урока попросите каждого записать один вопрос, который ещё остался, — так видно, кто уже готов идти дальше.",
        "questions": "Вот три вопроса на 5–7 минут: 1) «Как бы вы объяснили эту идею человеку, который пропустил начало занятия?» 2) «Где эта модель уже не сработает — и что нужно изменить?» 3) «Какой следующий маленький шаг вы попробуете на практике?» Первый вопрос проверяет понимание, второй — перенос, третий — личную ответственность за рост.",
        "timing": "Сократите объяснение на 3–4 минуты и сразу переходите к короткой пробе: один пример ученики решают сами, второй — в паре. Поставьте видимый таймер на практику и оставьте 5 минут в конце на разбор одной типичной ошибки, а не всех сразу. Если блок затянулся, лучше обрезать третий пример, чем рефлексию.",
        "default": "Опирайтесь на уже отмеченные сильные стороны и возьмите один конкретный фокус на следующий урок, а не сразу все зоны роста. Сформулируйте цель так, чтобы её было видно в действиях учеников за 5–7 минут. После занятия коротко запишите, что сработало и что поменяете в следующий раз — этой петли достаточно, чтобы рост был устойчивым.",
    },
    "kk": {
        "engagement": "Тартқыштықты күшейту үшін жаңа мысалдан кейін оқушыларға 60–90 секундтық жұптық талқылау беріңіз де, 2 жауапты ортақ чатқа немесе тақтаға жинаңыз. Үш жабық сұрақтың орнына бір ашық сұрақ қойыңыз («Бұл тәсіл мұнда неге жақсырақ?»). Сабақ соңында әркім әлі қалған бір сұрағын жазсын — кім алға жылжуға дайын екені көрінеді.",
        "questions": "5–7 минутқа үш сұрақ: 1) «Сабақтың басын өткізіп алған адамға бұл идеяны қалай түсіндіресіз?» 2) «Бұл модель қай жерде жұмыс істемейді және нені өзгерту керек?» 3) «Практикада қандай кішкентай қадамды көресіз?» Біріншісі түсінікті, екіншісі тасымалды, үшіншісі өсуге жауапкершілікті тексереді.",
        "timing": "Түсіндіруді 3–4 минутқа қысқартып, бірден қысқа сынаққа өтіңіз: бір мысалды оқушының өзі, екіншісін жұппен шешсін. Практикаға көрінетін таймер қойып, соңында 5 минутты барлық қатеге емес, бір типтік қатеге қалдырыңыз. Блок созылса, рефлексияны емес, үшінші мысалды қысқан дұрыс.",
        "default": "Бұрын атап өтілген күшті тұстарға сүйеніп, келесі сабаққа бір нақты фокус алыңыз. Мақсатты оқушылардың 5–7 минуттағы әрекетінен көрінетіндей етіп жазыңыз. Сабақтан кейін не жұмыс істегенін және келесіде нені өзгертетініңізді қысқа жазып қойыңыз — осы цикл өсуді тұрақты етеді.",
    },
    "en": {
        "engagement": "To deepen engagement, give learners 60–90 seconds of pair talk right after a new example and harvest two answers on the board or in chat. Ask one open question (“Why is this approach a better fit here?”) instead of three closed ones. At the end, ask everyone to write down one remaining question — it shows who is ready to move on.",
        "questions": "Three questions for a 5–7 minute stretch: 1) “How would you explain this idea to someone who missed the start?” 2) “Where does this model already fail, and what would you change?” 3) “What small step will you try in practice?” The first checks understanding, the second transfer, the third ownership of growth.",
        "timing": "Cut the explanation by 3–4 minutes and go straight into a short try-out: one example solo, the next in pairs. Put a visible timer on practice and keep five minutes at the end for one typical mistake, not every mistake. If a block overruns, trim a third example rather than the reflection.",
        "default": "Build on the strengths already noted and pick one concrete focus for the next lesson instead of every growth area at once. Write the aim so you can see it in learners’ actions within 5–7 minutes. After the session, jot down what worked and what you will change next time — that loop is enough to keep growth steady.",
    },
}


def ensure_lesson_chat_table(conn) -> None:
    statements = [part.strip() for part in CHAT_SCHEMA.split(";") if part.strip()]
    if getattr(conn, "pg", False):
        for statement in statements:
            sql = statement.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
            conn.execute(sql)
        conn.execute('ALTER TABLE "lesson_chat_messages" ENABLE ROW LEVEL SECURITY')
        return
    for statement in statements:
        conn.execute(statement)


def list_messages(lesson_id: int, account_id: int) -> list[dict]:
    with db.connect() as conn:
        rows = conn.execute(
            """SELECT id, role, content, created_at FROM lesson_chat_messages
               WHERE lesson_id=? AND account_id=? ORDER BY id ASC""",
            (lesson_id, account_id),
        ).fetchall()
    return [dict(row) for row in rows]


def _clean_message(content: str, role: str) -> str:
    text = (content or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="chat_empty")
    if len(text) > 4000:
        raise HTTPException(status_code=400, detail="chat_too_long")
    if role not in {"user", "coach"}:
        raise HTTPException(status_code=400, detail="chat_role")
    return text


def add_message(lesson_id: int, account_id: int, role: str, content: str) -> dict:
    text = _clean_message(content, role)
    with db.connect() as conn:
        new_id = conn.insert(
            """INSERT INTO lesson_chat_messages (lesson_id, account_id, role, content, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (lesson_id, account_id, role, text, db.utcnow()),
        )
        row = conn.execute(
            "SELECT id, role, content, created_at FROM lesson_chat_messages WHERE id=?",
            (new_id,),
        ).fetchone()
    return dict(row)


def _demo_reply(question: str, language: str) -> str:
    pack = DEMO_REPLIES.get(language) or DEMO_REPLIES["ru"]
    text = question.casefold()
    if any(token in text for token in ("вовлеч", "тартқыш", "engag", "вниман", "назар", "attention", "чат")):
        return pack["engagement"]
    if any(token in text for token in ("вопрос", "сұрақ", "question", "дискусс", "пікірталас")):
        return pack["questions"]
    if any(token in text for token in ("тайминг", "темп", "урок уақыт", "пауза", "timing", "pacing", "қарқын")):
        return pack["timing"]
    return pack["default"]


def _text_items(value) -> list[str]:
    """Normalize rubric lists that may be strings, dicts, or missing."""
    if not value:
        return []
    if isinstance(value, str):
        return [value]
    if not isinstance(value, list):
        return [str(value)]
    items: list[str] = []
    for item in value:
        if isinstance(item, dict):
            text = item.get("text") or item.get("action") or ""
            if text:
                items.append(str(text))
        elif item:
            items.append(str(item))
    return items


def _lesson_brief(analysis: dict, language: str) -> str:
    feedback = analysis.get("feedback") or {}
    scores = analysis.get("scores") if isinstance(analysis.get("scores"), dict) else {}
    score_bits = ", ".join(
        f"{key}={value if value is not None else 'insufficient data'}" for key, value in scores.items()
    )
    strengths = "; ".join(_text_items(feedback.get("strengths"))[:3])
    improvements = "; ".join(_text_items(feedback.get("improvements"))[:3])
    actions = "; ".join(_text_items(feedback.get("micro_actions"))[:3])
    average = effective_average(analysis.get("average_score"), scores)
    overall = f"{to_five(average)} out of 5" if average is not None else "not given (too few observable criteria)"
    parts = [
        f"Language: {language}. Subject: {analysis.get('subject')}. Audience: {analysis.get('grade')}.",
        f"Type: {analysis.get('material_type')}. Overall: {overall}.",
        f"Criterion scores (1-4): {score_bits}.",
        f"Summary: {feedback.get('summary') or ''}.",
        f"Strengths: {strengths}. Growth points: {improvements}. Next actions: {actions}.",
    ]
    scope = feedback.get("analysis_scope") or {}
    if isinstance(scope, dict) and scope.get("not_visible"):
        parts.append("Not visible in this material: " + "; ".join(str(v) for v in scope["not_visible"]) + ".")
    focus = feedback.get("main_focus") or {}
    if isinstance(focus, dict) and focus.get("criterion"):
        parts.append(f"Main focus: {focus.get('criterion')} — {focus.get('why') or ''}.")
    micro = feedback.get("micro_action") or {}
    if isinstance(micro, dict) and any(micro.values()):
        parts.append(
            f"Micro-action: when {micro.get('when') or '-'}; teacher {micro.get('teacher_says_or_does') or '-'}; "
            f"learners {micro.get('students_do') or '-'}."
        )
    if feedback.get("rehearsal"):
        parts.append(f"Rehearsal line: {feedback['rehearsal']}.")
    check = feedback.get("success_check") or {}
    if isinstance(check, dict) and any(check.values()):
        parts.append(
            f"Success check: teacher {check.get('teacher_action_check') or '-'}; learners {check.get('student_evidence_check') or '-'}."
        )
    return " ".join(parts)


def _build_messages(analysis: dict, account: dict, history: list[dict], question: str, lang: str) -> list[dict[str, str]]:
    context = format_coach_context(
        teaching_context=account.get("teaching_context"),
        experience_years=account.get("experience_years"),
        primary_subject=account.get("primary_subject"),
        growth_goal=account.get("growth_goal"),
        grade=analysis.get("grade"),
        material_type=analysis.get("material_type"),
    )
    reply_language = "Russian" if lang == "ru" else "Kazakh" if lang == "kk" else "English"
    messages = [
        {
            "role": "system",
            "content": (
                "You are CoTeach, a concise professional-growth coach for teachers in Kazakhstan. "
                "Answer only about this lesson review. Be practical, kind, and specific. "
                "Write 1 short paragraph plus at most 3 concrete moves. "
                f"Reply in {reply_language}. "
                "Do not invent scores or claim official evaluation. "
                "Keep the conversation anchored on the review's single main focus and micro-action; "
                "if a criterion was marked insufficient data, say what evidence would be needed instead of guessing. "
                f"Teacher profile: {context or 'not specified'}. "
                f"Lesson review: {_lesson_brief(analysis, lang)}"
            ),
        }
    ]
    for item in history[-12:]:
        role = "assistant" if item["role"] == "coach" else "user"
        messages.append({"role": role, "content": item["content"]})
    messages.append({"role": "user", "content": question})
    return messages


def reply(analysis: dict, account: dict, question: str, language: str = "ru") -> dict:
    lang = language if language in DEMO_REPLIES else "ru"
    question = _clean_message(question, "user")
    if coach.is_demo_mode():
        text = _demo_reply(question, lang)
    else:
        history = list_messages(analysis["id"], account["id"])
        try:
            messages = _build_messages(analysis, account, history, question, lang)
            text = coach.complete_text(messages)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=502, detail=coach.public_llm_error(exc, lang)) from exc
    user = add_message(analysis["id"], account["id"], "user", question)
    assistant = add_message(analysis["id"], account["id"], "coach", text)
    return {"user": user, "coach": assistant, "messages": list_messages(analysis["id"], account["id"]), "demo_mode": coach.is_demo_mode()}
