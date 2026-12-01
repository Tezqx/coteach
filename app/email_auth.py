"""Email verification and password reset by email.

Tokens are random, stored only as SHA-256 hashes, expire and work once.
When mail is not configured (no BREVO_API_KEY / MAIL_FROM) everything here is
inert: nobody is asked to verify and the reset page explains that email is
unavailable. Registration and login never depend on mail.
"""
from __future__ import annotations

import html
import json
import secrets
import time

from fastapi import BackgroundTasks, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from . import accounts, db, mailer

VERIFY = "verify"
RESET = "reset"
VERIFY_TTL = 24 * 3600
RESET_TTL = 3600
RESEND_COOLDOWN = 60
RESEND_PER_HOUR = 5
RESET_COOLDOWN = 60
RESET_PER_HOUR = 5
BRAND = "#0F766E"
BRAND_DARK = "#0B5A54"
FONT = "Inter, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


class ResetRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)


class ResetConfirm(BaseModel):
    token: str = Field(min_length=10, max_length=128)
    password: str = Field(min_length=8, max_length=128)


# ---------------------------------------------------------------- storage

def init_db() -> None:
    with db.connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS email_tokens (
            token_hash TEXT PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES accounts(id),
            purpose TEXT NOT NULL, expires_at BIGINT NOT NULL, created_ts BIGINT NOT NULL, used_at BIGINT)""")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_email_tokens_account ON email_tokens(account_id, purpose)")
        if "email_verified" not in db._table_columns(conn, "accounts"):
            conn.execute("ALTER TABLE accounts ADD COLUMN email_verified INTEGER DEFAULT 0")
            # Grandfather everyone who registered before verification existed.
            conn.execute("UPDATE accounts SET email_verified=1")
        if conn.pg:
            conn.execute('ALTER TABLE "email_tokens" ENABLE ROW LEVEL SECURITY')


def create_token(account_id: int, purpose: str, ttl: int, now: int | None = None) -> str:
    now = int(time.time()) if now is None else now
    token = secrets.token_urlsafe(32)
    with db.connect() as conn:
        conn.execute("DELETE FROM email_tokens WHERE expires_at<? AND created_ts<?", (now - 2 * 86400, now - 2 * 86400))
        if purpose == RESET:
            # A new reset link invalidates every earlier unused one.
            conn.execute("UPDATE email_tokens SET used_at=? WHERE account_id=? AND purpose=? AND used_at IS NULL",
                (now, account_id, RESET))
        conn.execute("INSERT INTO email_tokens(token_hash,account_id,purpose,expires_at,created_ts) VALUES(?,?,?,?,?)",
            (accounts.token_hash(token), account_id, purpose, now + ttl, now))
    return token


def peek_token(token: str | None, purpose: str) -> int | None:
    """Account id for a live token without using it up."""
    if not token or len(token) > 128:
        return None
    with db.connect() as conn:
        row = conn.execute("""SELECT account_id FROM email_tokens WHERE token_hash=? AND purpose=?
            AND used_at IS NULL AND expires_at>?""", (accounts.token_hash(token), purpose, int(time.time()))).fetchone()
    return int(row["account_id"]) if row else None


def consume_token(conn, token: str | None, purpose: str) -> int | None:
    """Atomically mark a live token used and return its account id (single use)."""
    if not token or len(token) > 128:
        return None
    now = int(time.time())
    digest = accounts.token_hash(token)
    row = conn.execute("""SELECT account_id FROM email_tokens WHERE token_hash=? AND purpose=?
        AND used_at IS NULL AND expires_at>?""", (digest, purpose, now)).fetchone()
    if not row:
        return None
    cur = conn.execute("UPDATE email_tokens SET used_at=? WHERE token_hash=? AND used_at IS NULL", (now, digest))
    if getattr(cur, "rowcount", 1) == 0:
        return None
    return int(row["account_id"])


def _recent(account_id: int, purpose: str, now: int) -> list[int]:
    with db.connect() as conn:
        rows = conn.execute("""SELECT created_ts FROM email_tokens WHERE account_id=? AND purpose=? AND created_ts>?
            ORDER BY created_ts""", (account_id, purpose, now - 3600)).fetchall()
    return [int(r["created_ts"]) for r in rows]


def _wait_seconds(stamps: list[int], now: int, cooldown: int, per_hour: int) -> int:
    if stamps and now - stamps[-1] < cooldown:
        return cooldown - (now - stamps[-1])
    if len(stamps) >= per_hour:
        return max(1, stamps[-per_hour] + 3600 - now)
    return 0


# ---------------------------------------------------------------- flows

def send_verification(account: dict) -> bool:
    if not mailer.enabled():
        return False
    token = create_token(int(account["id"]), VERIFY, VERIFY_TTL)
    return mailer.send(verification_email(account, f"{mailer.base_url()}/verify-email?token={token}"))


def send_verification_safe(account: dict) -> None:
    try:
        send_verification(account)
    except Exception as exc:  # never break registration
        print(f"[CoTeach] mail: verification send failed ({type(exc).__name__})", flush=True)


def resend_verification(account: dict) -> dict:
    if not mailer.enabled():
        raise HTTPException(status_code=503, detail="mail_disabled")
    if _verified(account):
        return {"ok": True, "already_verified": True}
    now = int(time.time())
    wait = _wait_seconds(_recent(int(account["id"]), VERIFY, now), now, RESEND_COOLDOWN, RESEND_PER_HOUR)
    if wait:
        raise HTTPException(status_code=429, detail="verify_rate_limit", headers={"Retry-After": str(wait)})
    send_verification(account)
    return {"ok": True, "retry_after": RESEND_COOLDOWN}


def verify_email(token: str | None) -> bool:
    with db.connect() as conn:
        account_id = consume_token(conn, token, VERIFY)
        if account_id is None:
            return False
        conn.execute("UPDATE accounts SET email_verified=1 WHERE id=?", (account_id,))
    return True


def request_reset(email: str, ip: str) -> dict | None:
    """Returns the account to mail, or None. The HTTP answer is identical either way."""
    accounts.throttle(f"reset-ip:{ip}", 10)
    email = email.strip().lower()
    if not mailer.enabled():
        return None
    with db.connect() as conn:
        row = conn.execute("SELECT * FROM accounts WHERE email=?", (email,)).fetchone()
    if not row:
        return None
    account = dict(row)
    now = int(time.time())
    if _wait_seconds(_recent(int(account["id"]), RESET, now), now, RESET_COOLDOWN, RESET_PER_HOUR):
        return None
    return account


def send_reset(account: dict) -> None:
    try:
        token = create_token(int(account["id"]), RESET, RESET_TTL)
        mailer.send(reset_email(account, f"{mailer.base_url()}/reset-password?token={token}"))
    except Exception as exc:
        print(f"[CoTeach] mail: reset send failed ({type(exc).__name__})", flush=True)


def confirm_reset(payload: ResetConfirm, ip: str) -> None:
    accounts.throttle(f"reset-confirm:{ip}", 20)
    encoded = accounts.hash_password(payload.password)
    with db.connect() as conn:
        account_id = consume_token(conn, payload.token, RESET)
        if account_id is None:
            raise HTTPException(status_code=400, detail="reset_invalid")
        # The link proved ownership of the mailbox, so the address counts as verified too.
        conn.execute("UPDATE accounts SET password_hash=?, email_verified=1 WHERE id=?", (encoded, account_id))
        conn.execute("UPDATE email_tokens SET used_at=? WHERE account_id=? AND purpose=? AND used_at IS NULL",
            (int(time.time()), account_id, RESET))
        # Sign out everywhere: a stolen session must not survive a password reset.
        conn.execute("DELETE FROM account_sessions WHERE account_id=?", (account_id,))


def _verified(account: dict) -> bool:
    value = account.get("email_verified", 1)
    try:
        return bool(int(value)) if value is not None else False
    except (TypeError, ValueError):
        return bool(value)


def _ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


# ---------------------------------------------------------------- emails

def _email_html(title: str, greeting: str, lines: list[str], button: str, url: str, note: str, kk: str) -> str:
    e = html.escape
    paragraphs = "".join(
        f'<p style="margin:0 0 14px;font-size:15px;line-height:1.6;color:#223330;">{e(line)}</p>' for line in lines)
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title></head>
<body style="margin:0;padding:0;background:#FBFAF6;font-family:{FONT};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#FBFAF6;padding:32px 12px;">
<tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;">
<tr><td style="padding:0 4px 18px;font-size:22px;font-weight:700;letter-spacing:-0.5px;color:{BRAND_DARK};font-family:{FONT};">CoTeach</td></tr>
<tr><td style="background:#ffffff;border:1px solid #E5E8E2;border-radius:18px;padding:32px 28px;font-family:{FONT};">
<h1 style="margin:0 0 16px;font-size:24px;line-height:1.2;font-weight:650;letter-spacing:-0.5px;color:#223330;">{e(title)}</h1>
<p style="margin:0 0 14px;font-size:15px;line-height:1.6;color:#223330;">{e(greeting)}</p>
{paragraphs}
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:22px 0 22px;"><tr><td style="border-radius:10px;background:{BRAND};">
<a href="{e(url)}" style="display:inline-block;padding:13px 22px;font-size:15px;font-weight:600;color:#ffffff;text-decoration:none;border-radius:10px;font-family:{FONT};">{e(button)}</a>
</td></tr></table>
<p style="margin:0 0 14px;font-size:13px;line-height:1.6;color:#697572;">{e(note)}</p>
<p style="margin:0 0 18px;font-size:12px;line-height:1.6;color:#697572;word-break:break-all;">Если кнопка не открывается, скопируйте ссылку в браузер:<br><a href="{e(url)}" style="color:{BRAND};">{e(url)}</a></p>
<p style="margin:0;padding-top:14px;border-top:1px solid #E5E8E2;font-size:13px;line-height:1.6;color:#697572;">{e(kk)}</p>
</td></tr>
<tr><td style="padding:16px 4px 0;font-size:12px;line-height:1.6;color:#8a948f;font-family:{FONT};">CoTeach, ИИ-коуч для профессионального роста учителей.<br>Это автоматическое письмо, отвечать на него не нужно.</td></tr>
</table></td></tr></table></body></html>"""


