"""LLM coaching layer: Gemini (default) or OpenAI, plus deterministic mock mode."""

from __future__ import annotations

import json
import logging
import os
import re
import time
from contextvars import ContextVar
from pathlib import Path
from typing import Any, Callable, TypeVar

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import ValidationError

from .schemas import CRITERION_IDS, CRITERION_LABELS, RUBRIC_CRITERIA, Feedback
from .profile import format_coach_context
from .progress_note import build_progress_note
from .rubric import MIN_SCORED_CRITERIA, RUBRIC_VERSION, prompt_rubric_block

T = TypeVar("T")

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MAX_MATERIAL_CHARS = 18000
MAX_OUTPUT_TOKENS = 16384
# gemini-2.5-flash is retired for new AI Studio keys (404). gemini-3.5-flash
# is a current Flash model that works with the official Gemini API. When it is
# overloaded (503 / high demand), we fall back to models that were verified to
# answer: gemini-3-flash-preview, then gemini-3.5-flash-lite. gemini-3.8-flash
# is not in the default chain (it timed out under the same load check).
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash"
DEFAULT_GEMINI_FALLBACK_MODELS = (
    "gemini-3-flash-preview",
    "gemini-3.5-flash-lite",
)
# Two attempts on the current model, then the next one. 503s fail quickly, so
# worst-case wait stays well under ~90s on Render (unlike 4 stacked retries).
GEMINI_ATTEMPTS_PER_MODEL = 2
GEMINI_RETRY_BACKOFF_SECONDS = 2

logger = logging.getLogger(__name__)
_last_gemini_model: ContextVar[str | None] = ContextVar("coteach_last_gemini_model", default=None)

LANGUAGE_NAMES = {"kk": "Kazakh", "ru": "Russian", "en": "English"}


def provider_name() -> str:
    return (os.getenv("LLM_PROVIDER") or "gemini").strip().lower()


def api_key() -> str:
    if provider_name() == "openai":
        return (os.getenv("OPENAI_API_KEY") or "").strip()
    return (os.getenv("GEMINI_API_KEY") or "").strip()


def is_demo_mode() -> bool:
    return not bool(api_key())


def model_name() -> str:
    # LLM_MODEL is the historical env var (already set on Render). GEMINI_MODEL
    # is an alias so either name works.
    explicit = (os.getenv("LLM_MODEL") or os.getenv("GEMINI_MODEL") or "").strip()
    if explicit:
        return explicit
    if provider_name() == "openai":
        return (os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip() or "gpt-4o-mini"
    return DEFAULT_GEMINI_MODEL


def last_model_used() -> str | None:
    """The Gemini model that last returned a successful response in this task."""
    return _last_gemini_model.get()


def gemini_model_chain(primary: str | None = None) -> list[str]:
    """Primary model first, then unique fallbacks.

    If GEMINI_FALLBACK_MODELS is unset, use DEFAULT_GEMINI_FALLBACK_MODELS.
    If it is set (including empty), use that comma-separated list as-is so
    fallbacks can be overridden or disabled in Render.
    """
    head = (primary or model_name()).strip() or DEFAULT_GEMINI_MODEL
    raw = os.getenv("GEMINI_FALLBACK_MODELS")
    if raw is None:
        fallbacks = list(DEFAULT_GEMINI_FALLBACK_MODELS)
    else:
        fallbacks = [item.strip() for item in raw.split(",") if item.strip()]
    chain: list[str] = []
    preferred = _last_gemini_model.get()
    for name in (preferred, head, *fallbacks):
        if name and name not in chain:
            chain.append(name)
    return chain


def config_public() -> dict[str, Any]:
    return {
        "demo_mode": is_demo_mode(),
        "provider": provider_name(),
        "model": model_name(),
    }


def get_client() -> OpenAI:
    key = api_key()
    if provider_name() == "openai":
        return OpenAI(api_key=key, timeout=120.0)
    return OpenAI(api_key=key, base_url=GEMINI_BASE_URL, timeout=120.0)


def analyze_material(
    *,
    teacher_name: str,
    language: str,
    subject: str,
    grade: str,
    material_type: str,
    text: str,
    history: list[dict[str, Any]],
    teaching_context: str | None = None,
    experience_years: str | None = None,
    primary_subject: str | None = None,
    growth_goal: str | None = None,
) -> Feedback:
    """Score one lesson. Prior scores are never sent to the model (no anchoring).

    `history` (most recent first) is only used for (a) text-only coaching
    continuity in the prompt and (b) the deterministic progress note built in
    code after scoring.
    """
    if is_demo_mode():
        feedback = localize_labels(_mock_feedback(language, text, history, material_type, growth_goal), language)
    else:
        messages = _build_messages(
            teacher_name=teacher_name,
            language=language,
            subject=subject,
            grade=grade,
            material_type=material_type,
            text=text,
            history=history,
            teaching_context=teaching_context,
            experience_years=experience_years,
            primary_subject=primary_subject,
            growth_goal=growth_goal,
        )
        feedback = complete_validated(messages, _parse_feedback, response_schema=FEEDBACK_RESPONSE_SCHEMA)
        feedback = localize_labels(feedback, language)
        used = last_model_used()
        if used:
            feedback.model_used = used
    feedback.rubric_version = RUBRIC_VERSION
    feedback.progress_note = build_progress_note(feedback, history, language, material_type)
    return feedback


PARSE_ERROR_MESSAGES = {
    "ru": "Не удалось получить разбор урока. Попробуйте ещё раз — обычно это проходит со второй попытки.",
    "kk": "Сабақ талдауын алу мүмкін болмады. Қайта көріңіз — әдетте екінші ретте жұмыс істейді.",
    "en": "The lesson analysis could not be completed. Please try again — it usually works on a second attempt.",
}
QUOTA_ERROR_MESSAGES = {
    "ru": "Дневной лимит бесплатного Gemini API исчерпан. Он автоматически обновится в течение 24 часов.",
    "kk": "Gemini API тегін күнделікті лимиті таусылды. Ол 24 сағат ішінде автоматты түрде жаңарады.",
    "en": "The free Gemini API daily request limit has been reached. It resets automatically within 24 hours.",
}
GENERIC_ERROR_MESSAGES = {
    "ru": "Сервис разбора временно недоступен. Подождите минуту и попробуйте ещё раз.",
    "kk": "Талдау қызметі уақытша қолжетімсіз. Бір минут күтіп, қайта көріңіз.",
    "en": "The coaching service is temporarily unavailable. Please wait a minute and try again.",
}
KEY_ERROR_MESSAGES = {
    "ru": "Языковая модель отклонила ключ API. Проверьте настройки GEMINI_API_KEY.",
    "kk": "Тіл моделі API кілтін қабылдамады. GEMINI_API_KEY параметрлерін тексеріңіз.",
    "en": "The language model rejected the API key. Check GEMINI_API_KEY or OPENAI_API_KEY.",
}
OVERLOAD_ERROR_MESSAGES = {
    "ru": "Модель сейчас перегружена или не ответила вовремя. Подождите минуту и попробуйте ещё раз.",
    "kk": "Модель қазір шамадан тыс жүктелген немесе уақытында жауап бермеді. Бір минут күтіп, қайта көріңіз.",
    "en": "The model is overloaded or timed out. Please wait a minute and try again.",
}

# Constrains Gemini JSON mode to the coaching feedback shape when feasible.
# Kept shallow (max depth 3) to stay within Gemini response-schema limits.
_STR = {"type": "string"}
_STR_LIST = {"type": "array", "items": {"type": "string"}}
FEEDBACK_RESPONSE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "analysis_scope": {
            "type": "object",
            "properties": {"source": _STR, "visible": _STR_LIST, "not_visible": _STR_LIST},
            "required": ["source", "visible", "not_visible"],
        },
        "summary": _STR,
        "rubric": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "enum": list(CRITERION_IDS)},
                    "status": {"type": "string", "enum": ["scored", "insufficient_data"]},
                    "score": {"type": "integer", "nullable": True},
                    "evidence": _STR,
                    "reason": _STR,
                },
                "required": ["id", "status", "evidence"],
            },
        },
        "strengths": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"text": _STR, "evidence": _STR},
                "required": ["text"],
            },
        },
        "improvements": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": _STR,
                    "priority": {"type": "string", "enum": ["high", "medium", "low"]},
                    "evidence": _STR,
                },
                "required": ["text", "priority"],
            },
        },
        "main_focus": {
            "type": "object",
            "properties": {
                "criterion": {"type": "string", "enum": list(CRITERION_IDS)},
                "why": _STR,
                "evidence": _STR,
                "goal_link": _STR,
            },
            "required": ["criterion", "why", "evidence"],
        },
        "micro_action": {
            "type": "object",
            "properties": {"when": _STR, "teacher_says_or_does": _STR, "students_do": _STR},
            "required": ["when", "teacher_says_or_does", "students_do"],
        },
        "rehearsal": _STR,
        "success_check": {
            "type": "object",
            "properties": {"teacher_action_check": _STR, "student_evidence_check": _STR},
            "required": ["teacher_action_check", "student_evidence_check"],
        },
        "next_attempt": _STR,
        "development_plan": {
            "type": "object",
            "properties": {
                "week1": {
                    "type": "object",
                    "properties": {"focus": _STR, "actions": _STR_LIST},
                    "required": ["focus", "actions"],
                },
                "week2": {
                    "type": "object",
                    "properties": {"focus": _STR, "actions": _STR_LIST},
                    "required": ["focus", "actions"],
                },
            },
            "required": ["week1", "week2"],
        },
    },
    "required": [
        "analysis_scope",
        "summary",
        "rubric",
        "strengths",
        "improvements",
        "main_focus",
        "micro_action",
        "rehearsal",
        "success_check",
        "next_attempt",
        "development_plan",
    ],
}


