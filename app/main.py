"""FastAPI application: marketing landing, teacher workspace, and API."""

from __future__ import annotations

import traceback
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException

# Load .env before importing db so DB_PATH (if set there) is visible.
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

from . import coach, db, program as growth
from . import audio
from . import accounts, account_routes, compare as lesson_compare, exports, lesson_chat, samples
from . import profile as teacher_profile
from . import pptx_improve
from . import rubric as rubric_defs
from .extract import ExtractionError, extract_text
from .schemas import LanguageCode, RUBRIC_CRITERIA, AnalyzeRequest, ProgramStartRequest


class CompareRequest(BaseModel):
    before_id: int
    after_id: int
    language: LanguageCode = "ru"


class ImprovePlanRequest(BaseModel):
    language: LanguageCode = "ru"
    regenerate: bool = False


class ImproveApplyRequest(BaseModel):
    edit_ids: list[str] = Field(default_factory=list, max_length=20)
    include_summary: bool = True
    language: LanguageCode = "ru"


class LessonChatRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
    language: LanguageCode = "ru"


STATIC = ROOT / "static"
BRAND = ROOT / "brand"

db.init_db()

app = FastAPI(
    title="CoTeach",
    description="AI professional growth coach for teachers in schools, universities, and online courses",
    version="0.1.0",
)
account_routes.install(app)



def _coach_profile(request: Request, override_context: str | None = None) -> dict:
    return teacher_profile.from_account(accounts.current(request), override_context)


def resolve_logo() -> Path | None:
    path = BRAND / "logo.jpg"
    return path if path.is_file() else None


@app.get("/brand/logo")
def brand_logo() -> FileResponse:
    path = resolve_logo()
    if path is None:
        raise HTTPException(status_code=404, detail="Logo not found.")
    return FileResponse(path)


if BRAND.exists():
    app.mount("/brand", StaticFiles(directory=BRAND), name="brand")
if STATIC.exists():
    app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def landing() -> FileResponse:
    return FileResponse(STATIC / "landing.html")


@app.get("/app")
def teacher_app() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, **coach.config_public()}


@app.get("/api/config")
def config() -> dict:
    return {**coach.config_public(), "db": db.backend_name()}


@app.get("/api/rubric")
def rubric() -> list[dict]:
    # Same list shape as v1 (id/en/ru/kk) plus v1.1 descriptors for tooltips.
    return rubric_defs.public_rubric()["criteria"]


@app.get("/api/rubric/meta")
def rubric_meta() -> dict:
    return rubric_defs.public_rubric()


@app.post("/api/analyze")
async def analyze(request: Request):
    try:
        payload, filename, file_bytes = await _parse_analyze_request(request)
    except ExtractionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    text = payload.text.strip()
    if not text:
        raise HTTPException(
            status_code=400,
            detail="Please paste lesson text or upload a .txt, .docx, .pdf, or .pptx file.",
        )

    teacher = accounts.teacher(request)
    demo = coach.is_demo_mode()
    # Demo reviews never feed real history; in demo mode the canned coach may
    # look at earlier demo reviews only to illustrate the progress note.
    history = db.get_recent_analyses(teacher["id"], limit=3, include_demo=demo)
    if demo:
        source_mode = "demo"
    elif db.is_sample_text(text):
        source_mode = "sample"
    else:
        source_mode = "live"
    try:
        feedback = coach.analyze_material(
            teacher_name=teacher["name"],
            language=payload.language,
            subject=payload.subject,
            grade=payload.grade,
            material_type=payload.material_type,
            text=text,
            history=history,
            **_coach_profile(request, payload.teaching_context),
        )
    except Exception as exc:
        raise _llm_error(exc, payload.language) from exc

    material_id = db.insert_material(
        teacher_id=teacher["id"],
        material_type=payload.material_type,
        subject=payload.subject,
        grade=payload.grade,
        language=payload.language,
        text=text,
        filename=filename,
    )
    analysis_id = db.insert_analysis(
        teacher_id=teacher["id"],
        material_id=material_id,
        language=payload.language,
        feedback=feedback,
        source_mode=source_mode,
    )
    pptx_stored = False
    if file_bytes and pptx_improve.is_pptx_name(filename):
        # Keep the original deck for the optional «improved presentation» step.
        try:
            pptx_improve.store_file(analysis_id, teacher["id"], filename, file_bytes)
            pptx_stored = True
        except pptx_improve.PptxError:
            pptx_stored = False
    stored = db.get_analysis(analysis_id)
    return {
        "id": analysis_id,
        "demo_mode": demo,
        "teacher": teacher,
        "material_id": material_id,
        "filename": filename,
        "pptx_stored": pptx_stored,
        "created_at": stored["created_at"],
        "language": payload.language,
        "subject": payload.subject,
        "grade": payload.grade,
        "material_type": payload.material_type,
        "average_score": feedback.average_score(),
        "scored_count": feedback.scored_count(),
        "scores": feedback.scores_dict(),
        "is_demo": stored["is_demo"],
        "source_mode": stored["source_mode"],
        "rubric_version": stored["rubric_version"],
        "feedback": feedback.model_dump(),
    }