def _email_text(title: str, greeting: str, lines: list[str], button: str, url: str, note: str, kk: str) -> str:
    body = "\n\n".join([greeting, *lines, f"{button}: {url}", note, kk])
    return f"{title}\n\n{body}\n\nCoTeach\nЭто автоматическое письмо, отвечать на него не нужно.\n"


def _name(account: dict) -> str:
    return (account.get("display_name") or "").strip() or "коллега"


def verification_email(account: dict, url: str) -> mailer.Message:
    parts = dict(
        title="Подтвердите почту",
        greeting=f"Здравствуйте, {_name(account)}!",
        lines=["Вы создали аккаунт в CoTeach. Подтвердите, пожалуйста, что это ваша почта: так мы сможем помочь, если вы забудете пароль."],
        button="Подтвердить почту", url=url,
        note="Ссылка действует 24 часа. Если вы не регистрировались в CoTeach, просто проигнорируйте это письмо.",
        kk="Поштаңызды растау үшін жоғарыдағы батырманы басыңыз. Сілтеме 24 сағат жарамды.",
    )
    return mailer.Message(to=account["email"], to_name=account.get("display_name"), subject="Подтвердите почту в CoTeach",
        html=_email_html(**parts), text=_email_text(**parts))


def reset_email(account: dict, url: str) -> mailer.Message:
    parts = dict(
        title="Восстановление пароля",
        greeting=f"Здравствуйте, {_name(account)}!",
        lines=["Мы получили запрос на смену пароля для вашего аккаунта CoTeach. Нажмите на кнопку и задайте новый пароль."],
        button="Задать новый пароль", url=url,
        note="Ссылка действует 1 час и срабатывает один раз. Если вы не запрашивали смену пароля, ничего делать не нужно: пароль останется прежним.",
        kk="Жаңа құпиясөз орнату үшін жоғарыдағы батырманы басыңыз. Сілтеме 1 сағат жарамды.",
    )
    return mailer.Message(to=account["email"], to_name=account.get("display_name"), subject="Восстановление пароля CoTeach",
        html=_email_html(**parts), text=_email_text(**parts))