def complete_text(messages: list[dict[str, str]]) -> str:
    """Plain-text completion for follow-up coaching chat (no JSON schema)."""
    raw, _truncated = _complete(messages, use_json_format=False, response_schema=None)
    text = (raw or "").strip()
    if not text:
        raise ValueError("Model returned an empty response.")
    return text


def complete_validated(
    messages: list[dict[str, str]],
    parse: Callable[[str], T],
    response_schema: Any | None = None,
) -> T:
    """Call the LLM in JSON mode, repair/validate, and retry once if needed."""
    raw, truncated = _complete(
        messages, use_json_format=True, response_schema=response_schema
    )
    try:
        if truncated:
            raise ValueError("Model output was truncated.")
        return parse(raw)
    except (ValueError, ValidationError, json.JSONDecodeError) as first_error:
        repair = messages + [
            {"role": "assistant", "content": raw[:8000]},
            {
                "role": "user",
                "content": (
                    "Your previous reply was not valid JSON matching the required schema"
                    + (" and may have been cut off" if truncated else "")
                    + ". "
                    "Return ONLY a single complete valid JSON object. "
                    "Keep quotes and evidence short. No markdown, no commentary."
                ),
            },
        ]
        raw, truncated = _complete(
            repair, use_json_format=True, response_schema=response_schema
        )
        try:
            if truncated:
                raise ValueError("Model output was truncated.")
            return parse(raw)
        except (ValueError, ValidationError, json.JSONDecodeError) as exc:
            raise RuntimeError(PARSE_ERROR_MESSAGES["ru"]) from exc


def public_llm_error(exc: Exception, language: str = "ru") -> str:
    """User-facing error text. Never includes raw parser or provider internals."""
    lang = language if language in PARSE_ERROR_MESSAGES else "ru"
    message = str(exc)
    lowered = message.lower()
    if message in PARSE_ERROR_MESSAGES.values():
        return PARSE_ERROR_MESSAGES[lang]
    if "api key" in lowered or "api_key" in lowered:
        return KEY_ERROR_MESSAGES[lang]
    if _is_parse_error(exc):
        return PARSE_ERROR_MESSAGES[lang]
    if "daily request limit" in lowered or "per day" in lowered or "perday" in lowered:
        return QUOTA_ERROR_MESSAGES[lang]
    if _is_overload_error(exc, lowered):
        return OVERLOAD_ERROR_MESSAGES[lang]
    return GENERIC_ERROR_MESSAGES[lang]


def _is_overload_error(exc: Exception, lowered: str | None = None) -> bool:
    """503/overload/timeout-style failures that should show a retry message."""
    text = (lowered if lowered is not None else str(exc)).lower()
    status = _http_status(exc)
    if status in {408, 502, 503, 504, 529}:
        return True
    if status == 429:
        return True
    tokens = (
        "timeout",
        "timed out",
        "time-out",
        "deadline exceeded",
        "overloaded",
        "high demand",
        "temporarily unavailable",
        "try again later",
        "resource exhausted",
        "service unavailable",
        "gateway time",
    )
    return any(token in text for token in tokens)


def _is_parse_error(exc: Exception) -> bool:
    if isinstance(exc, (json.JSONDecodeError, ValidationError)):
        return True
    msg = str(exc).lower()
    tokens = (
        "expecting",
        "delimiter",
        "unterminated",
        "not valid json",
        "model output",
        "json object",
        "jsondecode",
        "validation error",
        "truncated",
        "empty model",
    )
    return any(token in msg for token in tokens)


def localize_labels(feedback, language: str):
    lang = language if language in {"kk", "ru", "en"} else "en"
    for item in feedback.rubric:
        item.label = CRITERION_LABELS[item.id][lang]
    return feedback


