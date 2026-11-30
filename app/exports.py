"""PDF and DOCX export of a saved lesson review. Fonts are bundled for Kazakh Cyrillic."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor
from fpdf import FPDF
from fpdf.enums import XPos, YPos

from .accounts import DISPLAY_SCORE_MAX, STORED_SCORE_MAX, display_score
from .rubric import INSUFFICIENT_LABEL, MIN_SCORED_CRITERIA
from .schemas import CRITERION_LABELS
from .scoring import effective_average, numeric

FONTS_DIR = Path(__file__).resolve().parent / "fonts"
REGULAR = FONTS_DIR / "DejaVuSans.ttf"
BOLD = FONTS_DIR / "DejaVuSans-Bold.ttf"

# Always embedded in the PDF so tests can assert Kazakh letters even for a Russian lesson.
KAZAKH_ALPHABET = "ә і ң ғ ү ұ қ ө һ"
SITE = "coteach-84g6.onrender.com"

COPY = {
    "ru": {
        "title": "Разбор урока CoTeach",
        "subtitle": "ИИ-коуч профессионального роста для преподавателей",
        "score": "Средняя оценка",
        "criteria": "Оценка по критериям",
        "strengths": "Сильные стороны",
        "improvements": "Зоны роста",
        "actions": "Рекомендации на следующий урок",
        "audio": "Аудиоаналитика",
        "teacher": "Речь преподавателя",
        "students": "Речь обучающихся",
        "silence": "Тишина / паузы",
        "unknown": "Не определено",
        "summary": "Краткий обзор",
        "plan": "План развития",
        "week1": "Неделя 1",
        "week2": "Неделя 2",
        "progress": "Заметка о прогрессе",
        "footer": f"CoTeach · Казахстан · {SITE}",
        "kazakh_note": f"Поддержка казахского алфавита: {KAZAKH_ALPHABET}",
        "of4": "из 4",
        "of5": "из 5",
        "scope": "Границы анализа",
        "source": "Что проанализировано",
        "visible": "Видно в материале",
        "not_visible": "Не видно в материале",
        "focus": "Главный фокус",
        "why": "Почему это важно",
        "goal": "Связь с целью роста",
        "micro": "Микродействие на следующий урок",
        "when": "Когда",
        "teacher_does": "Что говорит / делает преподаватель",
        "students_do": "Что делают учащиеся",
        "rehearsal": "Фраза или задание для репетиции",
        "check": "Как проверить эффект",
        "teacher_check": "Действие преподавателя",
        "student_check": "Свидетельство у учащихся",
        "next_attempt": "Что принести в следующий раз",
        "no_overall": f"Общая оценка не выставлена: оценено меньше {MIN_SCORED_CRITERIA} критериев.",
    },
    "kk": {
        "title": "CoTeach сабақ талдауы",
        "subtitle": "Оқытушылардың кәсіби дамуына арналған ЖИ-коуч",
        "score": "Орташа баға",
        "criteria": "Критерийлер бойынша баға",
        "strengths": "Күшті тұстар",
        "improvements": "Өсу нүктелері",
        "actions": "Келесі сабаққа ұсыныстар",
        "audio": "Аудиоаналитика",
        "teacher": "Оқытушы сөзі",
        "students": "Білім алушылар сөзі",
        "silence": "Тыныштық / кідіріс",
        "unknown": "Анықталмаған",
        "summary": "Қысқаша шолу",
        "plan": "Даму жоспары",
        "week1": "1-апта",
        "week2": "2-апта",
        "progress": "Прогресс туралы жазба",
        "footer": f"CoTeach · Қазақстан · {SITE}",
        "kazakh_note": f"Қазақ әліпбиі: {KAZAKH_ALPHABET}",
        "of4": "4-тен",
        "of5": "5-тен",
        "scope": "Талдау шекарасы",
        "source": "Не талданды",
        "visible": "Материалда көрінеді",
        "not_visible": "Материалда көрінбейді",
        "focus": "Басты фокус",
        "why": "Неліктен маңызды",
        "goal": "Даму мақсатымен байланыс",
        "micro": "Келесі сабаққа микроәрекет",
        "when": "Қашан",
        "teacher_does": "Оқытушы не айтады / істейді",
        "students_do": "Оқушылар не істейді",
        "rehearsal": "Жаттығуға арналған фраза не тапсырма",
        "check": "Әсерін қалай тексеру",
        "teacher_check": "Оқытушы әрекеті",
        "student_check": "Оқушылардағы дәлел",
        "next_attempt": "Келесі жолы не әкелу керек",
        "no_overall": f"Жалпы баға қойылмады: {MIN_SCORED_CRITERIA}-тен аз критерий бағаланды.",
    },
    "en": {
        "title": "CoTeach lesson review",
        "subtitle": "An AI professional-growth coach for teachers",
        "score": "Average score",
        "criteria": "Criteria breakdown",
        "strengths": "Strengths",
        "improvements": "Areas to grow",
        "actions": "Recommendations for the next lesson",
        "audio": "Audio analytics",
        "teacher": "Teacher talk",
        "students": "Learner talk",
        "silence": "Silence / pauses",
        "unknown": "Unclassified",
        "summary": "Summary",
        "plan": "Development plan",
        "week1": "Week 1",
        "week2": "Week 2",
        "progress": "Progress note",
        "footer": f"CoTeach · Kazakhstan · {SITE}",
        "kazakh_note": f"Kazakh alphabet support: {KAZAKH_ALPHABET}",
        "of4": "out of 4",
        "of5": "out of 5",
        "scope": "Scope of this analysis",
        "source": "What was analysed",
        "visible": "Visible in the material",
        "not_visible": "Not visible in the material",
        "focus": "Main focus",
        "why": "Why it matters",
        "goal": "Link to your growth goal",
        "micro": "Micro-action for the next lesson",
        "when": "When",
        "teacher_does": "What the teacher says / does",
        "students_do": "What learners do",
        "rehearsal": "Phrase or task to rehearse",
        "check": "How to check the effect",
        "teacher_check": "Teacher action",
        "student_check": "Learner evidence",
        "next_attempt": "What to bring next time",
        "no_overall": f"No overall score: fewer than {MIN_SCORED_CRITERIA} criteria could be scored.",
    },
}


def _copy(language: str) -> dict:
    return COPY[language] if language in COPY else COPY["ru"]


def _pack(analysis: dict, language: str | None = None) -> dict:
    lang = language or analysis.get("language") or "ru"
    if lang not in COPY:
        lang = "ru"
    feedback = analysis.get("feedback") or {}
    raw = effective_average(analysis.get("average_score"), analysis.get("scores") or {})
    audio = feedback.get("audio_analysis") or analysis.get("audio_analysis") or {}
    metrics = audio.get("metrics") or {}
    return {
        "lang": lang,
        "i": _copy(lang),
        "feedback": feedback,
        "avg4": raw,
        "avg5": display_score(raw) if raw is not None else None,
        "metrics": metrics,
        "subject": analysis.get("subject") or "",
        "grade": analysis.get("grade") or "",
        "material_type": analysis.get("material_type") or "",
        "created_at": (analysis.get("created_at") or "")[:16].replace("T", " "),
        "teacher": analysis.get("teacher_name") or "",
        "filename": analysis.get("filename") or "",
    }


def _safe(value) -> str:
    return str(value or "").replace("\r\n", "\n").strip()


def _criterion_line(item: dict, lang: str) -> tuple[str, str]:
    """('Label: 3/4' or 'Label: Insufficient data', detail text)."""
    label = item.get("label") or (CRITERION_LABELS.get(item.get("id"), {}) or {}).get(lang) or item.get("id")
    score = numeric(item.get("score"))
    if score is None:
        reason = _safe(item.get("reason"))
        return f"{label}: {INSUFFICIENT_LABEL.get(lang, INSUFFICIENT_LABEL['ru'])}", reason
    return f"{label}: {int(score)}/{STORED_SCORE_MAX:.0f}", _safe(item.get("evidence"))


def _score_line(data: dict) -> str:
    i = data["i"]
    if data["avg5"] is None:
        return i["no_overall"]
    return f"{i['score']}: {data['avg5']:.1f} / {DISPLAY_SCORE_MAX:.0f} ({data['avg4']:.2f} {i['of4']})"


def _coaching_sections(feedback: dict, i: dict, lang: str) -> list[tuple[str, list[str]]]:
    """v1.1 coaching blocks. Old records simply have none of these keys."""
    out: list[tuple[str, list[str]]] = []
    scope = feedback.get("analysis_scope") or {}
    if isinstance(scope, dict) and any(scope.get(k) for k in ("source", "visible", "not_visible")):
        lines = []
        if scope.get("source"):
            lines.append(f"{i['source']}: {_safe(scope['source'])}")
        if scope.get("visible"):
            lines.append(f"{i['visible']}: " + "; ".join(_safe(v) for v in scope["visible"]))
        if scope.get("not_visible"):
            lines.append(f"{i['not_visible']}: " + "; ".join(_safe(v) for v in scope["not_visible"]))
        out.append((i["scope"], lines))
    focus = feedback.get("main_focus") or {}
    if isinstance(focus, dict) and (focus.get("criterion") or focus.get("why")):
        label = (CRITERION_LABELS.get(focus.get("criterion"), {}) or {}).get(lang) or focus.get("criterion") or ""
        lines = [label] if label else []
        if focus.get("why"):
            lines.append(f"{i['why']}: {_safe(focus['why'])}")
        if focus.get("evidence"):
            lines.append(f"«{_safe(focus['evidence'])}»")
        if focus.get("goal_link"):
            lines.append(f"{i['goal']}: {_safe(focus['goal_link'])}")
        out.append((i["focus"], lines))
    micro = feedback.get("micro_action") or {}
    if isinstance(micro, dict) and any(micro.get(k) for k in ("when", "teacher_says_or_does", "students_do")):
        lines = []
        for key, title in (("when", i["when"]), ("teacher_says_or_does", i["teacher_does"]), ("students_do", i["students_do"])):
            if micro.get(key):
                lines.append(f"{title}: {_safe(micro[key])}")
        out.append((i["micro"], lines))
    if feedback.get("rehearsal"):
        out.append((i["rehearsal"], [_safe(feedback["rehearsal"])]))
    check = feedback.get("success_check") or {}
    if isinstance(check, dict) and any(check.values()):
        lines = []
        if check.get("teacher_action_check"):
            lines.append(f"{i['teacher_check']}: {_safe(check['teacher_action_check'])}")
        if check.get("student_evidence_check"):
            lines.append(f"{i['student_check']}: {_safe(check['student_evidence_check'])}")
        out.append((i["check"], lines))
    if feedback.get("next_attempt"):
        out.append((i["next_attempt"], [_safe(feedback["next_attempt"])]))
    return out


def _audio_rows(metrics: dict, i: dict) -> list[tuple[str, str]]:
    percent = metrics.get("talk_percent") or {}
    rows = []
    mapping = (
        ("teacher", i["teacher"]),
        ("student", i["students"]),
        ("silence", i["silence"]),
        ("unknown", i["unknown"]),
    )
    if "silence" not in percent and metrics.get("unclassified_seconds") is not None:
        # Silence share is not always in talk_percent; skip if absent.
        pass
    for key, label in mapping:
        value = percent.get(key)
        if value is None and key == "silence":
            value = percent.get("unclassified")
        if value is None:
            continue
        rows.append((label, f"{value}%"))
    return rows


class ReviewPDF(FPDF):
    def __init__(self, footer_text: str):
        super().__init__(format="A4", unit="mm")
        self.footer_text = footer_text
        self.set_auto_page_break(auto=True, margin=18)
        self.add_font("DejaVu", "", str(REGULAR))
        self.add_font("DejaVu", "B", str(BOLD))
        self.set_margins(16, 16, 16)

    def footer(self):
        self.set_y(-14)
        self.set_font("DejaVu", "", 8)
        self.set_text_color(80, 90, 90)
        self.cell(0, 8, f"{self.footer_text}  ·  {self.page_no()}", align="C")


def build_pdf(analysis: dict, language: str | None = None) -> bytes:
    if not REGULAR.is_file() or not BOLD.is_file():
        raise RuntimeError("Bundled DejaVu fonts are missing from app/fonts.")
    data = _pack(analysis, language)
    i = data["i"]
    pdf = ReviewPDF(i["footer"])
    pdf.add_page()
    pdf.set_fill_color(11, 110, 79)
    pdf.rect(0, 0, 210, 28, "F")
    pdf.set_xy(16, 8)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("DejaVu", "B", 16)
    pdf.cell(0, 8, i["title"], new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(16)
    pdf.set_font("DejaVu", "", 10)
    pdf.cell(0, 6, i["subtitle"], new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_y(34)
    pdf.set_x(pdf.l_margin)
    pdf.set_text_color(17, 24, 39)

    meta = " · ".join(part for part in (data["teacher"], data["subject"], data["grade"], data["material_type"], data["created_at"]) if part)
    pdf.set_font("DejaVu", "", 11)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(0, 6, meta)
    pdf.ln(2)

    pdf.set_font("DejaVu", "B", 13)
    pdf.set_text_color(11, 110, 79)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(0, 7, _score_line(data))
    pdf.set_text_color(17, 24, 39)
    pdf.ln(2)

    def heading(text: str):
        pdf.ln(2)
        pdf.set_x(pdf.l_margin)
        pdf.set_font("DejaVu", "B", 12)
        pdf.set_text_color(11, 110, 79)
        pdf.multi_cell(0, 7, text)
        pdf.set_text_color(17, 24, 39)
        pdf.set_font("DejaVu", "", 10)

    def body(text: str):
        pdf.set_x(pdf.l_margin)
        pdf.set_font("DejaVu", "", 10)
        pdf.multi_cell(0, 5.5, _safe(text))
        pdf.ln(1)

    feedback = data["feedback"]
    coaching = _coaching_sections(feedback, i, data["lang"])
    scope = [block for block in coaching if block[0] == i["scope"]]
    for title, lines in scope:
        heading(title)
        for line in lines:
            body(line)
    heading(i["summary"])
    body(feedback.get("summary") or "")

    heading(i["criteria"])
    for item in feedback.get("rubric") or []:
        title, detail = _criterion_line(item, data["lang"])
        pdf.set_font("DejaVu", "B", 10)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 5.5, title)
        if detail:
            body(detail)

    heading(i["strengths"])
    for item in feedback.get("strengths") or []:
        text = item.get("text") if isinstance(item, dict) else str(item)
        evidence = item.get("evidence") if isinstance(item, dict) else ""
        body(f"• {text}" + (f"\n  «{evidence}»" if evidence else ""))

    heading(i["improvements"])
    for item in feedback.get("improvements") or []:
        text = item.get("text") if isinstance(item, dict) else str(item)
        evidence = item.get("evidence") if isinstance(item, dict) else ""
        body(f"• {text}" + (f"\n  «{evidence}»" if evidence else ""))

    for title, lines in [block for block in coaching if block[0] != i["scope"]]:
        heading(title)
        for line in lines:
            body(line)

    if not feedback.get("micro_action"):
        heading(i["actions"])
        for item in feedback.get("micro_actions") or []:
            body(f"• {_safe(item)}")

    plan = feedback.get("development_plan") or {}
    if plan:
        heading(i["plan"])
        for key, title in (("week1", i["week1"]), ("week2", i["week2"])):
            week = plan.get(key) or {}
            focus = week.get("focus") or ""
            actions = week.get("actions") or []
            body(f"{title}: {focus}")
            for action in actions:
                body(f"  — {action}")

    if feedback.get("progress_note"):
        heading(i["progress"])
        body(feedback["progress_note"])

    rows = _audio_rows(data["metrics"], i)
    if rows:
        heading(i["audio"])
        for label, value in rows:
            body(f"• {label}: {value}")

    pdf.ln(4)
    pdf.set_font("DejaVu", "", 9)
    pdf.set_text_color(11, 110, 79)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(0, 5, i["kazakh_note"])
    return bytes(pdf.output())


def build_docx(analysis: dict, language: str | None = None) -> bytes:
    data = _pack(analysis, language)
    i = data["i"]
    feedback = data["feedback"]
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    heading = doc.add_paragraph()
    run = heading.add_run(i["title"])
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(0x0B, 0x6E, 0x4F)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sub = doc.add_paragraph(i["subtitle"])
    sub.runs[0].italic = True

    meta = " · ".join(part for part in (data["teacher"], data["subject"], data["grade"], data["material_type"], data["created_at"]) if part)
    doc.add_paragraph(meta)
    score = doc.add_paragraph()
    run = score.add_run(_score_line(data))
    run.bold = True
    run.font.color.rgb = RGBColor(0x0B, 0x6E, 0x4F)

    def section(title: str):
        p = doc.add_paragraph()
        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(0x0B, 0x6E, 0x4F)

    coaching = _coaching_sections(feedback, i, data["lang"])
    for title, lines in [block for block in coaching if block[0] == i["scope"]]:
        section(title)
        for line in lines:
            doc.add_paragraph(line, style="List Bullet")

    section(i["summary"])
    doc.add_paragraph(_safe(feedback.get("summary")))

    section(i["criteria"])
    for item in feedback.get("rubric") or []:
        title, detail = _criterion_line(item, data["lang"])
        p = doc.add_paragraph()
        run = p.add_run(title)
        run.bold = True
        if detail:
            ev = doc.add_paragraph(detail)
            ev.paragraph_format.left_indent = Pt(12)

    section(i["strengths"])
    for item in feedback.get("strengths") or []:
        text = item.get("text") if isinstance(item, dict) else str(item)
        evidence = item.get("evidence") if isinstance(item, dict) else ""
        doc.add_paragraph(_safe(text), style="List Bullet")
        if evidence:
            doc.add_paragraph(f"«{evidence}»")

    section(i["improvements"])
    for item in feedback.get("improvements") or []:
        text = item.get("text") if isinstance(item, dict) else str(item)
        doc.add_paragraph(_safe(text), style="List Bullet")
        if isinstance(item, dict) and item.get("evidence"):
            doc.add_paragraph(f"«{item['evidence']}»")

    for title, lines in [block for block in coaching if block[0] != i["scope"]]:
        section(title)
        for line in lines:
            doc.add_paragraph(line)

    if not feedback.get("micro_action"):
        section(i["actions"])
        for item in feedback.get("micro_actions") or []:
            doc.add_paragraph(_safe(item), style="List Bullet")

    plan = feedback.get("development_plan") or {}
    if plan:
        section(i["plan"])
        for key, title in (("week1", i["week1"]), ("week2", i["week2"])):
            week = plan.get(key) or {}
            doc.add_paragraph(f"{title}: {week.get('focus') or ''}")
            for action in week.get("actions") or []:
                doc.add_paragraph(_safe(action), style="List Bullet")

    if feedback.get("progress_note"):
        section(i["progress"])
        doc.add_paragraph(_safe(feedback["progress_note"]))

    rows = _audio_rows(data["metrics"], i)
    if rows:
        section(i["audio"])
        for label, value in rows:
            doc.add_paragraph(f"{label}: {value}", style="List Bullet")

    note = doc.add_paragraph(i["kazakh_note"])
    note.runs[0].italic = True
    doc.add_paragraph(i["footer"])
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def filename_for(analysis: dict, fmt: str) -> str:
    import re
    raw = analysis.get("subject") or "lesson"
    subject = "".join(ch if ch.isascii() and (ch.isalnum() or ch in "._-") else "-" for ch in raw)
    subject = re.sub(r"-{2,}", "-", subject).strip("-") or "lesson"
    return f"CoTeach-{subject[:40]}-review.{fmt}"