# ---------------------------------------------------------------- pages

PAGE_COPY = {
    "ru": {
        "back": "Вернуться ко входу", "toApp": "Перейти в CoTeach", "login": "Войти",
        "forgotTitle": "Восстановление пароля",
        "forgotText": "Введите почту, которую указали при регистрации. Мы пришлём ссылку, по которой можно задать новый пароль.",
        "email": "Электронная почта", "send": "Отправить ссылку", "sending": "Отправляем…",
        "forgotDone": "Если такая почта зарегистрирована в CoTeach, мы отправили на неё письмо со ссылкой. Ссылка действует 1 час. Если письма нет, проверьте папку «Спам».",
        "mailOff": "Сейчас отправка писем на сайте не настроена, поэтому восстановить пароль по почте нельзя. Напишите администратору CoTeach, и он поможет вернуть доступ.",
        "resetTitle": "Новый пароль", "resetText": "Придумайте новый пароль для своего аккаунта.",
        "password": "Новый пароль", "password2": "Повторите пароль", "passwordHint": "От 8 до 128 символов",
        "save": "Сохранить пароль", "mismatch": "Пароли не совпадают.", "tooShort": "Пароль должен быть от 8 до 128 символов.",
        "resetDoneTitle": "Пароль изменён",
        "resetDone": "Готово! Мы завершили все прежние входы в аккаунт. Войдите с новым паролем.",
        "invalidTitle": "Ссылка недействительна",
        "resetInvalid": "Эта ссылка устарела или уже была использована. Запросите новую на странице восстановления пароля.",
        "newLink": "Запросить новую ссылку",
        "verifiedTitle": "Почта подтверждена",
        "verified": "Спасибо! Ваша почта подтверждена. Теперь при необходимости вы сможете восстановить пароль по почте.",
        "verifyInvalid": "Эта ссылка устарела или уже была использована. Если почта ещё не подтверждена, войдите в CoTeach и нажмите «Отправить ещё раз».",
        "rate": "Слишком много попыток. Подождите немного и попробуйте снова.", "network": "Не удалось связаться с сервером. Попробуйте ещё раз.",
    },
    "kk": {
        "back": "Кіру бетіне оралу", "toApp": "CoTeach-ке өту", "login": "Кіру",
        "forgotTitle": "Құпиясөзді қалпына келтіру",
        "forgotText": "Тіркелу кезінде көрсеткен поштаңызды енгізіңіз. Жаңа құпиясөз орнатуға арналған сілтеме жібереміз.",
        "email": "Электрондық пошта", "send": "Сілтеме жіберу", "sending": "Жіберілуде…",
        "forgotDone": "Егер бұл пошта CoTeach-те тіркелген болса, оған сілтемесі бар хат жібердік. Сілтеме 1 сағат жарамды. Хат келмесе, «Спам» қалтасын тексеріңіз.",
        "mailOff": "Қазір сайтта хат жіберу бапталмаған, сондықтан құпиясөзді пошта арқылы қалпына келтіру мүмкін емес. CoTeach әкімшісіне жазыңыз.",
        "resetTitle": "Жаңа құпиясөз", "resetText": "Аккаунтыңыз үшін жаңа құпиясөз ойлап табыңыз.",
        "password": "Жаңа құпиясөз", "password2": "Құпиясөзді қайталаңыз", "passwordHint": "8-ден 128 таңбаға дейін",
        "save": "Құпиясөзді сақтау", "mismatch": "Құпиясөздер сәйкес емес.", "tooShort": "Құпиясөз 8-ден 128 таңбаға дейін болуы керек.",
        "resetDoneTitle": "Құпиясөз өзгертілді",
        "resetDone": "Дайын! Аккаунттағы барлық бұрынғы кірулерді аяқтадық. Жаңа құпиясөзбен кіріңіз.",
        "invalidTitle": "Сілтеме жарамсыз",
        "resetInvalid": "Бұл сілтеменің мерзімі өтті немесе ол қолданылып қойған. Қалпына келтіру бетінде жаңасын сұраңыз.",
        "newLink": "Жаңа сілтеме сұрау",
        "verifiedTitle": "Пошта расталды",
        "verified": "Рахмет! Поштаңыз расталды. Енді қажет болса, құпиясөзді пошта арқылы қалпына келтіре аласыз.",
        "verifyInvalid": "Бұл сілтеменің мерзімі өтті немесе ол қолданылып қойған. Пошта әлі расталмаса, CoTeach-ке кіріп, «Қайта жіберу» батырмасын басыңыз.",
        "rate": "Әрекет тым көп. Біраз күтіп, қайталап көріңіз.", "network": "Сервермен байланыс болмады. Қайталап көріңіз.",
    },
    "en": {
        "back": "Back to sign in", "toApp": "Open CoTeach", "login": "Sign in",
        "forgotTitle": "Reset your password",
        "forgotText": "Enter the email you used to sign up. We will send a link to set a new password.",
        "email": "Email", "send": "Send link", "sending": "Sending…",
        "forgotDone": "If this email is registered with CoTeach, we have sent it a link. The link is valid for 1 hour. If you do not see the email, check your spam folder.",
        "mailOff": "Email is not set up on this site right now, so the password cannot be reset by email. Please contact the CoTeach administrator.",
        "resetTitle": "New password", "resetText": "Choose a new password for your account.",
        "password": "New password", "password2": "Repeat password", "passwordHint": "8 to 128 characters",
        "save": "Save password", "mismatch": "Passwords do not match.", "tooShort": "The password must be 8 to 128 characters.",
        "resetDoneTitle": "Password changed",
        "resetDone": "Done! We signed you out everywhere. Sign in with your new password.",
        "invalidTitle": "Link is not valid",
        "resetInvalid": "This link has expired or was already used. Request a new one on the password reset page.",
        "newLink": "Request a new link",
        "verifiedTitle": "Email confirmed",
        "verified": "Thank you! Your email is confirmed. You can now reset your password by email if you ever need to.",
        "verifyInvalid": "This link has expired or was already used. If your email is not confirmed yet, sign in to CoTeach and press “Send again”.",
        "rate": "Too many attempts. Please wait a little and try again.", "network": "Could not reach the server. Please try again.",
    },
}

