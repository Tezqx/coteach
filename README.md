---
title: CoTeach
emoji: 🍎
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# CoTeach

## Private accounts, profile and game ranks

The site now requires an account for lesson analysis, history, audio and programs.
Register with a unique username, email, display name and an 8–128 character password;
sign in using either username or email. Usernames and emails are case insensitive.
Email verification and password reset by email are supported when `BREVO_API_KEY` and `MAIL_FROM` are set (see `.env.example`); without them the site works as before.
Passwords use salted PBKDF2-SHA256 (600,000 iterations). Revocable, random sessions
are stored as SHA-256 token hashes in the database. Cookies are HttpOnly,
SameSite=Lax and Secure on HTTPS/Render. “Remember me” retains a session for
30 days; otherwise the cookie is browser-session scoped with a 12-hour server
expiry. Logout revokes the session. “Add account” opens another login/registration
screen and allows returning to the current account before signing into another.

The profile includes a 12-week activity calendar/bar chart, lesson score chart,
practice days, streak and completed programs. Activity counts completed analyses
and submitted program weeks, not logins. Dates use the current browser timezone
offset (historical daylight-saving shifts are not reconstructed).

Ranking uses all distinct reviewed lesson materials, including program weeks:

```text
N = number of unique reviewed lesson materials
A = arithmetic mean of their latest completed review scores
experience = 0.6 + 0.4 * min(N / 20, 1)
rating = 25 * A * experience
```

The first 5 unique lessons are calibration. Ranks after calibration are
Начинающий (0–25), Практикант (>25–<40), Доцент (40–<50), Учитель (50–<65),
Профессор (65–<80), Академик (80–<95), Легенда CoTeach (95–100).
The current rank can move with the rating; historically unlocked badges stay in
the collection. Exact duplicates are recognized by normalized text, subject and
grade. A re-review updates that material's score without increasing N. This is
exact-content deduplication, not semantic plagiarism detection. For example, 1.0
and 4.0 average to 2.5 and remain in calibration; 20 unique lessons averaging
3.8 produce a rating of 95. Ranks are game achievements, not qualifications.

Tables `accounts`, `account_sessions` and `account_throttle` are added
automatically, without removing existing lesson data. Legacy history stored
only by teacher name is preserved but **not automatically claimed by a matching
display name**; an administrator must verify ownership before migrating it to an
account. New accounts receive private teacher identities even if their display
names match. All analysis/program reads and writes check authenticated ownership.

**Render persistence:** configure a durable PostgreSQL `DATABASE_URL`, or mount a
persistent disk and set `DB_PATH` to a file on it. SQLite on Render's ephemeral
filesystem does not preserve accounts, sessions or lesson history across
redeploys. Adding login does not make that filesystem durable. No Render secrets
are stored in this repository.

For API integrations: authenticate at `POST /api/auth/login` or
`POST /api/auth/register`, retain the returned session cookie, and send
`X-CoTeach-Request: 1` on POST requests. Cross-origin browser writes are rejected.
`GET /api/auth/me` returns the signed-in account; `POST /api/auth/logout` revokes
it. `GET /api/profile?timezone_offset=60` returns activity, mean score,
calibration, rating and badge unlocks. `teacher_name` on legacy API requests is
accepted for compatibility but cannot select another user's data. Existing
ChatGPT Actions require updating their authentication integration; anonymous
access to teacher history is intentionally removed.

Security references: [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html),
[OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).

## Teacher workspace and audio lesson insights

The home screen brings together lesson upload, the current growth-program task,
recent reviews and progress from saved analyses. The sidebar opens analysis,
lesson history with a score chart, and the existing multi-week growth program.
All interface screens support Russian, Kazakh and English and adapt to mobile.

Choose **Audio lesson / Аудиоурок / Аудиосабақ** in the lesson form to upload
MP3, WAV, M4A, OGG or FLAC (up to **14 MiB, 60 minutes**). Video is not accepted.
The result includes a timestamped transcript, estimated teacher/student/unknown
speech shares, open/closed teacher questions with quotes, a speech timeline, and
independent-work duration only when explicit activity boundaries are identified.
Shares use recognized speech time; silence is reported separately. Overlapping
teacher/student speech is counted once as unknown. Missing activity evidence is
shown as **not determined**, never invented as zero minutes.

