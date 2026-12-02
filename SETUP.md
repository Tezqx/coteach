# CoTeach setup

Follow these steps to run CoTeach with live AI feedback. Until a key is set, the app still works in **demo mode**.

## 1. Get a Gemini API key (default)

1. Open [Google AI Studio — API keys](https://aistudio.google.com/apikey) and sign in with a Google account.
2. Create an API key and copy it.
3. Gemini’s free tier is enough to try the prototype. If you later hit quota limits, check usage in AI Studio.

## 2. Add the key to a `.env` file

From the `teachercoach` folder:

```bash
cp .env.example .env
```

Edit `.env`:

```
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.5-flash
GEMINI_API_KEY=your-key-here
```

Do not commit `.env` or share the key.

## 3. Install and run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open http://127.0.0.1:8000, enter your name, choose a language, paste a lesson (or use `samples/lesson_plan_ru.txt` / `samples/lesson_plan_kk.txt`), and submit.

## Optional: OpenAI instead of Gemini

1. Get a key at [platform.openai.com/api-keys](https://platform.openai.com/api-keys). OpenAI requires billing credit for live requests.
2. In `.env` set:

```
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=your-key-here
```

## Deploy (Render / Railway)

A simple deploy works with the same code:

- **Build:** `pip install -r requirements.txt`
- **Start:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips='*'`
- **Env vars:** set `LLM_PROVIDER`, `LLM_MODEL`, and `GEMINI_API_KEY` (or `OPENAI_API_KEY`) in the service dashboard. Optionally set `GEMINI_FALLBACK_MODELS` (comma-separated) if you want to override the default fallbacks `gemini-3-flash-preview,gemini-3.5-flash-lite`. A `Procfile` is included.

Persist the `data/` folder (SQLite) if you want teacher progress to survive redeploys. This prototype uses a local file database; it is not a multi-instance production setup.

## Email verification and password reset (optional)

CoTeach sends two kinds of email through the Brevo transactional HTTP API: a
verification link after registration (valid 24 h) and a password reset link
(valid 1 h, single use, signs the account out everywhere). Render free
instances block SMTP ports, which is why mail goes over HTTPS.

Set these environment variables to turn it on:

- `BREVO_API_KEY`: API key from Brevo (SMTP & API, API Keys).
- `MAIL_FROM`: sender address verified in Brevo (Senders, Domains & Dedicated IPs).
- `MAIL_FROM_NAME`: optional, defaults to `CoTeach`.
- `PUBLIC_BASE_URL`: optional, defaults to `https://coteach-84g6.onrender.com`; used in links.

Without `BREVO_API_KEY` and `MAIL_FROM` the features are inert: nobody is asked
to verify, and `/forgot-password` explains that email is unavailable. Accounts
that existed before this feature are marked as verified by the startup migration.
The mail backend lives in `app/mailer.py`; another provider only needs a class
with a `send(message)` method.