PAGE_CSS = """
:root{--bg:#FBFAF6;--ink:#223330;--muted:#697572;--line:#E5E8E2;--teal:#0F766E;--teal-dark:#0B5A54;--gold:#b58b32}
*{box-sizing:border-box}html,body{margin:0;padding:0;background:var(--bg);color:var(--ink);font-family:"Inter","Segoe UI",system-ui,sans-serif;font-size:15px;line-height:1.5}
.wrap{min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:40px 18px}
.top{width:100%;max-width:460px;display:flex;justify-content:space-between;align-items:center;margin-bottom:22px}
.wordmark{color:var(--teal-dark);font-size:28px;font-weight:750;letter-spacing:-1.1px;text-decoration:none}
.langs{display:flex;gap:4px}.langs button{border:0;background:transparent;color:var(--muted);border-radius:20px;padding:6px 10px;font:inherit;font-size:12px;cursor:pointer}
.langs button.is-active{background:var(--teal);color:#fff}
.card{width:100%;max-width:460px;background:#fff;border:1px solid var(--line);border-radius:22px;padding:34px 32px}
.icon{width:54px;height:54px;border-radius:16px;display:grid;place-items:center;background:#dfeee8;color:var(--teal-dark);margin-bottom:20px}
.icon.warn{background:#fff3df;color:#9a5b00}.icon svg{width:26px;height:26px}
h1{font-size:26px;font-weight:650;line-height:1.1;letter-spacing:-0.03em;margin:0 0 10px}
p.lead{color:var(--muted);font-size:14px;margin:0 0 24px;line-height:1.65}
label{display:flex;flex-direction:column;gap:7px;font-size:12px;font-weight:600;margin-bottom:16px}
input{font:inherit;font-size:15px;padding:12px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--ink)}
input:focus{outline:3px solid #cfe5dd;border-color:var(--teal)}
small{font-size:11px;color:var(--muted);font-weight:400}
.btn{display:inline-flex;justify-content:center;align-items:center;width:100%;border:0;border-radius:10px;background:var(--teal);color:#fff;font:inherit;font-size:14px;font-weight:600;padding:13px 18px;min-height:46px;cursor:pointer;text-decoration:none}
.btn:hover{background:var(--teal-dark)}.btn:disabled{opacity:.6;cursor:wait}
.link{display:block;text-align:center;margin-top:18px;color:var(--teal);font-size:13px;font-weight:600;text-decoration:none}
.note{background:#f1f7f3;border:1px solid #d5e8de;color:#1d4d40;border-radius:12px;padding:14px 16px;font-size:14px;line-height:1.6;margin:0 0 6px}
.note.warn{background:#fff9e9;border-color:#ecd9a6;color:#6a4b00}
.error{color:#b42318;font-size:13px;margin:0 0 12px}.hidden{display:none!important}
"""

