"""Configuration loading. Secrets come from env or Streamlit Cloud Secrets."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Free models change often: check https://openrouter.ai/models?pricing=free
# Tried left to right. "openrouter/free" picks any available free model.
DEFAULT_MODELS = (
    "nvidia/nemotron-3-ultra-550b-a55b:free,"
    "google/gemma-4-31b-it:free,"
    "openrouter/free"
)


@dataclass(frozen=True)
class Config:
    api_key: str
    models: tuple
    judge_models: tuple
    timeout: int = 90


def _split(value: str) -> tuple:
    return tuple(m.strip() for m in value.split(",") if m.strip())


def _setting(name: str, default: str = "") -> str:
    """Read from process env first, then Streamlit secrets (Cloud-compatible)."""
    value = (os.getenv(name) or "").strip()
    if value:
        return value
    try:
        import streamlit as st  # local/cloud UI only
        secrets = getattr(st, "secrets", None)
        if secrets is not None and name in secrets:
            return str(secrets[name]).strip()
    except Exception:
        pass
    return default


def load_config() -> Config:
    load_dotenv()
    models = _split(_setting("MODELS") or DEFAULT_MODELS)
    judge = _split(_setting("JUDGE_MODELS") or "") or models
    # Refuse paid models so that a typo can never cost money.
    for name in models + judge:
        if not (name.endswith(":free") or name == "openrouter/free"):
            raise ValueError(f"'{name}' is not a free model. Use an ID ending in ':free'.")
    return Config(
        api_key=_setting("OPENROUTER_API_KEY"),
        models=models,
        judge_models=judge,
        timeout=int(_setting("REQUEST_TIMEOUT") or "90"),
    )