Audio uses the existing `LLM_PROVIDER` and API key on Render. For Gemini,
`AUDIO_MODEL` optionally overrides `LLM_MODEL` for native audio transcription.
The OpenAI path uses `AUDIO_TRANSCRIPTION_MODEL` (default
`gpt-4o-transcribe-diarize`) followed by the configured coaching model. That path
does not infer independent-work durations from silence. The default OpenAI
diarization model is scheduled for retirement on February 26, 2027; replace it
with a model supporting `diarized_json` before then. Audio requires a real key;
demo mode does not fabricate metrics for uploaded recordings.

Source audio is processed in memory and is not persisted by CoTeach. Transcript,
AI observations and calculated metrics are saved in the existing analysis JSON;
no analysis-table migration is required. History is private to the signed-in
account. The upload form explains provider transfer
and requires explicit permission before submission. AI diarization, timestamps
and question classifications are estimates; check them against the recording.

Validation (no API keys required):

```bash
python -m unittest discover -s tests -v
node --check static/app.js
node --check static/dashboard.js
node --check static/audio.js
```

Audio API: `POST /api/analyze-audio` with multipart `file`, `teacher_name`,
`language`, `subject`, `grade`, and `audio_consent=true`. Returns the same saved
analysis shape as `/api/analyses/{id}`, with `feedback.audio_analysis`.

