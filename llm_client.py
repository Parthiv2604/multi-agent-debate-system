"""OpenRouter communication with a limited, reported model fallback."""
from __future__ import annotations

import logging

import requests

URL = "https://openrouter.ai/api/v1/chat/completions"
log = logging.getLogger("debate")


class LLMError(Exception):
    """A failure that is safe to show to the user (never contains the key)."""


class OpenRouterClient:
    def __init__(self, api_key: str, timeout: int = 90, post=requests.post):
        if not api_key:
            raise LLMError("OPENROUTER_API_KEY is missing. Add it to the .env file.")
        self._key = api_key
        self._timeout = timeout
        self._post = post
        self.request_count = 0

    def complete(self, messages, models, stage="", is_usable=bool):
        """Return (text, model_used). Each model is tried at most once."""
        problems = []
        for model in models:
            try:
                self.request_count += 1
                response = self._post(
                    URL,
                    headers={"Authorization": f"Bearer {self._key}"},
                    json={
                        "model": model,
                        "messages": messages,
                        "temperature": 0.7,
                        # Generous: some free models spend tokens on reasoning.
                        "max_tokens": 3000,
                    },
                    timeout=self._timeout,
                )
            except requests.RequestException as exc:
                problems.append(f"{model}: network problem ({type(exc).__name__})")
                log.warning("stage=%s %s", stage, problems[-1])
                continue

            try:
                data = response.json()
            except ValueError:
                data = {}
            if not isinstance(data, dict):
                data = {}

            # OpenRouter can report an error inside an HTTP 200 response.
            error = data.get("error") or {}
            status = response.status_code
            if status == 200 and error:
                status = error.get("code", 500)
            detail = str(error.get("message", ""))[:200].replace(self._key, "***")

            if status == 401:
                raise LLMError("Authentication failed: the API key is invalid or disabled.")
            if status == 402:
                raise LLMError("OpenRouter reports a negative credit balance (error 402).")
            if status == 429 and "per-day" in detail:
                raise LLMError("Daily free request limit reached. It resets at 00:00 UTC "
                               "(5:30 AM India time).")
            if status != 200:
                problems.append(f"{model}: error {status} {detail}".strip())
                log.warning("stage=%s %s", stage, problems[-1])
                continue

            try:
                choice = data["choices"][0]
                text = (choice["message"]["content"] or "").strip()
            except (KeyError, IndexError, TypeError, AttributeError):
                choice, text = {}, ""
            if text and choice.get("finish_reason") != "length" and is_usable(text):
                used = data.get("model", model)
                log.info("stage=%s model=%s usable=yes", stage, used)
                return text, used
            problems.append(f"{model}: empty, cut-off or unusable reply")
            log.warning("stage=%s %s", stage, problems[-1])

        raise LLMError("No model returned a usable reply. " + " | ".join(problems))
