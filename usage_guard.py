"""Lightweight session usage limits for public deployments (no database)."""
from __future__ import annotations

import time

# Soft limits per browser session — reduce accidental quota burn on a public app.
MAX_DEBATES_PER_SESSION = 5
COOLDOWN_SECONDS = 60


def guard_may_start(session_state) -> str | None:
    """Return an error message if a new deliberation should not start, else None."""
    if session_state.get("running"):
        return "A deliberation is already running. Wait for it to finish."

    started = int(session_state.get("debates_started") or 0)
    if started >= MAX_DEBATES_PER_SESSION:
        return (
            f"This browser session has reached the limit of "
            f"{MAX_DEBATES_PER_SESSION} deliberations. Open a new tab/session "
            "or try again later to conserve the shared free API quota."
        )

    last = float(session_state.get("last_debate_started_at") or 0)
    if last:
        wait = COOLDOWN_SECONDS - (time.time() - last)
        if wait > 0:
            return (
                f"Please wait {int(wait) + 1}s before starting another deliberation "
                "(public usage cooldown)."
            )
    return None


def mark_debate_started(session_state) -> None:
    session_state.debates_started = int(session_state.get("debates_started") or 0) + 1
    session_state.last_debate_started_at = time.time()