def _complete(
    messages: list[dict[str, str]],
    use_json_format: bool,
    response_schema: Any | None = None,
) -> tuple[str, bool]:
    if provider_name() != "openai":
        try:
            return _complete_gemini(
                messages,
                use_json_format=use_json_format,
                response_schema=response_schema,
            )
        except Exception as exc:
            if _is_missing_genai(exc):
                return _complete_openai(messages, use_json_format=use_json_format)
            raise
    return _complete_openai(messages, use_json_format=use_json_format)


def _is_missing_genai(exc: Exception) -> bool:
    return isinstance(exc, ImportError) or "google.genai" in str(exc).lower()


def _complete_openai(messages: list[dict[str, str]], use_json_format: bool) -> tuple[str, bool]:
    client = get_client()
    kwargs: dict[str, Any] = {
        "model": model_name(),
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": MAX_OUTPUT_TOKENS,
    }
    if use_json_format:
        kwargs["response_format"] = {"type": "json_object"}
    last_error: Exception | None = None
    response = None
    for attempt in range(4):
        try:
            response = client.chat.completions.create(**kwargs)
            last_error = None
            break
        except Exception as exc:
            last_error = exc
            if use_json_format and _is_format_unsupported(exc):
                return _complete_openai(messages, use_json_format=False)
            if _is_transient(exc) and attempt < 3:
                import time as _time
                _time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError(_friendly_llm_error(exc)) from exc
    if last_error is not None or response is None:
        raise RuntimeError(_friendly_llm_error(last_error or RuntimeError("Empty response")))
    choice = response.choices[0]
    message = choice.message
    content = message.content
    if not content and getattr(message, "refusal", None):
        raise ValueError(f"Model refused to respond: {message.refusal}")
    if not content:
        raise ValueError("Model returned an empty response.")
    finish = str(getattr(choice, "finish_reason", "") or "")
    truncated = finish.lower() in {"length", "max_tokens"}
    return content, truncated


def _complete_gemini(
    messages: list[dict[str, str]],
    use_json_format: bool,
    response_schema: Any | None = None,
) -> tuple[str, bool]:
    from google import genai
    from google.genai import types

    system, contents = _gemini_contents(messages)
    client = genai.Client(
        api_key=api_key(),
        http_options=types.HttpOptions(timeout=180_000),
    )

    def call(model: str) -> tuple[str, bool]:
        config_kwargs: dict[str, Any] = {
            "temperature": 0.3,
            "max_output_tokens": MAX_OUTPUT_TOKENS,
            "system_instruction": system or None,
        }
        thinking = _gemini_thinking_config(model, types)
        if thinking is not None:
            config_kwargs["thinking_config"] = thinking
        json_mode = use_json_format
        if json_mode:
            config_kwargs["response_mime_type"] = "application/json"
            if response_schema is not None:
                config_kwargs["response_schema"] = response_schema
        dropped_schema = False
        dropped_thinking = False
        while True:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(**config_kwargs),
                )
                break
            except Exception as exc:
                if (
                    json_mode
                    and not dropped_schema
                    and "response_schema" in config_kwargs
                    and _is_format_unsupported(exc)
                ):
                    config_kwargs.pop("response_schema", None)
                    dropped_schema = True
                    continue
                if (
                    not dropped_thinking
                    and "thinking_config" in config_kwargs
                    and _is_format_unsupported(exc)
                ):
                    config_kwargs.pop("thinking_config", None)
                    dropped_thinking = True
                    continue
                if json_mode and _is_format_unsupported(exc):
                    json_mode = False
                    config_kwargs.pop("response_mime_type", None)
                    config_kwargs.pop("response_schema", None)
                    continue
                raise
        text = ""
        try:
            text = (response.text or "").strip()
        except Exception:
            text = ""
        if not text:
            raise ValueError("Model returned an empty response.")
        return text, _gemini_truncated(response)

    return run_with_gemini_fallback(call)


def _gemini_contents(messages: list[dict[str, str]]) -> tuple[str, list[dict[str, Any]]]:
    system_parts = [m["content"] for m in messages if m.get("role") == "system"]
    system = "\n\n".join(part for part in system_parts if part)
    contents: list[dict[str, Any]] = []
    for message in messages:
        role = message.get("role") or "user"
        if role == "system":
            continue
        gemini_role = "user" if role == "user" else "model"
        contents.append({"role": gemini_role, "parts": [{"text": message.get("content") or ""}]})
    if not contents:
        contents.append({"role": "user", "parts": [{"text": ""}]})
    return system, contents


def _gemini_thinking_config(model: str, types: Any) -> Any | None:
    name = (model or "").lower()
    try:
        if "gemini-3" in name or name.startswith("gemini-4"):
            return types.ThinkingConfig(thinking_level="LOW")
        return types.ThinkingConfig(thinking_budget=256)
    except Exception:
        return None


def _gemini_truncated(response: Any) -> bool:
    try:
        candidates = getattr(response, "candidates", None) or []
        if not candidates:
            return False
        reason = str(getattr(candidates[0], "finish_reason", "") or "")
        return "MAX_TOKEN" in reason.upper()
    except Exception:
        return False


def _friendly_llm_error(exc: Exception) -> str:
    """Surface a safe, key-free message from a provider error."""
    status = _http_status(exc)
    body = ""
    response = getattr(exc, "response", None)
    if response is not None:
        try:
            body = response.text or ""
        except Exception:
            body = ""
    message = body or str(exc)
    if _is_html_error(exc):
        message = "The language model service returned a temporary error page. Please try again in a minute."
    # Never include credentials if a library leaked them.
    import re as _re
    message = _re.sub(r"AIza[0-9A-Za-z_-]{8,}", "[REDACTED]", message)
    message = _re.sub(r"(key=)[^&\s]+", r"\1[REDACTED]", message, flags=_re.I)
    # Prefer the provider's JSON error message when present.
    try:
        try:
            parsed = json.loads(message)
        except json.JSONDecodeError:
            parsed = json.loads(message[message.find("{"):] if "{" in message else message)
        if isinstance(parsed, list) and parsed:
            parsed = parsed[0]
        if isinstance(parsed, dict):
            err = parsed.get("error") or parsed
            if isinstance(err, dict) and err.get("message"):
                message = str(err["message"])
    except Exception:
        pass
    if _is_daily_quota(exc):
        message = QUOTA_ERROR_MESSAGES["en"]
    prefix = f"HTTP {status}: " if status else ""
    return (prefix + message).strip()[:800]