ICON_OK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>'
ICON_MAIL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>'
ICON_KEY = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5l3 3L22 7l-3-3"/></svg>'
ICON_WARN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/></svg>'

PAGE_JS = """
const COPY = %s;
let lang = localStorage.getItem("coteach.lang") || "ru"; if (!COPY[lang]) lang = "ru";
function t(k){return (COPY[lang]||COPY.ru)[k]||COPY.ru[k]||"";}
function applyCopy(){document.documentElement.lang=lang;document.querySelectorAll("[data-k]").forEach(el=>{el.textContent=t(el.dataset.k);});
document.querySelectorAll("[data-lang]").forEach(b=>b.classList.toggle("is-active",b.dataset.lang===lang));}
document.querySelectorAll("[data-lang]").forEach(b=>b.onclick=()=>{lang=b.dataset.lang;localStorage.setItem("coteach.lang",lang);applyCopy();});
async function post(url, body){return fetch(url,{method:"POST",headers:{"Content-Type":"application/json","X-CoTeach-Request":"1"},body:JSON.stringify(body)});}
applyCopy();
"""


def _page(title_key: str, body: str, script: str = "") -> HTMLResponse:
    copy = json.dumps(PAGE_COPY, ensure_ascii=False).replace("</", "<\\/")
    title = html.escape(PAGE_COPY["ru"][title_key])
    page = f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><meta name="robots" content="noindex">
