"""Debate sequence and state (report sections 5.13 and 5.20)."""
from __future__ import annotations

import time
from typing import Callable, Optional

from agents import STAGES, messages_for
from formatter import parse_verdict
from llm_client import LLMError

MAX_QUERY_CHARS = 2000

EventCallback = Optional[Callable[[dict], None]]


class DebateFailed(Exception):
    def __init__(self, stage: str, reason: str, debate: dict):
        super().__init__(f"Failed at '{STAGES[stage]}': {reason}")
        self.stage, self.reason, self.debate = stage, reason, debate


def prepare(user_input: str) -> str:
    query = (user_input or "").strip()
    if not query:
        raise ValueError("Please enter a decision question.")
    if len(query) > MAX_QUERY_CHARS:
        raise ValueError(f"Please keep the question under {MAX_QUERY_CHARS} characters.")
    return query


def _emit(on_event: EventCallback, event: dict) -> None:
    if on_event:
        on_event(event)


def run_debate(
    user_input,
    client,
    config,
    on_stage=None,
    previous=None,
    on_event: EventCallback = None,
) -> dict:
    """Run all stages. Pass `previous` to resume a failed debate and save requests.

    Callbacks (both optional, backward compatible):
    - on_stage(stage_key, label): fired just before a missing stage starts (legacy).
    - on_event(event_dict): richer lifecycle events for progressive UI.
      Types: stage_restored | stage_started | stage_completed | stage_failed
    """
    query = prepare(user_input)
    resume = previous and previous.get("query") == query
    debate = dict(previous) if resume else {"query": query, "models_used": {}}
    debate["models_used"] = dict(debate.get("models_used") or {})
    debate["stage_durations"] = dict(debate.get("stage_durations") or {})

    # Announce stages already present when resuming (no new API calls).
    for stage, label in STAGES.items():
        if stage in debate:
            _emit(on_event, {
                "type": "stage_restored",
                "stage": stage,
                "label": label,
                "text": debate[stage],
                "model": debate["models_used"].get(stage),
                "duration_s": debate["stage_durations"].get(stage),
            })

    for stage, label in STAGES.items():
        if stage in debate:
            continue

        if on_stage:
            on_stage(stage, label)
        _emit(on_event, {
            "type": "stage_started",
            "stage": stage,
            "label": label,
        })

        is_judge = stage == "judge_report"
        started = time.perf_counter()
        try:
            text, model = client.complete(
                messages_for(stage, debate),
                config.judge_models if is_judge else config.models,
                stage=stage,
                # Rejects stray one-line replies and verdict-less judge reports.
                is_usable=(lambda t: parse_verdict(t) is not None) if is_judge
                else (lambda t: len(t) >= 80),
            )
        except LLMError as exc:
            duration = round(time.perf_counter() - started, 2)
            _emit(on_event, {
                "type": "stage_failed",
                "stage": stage,
                "label": label,
                "reason": str(exc),
                "duration_s": duration,
            })
            raise DebateFailed(stage, str(exc), debate) from exc

        duration = round(time.perf_counter() - started, 2)
        debate[stage] = text
        debate["models_used"][stage] = model
        debate["stage_durations"][stage] = duration
        _emit(on_event, {
            "type": "stage_completed",
            "stage": stage,
            "label": label,
            "text": text,
            "model": model,
            "duration_s": duration,
        })
    return debate