@app.get("/api/progress")
def progress(request: Request, teacher_name: str = "") -> dict:
    result = db.get_progress(accounts.teacher_key(request))
    if result is None:
        raise HTTPException(status_code=404, detail="No teacher found with that name.")
    result["teacher"]["name"] = accounts.current(request)["display_name"]
    return result


@app.post("/api/analyze-audio")
async def analyze_audio(request: Request):
    async with request.form(max_files=1, max_fields=12) as form:
        try:
            payload = AnalyzeRequest.model_validate({
                "teacher_name": str(form.get("teacher_name", "")).strip(),
                "subject": str(form.get("subject", "")).strip(),
                "grade": str(form.get("grade", "")),
                "language": str(form.get("language", "ru")),
                "material_type": "transcript",
                "teaching_context": str(form.get("teaching_context") or "").strip() or None,
            })
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail="audio_fields") from exc
        if form.get("audio_consent") != "true":
            raise HTTPException(status_code=400, detail="audio_consent")
        upload = form.get("file")
        if not hasattr(upload, "read") or not upload.filename:
            raise HTTPException(status_code=400, detail="audio_format")
        filename = Path(upload.filename.replace("\\", "/")).name
        data = await upload.read(audio.MAX_AUDIO_BYTES + 1)
    try:
        mime, duration = audio.inspect_audio(filename, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if coach.is_demo_mode():
        raise HTTPException(status_code=503, detail="audio_key_required")
    try:
        observation = await run_in_threadpool(audio.observe_audio, data, filename, mime, duration, payload.language)
        metrics = audio.compute_metrics(observation, duration)
        if not observation.segments or not any(s.text.strip() for s in observation.segments):
            raise HTTPException(status_code=422, detail="audio_no_speech")
        text = audio.transcript_text(observation)
        teacher = accounts.teacher(request)
        feedback = await run_in_threadpool(
            coach.analyze_material, teacher_name=teacher["name"], language=payload.language,
            subject=payload.subject, grade=payload.grade, material_type="transcript", text=text,
            history=db.get_recent_analyses(teacher["id"], limit=3),  # live only; audio needs a key
            **_coach_profile(request, payload.teaching_context),
        )
    except HTTPException:
        raise
    except Exception as exc:
        # Provider responses can contain credentials or private transcript fragments.
        raise HTTPException(status_code=502, detail="audio_provider_error") from exc
    feedback.audio_analysis = {**observation.model_dump(), "metrics": metrics, "provider": coach.provider_name(), "estimated": True}
    material_id = db.insert_material(teacher_id=teacher["id"], material_type="transcript", subject=payload.subject,
        grade=payload.grade, language=payload.language, text=text, filename=filename)
    analysis_id = db.insert_analysis(teacher_id=teacher["id"], material_id=material_id, language=payload.language, feedback=feedback)
    result = db.get_analysis(analysis_id)
    result["teacher_name"] = teacher["name"]
    return {**result, "demo_mode": False}


@app.get("/api/analyses/{analysis_id}")
def get_analysis(analysis_id: int, request: Request) -> dict:
    accounts.owned_analysis(request, analysis_id)
    row = db.get_analysis(analysis_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    row["teacher_name"] = accounts.current(request)["display_name"]
    return row


@app.get("/api/samples")
def list_samples(language: str = "ru") -> dict:
    lang = language if language in {"ru", "kk", "en"} else "ru"
    return {"samples": [samples.localize_sample(item, lang) for item in samples.SAMPLES]}


@app.get("/api/lessons/{lesson_id}/export")
def export_lesson(lesson_id: int, request: Request, format: str = Query("pdf"), language: str | None = None):
    accounts.owned_analysis(request, lesson_id)
    row = db.get_analysis(lesson_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    row["teacher_name"] = accounts.current(request)["display_name"]
    fmt = (format or "pdf").lower().strip()
    lang = language or row.get("language") or "ru"
    if fmt == "pdf":
        payload = exports.build_pdf(row, lang)
        media = "application/pdf"
    elif fmt == "docx":
        payload = exports.build_docx(row, lang)
        media = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        raise HTTPException(status_code=400, detail="export_format")
    filename = exports.filename_for(row, fmt)
    return Response(
        content=payload,
        media_type=media,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/lessons/compare")
def compare_lessons(payload: CompareRequest, request: Request) -> dict:
    if payload.before_id == payload.after_id:
        raise HTTPException(status_code=400, detail="compare_same")
    accounts.owned_analysis(request, payload.before_id)
    accounts.owned_analysis(request, payload.after_id)
    before = db.get_analysis(payload.before_id)
    after = db.get_analysis(payload.after_id)
    if before is None or after is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return lesson_compare.compare_lessons(before, after, payload.language)


@app.get("/api/lessons/{lesson_id}/chat")
def get_lesson_chat(lesson_id: int, request: Request) -> dict:
    accounts.owned_analysis(request, lesson_id)
    account = accounts.current(request)
    return {"messages": lesson_chat.list_messages(lesson_id, account["id"])}


@app.post("/api/lessons/{lesson_id}/chat")
def post_lesson_chat(lesson_id: int, payload: LessonChatRequest, request: Request) -> dict:
    accounts.owned_analysis(request, lesson_id)
    row = db.get_analysis(lesson_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return lesson_chat.reply(row, accounts.current(request), payload.content, payload.language)



# ---------------------------------------------------------------------------
# Improved presentation (.pptx only)
# ---------------------------------------------------------------------------


def _owned_lesson(request: Request, lesson_id: int) -> dict:
    accounts.owned_analysis(request, lesson_id)
    row = db.get_analysis(lesson_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return row


@app.get("/api/lessons/{lesson_id}/improve-pptx")
def improve_pptx_status(lesson_id: int, request: Request) -> dict:
    row = _owned_lesson(request, lesson_id)
    info = pptx_improve.file_info(lesson_id)
    is_pptx = pptx_improve.is_pptx_name(row.get("filename")) or info is not None
    plan = pptx_improve.get_saved_plan(lesson_id, info["sha256"]) if info else None
    return {
        "available": is_pptx,
        "has_file": info is not None,
        "filename": (info or {}).get("filename") or row.get("filename"),
        "plan": plan,
        "max_regenerations": pptx_improve.MAX_REGENERATIONS,
        "demo_mode": coach.is_demo_mode(),
    }


@app.post("/api/lessons/{lesson_id}/improve-pptx/file")
async def improve_pptx_upload(lesson_id: int, request: Request) -> dict:
    row = _owned_lesson(request, lesson_id)
    if not pptx_improve.is_pptx_name(row.get("filename")):
        raise HTTPException(status_code=400, detail="pptx_only")
    async with request.form(max_files=1, max_fields=4) as form:
        upload = form.get("file")
        if not hasattr(upload, "read"):
            raise HTTPException(status_code=400, detail="pptx_not_pptx")
        name = Path(str(upload.filename or "presentation.pptx").replace("\\", "/")).name
        data = await upload.read(pptx_improve.MAX_PPTX_BYTES + 1)
    if not pptx_improve.is_pptx_name(name):
        raise HTTPException(status_code=400, detail="pptx_not_pptx")
    try:
        pptx_improve.store_file(lesson_id, row_teacher_id(lesson_id), name, data)
        pptx_improve.extract_slides(data)
    except pptx_improve.PptxError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"ok": True, "has_file": True, "filename": name}


def row_teacher_id(lesson_id: int) -> int:
    with db.connect() as conn:
        found = conn.execute("SELECT teacher_id FROM analyses WHERE id=?", (lesson_id,)).fetchone()
    return int(dict(found)["teacher_id"])


@app.post("/api/lessons/{lesson_id}/improve-pptx/plan")
async def improve_pptx_plan(lesson_id: int, payload: ImprovePlanRequest, request: Request) -> dict:
    row = _owned_lesson(request, lesson_id)
    stored = pptx_improve.get_file(lesson_id)
    if stored is None:
        if not pptx_improve.is_pptx_name(row.get("filename")):
            raise HTTPException(status_code=400, detail="pptx_only")
        raise HTTPException(status_code=409, detail="pptx_reupload")
    try:
        slides = pptx_improve.extract_slides(stored["data"])
    except pptx_improve.PptxError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    outline = [{"slide_index": s["slide_index"], "title": (s["title"] or s["body"].split("\n")[0])[:120]} for s in slides]
    saved = pptx_improve.get_saved_plan(lesson_id, stored["sha256"])
    if saved and not payload.regenerate:
        return {**saved, "cached": True, "outline": outline, "filename": stored["filename"]}
    if saved and saved.get("generations", 0) >= pptx_improve.MAX_REGENERATIONS:
        raise HTTPException(status_code=429, detail="pptx_regen_limit")
    demo = coach.is_demo_mode()
    if demo:
        plan = pptx_improve.demo_plan(slides, row, payload.language)
    else:
        try:
            plan = await run_in_threadpool(pptx_improve.llm_plan, slides, row, payload.language)
        except Exception as exc:
            raise _llm_error(exc, payload.language) from exc
    plan["language"] = payload.language
    generations = pptx_improve.save_plan(lesson_id, stored["sha256"], plan, demo)
    return {**plan, "generations": generations, "downloads": 0 if not saved else saved.get("downloads", 0),
            "is_demo": demo, "cached": False, "outline": outline, "filename": stored["filename"]}


@app.post("/api/lessons/{lesson_id}/improve-pptx/apply")
async def improve_pptx_apply(lesson_id: int, payload: ImproveApplyRequest, request: Request):
    _owned_lesson(request, lesson_id)
    stored = pptx_improve.get_file(lesson_id)
    if stored is None:
        raise HTTPException(status_code=409, detail="pptx_reupload")
    plan = pptx_improve.get_saved_plan(lesson_id, stored["sha256"])
    if plan is None:
        raise HTTPException(status_code=409, detail="pptx_plan_missing")
    known = {e["edit_id"] for e in plan.get("edits") or []}
    selected = [eid for eid in payload.edit_ids if eid in known]
    if not selected:
        raise HTTPException(status_code=400, detail="pptx_no_edits")
    try:
        data, _applied = await run_in_threadpool(
            pptx_improve.apply_plan, stored["data"], plan, selected, payload.language, payload.include_summary
        )
    except pptx_improve.PptxError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    pptx_improve.count_download(lesson_id)
    name = pptx_improve.download_name(stored["filename"])
    return Response(
        content=data,
        media_type=pptx_improve.PPTX_MEDIA_TYPE,
        headers={"Content-Disposition": pptx_improve.content_disposition(name)},
    )


# ---------------------------------------------------------------------------
# Growth Program
# ---------------------------------------------------------------------------


def _llm_error(exc: Exception, language: str = "ru") -> HTTPException:
    return HTTPException(status_code=502, detail=coach.public_llm_error(exc, language))


def _program_view(program: dict) -> dict:
    """Program plus a merged week timeline, current task, and chart series."""
    subs = {s["week_number"]: s for s in program.get("submissions") or []}
    done = len(subs)
    completed = program["status"] == "completed" or done >= program["weeks"]
    current_week = None if completed else done + 1
    plan_weeks = program["plan"].get("weeks") or []
    timeline = []
    for n in range(1, program["weeks"] + 1):
        if n in subs:
            task = subs[n]["task"]
            status = "done"
        else:
            task = growth.current_task(program, n) if n == current_week else {
                **(plan_weeks[n - 1] if n <= len(plan_weeks) else {}), "adjusted": False
            }
            status = "current" if n == current_week else "upcoming"
        timeline.append({"week": n, "status": status, "task": task, "submission": subs.get(n)})

    baseline = program.get("baseline") or {}
    labels, series = [], {cid: [] for cid in program["focus_criteria"]}
    averages = []
    if baseline.get("scores"):
        labels.append("baseline")
        for cid in series:
            series[cid].append(baseline["scores"].get(cid))
        averages.append(baseline.get("average_score"))
    for n in sorted(subs):
        labels.append(f"week{n}")
        for cid in series:
            series[cid].append(subs[n]["scores"].get(cid))
        averages.append(subs[n]["average_score"])
    view = dict(program)
    view.update(
        {
            "submitted": done,
            "current_week": current_week,
            "current_task": growth.current_task(program, current_week) if current_week else None,
            "timeline": timeline,
            "chart": {"labels": labels, "series": series, "average": averages},
            "before_after": growth.before_after(program) if done else {},
            "demo_mode": coach.is_demo_mode(),
        }
    )
    return view


@app.post("/api/programs")
async def start_program(request: Request):
    try:
        payload = ProgramStartRequest.model_validate(await request.json())
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    teacher = accounts.teacher(request)
    latest = db.get_latest_analysis(teacher["id"], include_demo=coach.is_demo_mode())
    focus = list(payload.focus_criteria)
    focus_source = "teacher" if focus else "coach"
    try:
        plan = growth.generate_plan(
            teacher_name=teacher["name"],
            language=payload.language,
            subject=payload.subject,
            grade=payload.grade,
            weeks=payload.weeks,
            focus_criteria=focus,
            goal=payload.goal.strip(),
            latest_analysis=latest,
            **_coach_profile(request),
        )
    except Exception as exc:
        raise _llm_error(exc, payload.language) from exc

    baseline = None
    if latest:
        baseline = {
            "analysis_id": latest["id"],
            "created_at": latest["created_at"],
            "scores": latest["scores"],
            "average_score": latest["average_score"],
        }
    program_id = db.insert_program(
        teacher_id=teacher["id"],
        language=payload.language,
        subject=payload.subject,
        grade=payload.grade,
        weeks=payload.weeks,
        goal=payload.goal.strip(),
        focus=plan.focus_criteria,
        focus_source=focus_source,
        plan=plan.model_dump(),
        baseline=baseline,
    )
    return _program_view(db.get_program(program_id))


@app.get("/api/programs")
def list_programs(request: Request, teacher_name: str = "") -> dict:
    programs = db.list_programs(accounts.teacher_key(request))
    return {"programs": programs or []}


@app.get("/api/programs/{program_id}")
def get_program(program_id: int, request: Request) -> dict:
    program = accounts.own(request, db.get_program(program_id))
    if program is None:
        raise HTTPException(status_code=404, detail="Program not found.")
    return _program_view(program)


@app.post("/api/programs/{program_id}/weeks")
async def submit_week(program_id: int, request: Request):
    program = accounts.own(request, db.get_program(program_id))
    if program is None:
        raise HTTPException(status_code=404, detail="Program not found.")
    week_number = len(program["submissions"]) + 1
    if program["status"] == "completed" or week_number > program["weeks"]:
        raise HTTPException(status_code=409, detail="This program is already complete.")

    try:
        text, reflection, filenames = await _parse_week_request(request)
    except ExtractionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Please paste this week's materials or upload a .txt, .docx, .pdf, or .pptx file.",
        )

    task = growth.current_task(program, week_number)
    try:
        feedback = growth.review_week(
            program=program,
            week_number=week_number,
            task=task,
            material=text,
            reflection=reflection,
        )
    except Exception as exc:
        raise _llm_error(exc, program.get("language") or "ru") from exc

    try:
        db.insert_program_week(
            program_id=program_id,
            week_number=week_number,
            task=task,
            material_text=text,
            filenames=filenames,
            reflection=reflection,
            result=feedback.model_dump(),
            scores=feedback.scores_dict(),
            average_score=feedback.average_score(),
            is_demo=coach.is_demo_mode(),
        )
    except Exception as exc:
        if "unique" in str(exc).lower():
            raise HTTPException(status_code=409, detail="This week was already submitted.") from exc
        raise

    report_error = None
    if week_number >= program["weeks"]:
        report_error = _build_report(program_id)
    view = _program_view(db.get_program(program_id))
    view["submitted_week"] = week_number
    view["report_error"] = report_error
    return view


@app.post("/api/programs/{program_id}/report")
def regenerate_report(program_id: int, request: Request) -> dict:
    program = accounts.own(request, db.get_program(program_id))
    if program is None:
        raise HTTPException(status_code=404, detail="Program not found.")
    if len(program["submissions"]) < program["weeks"]:
        raise HTTPException(status_code=409, detail="Submit every week before the final report.")
    error = _build_report(program_id)
    if error:
        raise HTTPException(status_code=502, detail=error)
    return _program_view(db.get_program(program_id))


def _build_report(program_id: int) -> str | None:
    program = db.get_program(program_id)
    try:
        report = growth.final_report(program)
    except Exception as exc:
        traceback.print_exc()
        return _llm_error(exc, program.get("language") or "ru").detail
    db.complete_program(program_id, report.model_dump())
    return None


async def _parse_week_request(request: Request) -> tuple[str, str, list[str]]:
    content_type = request.headers.get("content-type", "")
    if "multipart/form-data" not in content_type and "application/x-www-form-urlencoded" not in content_type:
        try:
            body = await request.json()
        except Exception as exc:
            raise ExtractionError("Send this week's materials as form data or JSON.") from exc
        if not isinstance(body, dict):
            raise ExtractionError("Send this week's materials as form data or JSON.")
        return str(body.get("text") or ""), str(body.get("reflection") or "").strip()[:4000], []
    form = await request.form()
    parts = [str(form.get("text") or "").strip()]
    filenames: list[str] = []
    for upload in list(form.getlist("files")) + list(form.getlist("file")):
        if upload is None or not hasattr(upload, "read"):
            continue
        data = await upload.read()
        if not data:
            continue
        name = getattr(upload, "filename", None) or "upload"
        extracted = extract_text(name, data, getattr(upload, "content_type", None))
        parts.append(f"=== {name} ===\n{extracted}")
        filenames.append(name)
    text = "\n\n".join(p for p in parts if p)
    reflection = str(form.get("reflection") or "").strip()[:4000]
    return text, reflection, filenames


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception) -> JSONResponse:
    # Re-raising HTTPException from a catch-all handler can become a generic 500.
    # Return the original status and detail instead.
    if isinstance(exc, StarletteHTTPException):
        return await http_exception_handler(request, exc)
    traceback.print_exc()
    return JSONResponse(status_code=500, content={"detail": "Unexpected server error."})


async def _parse_analyze_request(request: Request) -> tuple[AnalyzeRequest, str | None, bytes | None]:
    content_type = request.headers.get("content-type", "")
    filename: str | None = None
    file_bytes: bytes | None = None
    if "multipart/form-data" in content_type:
        form = await request.form()
        pasted = str(form.get("text") or "").strip()
        file_text = ""
        upload = form.get("file")
        if upload is not None and hasattr(upload, "read"):
            data = await upload.read()
            name = getattr(upload, "filename", None) or "upload"
            if data:
                file_text = extract_text(
                    name, data, getattr(upload, "content_type", None)
                )
                filename = name
                file_bytes = data
        text = "\n\n".join(part for part in (pasted, file_text) if part)
        payload = AnalyzeRequest(
            teacher_name=str(form.get("teacher_name") or ""),
            language=str(form.get("language") or "en"),
            subject=str(form.get("subject") or ""),
            grade=str(form.get("grade") or ""),
            material_type=str(form.get("material_type") or "lesson_plan"),
            text=text,
            teaching_context=str(form.get("teaching_context") or "").strip() or None,
        )
        return payload, filename, file_bytes

    body = await request.json()
    payload = AnalyzeRequest.model_validate(body)
    return payload, None, None