<title>{title} · CoTeach</title><link rel="icon" href="/brand/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&display=swap" rel="stylesheet">
<style>{PAGE_CSS}</style></head>
<body><div class="wrap">
<div class="top"><a class="wordmark" href="/">🍎 CoTeach</a><div class="langs"><button type="button" data-lang="kk">Қаз</button><button type="button" data-lang="ru">Рус</button><button type="button" data-lang="en">Eng</button></div></div>
<main class="card">{body}</main></div>
<script>{PAGE_JS % copy}{script}</script></body></html>"""
    return HTMLResponse(page, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Robots-Tag": "noindex"})


def _status_page(ok: bool, title_key: str, text_key: str, link_href: str, link_key: str, icon: str | None = None) -> HTMLResponse:
    icon = icon or (ICON_OK if ok else ICON_WARN)
    body = f"""<div class="icon{'' if ok else ' warn'}">{icon}</div>
<h1 data-k="{title_key}">{html.escape(PAGE_COPY['ru'][title_key])}</h1>
<p class="lead" data-k="{text_key}">{html.escape(PAGE_COPY['ru'][text_key])}</p>
<a class="btn" href="{link_href}" data-k="{link_key}">{html.escape(PAGE_COPY['ru'][link_key])}</a>"""
    return _page(title_key, body)


def forgot_page() -> HTMLResponse:
    ru = PAGE_COPY["ru"]
    if not mailer.enabled():
        body = f"""<div class="icon warn">{ICON_MAIL}</div><h1 data-k="forgotTitle">{ru['forgotTitle']}</h1>
<p class="note warn" data-k="mailOff">{ru['mailOff']}</p><a class="link" href="/app" data-k="back">{ru['back']}</a>"""
        return _page("forgotTitle", body)
    body = f"""<div class="icon">{ICON_MAIL}</div><h1 data-k="forgotTitle">{ru['forgotTitle']}</h1>
<div id="step-form"><p class="lead" data-k="forgotText">{ru['forgotText']}</p>
<form id="forgot-form" novalidate><label><span data-k="email">{ru['email']}</span><input id="email" type="email" autocomplete="email" maxlength="254" required></label>
<p id="err" class="error hidden" role="alert"></p><button class="btn" id="submit" type="submit" data-k="send">{ru['send']}</button></form></div>
<p id="done" class="note hidden" role="status" data-k="forgotDone">{ru['forgotDone']}</p>
<a class="link" href="/app" data-k="back">{ru['back']}</a>"""
    script = """
