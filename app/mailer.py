"""Transactional mail behind a tiny interface.

Render free instances block outbound SMTP, so the default backend talks to the
Brevo HTTP API. Another provider only needs a class with the same `send`
signature; `set_backend` swaps it (tests use it to capture mail offline).
"""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import Protocol

log = logging.getLogger("coteach.mail")

BREVO_URL = "https://api.brevo.com/v3/smtp/email"
DEFAULT_BASE_URL = "https://coteach-84g6.onrender.com"


@dataclass(frozen=True)
class Message:
    to: str
    subject: str
    html: str
    text: str
    to_name: str | None = None


class Backend(Protocol):
    def send(self, message: Message) -> bool: ...


class BrevoBackend:
    def __init__(self, api_key: str, sender: str, sender_name: str) -> None:
        self.api_key = api_key
        self.sender = sender
        self.sender_name = sender_name

    def send(self, message: Message) -> bool:
        import httpx

        recipient = {"email": message.to}
        if message.to_name:
            recipient["name"] = message.to_name
        payload = {
            "sender": {"email": self.sender, "name": self.sender_name},
            "to": [recipient],
            "subject": message.subject,
            "htmlContent": message.html,
            "textContent": message.text,
        }
        try:
            response = httpx.post(
                BREVO_URL, json=payload, timeout=10,
                headers={"api-key": self.api_key, "accept": "application/json"},
            )
        except httpx.HTTPError as exc:
            log.warning("mail: Brevo request failed (%s)", type(exc).__name__)
            return False
        if response.status_code >= 300:
            # Never log the key or the message body; status and Brevo's error code are enough.
            code = ""
            try:
                code = str(response.json().get("code", ""))
            except ValueError:
                pass
            log.warning("mail: Brevo returned %s %s", response.status_code, code)
            return False
        return True


_override: Backend | None = None


def set_backend(backend: Backend | None) -> None:
    """Install a custom backend (another provider or a test double). None restores env config."""
    global _override
    _override = backend


def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def backend() -> Backend | None:
    if _override is not None:
        return _override
    key, sender = _env("BREVO_API_KEY"), _env("MAIL_FROM")
    if not key or not sender:
        return None
    return BrevoBackend(key, sender, _env("MAIL_FROM_NAME", "CoTeach"))


def enabled() -> bool:
    return backend() is not None


def base_url() -> str:
    return _env("PUBLIC_BASE_URL", DEFAULT_BASE_URL).rstrip("/")


def send(message: Message) -> bool:
    active = backend()
    if active is None:
        return False
    try:
        return bool(active.send(message))
    except Exception as exc:  # mail must never break auth flows
        log.warning("mail: send failed (%s)", type(exc).__name__)
        return False


def log_status() -> None:
    if enabled():
        print("[CoTeach] mail: enabled, email verification and password reset are active", flush=True)
    else:
        print("[CoTeach] mail: disabled, set BREVO_API_KEY and MAIL_FROM to enable email verification and password reset", flush=True)