Provider references: [Gemini audio](https://ai.google.dev/gemini-api/docs/audio),
[Gemini generateContent](https://ai.google.dev/api/generate-content),
[OpenAI transcription and diarization](https://developers.openai.com/api/docs/guides/speech-to-text).

CoTeach is a minimal AI professional growth coach for teachers in Kazakhstan — a structured alternative to CritiSabaq. A teacher pastes a lesson plan, presentation text, transcript, or student work (or uploads a `.txt`, `.docx`, `.pdf`, or `.pptx`). CoTeach returns card-based feedback in Kazakh, Russian, or English: a summary, rubric scores with evidence, strengths, prioritized improvements, micro-actions for the next lesson, a two-week development plan, and a progress note that remembers earlier analyses.

## Codex Challenge MVP (Амирхан Касымов, школа)

- **Объект MVP:** GPT в ChatGPT Edu «CoTeach — AI-коуч учителя (Амирхан Касымов)». Все материалы для публикации лежат в [`chatgpt_edu/`](chatgpt_edu/):
  - [инструкции](chatgpt_edu/instructions.txt) и [настройки](chatgpt_edu/gpt_config.md);
  - [файлы Knowledge](chatgpt_edu/knowledge/);
  - [инструкция публикации](chatgpt_edu/PUBLISH_GUIDE.md);
  - необязательная [схема Action](chatgpt_edu/action_openapi.yaml).
- **Паспорт проекта, инструкция запуска и проверочный пример:** [`PASSPORT.md`](PASSPORT.md), а также [`PASSPORT.docx`](PASSPORT.docx), чтобы приложить в workspace.
- **Проверочный урок (синтетический):** [`samples/test_lesson_7_linear_function.pptx`](samples/test_lesson_7_linear_function.pptx), текстовая версия — [`.txt`](samples/test_lesson_7_linear_function.txt).
- **Веб-версия (дополнительно):** https://coteach-84g6.onrender.com — стартовая страница; рабочий кабинет учителя открывается на https://coteach-84g6.onrender.com/app. Бесплатный Render, первая загрузка занимает около 50 с.

## Improved presentation (.pptx)

When a review is made from an uploaded `.pptx`, CoTeach keeps the original deck
(table `lesson_files`, BLOB/BYTEA, owner-checked, 20 MB limit). Under the review the
teacher can press **«Сделать презентацию с улучшениями»**:

1. `POST /api/lessons/{id}/improve-pptx/plan` — one LLM call (JSON mode + response
   schema, existing Gemini fallback chain) turns the slide text and the coach's own
   review into at most 8 explained edits (`rewrite_text`, `trim_text`,
   `add_slide_after`, `add_speaker_notes`), each with the criterion and a short «why».
   The plan is saved in `pptx_plans`, so re-downloading never calls the LLM again
   (`regenerate: true` asks for a new plan, max 5 per lesson). Demo mode builds a
   deterministic plan from the real deck.
2. The teacher ticks the edits to keep (trims are opt-in) and
   `POST /api/lessons/{id}/improve-pptx/apply` applies them with python-pptx to a copy
   (no LLM): only title/body text frames change, first-run formatting is kept, new
   slides use the deck's own title+content layout, edited/new slides get a small green
   «CoTeach» tag, speaker notes are appended with `CoTeach:` hints, and an optional final
   «Что изменено и почему» slide lists every change. Pictures, charts, tables,
   SmartArt, groups and animations are never touched.
3. Old reviews without a stored file ask to re-upload the `.pptx`
   (`POST /api/lessons/{id}/improve-pptx/file`); other materials show a "PPTX only" hint.

## Features

- Single-page app (FastAPI + HTML/JS, no build step) with a full UI in `kk` / `ru` / `en`
- SQLite storage by default; PostgreSQL (e.g. free Neon or Supabase) when `DATABASE_URL` is set
- Rubric (scores 1–4, with evidence), loosely aligned with Kazakhstan’s updated-content and criteria-based assessment approach:
  - clarity of learning objectives
  - structure, pacing and attention management
  - balance of explanation vs student practice / active learning
  - differentiation / support for different levels
  - engagement techniques
  - language clarity (Kazakh and Russian support)
- Memory: the last 3 analyses (scores + prior micro-actions) are sent with the next prompt
- Live mode uses Google Gemini by default (OpenAI-compatible endpoint) or OpenAI
- Mock / demo mode when no API key is set, so the app is fully clickable
- Progress view with a Chart.js score trend
- **Growth Program** (Программа роста / Даму бағдарламасы): a 2–8 week coaching cycle
  - the teacher picks 1–2 focus criteria (or lets the coach choose them from the latest analysis) and an optional personal goal
  - the coach writes a week-by-week plan: focus, one concrete practice task, and what evidence to submit
  - every week the teacher submits materials (text or several `.txt` / `.docx` / `.pdf` / `.pptx` files) plus a short reflection
  - the coach checks whether the week's task was done, scores the full rubric, gives strengths, 1–2 improvements, micro-actions, and an adjusted task for next week, using the whole program history
  - the dashboard shows a timeline (done / current / upcoming), the current task, focus-score chart, and per-week feedback
  - after the last week there is a printable final report: growth summary, before/after on the focus criteria (numbers come from the stored scores), achievements, and recommendations

## How to run

```bash
cd teachercoach
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your key — see SETUP.md
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open http://127.0.0.1:8000

On Debian/Ubuntu, a virtual environment is required (`pip` will refuse a system-wide install). If you already have the packages in an environment, `pip install -r requirements.txt` followed by the `uvicorn` command is enough.

## Environment variables

| Variable | Meaning |
| --- | --- |
| `LLM_PROVIDER` | `gemini` (default) or `openai` |
| `LLM_MODEL` / `GEMINI_MODEL` | Defaults to `gemini-3.5-flash` (Gemini) or `gpt-4o-mini` (OpenAI). `LLM_MODEL` is the historical name and wins if both are set. New Google AI Studio keys no longer serve `gemini-2.5-flash`. |
| `GEMINI_FALLBACK_MODELS` | Optional comma-separated Gemini fallbacks when the primary model is overloaded (503), missing (404), or temporarily unavailable. Default: `gemini-3-flash-preview,gemini-3.5-flash-lite`. Set the variable empty to disable fallbacks. |
| `GEMINI_API_KEY` | Required for live Gemini requests. Get a key at https://aistudio.google.com/apikey |
| `OPENAI_API_KEY` | Required only if `LLM_PROVIDER=openai` |
| `OPENAI_MODEL` | Optional fallback model name when using OpenAI and `LLM_MODEL` is unset |
| `DATABASE_URL` | Optional `postgresql://...` URL. When set, CoTeach uses PostgreSQL (psycopg 3) instead of SQLite and creates its tables on startup. Use this for persistent data on Render's free plan, for example with Neon or Supabase. |
| `DB_PATH` | Optional SQLite file path. Defaults to `data/teachercoach.db` locally, or `/tmp/coteach.db` (or `/data/coteach.db` if writable) in Docker / Spaces |

If the key for the chosen provider is missing, CoTeach runs in **demo mode** and returns deterministic sample feedback. The UI shows a demo-mode banner.

## File layout

```
teachercoach/
  app/
    main.py          # FastAPI routes and static serving
    coach.py         # Gemini/OpenAI client, prompts, mock mode, JSON validation
    program.py       # Growth Program: plan, weekly review, final report (+ mock mode)
    db.py            # SQLite / PostgreSQL helpers
    schemas.py       # Pydantic feedback, program, and report schemas
    extract.py       # .txt / .docx / .pdf / .pptx text extraction
  static/            # Landing (landing.html) and teacher app (index.html, styles.css, app.js, program.js)
  brand/             # Logo and hero images (served at /brand/...)
  samples/           # Sample lesson plans (Russian and Kazakh) + synthetic MVP test lesson
  chatgpt_edu/       # ChatGPT Edu GPT package (instructions, knowledge, publish guide)
  PASSPORT.md/.docx  # Codex Challenge project passport, launch instruction, test example
  screenshots/       # Captured UI screenshots
  data/              # SQLite database created at runtime
  requirements.txt
  Dockerfile
  .dockerignore
  deploy_hf.py
  .env.example
  SETUP.md
  README.md
```

Sample materials:

- `samples/lesson_plan_ru.txt` — Grade 6 mathematics (percentages), Russian
- `samples/lesson_plan_kk.txt` — Grade 6 Kazakh language (synonyms), Kazakh

## API (for checks and integrations)

- `GET /api/config` — `{ demo_mode, provider, model, db }`
- `POST /api/analyze` — JSON or `multipart/form-data` with `teacher_name`, `language` (`kk`/`ru`/`en`), `subject`, `grade`, `material_type`, `text`, optional `file`
- `GET /api/progress?teacher_name=...` — history and rubric scores
- `GET /api/analyses/{id}` — one saved analysis
- `GET /api/health`
- `GET /api/rubric` — rubric criteria ids and labels in all languages
- `POST /api/programs` — JSON `{teacher_name, language, subject, grade, weeks (2-8), focus_criteria ([] = coach chooses), goal}`
- `GET /api/programs?teacher_name=...` — the teacher's programs
- `GET /api/programs/{id}` — program with timeline, current task, chart data, submissions, and report
- `POST /api/programs/{id}/weeks` — `multipart/form-data` with `text`, `reflection`, and any number of `files`
- `POST /api/programs/{id}/report` — (re)generate the final report once every week is submitted

## Deploy

### Hugging Face Spaces (recommended for a public demo link)

This repo is ready to run as a Docker Space (`sdk: docker`, port `7860`).

1. Create a public Space named `coteach` (Docker SDK) at https://huggingface.co/new-space
2. In the Space settings, add a **secret** `GEMINI_API_KEY` and a **variable** `LLM_MODEL=gemini-3.5-flash`
3. Push this folder to the Space, or run:

```bash
pip install huggingface_hub
export HF_TOKEN=...          # a token with write access, from https://huggingface.co/settings/tokens
export GEMINI_API_KEY=...    # same key used locally
python deploy_hf.py
```

The script prints the Space URL (`https://huggingface.co/spaces/<user>/coteach`) and the direct app URL (`https://<user>-coteach.hf.space`). SQLite is stored at `/tmp/coteach.db` inside the container (`DB_PATH`); history does not persist across rebuilds unless you attach persistent storage at `/data` and set `DB_PATH=/data/coteach.db`.

### Render or Railway

Set the same environment variables on [Render](https://render.com) or [Railway](https://railway.app). Start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips='*'
```

A `Procfile` is included for platforms that use one. Persist the `data/` directory if you want history to survive restarts.

## What you need to provide

For real (non-demo) feedback, a **Gemini API key** as `GEMINI_API_KEY` (see [SETUP.md](SETUP.md)). An OpenAI key is optional and used only if you switch `LLM_PROVIDER=openai`.
