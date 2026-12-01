"""Delibera AI — Streamlit interface. Run with: streamlit run app.py"""
from __future__ import annotations

import logging
import time
from copy import deepcopy

import streamlit as st

from agents import STAGES
from config import Config, load_config
from controller import MAX_QUERY_CHARS, DebateFailed, prepare, run_debate
from formatter import parse_verdict, to_html, to_markdown
from llm_client import LLMError, OpenRouterClient
from ui.arena import render_arena_svg
from ui.components import (
    ACTIVITY_MESSAGES,
    EXAMPLES,
    render_argument_card,
    render_decision_report,
    render_landing,
    render_stats,
    render_timeline,
)
from ui.theme import inject_theme
from usage_guard import guard_may_start, mark_debate_started

_LOG_FMT = "%(asctime)s %(levelname)s %(message)s"
try:
    logging.basicConfig(filename="debate.log", level=logging.INFO, format=_LOG_FMT)
except OSError:
    logging.basicConfig(level=logging.INFO, format=_LOG_FMT)

st.set_page_config(
    page_title="Delibera AI — Multi-Agent Decision Intelligence",
    page_icon="◇",
    layout="wide",
    initial_sidebar_state="expanded",
)

state = st.session_state
DEFAULTS = {
    "running": False,
    "debate": None,
    "error": None,
    "failed_stage": None,
    "history": [],
    "view_mode": "Arena View",
    "present": False,
    "query_text": "",
    "example_category": "Career",
    "live_log": [],
    "request_count": None,
    "elapsed_s": None,
}
for key, default in DEFAULTS.items():
    state.setdefault(key, default)

inject_theme()


def _start():
    if state.running:
        return
    # Resume unfinished debates without consuming another session slot.
    is_resume = bool(state.debate and "judge_report" not in state.debate)
    if not is_resume:
        blocked = guard_may_start(state)
        if blocked:
            state.error = blocked
            return
        mark_debate_started(state)
    state.running = True
    state.error = None
    state.failed_stage = None
    state.live_log = []


def _new_debate():
    state.debate = None
    state.error = None
    state.failed_stage = None
    state.running = False
    state.live_log = []
    state.request_count = None
    state.elapsed_s = None


def _use_example(text: str):
    state.query_text = text


def _pair_keys():
    return [
        ("Opening statements", "pro_opening", "con_opening"),
        ("Rebuttal exchange", "pro_rebuttal", "con_rebuttal"),
        ("Closing arguments", "pro_closing", "con_closing"),
    ]


def _render_pairs(debate: dict, animate_stage: str | None = None):
    models = debate.get("models_used") or {}
    durs = debate.get("stage_durations") or {}
    for title, left, right in _pair_keys():
        if left not in debate and right not in debate:
            continue
        st.markdown(f"#### {title}")
        c1, c2 = st.columns(2)
        with c1:
            if left in debate:
                st.markdown(
                    render_argument_card(
                        left, debate[left], models.get(left, ""),
                        durs.get(left), animate=(animate_stage == left),
                    ),
                    unsafe_allow_html=True,
                )
            else:
                st.markdown('<div class="skeleton">Awaiting Pro…</div>',
                            unsafe_allow_html=True)
        with c2:
            if right in debate:
                st.markdown(
                    render_argument_card(
                        right, debate[right], models.get(right, ""),
                        durs.get(right), animate=(animate_stage == right),
                    ),
                    unsafe_allow_html=True,
                )
            else:
                st.markdown('<div class="skeleton">Awaiting Con…</div>',
                            unsafe_allow_html=True)


def _render_transcript(debate: dict):
    models = debate.get("models_used") or {}
    durs = debate.get("stage_durations") or {}
    for key, label in STAGES.items():
        if key == "judge_report" or key not in debate:
            continue
        with st.expander(f"{label}", expanded=True):
            st.markdown(
                render_argument_card(
                    key, debate[key], models.get(key, ""), durs.get(key),
                ),
                unsafe_allow_html=True,
            )
            b1, b2 = st.columns([1, 4])
            with b1:
                st.download_button(
                    "Copy as file",
                    debate[key],
                    file_name=f"{key}.txt",
                    mime="text/plain",
                    key=f"dl_{key}",
                    use_container_width=True,
                )


try:
    config = load_config()
except ValueError as exc:
    st.error(str(exc))
    st.stop()

if not config.api_key:
    st.error(
        "OPENROUTER_API_KEY is not configured. "
        "Locally: add it to `.env`. "
        "On Streamlit Community Cloud: App settings → Secrets → "
        '`OPENROUTER_API_KEY = "sk-or-..."`.'
    )
    st.stop()