const f=document.getElementById("forgot-form"),err=document.getElementById("err"),btn=document.getElementById("submit");
f.onsubmit=async e=>{e.preventDefault();err.classList.add("hidden");const email=document.getElementById("email");
if(!email.checkValidity()){email.reportValidity();return;}btn.disabled=true;btn.textContent=t("sending");
try{const r=await post("/api/auth/password-reset/request",{email:email.value.trim()});
if(r.status===429){err.textContent=t("rate");err.classList.remove("hidden");return;}
if(!r.ok&&r.status!==422)throw new Error();
document.getElementById("step-form").classList.add("hidden");document.getElementById("done").classList.remove("hidden");}
catch{err.textContent=t("network");err.classList.remove("hidden");}
finally{btn.disabled=false;btn.textContent=t("send");}};
"""
    return _page("forgotTitle", body, script)


def reset_page(token: str | None) -> HTMLResponse:
    if peek_token(token, RESET) is None:
        return _status_page(False, "invalidTitle", "resetInvalid", "/forgot-password", "newLink")
    ru = PAGE_COPY["ru"]
    body = f"""<div id="step-form"><div class="icon">{ICON_KEY}</div><h1 data-k="resetTitle">{ru['resetTitle']}</h1>
<p class="lead" data-k="resetText">{ru['resetText']}</p>
<form id="reset-form" novalidate>
<input type="text" name="username" autocomplete="username" class="hidden" aria-hidden="true" tabindex="-1">
<label><span data-k="password">{ru['password']}</span><input id="pw" type="password" autocomplete="new-password" minlength="8" maxlength="128" required><small data-k="passwordHint">{ru['passwordHint']}</small></label>
<label><span data-k="password2">{ru['password2']}</span><input id="pw2" type="password" autocomplete="new-password" minlength="8" maxlength="128" required></label>
<p id="err" class="error hidden" role="alert"></p><button class="btn" id="submit" type="submit" data-k="save">{ru['save']}</button></form></div>
<div id="done" class="hidden"><div class="icon">{ICON_OK}</div><h1 data-k="resetDoneTitle">{ru['resetDoneTitle']}</h1>
<p class="lead" data-k="resetDone">{ru['resetDone']}</p><a class="btn" href="/app" data-k="login">{ru['login']}</a></div>"""
    script = """
const token=new URLSearchParams(location.search).get("token")||"";history.replaceState(null,"","/reset-password");
const f=document.getElementById("reset-form"),err=document.getElementById("err"),btn=document.getElementById("submit");
function fail(k){err.textContent=t(k);err.classList.remove("hidden");}
f.onsubmit=async e=>{e.preventDefault();err.classList.add("hidden");const a=document.getElementById("pw").value,b=document.getElementById("pw2").value;
if(a.length<8||a.length>128)return fail("tooShort");if(a!==b)return fail("mismatch");btn.disabled=true;
try{const r=await post("/api/auth/password-reset/confirm",{token,password:a});const d=await r.json().catch(()=>({}));
if(r.status===429)return fail("rate");if(d.detail==="reset_invalid")return fail("resetInvalid");if(!r.ok)return fail(r.status===422?"tooShort":"network");
localStorage.removeItem("coteach.accountId");document.getElementById("step-form").classList.add("hidden");document.getElementById("done").classList.remove("hidden");}
catch{fail("network");}finally{btn.disabled=false;}};
"""
    return _page("resetTitle", body, script)


# ---------------------------------------------------------------- routes

def install(app) -> None:
    init_db()
    mailer.log_status()

    @app.post("/api/auth/verify/resend")
    def resend(request: Request):
        return resend_verification(accounts.current(request))

    @app.post("/api/auth/password-reset/request")
    async def password_reset_request(payload: ResetRequest, request: Request, background: BackgroundTasks):
        account = await run_in_threadpool(request_reset, payload.email, _ip(request))
        if account is not None:
            # Sent after the response so timing does not reveal whether the address exists.
            background.add_task(send_reset, account)
        return {"ok": True, "mail_enabled": mailer.enabled()}

    @app.post("/api/auth/password-reset/confirm")
    async def password_reset_confirm(payload: ResetConfirm, request: Request):
        await run_in_threadpool(confirm_reset, payload, _ip(request))
        response = JSONResponse({"ok": True})
        response.delete_cookie(accounts.COOKIE, path="/", secure=accounts.secure_cookie(request), httponly=True, samesite="lax")
        return response

    @app.get("/verify-email")
    def verify_email_page(token: str = ""):
        if verify_email(token):
            return _status_page(True, "verifiedTitle", "verified", "/app", "toApp")
        return _status_page(False, "invalidTitle", "verifyInvalid", "/app", "toApp")

    @app.get("/forgot-password")
    def forgot_password_page():
        return forgot_page()

    @app.get("/reset-password")
    def reset_password_page(token: str = ""):
        return reset_page(token)