def run_with_gemini_fallback(
    fn: Callable[[str], T],
    *,
    models: list[str] | None = None,
) -> T:
    """Call `fn(model)` walking the Gemini model chain.

    Policy:
    - Transient errors (503/500/502/504, high demand, per-minute 429, timeouts):
      retry the same model once (2 attempts, short backoff), then the next model.
    - 404 / model not found / no longer available: skip immediately to the next
      model (no retry).
    - Daily quota (429 + per-day language): stop the chain. The same API key is
      likely exhausted project-wide, so walking every fallback would only delay
      the friendly quota message and can burn leftover per-model budget.
    - Auth errors (invalid key, 401, non-HTML 403): no retry and no fallback.
    - Other errors: raise immediately without walking the chain.
    Friendly user-facing errors are raised only after the policy above finishes.
    """
    chain = models or gemini_model_chain()
    last_error: Exception | None = None
    for model in chain:
        for attempt in range(GEMINI_ATTEMPTS_PER_MODEL):
            try:
                result = fn(model)
            except Exception as exc:
                last_error = exc
                if _is_auth_error(exc) or _is_daily_quota(exc):
                    logger.warning(
                        "Gemini model %s failed with a non-fallback error (%s)",
                        model,
                        _error_label(exc),
                    )
                    raise RuntimeError(_friendly_llm_error(exc)) from exc
                if _is_model_missing(exc):
                    logger.warning("Gemini model %s is unavailable; trying the next model", model)
                    break
                if _is_transient(exc) and attempt < GEMINI_ATTEMPTS_PER_MODEL - 1:
                    logger.warning(
                        "Gemini model %s transient error (%s); retrying",
                        model,
                        _error_label(exc),
                    )
                    _sleep(GEMINI_RETRY_BACKOFF_SECONDS * (attempt + 1))
                    continue
                if _is_transient(exc):
                    logger.warning(
                        "Gemini model %s still failing (%s); trying the next model",
                        model,
                        _error_label(exc),
                    )
                    break
                raise RuntimeError(_friendly_llm_error(exc)) from exc
            else:
                _last_gemini_model.set(model)
                logger.info("Gemini request succeeded with model=%s", model)
                return result
    raise RuntimeError(_friendly_llm_error(last_error or RuntimeError("Empty response")))


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


def _error_label(exc: Exception) -> str:
    status = _http_status(exc)
    kind = "quota" if _is_daily_quota(exc) else (
        "auth" if _is_auth_error(exc) else (
            "missing" if _is_model_missing(exc) else (
                "transient" if _is_transient(exc) else "error"
            )
        )
    )
    return f"{kind}/{status or 'n/a'}"


def _http_status(exc: Exception) -> int | None:
    for value in (
        getattr(exc, "status_code", None),
        getattr(exc, "code", None),
        getattr(getattr(exc, "response", None), "status_code", None),
        getattr(getattr(exc, "response", None), "status", None),
    ):
        if value is None or isinstance(value, bool):
            continue
        try:
            return int(value)
        except (TypeError, ValueError):
            continue
    return None


def _is_daily_quota(exc: Exception) -> bool:
    text = (_response_text(exc) or str(exc)).lower()
    return _http_status(exc) == 429 and ("per day" in text or "perday" in text)


def _is_auth_error(exc: Exception) -> bool:
    if _is_html_error(exc) and _http_status(exc) == 403:
        return False  # Google's edge HTML 403 is treated as transient.
    status = _http_status(exc)
    text = (_response_text(exc) or str(exc)).lower()
    if status in {401, 403}:
        return True
    tokens = (
        "api key not valid",
        "invalid api key",
        "invalid_api_key",
        "api_key_invalid",
        "unauthorized",
        "permission denied",
        "provided api key",
    )
    return any(token in text for token in tokens)


def _is_model_missing(exc: Exception) -> bool:
    status = _http_status(exc)
    text = (_response_text(exc) or str(exc)).lower()
    if status == 404:
        return True
    tokens = (
        "model not found",
        "is not found",
        "not found for api",
        "no longer available",
        "is not available",
        "not supported for generatecontent",
        "not supported for use",
    )
    if not any(token in text for token in tokens):
        return False
    # Keep format/config errors on the same model; they are not a missing model.
    return not _is_format_unsupported(exc)


def _response_text(exc: Exception) -> str:
    response = getattr(exc, "response", None)
    try:
        return (response.text or "") if response is not None else ""
    except Exception:
        return ""


def _is_html_error(exc: Exception) -> bool:
    body = _response_text(exc).lstrip().lower()
    return body.startswith("<!doctype html") or body.startswith("<html")


def _is_transient(exc: Exception) -> bool:
    if _is_daily_quota(exc) or _is_auth_error(exc) or _is_model_missing(exc):
        return False
    status = _http_status(exc)
    if status in {429, 500, 502, 503, 504}:
        return True
    # Google's edge occasionally answers with an HTML 403 page; a retry succeeds.
    if status == 403 and _is_html_error(exc):
        return True
    msg = (_response_text(exc) or str(exc)).lower()
    timeout_tokens = ("timeout", "timed out", "deadline exceeded", "deadline_exceeded")
    if any(token in msg for token in timeout_tokens) or isinstance(exc, TimeoutError):
        return True
    return "high demand" in msg or "unavailable" in msg or "try again later" in msg or "429" in msg


def _is_format_unsupported(exc: Exception) -> bool:
    msg = str(exc).lower()
    tokens = (
        "response_format",
        "response_mime_type",
        "response_schema",
        "thinking_config",
        "thinking_level",
        "thinking_budget",
        "json_object",
        "unknown field",
        "not supported",
        "unsupported",
        "invalid argument",
        "invalid_request",
        "invalid argument",
    )
    auth_tokens = ("api key", "unauthorized", "permission", "401", "403", "invalid_api_key")
    if any(token in msg for token in auth_tokens) and not any(
        token in msg for token in ("response_format", "response_mime", "thinking_")
    ):
        return False
    return any(token in msg for token in tokens)


def _parse_feedback(raw: str) -> Feedback:
    payload = extract_json_object(raw)
    data = json.loads(payload)
    if isinstance(data, dict) and "feedback" in data and isinstance(data["feedback"], dict):
        data = data["feedback"]
    return Feedback.model_validate(data)


def extract_json_object(text: str) -> str:
    """Return a valid JSON object string, repairing common model mistakes."""
    text = _strip_code_fences(text)
    if not text:
        raise ValueError("Empty model output.")
    parsed = _loads_json_object(text)
    if parsed is not None:
        return json.dumps(parsed, ensure_ascii=False)
    start = text.find("{")
    if start != -1:
        try:
            obj, _end = json.JSONDecoder().raw_decode(text[start:])
            if isinstance(obj, dict):
                return json.dumps(obj, ensure_ascii=False)
        except json.JSONDecodeError:
            pass
    candidate = text[start:] if start != -1 else text
    try:
        from json_repair import repair_json

        repaired = repair_json(candidate, return_objects=False, ensure_ascii=False)
        parsed = _loads_json_object(str(repaired))
        if parsed is not None:
            return json.dumps(parsed, ensure_ascii=False)
    except Exception:
        pass
    raise ValueError("Model output was not valid JSON.")