# ── Sidebar ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Delibera AI")
    st.caption("Multi-Agent Debate System for Decision Support")
    state.view_mode = st.radio(
        "Workspace",
        ["Arena View", "Transcript View"],
        index=0 if state.view_mode == "Arena View" else 1,
    )
    state.present = st.toggle("Presentation mode", value=state.present)
    with st.expander("Advanced model settings", expanded=False):
        model_choice = st.selectbox(
            "Preferred free model",
            options=list(config.models),
            index=0,
            help="Tried first; remaining free models are fallbacks.",
        )
        st.caption("Judge models")
        st.code("\n".join(config.judge_models))
        st.caption("Only `:free` OpenRouter models are allowed.")
    st.markdown("---")
    st.markdown("**Session history**")
    if not state.history:
        st.caption("No completed debates yet this session.")
    else:
        for i, item in enumerate(reversed(state.history[-8:])):
            label = (item.get("query") or "")[:48]
            verdict = item.get("verdict") or "?"
            if st.button(f"{verdict} · {label}…", key=f"hist_{i}",
                         use_container_width=True):
                state.debate = deepcopy(item["debate"])
                state.error = None
                state.failed_stage = None
                st.rerun()
    st.caption("History stays in this browser session only.")

models = (model_choice,) + tuple(m for m in config.models if m != model_choice)
run_config = Config(
    api_key=config.api_key,
    models=models,
    judge_models=config.judge_models,
    timeout=config.timeout,
)

wrapper = "present-mode" if state.present else ""
if wrapper:
    st.markdown(f'<div class="{wrapper}">', unsafe_allow_html=True)

debate = state.debate
show_landing = debate is None and not state.running

if show_landing:
    render_landing()
    st.text_area(
        "Your decision",
        key="query_text",
        height=120,
        placeholder="State the option, your objective, and your constraints…",
        max_chars=MAX_QUERY_CHARS,
    )
    count = len(state.query_text or "")
    cls = "over" if count > MAX_QUERY_CHARS else ("warn" if count > MAX_QUERY_CHARS * 0.9 else "")
    st.markdown(
        f'<div class="char-count {cls}">{count} / {MAX_QUERY_CHARS}</div>',
        unsafe_allow_html=True,
    )

    cats = list(EXAMPLES.keys())
    state.example_category = st.selectbox(
        "Example categories", cats,
        index=cats.index(state.example_category)
        if state.example_category in cats else 0,
    )
    st.caption("Examples only fill the input — they do not call the API.")
    cols = st.columns(2)
    for i, example in enumerate(EXAMPLES[state.example_category]):
        with cols[i % 2]:
            if st.button(example, key=f"ex_{i}", use_container_width=True):
                _use_example(example)
                st.rerun()

    st.button(
        "Start Deliberation",
        type="primary",
        on_click=_start,
        disabled=state.running,
        use_container_width=True,
    )
    st.info(
        "One deliberation uses at least 7 free API requests. "
        "Failed retries resume unfinished stages only."
    )

else:
    # Active / completed workspace header
    st.markdown(
        """
<div class="brand-lockup">
  <div class="brand-kicker">Delibera AI</div>
  <h1 class="brand-title" style="font-size:2rem">Live Deliberation</h1>
</div>
""",
        unsafe_allow_html=True,
    )
    if debate:
        st.caption(f"Question: {debate.get('query', '')}")
    t1, t2, t3 = st.columns([1, 1, 2])
    with t1:
        st.button(
            "Start / Resume",
            type="primary",
            on_click=_start,
            disabled=state.running,
            use_container_width=True,
        )
    with t2:
        if st.button("New debate", disabled=state.running, use_container_width=True):
            _new_debate()
            st.rerun()

