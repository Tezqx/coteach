"""Offline tests for the Gemini model fallback chain (no live API calls)."""

from __future__ import annotations

import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app import coach


class ApiError(Exception):
    def __init__(self, message: str, status_code: int | None = None, body: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = SimpleNamespace(
            text=body if body is not None else message,
            status_code=status_code,
        )


def _ok(text: str = "hello from fallback"):
    return SimpleNamespace(text=text, candidates=[SimpleNamespace(finish_reason="STOP")])


def _reset_last_model() -> None:
    coach._last_gemini_model.set(None)


class GeminiFallbackHelperTests(unittest.TestCase):
    def setUp(self):
        _reset_last_model()
        self.sleep = patch("app.coach._sleep").start()
        self.addCleanup(patch.stopall)
        self.addCleanup(_reset_last_model)

    def test_primary_503_then_fallback_succeeds(self):
        calls: list[str] = []

        def fn(model: str) -> str:
            calls.append(model)
            if model == "gemini-3.5-flash":
                raise ApiError("This model is currently experiencing high demand. Please try again later.", 503)
            return f"ok:{model}"

        result = coach.run_with_gemini_fallback(
            fn,
            models=["gemini-3.5-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite"],
        )
        self.assertEqual(result, "ok:gemini-3-flash-preview")
        # Two attempts on the overloaded primary, then the first fallback wins.
        self.assertEqual(calls, ["gemini-3.5-flash", "gemini-3.5-flash", "gemini-3-flash-preview"])
        self.assertEqual(coach.last_model_used(), "gemini-3-flash-preview")
        self.assertEqual(self.sleep.call_count, 1)

    def test_404_skips_to_next_model_without_retry(self):
        calls: list[str] = []

        def fn(model: str) -> str:
            calls.append(model)
            if model == "gemini-2.5-flash":
                raise ApiError(
                    "models/gemini-2.5-flash is not found for API version v1beta, "
                    "or is no longer available to new users",
                    404,
                )
            return "ok"

        result = coach.run_with_gemini_fallback(
            fn, models=["gemini-2.5-flash", "gemini-3-flash-preview"]
        )
        self.assertEqual(result, "ok")
        self.assertEqual(calls, ["gemini-2.5-flash", "gemini-3-flash-preview"])
        self.sleep.assert_not_called()
        self.assertEqual(coach.last_model_used(), "gemini-3-flash-preview")

    def test_daily_quota_does_not_fallback_or_retry(self):
        """Daily quota is treated as key/project-level: stop immediately.

        Walking every fallback would delay the same quota error and can burn
        leftover per-model budget ('no fallback storm').
        """
        calls: list[str] = []

        def fn(model: str) -> str:
            calls.append(model)
            raise ApiError(
                "You exceeded your current quota.",
                429,
                '{"error":{"message":"Per day request limit exceeded"}}',
            )

        with self.assertRaises(RuntimeError) as ctx:
            coach.run_with_gemini_fallback(
                fn, models=["gemini-3.5-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite"]
            )
        self.assertEqual(calls, ["gemini-3.5-flash"])
        self.sleep.assert_not_called()
        self.assertIsNone(coach.last_model_used())
        self.assertIn("daily request limit", str(ctx.exception).lower())

    def test_auth_error_does_not_fallback_or_retry(self):
        calls: list[str] = []

        def fn(model: str) -> str:
            calls.append(model)
            raise ApiError("API key not valid. Please pass a valid API key.", 400)

        with self.assertRaises(RuntimeError) as ctx:
            coach.run_with_gemini_fallback(
                fn, models=["gemini-3.5-flash", "gemini-3-flash-preview"]
            )
        self.assertEqual(calls, ["gemini-3.5-flash"])
        self.sleep.assert_not_called()
        self.assertIsNone(coach.last_model_used())
        self.assertIn("api key", str(ctx.exception).lower())


class GeminiModelChainTests(unittest.TestCase):
    def setUp(self):
        _reset_last_model()
        self.addCleanup(_reset_last_model)

    def test_default_chain_is_primary_then_verified_fallbacks(self):
        saved = os.environ.pop("GEMINI_FALLBACK_MODELS", None)
        try:
            with patch.dict(os.environ, {"LLM_MODEL": "gemini-3.5-flash", "LLM_PROVIDER": "gemini"}):
                self.assertEqual(
                    coach.gemini_model_chain(),
                    [
                        "gemini-3.5-flash",
                        "gemini-3-flash-preview",
                        "gemini-3.5-flash-lite",
                    ],
                )
        finally:
            if saved is not None:
                os.environ["GEMINI_FALLBACK_MODELS"] = saved

    def test_env_override_and_empty_disables_fallbacks(self):
        with patch.dict(
            os.environ,
            {
                "LLM_MODEL": "gemini-3.5-flash",
                "GEMINI_FALLBACK_MODELS": "only-this-model",
            },
        ):
            self.assertEqual(
                coach.gemini_model_chain(),
                ["gemini-3.5-flash", "only-this-model"],
            )
        with patch.dict(
            os.environ,
            {"LLM_MODEL": "gemini-3.5-flash", "GEMINI_FALLBACK_MODELS": ""},
        ):
            self.assertEqual(coach.gemini_model_chain(), ["gemini-3.5-flash"])


class CompleteGeminiClientTests(unittest.TestCase):
    def setUp(self):
        _reset_last_model()
        self.sleep = patch("app.coach._sleep").start()
        self.env = patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "gemini",
                "LLM_MODEL": "gemini-3.5-flash",
                "GEMINI_FALLBACK_MODELS": "gemini-3-flash-preview,gemini-3.5-flash-lite",
                "GEMINI_API_KEY": "test-key-not-real",
            },
        )
        self.env.start()
        self.addCleanup(patch.stopall)
        self.addCleanup(_reset_last_model)

    def _patch_client(self, side_effect):
        fake = MagicMock()
        fake.models.generate_content.side_effect = side_effect
        return patch("google.genai.Client", return_value=fake), fake

    def _models(self, fake) -> list[str]:
        return [call.kwargs["model"] for call in fake.models.generate_content.call_args_list]

    def test_mocked_client_primary_503_fallback_succeeds(self):
        def side_effect(model, contents, config):
            if model == "gemini-3.5-flash":
                raise ApiError("This model is currently experiencing high demand", 503)
            return _ok("fallback-text")

        client_patch, fake = self._patch_client(side_effect)
        with client_patch:
            text, truncated = coach._complete_gemini(
                [{"role": "user", "content": "hi"}],
                use_json_format=False,
            )
        self.assertEqual(text, "fallback-text")
        self.assertFalse(truncated)
        self.assertEqual(
            self._models(fake),
            ["gemini-3.5-flash", "gemini-3.5-flash", "gemini-3-flash-preview"],
        )
        self.assertEqual(coach.last_model_used(), "gemini-3-flash-preview")

    def test_mocked_client_404_skips_without_retry(self):
        def side_effect(model, contents, config):
            if model == "gemini-3.5-flash":
                raise ApiError("This model is no longer available to new users", 404)
            return _ok("next-model")

        client_patch, fake = self._patch_client(side_effect)
        with client_patch:
            text, _truncated = coach._complete_gemini(
                [{"role": "user", "content": "hi"}],
                use_json_format=False,
            )
        self.assertEqual(text, "next-model")
        self.assertEqual(self._models(fake), ["gemini-3.5-flash", "gemini-3-flash-preview"])
        self.sleep.assert_not_called()

    def test_mocked_client_daily_quota_no_fallback_storm(self):
        def side_effect(model, contents, config):
            raise ApiError(
                "RESOURCE_EXHAUSTED",
                429,
                '{"error":{"message":"GenerateRequestsPerDay limit"}}',
            )

        client_patch, fake = self._patch_client(side_effect)
        with client_patch, self.assertRaises(RuntimeError) as ctx:
            coach._complete_gemini([{"role": "user", "content": "hi"}], use_json_format=False)
        self.assertEqual(self._models(fake), ["gemini-3.5-flash"])
        self.sleep.assert_not_called()
        self.assertIn("daily request limit", str(ctx.exception).lower())

    def test_mocked_client_auth_error_no_fallback(self):
        def side_effect(model, contents, config):
            raise ApiError("API key not valid. Please pass a valid API key.", 401)

        client_patch, fake = self._patch_client(side_effect)
        with client_patch, self.assertRaises(RuntimeError):
            coach._complete_gemini([{"role": "user", "content": "hi"}], use_json_format=False)
        self.assertEqual(self._models(fake), ["gemini-3.5-flash"])
        self.sleep.assert_not_called()

    def test_format_unsupported_stays_on_the_same_model(self):
        calls: list[tuple[str, bool]] = []

        def side_effect(model, contents, config):
            has_schema = getattr(config, "response_schema", None) is not None
            calls.append((model, has_schema))
            if has_schema:
                raise ApiError("Invalid argument: response_schema is not supported", 400)
            return _ok("plain-json")

        client_patch, fake = self._patch_client(side_effect)
        with client_patch:
            text, _truncated = coach._complete_gemini(
                [{"role": "user", "content": "hi"}],
                use_json_format=True,
                response_schema={"type": "object"},
            )
        self.assertEqual(text, "plain-json")
        self.assertEqual([model for model, _has in calls], ["gemini-3.5-flash", "gemini-3.5-flash"])
        self.assertTrue(calls[0][1])
        self.assertFalse(calls[1][1])
        self.sleep.assert_not_called()
        self.assertEqual(coach.last_model_used(), "gemini-3.5-flash")
        self.assertEqual(len(self._models(fake)), 2)


class PublicLlmErrorTests(unittest.TestCase):
    def test_overload_and_timeout_use_retry_message(self):
        over = RuntimeError("HTTP 503: The model is currently experiencing high demand.")
        self.assertIn("перегружена", coach.public_llm_error(over, "ru"))
        self.assertIn("overloaded", coach.public_llm_error(over, "en").lower())
        timeout = TimeoutError("Deadline exceeded, request timed out")
        self.assertIn("не ответила вовремя", coach.public_llm_error(timeout, "ru"))

    def test_quota_still_wins_over_generic_overload(self):
        err = RuntimeError("HTTP 429: You exceeded your current quota, per day limit")
        self.assertEqual(coach.public_llm_error(err, "ru"), coach.QUOTA_ERROR_MESSAGES["ru"])




if __name__ == "__main__":
    unittest.main()