def _strip_code_fences(text: str) -> str:
    text = (text or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```\s*$", "", text)
    return text.strip()


def _loads_json_object(text: str) -> dict[str, Any] | None:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    if isinstance(data, list) and data and isinstance(data[0], dict):
        data = data[0]
    return data if isinstance(data, dict) else None


def _build_messages(
    *,
    teacher_name: str,
    language: str,
    subject: str,
    grade: str,
    material_type: str,
    text: str,
    history: list[dict[str, Any]],
    teaching_context: str | None = None,
    experience_years: str | None = None,
    primary_subject: str | None = None,
    growth_goal: str | None = None,
) -> list[dict[str, str]]:
    lang_name = LANGUAGE_NAMES.get(language, "English")
    material = text.strip()
    if len(material) > MAX_MATERIAL_CHARS:
        material = material[:MAX_MATERIAL_CHARS] + "\n[...truncated...]"

    system = (
        "You are an experienced, supportive instructional coach for teachers in "
        "schools, universities, and online courses in Kazakhstan and beyond. "
        "You give structured, evidence-based feedback using a fixed rubric with "
        "behavioural descriptors. When the teacher works in a "
        "school, align loosely with the updated curriculum content "
        "(жаңартылған білім мазмұны) and criteria-based assessment "
        "(критериалды бағалау / критериальное оценивание). "
        "For university instructors, emphasise academic depth, discussion and the "
        "link between theory and practice. For online-course teachers, emphasise "
        "screen attention, interaction and pacing for remote learners. "
        "Be specific, kind, and practical. Never invent evidence: quote or closely "
        "paraphrase the submitted material only. "
        f"Write EVERY text field in {lang_name} ({language}) only. "
        "Return ONLY a single JSON object. No markdown fences, no preamble."
    )
    practice = format_coach_context(
        teaching_context=teaching_context,
        experience_years=experience_years,
        primary_subject=primary_subject,
        growth_goal=growth_goal,
        grade=grade,
        material_type=material_type,
    )
    schema = """
{
  "analysis_scope": {"source": "what was analysed (material type, approximate length/part)", "visible": ["what this material lets you see"], "not_visible": ["what it cannot show, e.g. oral checks, real timing, student answers"]},
  "summary": "string, 3-5 sentences",
  "rubric": [
    {"id": "objectives", "status": "scored", "score": 1-4, "evidence": "short quote or close paraphrase", "reason": ""},
    {"id": "structure_pacing", "status": "scored|insufficient_data", "score": 1-4 or null, "evidence": "string", "reason": "if insufficient_data: what this material cannot show"},
    {"id": "explanation_practice", ...}, {"id": "differentiation", ...}, {"id": "engagement", ...}, {"id": "language_clarity", ...}
  ],
  "strengths": [{"text": "string", "evidence": "quote"}],
  "improvements": [{"text": "string", "priority": "high|medium|low", "evidence": "quote"}]  (max 3),
  "main_focus": {"criterion": "ONE criterion id", "why": "why this matters most for learners now", "evidence": "quote that shows the gap", "goal_link": "link to the teacher's growth goal if one is set, else empty"},
  "micro_action": {"when": "exact moment in the next lesson", "teacher_says_or_does": "exact words or move", "students_do": "observable learner action"},
  "rehearsal": "a ready-to-use phrase, question or task the teacher can practise aloud before the lesson",
  "success_check": {"teacher_action_check": "how the teacher knows they did the move", "student_evidence_check": "what learner evidence shows it worked"},
  "next_attempt": "what evidence to bring to CoTeach next time (material type, which part) and when",
  "development_plan": {
    "week1": {"focus": "string", "actions": ["string", "string"]},
    "week2": {"focus": "string", "actions": ["string", "string"]}
  }
}
""".strip()

    user = (
        f"Teacher name: {teacher_name}\n"
        f"Subject: {subject}\n"
        f"Audience / grade field: {grade}\n"
        f"Material type: {material_type}\n"
        f"Interface / response language: {lang_name} ({language})\n\n"
        f"{practice}\n\n"
        f"Rubric {RUBRIC_VERSION} — six fixed criteria with behavioural descriptors:\n"
        f"{prompt_rubric_block()}\n\n"
        "Scoring procedure — follow this order for EACH criterion:\n"
        "1. Extract evidence: quote or closely paraphrase what the material actually shows.\n"
        "2. Check observability: can this criterion honestly be seen in this material type?\n"
        "3. Match the evidence to a descriptor, using the explicit 2→3 boundary.\n"
        "4. Look for counter-evidence that would move the level down or up.\n"
        "5. Only then give status \"scored\" with score 1-4, OR status \"insufficient_data\" with score null "
        "and a short reason naming what this material cannot show.\n"
        "Rules: use insufficient_data only when the material type cannot show the criterion "
        "(e.g. slides cannot show oral checks for understanding). If the material could show it and "
        "it is absent, that is evidence for a low score, not missing data. Never invent evidence. "
        "A 4 is not \"more technology\" or \"more group work\"; it means learners carry the thinking. "
        "language_clarity: judge clarity and fit for this group's language needs; a one-language lesson, "
        "accent or Kazakh–Russian code-switching are not penalties; speech-recognition errors are not teacher errors. "
        f"Score at least {MIN_SCORED_CRITERIA} criteria whenever the material allows it.\n\n"
        "Coaching format: choose exactly ONE main_focus (usually the lowest scored criterion that matters "
        "most for learners; connect to the teacher's growth goal when it fits). micro_action, rehearsal and "
        "success_check must all serve that one focus and be concrete enough to try tomorrow. "
        "Strengths and improvements must cite evidence. Max 3 improvements.\n\n"
        "Coaching continuity (context only — NOT evidence and NOT a reason to raise or lower any score):\n"
        f"{_format_history(history)}\n\n"
        "Submitted material:\n---\n"
        f"{material}\n---\n\n"
        f"Required JSON schema:\n{schema}"
    )
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]


def _format_history(history: list[dict[str, Any]]) -> str:
    """Text-only coaching memory. Deliberately contains NO prior scores or averages."""
    if not history:
        return "This is the teacher's first analysis. Do not refer to prior results."
    blocks: list[str] = []
    for row in reversed(history[:3]):
        try:
            result = json.loads(row["result_json"]) if isinstance(row.get("result_json"), str) else (row.get("result_json") or {})
        except (KeyError, TypeError, json.JSONDecodeError):
            result = {}
        focus = (result.get("main_focus") or {}).get("criterion") if isinstance(result.get("main_focus"), dict) else None
        actions = result.get("micro_actions") or []
        if isinstance(actions, list):
            action_text = "; ".join(str(a) for a in actions[:2]) or "(none recorded)"
        else:
            action_text = str(actions)
        focus_text = f"previous focus: {focus}; " if focus in CRITERION_IDS else ""
        blocks.append(
            f"- earlier {row.get('material_type') or 'material'} ({row.get('subject')}): "
            f"{focus_text}micro-actions the teacher planned: {action_text}"
        )
    return "\n".join(blocks)


def _snippet(text: str, fallback: str) -> str:
    lines = [ln.strip() for ln in (text or "").splitlines() if len(ln.strip()) > 30]
    if lines:
        return lines[min(1, len(lines) - 1)][:180]
    compact = " ".join((text or "").split())
    return (compact[:180] if compact else fallback)


def _mock_feedback(
    language: str,
    text: str,
    history: list[dict[str, Any]],
    material_type: str = "lesson_plan",
    growth_goal: str | None = None,
) -> Feedback:
    quote = _snippet(text, "—")
    first = not history
    bump = 1 if not first else 0

    def cap(n: int) -> int:
        return min(4, n + bump)

    scores = {
        "objectives": cap(3),
        "structure_pacing": cap(2),
        "explanation_practice": cap(2),
        "differentiation": 2,
        "engagement": cap(3),
        "language_clarity": cap(3),
    }

    packs = {
        "en": {
            "summary": (
                "This is a clearly organised lesson with stated objectives and a recognisable "
                "beginning–middle–end shape. Student thinking is invited, but practice time and "
                "support for different levels are still thinner than the explanation. "
                "The comments below are sample coaching notes (demo mode) to show how CoTeach works."
            ),
            "evidence": {
                "objectives": f"Objectives are written down, e.g.: “{quote}”",
                "structure_pacing": "Stages are listed, but transitions and timing for practice are only partly specified.",
                "explanation_practice": "Teacher explanation still occupies more of the plan than independent or paired student work.",
                "differentiation": "Tasks appear largely the same for all students; stretch and support are mentioned only lightly.",
                "engagement": "There are moments that can involve students (questions, short tasks), but routines could be more varied.",
                "language_clarity": "The wording is generally understandable; task instructions could say more explicitly what to do and for how long.",
            },
            "strengths": [
                {
                    "text": "Learning goals are visible and give the lesson a clear direction.",
                    "evidence": quote,
                },
                {
                    "text": "The plan has a familiar lesson flow that students can follow.",
                    "evidence": "Beginning, main part and closing/reflection are present.",
                },
            ],
            "improvements": [
                {
                    "text": "Build in a short formative check before moving on, and use the results to adjust the next task.",
                    "priority": "high",
                    "evidence": "Success criteria and mid-lesson checks are not fully operationalised.",
                },
                {
                    "text": "Prepare one support version and one stretch version of the core task for different levels.",
                    "priority": "high",
                    "evidence": "Differentiation is not yet visible as concrete tasks.",
                },
                {
                    "text": "Shift a few minutes from teacher explanation to student practice or talk.",
                    "priority": "medium",
                    "evidence": "The balance of talk vs practice can be tightened.",
                },
            ],
            "micro_actions": [
                "Before the next lesson, write two success-criteria sentences students can self-check in the last 5 minutes.",
                "Prepare one simplified prompt and one extension question for the main task.",
            ],
            "week1_focus": "Make learning intentions and success criteria visible to students",
            "week1_actions": [
                "Post the objective in student-friendly language and read it with the class.",
                "End one lesson with a 3-question exit ticket and sort the responses the same day.",
            ],
            "week2_focus": "Differentiate the core task and rebalance talk/practice",
            "week2_actions": [
                "Offer a support scaffold (word bank, worked example) and a stretch challenge.",
                "Time a 7-minute pair-practice block and keep teacher talk to a short model first.",
            ],
            "progress_first": (
                "This is your first saved analysis, so it is a baseline. We will look especially "
                "at formative checks and differentiation in the next lesson you share."
            ),
            "progress_next": (
                "Compared with your previous analysis, keep the clear objectives and follow through "
                "on the last micro-actions: visible success criteria and a support/stretch pair for "
                "the main task. Demo mode shows a modest upward shift to illustrate progress tracking."
            ),
        },
        "ru": {
            "summary": (
                "Урок выстроен логично: цели обозначены, есть привычная структура «начало — основная часть — завершение». "
                "Учеников уже приглашают к размышлению, но времени на практику и поддержки разных уровней пока меньше, "
                "чем объяснения учителя. Ниже — демонстрационная обратная связь (демо-режим), чтобы показать работу сервиса."
            ),
            "evidence": {
                "objectives": f"Цели зафиксированы, например: «{quote}»",
                "structure_pacing": "Этапы урока названы, но переходы и время на практику прописаны лишь частично.",
                "explanation_practice": "Объяснение учителя занимает больше места, чем самостоятельная или парная работа.",
                "differentiation": "Задания в основном общие для всего класса; поддержка и усложнение обозначены слабо.",
                "engagement": "Есть вопросы и короткие задания, но приёмы вовлечения можно разнообразить.",
                "language_clarity": "Формулировки в целом понятны; в инструкциях к заданиям стоит явнее указать, что делать и сколько времени.",
            },
            "strengths": [
                {
                    "text": "Учебные цели видны и задают уроку понятное направление.",
                    "evidence": quote,
                },
                {
                    "text": "Есть узнаваемая структура урока, по которой удобно двигаться классу.",
                    "evidence": "Присутствуют начало, основная часть и завершение/рефлексия.",
                },
            ],
            "improvements": [
                {
                    "text": "Добавьте короткое формирующее оценивание до перехода к следующему этапу и используйте результат для корректировки задания.",
                    "priority": "high",
                    "evidence": "Критерии успеха и промежуточная проверка ещё не стали рабочим инструментом.",
                },
                {
                    "text": "Подготовьте поддерживающий и усложнённый варианты основного задания.",
                    "priority": "high",
                    "evidence": "Дифференциация пока не выражена в конкретных задачах.",
                },
                {
                    "text": "Перенесите несколько минут с объяснения учителя на практику или учебный разговор учеников.",
                    "priority": "medium",
                    "evidence": "Баланс «объяснение / практика» можно усилить в пользу учеников.",
                },
            ],
            "micro_actions": [
                "К следующему уроку напишите два критерия успеха, по которым ученики проверят себя в последние 5 минут.",
                "Подготовьте упрощённую подсказку и один вопрос на углубление к основному заданию.",
            ],
            "week1_focus": "Сделать цели и критерии успеха видимыми для учеников",
            "week1_actions": [
                "Запишите цель простым языком и проговорите её вместе с классом.",
                "Завершите один урок мини-билетом из 3 вопросов и в тот же день разберите ответы.",
            ],
            "week2_focus": "Дифференцировать основное задание и перераспределить время",
            "week2_actions": [
                "Дайте опору (банк слов, образец) и задание-вызов.",
                "Засеките 7 минут парной практики после короткого образца учителя.",
            ],
            "progress_first": (
                "Это ваш первый сохранённый разбор — отправная точка. В следующем материале "
                "особое внимание уделим формирующему оцениванию и дифференциации."
            ),
            "progress_next": (
                "По сравнению с предыдущим разбором сохраните ясные цели и закройте прошлые микродействия: "
                "видимые критерии успеха и пара «поддержка / усложнение» к основному заданию. "
                "В демо-режиме оценки немного повышены, чтобы показать отслеживание прогресса."
            ),
        },
        "kk": {
            "summary": (
                "Сабақ қисынды құрылған: мақсаттар көрсетілген, «басталуы — негізгі бөлім — қорытынды» құрылымы бар. "
                "Оқушыларды ойлауға шақыру бар, бірақ практика мен деңгейлік қолдауға бөлінген уақыт әзірге мұғалім "
                "түсіндірмесінен аз. Төменде сервисті көрсету үшін демо-режимдегі үлгілік кері байланыс берілген."
            ),
            "evidence": {
                "objectives": f"Мақсаттар жазылған, мысалы: «{quote}»",
                "structure_pacing": "Кезеңдер аталады, бірақ өткелдер мен практика уақыты толық нақтыланбаған.",
                "explanation_practice": "Мұғалімнің түсіндіруі өздік не жұптық жұмыстан көбірек орын алады.",
                "differentiation": "Тапсырмалар негізінен бүкіл сыныпқа ортақ; қолдау мен күрделендіру әлсіз көрсетілген.",
                "engagement": "Сұрақтар мен қысқа тапсырмалар бар, бірақ тартқыштық тәсілдерін әртараптандыруға болады.",
                "language_clarity": "Тұжырымдар жалпы түсінікті; тапсырма нұсқауларында не істеу керегін және қанша уақыт берілетінін айқынырақ көрсетуге болады.",
            },
            "strengths": [
                {
                    "text": "Оқу мақсаттары көрінеді және сабаққа айқын бағыт береді.",
                    "evidence": quote,
                },
                {
                    "text": "Сыныпқа ыңғайлы, таныс сабақ құрылымы бар.",
                    "evidence": "Басталуы, негізгі бөлім және қорытынды/рефлексия бар.",
                },
            ],
            "improvements": [
                {
                    "text": "Келесі кезеңге өтпес бұрын қысқа қалыптастырушы бағалау енгізіп, нәтижені тапсырманы түзетуге пайдаланыңыз.",
                    "priority": "high",
                    "evidence": "Табыс критерийлері мен аралық тексеру әлі толық жұмыс құралы емес.",
                },
                {
                    "text": "Негізгі тапсырманың қолдау және күрделендірілген нұсқасын дайындаңыз.",
                    "priority": "high",
                    "evidence": "Деңгейлеп оқыту нақты тапсырмалар түрінде әлі көрінбейді.",
                },
                {
                    "text": "Мұғалім түсіндірмесінің бірнеше минутын оқушы практикасына немесе оқу әңгімесіне беріңіз.",
                    "priority": "medium",
                    "evidence": "«Түсіндіру / практика» теңгерімін оқушы пайдасына күшейтуге болады.",
                },
            ],
            "micro_actions": [
                "Келесі сабаққа дейін оқушылар соңғы 5 минутта өзін тексеретін екі табыс критерийін жазыңыз.",
                "Негізгі тапсырмаға жеңілдетілген тірек және бір тереңдететін сұрақ дайындаңыз.",
            ],
            "week1_focus": "Оқу мақсаты мен табыс критерийлерін оқушыға көрінетін ету",
            "week1_actions": [
                "Мақсатты қарапайым тілмен жазып, сыныппен бірге оқыңыз.",
                "Бір сабақты 3 сұрақтық шығу билетімен аяқтап, жауаптарды сол күні іріктеңіз.",
            ],
            "week2_focus": "Негізгі тапсырманы деңгейлеу және уақытты қайта бөлу",
            "week2_actions": [
                "Тірек (сөз банкі, үлгі) және күрделі тапсырма ұсыныңыз.",
                "Қысқа мұғалім үлгісінен кейін 7 минуттық жұптық практиканы өлшеп өткізіңіз.",
            ],
            "progress_first": (
                "Бұл — сіздің алғашқы сақталған талдауыңыз, бастапқы нүкте. Келесі материалда "
                "қалыптастырушы бағалау мен деңгейлеп оқытуға ерекше назар аударамыз."
            ),
            "progress_next": (
                "Алдыңғы талдаумен салыстырғанда айқын мақсаттарды сақтап, өткен микроәрекеттерді жабыңыз: "
                "көрінетін табыс критерийлері және негізгі тапсырмаға «қолдау / күрделендіру» жұбы. "
                "Демо-режимде прогресті көрсету үшін ұпайлар сәл көтерілген."
            ),
        },
    }
    pack = packs.get(language, packs["en"])
    coaching = MOCK_COACHING.get(language, MOCK_COACHING["en"])
    # Slides cannot show oral checks or who answered: a natural insufficient_data case.
    not_observable = {"engagement"} if material_type == "presentation_text" else set()
    rubric = []
    for cid in CRITERION_IDS:
        item = {
            "id": cid,
            "label": CRITERION_LABELS[cid].get(language, CRITERION_LABELS[cid]["en"]),
            "score": scores[cid],
            "status": "scored",
            "evidence": pack["evidence"][cid],
        }
        if cid in not_observable:
            item.update({"score": None, "status": "insufficient_data", "reason": coaching["na_engagement"], "evidence": ""})
        rubric.append(item)
    scope = dict(coaching["scope"])
    scope["source"] = coaching["source"].format(kind=coaching["kinds"].get(material_type, material_type))
    goal_link = coaching["goal_link"] if growth_goal else ""
    return Feedback.model_validate(
        {
            "analysis_scope": scope,
            "summary": pack["summary"],
            "rubric": rubric,
            "strengths": pack["strengths"],
            "improvements": pack["improvements"],
            "main_focus": {**coaching["main_focus"], "goal_link": goal_link},
            "micro_action": coaching["micro_action"],
            "rehearsal": coaching["rehearsal"],
            "success_check": coaching["success_check"],
            "next_attempt": coaching["next_attempt"],
            "micro_actions": pack["micro_actions"][:1],
            "development_plan": {
                "week1": {"focus": pack["week1_focus"], "actions": pack["week1_actions"]},
                "week2": {"focus": pack["week2_focus"], "actions": pack["week2_actions"]},
            },
            "progress_note": "",
        }
    )


MOCK_COACHING: dict[str, dict[str, Any]] = {
    "ru": {
        "source": "{kind}: текст, присланный учителем (демо-разбор)",
        "kinds": {
            "lesson_plan": "План урока", "presentation_text": "Текст презентации", "transcript": "Транскрипт",
            "student_work": "Работа учащегося", "lecture": "Лекция", "seminar": "Семинар", "webinar": "Вебинар",
        },
        "scope": {
            "visible": ["цели и критерии успеха", "этапы и задуманный тайминг", "задания и их уровни"],
            "not_visible": ["реальный темп урока", "ответы учащихся и устные проверки понимания", "реакция учителя на ошибки"],
        },
        "na_engagement": "По слайдам не видно, кто отвечал и проверялось ли понимание устно — для этого нужен транскрипт или аудио.",
        "main_focus": {
            "criterion": "differentiation",
            "why": "Основное задание одинаково для всех: сильные учащиеся быстро заканчивают, а тем, кому трудно, не за что зацепиться.",
            "evidence": "Задания в основном общие для всего класса; поддержка и усложнение обозначены слабо.",
        },
        "goal_link": "Это напрямую работает на вашу цель роста из профиля.",
        "micro_action": {
            "when": "Сразу после того, как вы раздали основное задание",
            "teacher_says_or_does": "Покажите на доске две карточки: «Опора» (разобранный пример) и «Вызов» (вопрос «а если…?») и скажите, кто и когда может их взять",
            "students_do": "Через 3 минуты каждый сам выбирает карточку и продолжает работу",
        },
        "rehearsal": "«Если застряли больше чем на 2 минуты — возьмите карточку „Опора“. Если всё готово — карточку „Вызов“: что изменится, если условие поменять?»",
        "success_check": {
            "teacher_action_check": "Обе карточки готовы до урока, и фраза прозвучала в первые 5 минут практики.",
            "student_evidence_check": "Хотя бы 3 учащихся взяли «Опору» и закончили задание, а 2–3 решили «Вызов».",
        },
        "next_attempt": "После следующего урока пришлите план или транскрипт фрагмента практики (10–15 минут) — так будет видно, как сработали карточки.",
    },
    "kk": {
        "source": "{kind}: мұғалім жіберген мәтін (демо-талдау)",
        "kinds": {
            "lesson_plan": "Сабақ жоспары", "presentation_text": "Презентация мәтіні", "transcript": "Транскрипт",
            "student_work": "Оқушы жұмысы", "lecture": "Дәріс", "seminar": "Семинар", "webinar": "Вебинар",
        },
        "scope": {
            "visible": ["мақсаттар мен табыс критерийлері", "кезеңдер мен көзделген уақыт", "тапсырмалар мен деңгейлер"],
            "not_visible": ["сабақтың нақты қарқыны", "оқушылар жауабы және ауызша тексеру", "мұғалімнің қателерге реакциясы"],
        },
        "na_engagement": "Слайдтардан кім жауап бергені және түсіну ауызша тексерілгені көрінбейді — ол үшін транскрипт не аудио керек.",
        "main_focus": {
            "criterion": "differentiation",
            "why": "Негізгі тапсырма барлығына бірдей: мықты оқушылар тез бітіреді, ал қиналатындарға тірек жоқ.",
            "evidence": "Тапсырмалар негізінен бүкіл сыныпқа ортақ; қолдау мен күрделендіру әлсіз көрсетілген.",
        },
        "goal_link": "Бұл профильдегі даму мақсатыңызға тікелей қызмет етеді.",
        "micro_action": {
            "when": "Негізгі тапсырманы таратқаннан кейін бірден",
            "teacher_says_or_does": "Тақтада екі карточка көрсетіңіз: «Тірек» (талданған мысал) және «Сынақ» («ал егер…?» сұрағы) және кім, қашан ала алатынын айтыңыз",
            "students_do": "3 минуттан кейін әр оқушы карточканы өзі таңдап, жұмысын жалғастырады",
        },
        "rehearsal": "«2 минуттан артық тоқтап қалсаңыз — „Тірек“ карточкасын алыңыз. Бәрі дайын болса — „Сынақ“: шарт өзгерсе не болады?»",
        "success_check": {
            "teacher_action_check": "Екі карточка сабаққа дейін дайын, фраза практиканың алғашқы 5 минутында айтылды.",
            "student_evidence_check": "Кемінде 3 оқушы «Тірек» алып, тапсырманы бітірді, 2–3 оқушы «Сынақты» шешті.",
        },
        "next_attempt": "Келесі сабақтан кейін практика бөлігінің (10–15 минут) жоспарын не транскриптін жіберіңіз — карточкалардың әсері көрінеді.",
    },
    "en": {
        "source": "{kind}: text submitted by the teacher (demo review)",
        "kinds": {
            "lesson_plan": "Lesson plan", "presentation_text": "Presentation text", "transcript": "Transcript",
            "student_work": "Learner work", "lecture": "Lecture", "seminar": "Seminar", "webinar": "Webinar",
        },
        "scope": {
            "visible": ["objectives and success criteria", "stages and planned timing", "tasks and their levels"],
            "not_visible": ["actual pacing", "learner answers and oral checks for understanding", "how the teacher responds to errors"],
        },
        "na_engagement": "Slides do not show who answered or whether understanding was checked orally — that needs a transcript or audio.",
        "main_focus": {
            "criterion": "differentiation",
            "why": "The core task is the same for everyone: confident learners finish fast, and those who struggle have nothing to hold on to.",
            "evidence": "Tasks appear largely the same for all students; stretch and support are mentioned only lightly.",
        },
        "goal_link": "This directly serves the growth goal in your profile.",
        "micro_action": {
            "when": "Right after you hand out the main task",
            "teacher_says_or_does": "Show two cards on the board — \u201cSupport\u201d (a worked example) and \u201cChallenge\u201d (a \u201cwhat if\u2026?\u201d question) — and say who can take them and when",
            "students_do": "After 3 minutes every learner picks a card and keeps working",
        },
        "rehearsal": "\u201cIf you are stuck for more than 2 minutes, take the Support card. If you are done, take the Challenge card: what changes if the condition changes?\u201d",
        "success_check": {
            "teacher_action_check": "Both cards are ready before the lesson, and you said the phrase in the first 5 minutes of practice.",
            "student_evidence_check": "At least 3 learners used Support and finished the task, and 2–3 solved the Challenge.",
        },
        "next_attempt": "After your next lesson, send the plan or a transcript of 10–15 minutes of practice so we can see how the cards worked.",
    },
}