# ── Live execution (progressive updates in one script run) ───────────────
if state.running:
    arena_ph = st.empty()
    timeline_ph = st.empty()
    activity_ph = st.empty()
    cards_ph = st.empty()
    log_ph = st.empty()

    live_debate = {
        "query": "",
        "models_used": {},
        "stage_durations": {},
    }
    # Seed from previous unfinished debate for resume UI.
    previous = state.debate
    query_source = state.get("query_text") or (previous or {}).get("query", "")
    if previous and "judge_report" in previous:
        previous = None
    if previous and previous.get("query") != (query_source or "").strip():
        # Will be re-validated in prepare; clear resume if question changed.
        if (query_source or "").strip() and previous.get("query") != (query_source or "").strip():
            previous = None
    if previous:
        live_debate = {
            "query": previous["query"],
            "models_used": dict(previous.get("models_used") or {}),
            "stage_durations": dict(previous.get("stage_durations") or {}),
        }
        for k in STAGES:
            if k in previous:
                live_debate[k] = previous[k]

    live = {
        "completed": [k for k in STAGES if k in live_debate],
        "active": None,
        "failed": None,
    }
    started_at = time.perf_counter()
    client = None

    def refresh_ui():
        arena_ph.markdown(
            render_arena_svg(live["active"], live["completed"], live["failed"]),
            unsafe_allow_html=True,
        )
        timeline_ph.markdown(
            render_timeline(live["completed"], live["active"], live["failed"]),
            unsafe_allow_html=True,
        )
        if live["active"]:
            msg = ACTIVITY_MESSAGES.get(live["active"], STAGES[live["active"]])
            activity_ph.markdown(
                f'<div class="thinking"><span class="thinking-dots">'
                f'<span></span><span></span><span></span></span>'
                f'{msg}</div>',
                unsafe_allow_html=True,
            )
        else:
            activity_ph.empty()
        with cards_ph.container():
            _render_pairs(live_debate, animate_stage=None)
            if "judge_report" in live_debate:
                st.markdown("#### Decision intelligence")
                render_decision_report(live_debate)
        with log_ph.expander("Live activity log", expanded=False):
            for line in state.live_log[-40:]:
                st.text(line)

    def on_event(event: dict):
        et = event["type"]
        stage = event["stage"]
        label = event.get("label", stage)
        if et == "stage_restored":
            live_debate[stage] = event["text"]
            if event.get("model"):
                live_debate["models_used"][stage] = event["model"]
            if event.get("duration_s") is not None:
                live_debate["stage_durations"][stage] = event["duration_s"]
            if stage not in live["completed"]:
                live["completed"].append(stage)
            state.live_log.append(f"Restored · {label}")
        elif et == "stage_started":
            live["active"] = stage
            state.live_log.append(f"Started · {label}")
        elif et == "stage_completed":
            live_debate[stage] = event["text"]
            live_debate["models_used"][stage] = event.get("model")
            live_debate["stage_durations"][stage] = event.get("duration_s")
            if stage not in live["completed"]:
                live["completed"].append(stage)
            live["active"] = None
            state.live_log.append(
                f"Completed · {label} · {event.get('duration_s')}s · {event.get('model')}"
            )
        elif et == "stage_failed":
            live["failed"] = stage
            live["active"] = None
            state.live_log.append(f"Failed · {label} · {event.get('reason')}")
        refresh_ui()

    refresh_ui()
    try:
        clean = prepare(query_source)
        live_debate["query"] = clean
        client = OpenRouterClient(run_config.api_key, run_config.timeout)
        # Resume only unfinished debate on the same question.
        resume = previous
        if resume and resume.get("query") != clean:
            resume = None
        if resume and "judge_report" in resume:
            resume = None
        result = run_debate(
            clean, client, run_config,
            previous=resume,
            on_event=on_event,
        )
        state.debate = result
        state.error = None
        state.failed_stage = None
        state.request_count = client.request_count
        state.elapsed_s = round(time.perf_counter() - started_at, 1)
        if "judge_report" in result:
            state.history.append({
                "query": result["query"],
                "verdict": parse_verdict(result["judge_report"]),
                "debate": deepcopy(result),
            })
    except DebateFailed as exc:
        state.debate = exc.debate
        state.error = str(exc)
        state.failed_stage = exc.stage
        if client is not None:
            state.request_count = client.request_count
        state.elapsed_s = round(time.perf_counter() - started_at, 1)
    except (ValueError, LLMError) as exc:
        state.error = str(exc)
        if client is not None:
            state.request_count = getattr(client, "request_count", None)
        state.elapsed_s = round(time.perf_counter() - started_at, 1)
    finally:
        state.running = False
    st.rerun()

# ── Static workspace after run / on history load ─────────────────────────
if state.error:
    st.error(state.error)

debate = state.debate
if debate and not state.running:
    completed = [k for k in STAGES if k in debate]
    st.markdown(
        render_arena_svg(
            active_stage=None,
            completed_stages=completed,
            failed_stage=state.failed_stage,
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        render_timeline(completed, failed=state.failed_stage),
        unsafe_allow_html=True,
    )
    st.markdown(
        render_stats(debate, state.request_count, state.elapsed_s),
        unsafe_allow_html=True,
    )

    if state.view_mode == "Arena View":
        _render_pairs(debate)
    else:
        _render_transcript(debate)

    if "judge_report" in debate:
        st.markdown("## Decision Intelligence Report")
        render_decision_report(debate)
        v = parse_verdict(debate["judge_report"]) or ""
        d1, d2, d3 = st.columns(3)
        with d1:
            st.download_button(
                "Download Markdown",
                to_markdown(debate),
                file_name="decision_report.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with d2:
            st.download_button(
                "Download HTML report",
                to_html(debate),
                file_name="decision_report.html",
                mime="text/html",
                use_container_width=True,
            )
        with d3:
            st.download_button(
                "Download verdict text",
                f"Verdict: {v}\n\n{debate['judge_report']}",
                file_name="verdict.txt",
                mime="text/plain",
                use_container_width=True,
            )
    elif not state.error:
        st.info("Incomplete debate: no verdict yet. Press Start / Resume to continue.")

if wrapper:
    st.markdown("</div>", unsafe_allow_html=True)
