"""Reusable Streamlit UI fragments. All LLM/user text is HTML-escaped."""
from __future__ import annotations

from html import escape

import streamlit as st

from agents import STAGES
from formatter import ADVISORY, parse_sections, parse_verdict
from ui.arena import STAGE_AGENT

ACTIVITY_MESSAGES = {
    "pro_opening": "Pro Agent is constructing a supporting case.",
    "con_opening": "Con Agent is examining potential risks.",
    "con_rebuttal": "Con Agent is reviewing the Pro opening.",
    "pro_rebuttal": "Pro Agent is responding to opposing objections.",
    "pro_closing": "Agents are preparing their closing positions.",
    "con_closing": "Agents are preparing their closing positions.",
    "judge_report": "Judge Agent is evaluating the completed transcript.",
}

EXAMPLES = {
    "Technology": [
        "Should a 3-person student team use Streamlit for a 6-week prototype?",
        "Should our team adopt a microservices architecture for a campus project?",
    ],
    "Education": [
        "Should I pursue a research-focused master's instead of an industry role?",
        "Should our department replace written exams with project-based assessment?",
    ],
    "Business": [
        "Should a bootstrapped startup spend its first marketing budget on LinkedIn ads?",
        "Should we open-source our internal developer tools this quarter?",
    ],
    "Career": [
        "Should I accept a job offer from an early-stage startup instead of staying at my current large company?",
        "Should I switch from backend engineering into product management?",
    ],
    "General Decisions": [
        "Should our housing society install solar panels this financial year?",
        "Should we postpone a destination wedding to reduce costs?",
    ],
}


def agent_for_stage(stage: str) -> str:
    return STAGE_AGENT.get(stage, "judge")


def render_landing() -> None:
    st.markdown(
        """
<div class="brand-lockup">
  <div class="brand-kicker">Delibera AI</div>
  <h1 class="brand-title">Multi-Agent Decision Intelligence</h1>
  <p class="brand-sub">
    Three specialized agents deliberate your decision: one builds the case for it,
    one stress-tests the risks, and an independent judge weighs the full transcript.
    Academic project title: <em>Multi-Agent Debate System for Decision Support</em>.
  </p>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        """
<div class="agent-intro">
  <div class="card pro">
    <span class="pill pill-pro">Pro Agent</span>
    <h3>Builds the affirmative case</h3>
    <p>Surfaces benefits, assumptions and upside specific to your constraints.</p>
  </div>
  <div class="card con">
    <span class="pill pill-con">Con Agent</span>
    <h3>Pressure-tests the proposal</h3>
    <p>Identifies risks, hidden costs and weak evidence before you commit.</p>
  </div>
  <div class="card judge">
    <span class="pill pill-judge">Judge Agent</span>
    <h3>Delivers a reasoned verdict</h3>
    <p>Reads the full exchange and returns Pro, Con or Close — never a fake score.</p>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        """
<div class="panel" style="padding:0.95rem 1.05rem;margin-bottom:1rem">
  <strong>How deliberation works</strong>
  <div class="workflow-steps">
    <span>1 Pro opening</span><span>2 Con opening</span><span>3 Con rebuttal</span>
    <span>4 Pro rebuttal</span><span>5 Pro closing</span><span>6 Con closing</span>
    <span>7 Judge verdict</span>
  </div>
  <p style="color:var(--muted);font-size:0.88rem;margin:0.65rem 0 0">
    Openings are independent. Rebuttals see only the opposing opening. The judge sees the full transcript.
  </p>
</div>
""",
        unsafe_allow_html=True,
    )


def render_timeline(
    completed: list[str],
    active: str | None = None,
    failed: str | None = None,
) -> str:
    items = []
    for key, label in STAGES.items():
        short = label.replace(" response to ", "↔ ").replace(" opening", " open.")
        cls = "pending"
        if key == failed:
            cls = "failed"
        elif key == active:
            cls = "active"
        elif key in completed:
            cls = "done"
        items.append(
            f'<div class="tl-item {cls}" title="{escape(label)}">{escape(short)}</div>'
        )
    return f'<div class="timeline">{"".join(items)}</div>'


def render_argument_card(
    stage: str,
    text: str,
    model: str = "",
    duration_s=None,
    animate: bool = False,
) -> str:
    agent = agent_for_stage(stage)
    label = STAGES.get(stage, stage)
    meta_bits = []
    if model:
        meta_bits.append(f"Model: {escape(str(model))}")
    if duration_s is not None:
        meta_bits.append(f"{duration_s}s")
    meta = " · ".join(meta_bits)
    enter = " card-enter" if animate else ""
    return f"""
<div class="arg-card {agent}{enter}">
  <span class="pill pill-{agent}">{escape(agent.title())} Agent</span>
  <strong>{escape(label)}</strong>
  <div class="arg-meta">{meta}</div>
  <div class="arg-body">{escape(text or "—")}</div>
</div>
"""


def render_decision_report(debate: dict) -> None:
    report = debate.get("judge_report", "")
    verdict = parse_verdict(report)
    sections = parse_sections(report)
    verdict_label = verdict or "Unavailable"
    cls = verdict if verdict in ("Pro", "Con", "Close") else "Close"

    headline = {
        "Pro": "Verdict: Pro",
        "Con": "Verdict: Con",
        "Close": "Verdict: Close",
    }.get(verdict, "Verdict unavailable")

    st.markdown(
        f"""
<div class="verdict-banner {cls}">
  <span class="pill pill-judge">Judge Agent</span>
  <h2>{escape(headline)}</h2>
  <p style="color:var(--muted);margin:0">Based only on the completed debate transcript.</p>
</div>
""",
        unsafe_allow_html=True,
    )

    reasons = (
        sections.get("main reasons")
        or sections.get("preamble")
        or ("" if "strongest supporting points" in sections else sections.get("body", ""))
    )
    if reasons:
        st.markdown("#### Main reasons")
        st.markdown(
            f'<div class="arg-card judge"><div class="arg-body">{escape(reasons)}</div></div>',
            unsafe_allow_html=True,
        )

    support = sections.get("strongest supporting points", "")
    oppose = sections.get("strongest opposing points", "")
    if support or oppose:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                f'<div class="arg-card pro"><strong>Strongest supporting points</strong>'
                f'<div class="arg-body">{escape(support or "—")}</div></div>',
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f'<div class="arg-card con"><strong>Strongest opposing points</strong>'
                f'<div class="arg-body">{escape(oppose or "—")}</div></div>',
                unsafe_allow_html=True,
            )

    unresolved = (
        sections.get("unresolved questions")
        or sections.get("unresolved uncertainty")
        or ""
    )
    if unresolved:
        st.markdown("#### Unresolved questions")
        st.markdown(
            f'<div class="arg-card"><div class="arg-body">{escape(unresolved)}</div></div>',
            unsafe_allow_html=True,
        )

    limits = sections.get("decision limitations") or sections.get("limitations") or ""
    if limits:
        st.markdown("#### Decision limitations")
        st.markdown(
            f'<div class="arg-card"><div class="arg-body">{escape(limits)}</div></div>',
            unsafe_allow_html=True,
        )

    # If headings were missing, show the original response safely.
    if not reasons and not support and not oppose:
        with st.expander("Full Judge response", expanded=True):
            st.code(report, language="markdown")
    else:
        with st.expander("Full original Judge response"):
            st.code(report, language="markdown")

    with st.expander("Complete debate transcript"):
        for key, label in STAGES.items():
            if key not in debate:
                continue
            model = debate.get("models_used", {}).get(key, "unknown")
            dur = debate.get("stage_durations", {}).get(key)
            st.markdown(f"**{label}** · `{model}`" + (f" · {dur}s" if dur is not None else ""))
            st.code(debate[key], language=None)
            st.divider()

    st.warning(ADVISORY)


def render_stats(debate: dict, request_count: int | None = None, elapsed_s=None) -> str:
    completed = sum(1 for k in STAGES if k in debate)
    models = sorted({m for m in (debate.get("models_used") or {}).values() if m})
    model_txt = escape(", ".join(models) if models else "—")
    req = "—" if request_count is None else str(request_count)
    elapsed = "—" if elapsed_s is None else f"{elapsed_s:.1f}s"
    return f"""
<div class="stats-row">
  <div class="stat"><div class="label">Stages complete</div><div class="value">{completed}/7</div></div>
  <div class="stat"><div class="label">Elapsed</div><div class="value">{escape(elapsed)}</div></div>
  <div class="stat"><div class="label">API requests</div><div class="value">{escape(req)}</div></div>
  <div class="stat"><div class="label">Models used</div><div class="value" style="font-size:0.85rem">{model_txt}</div></div>
</div>
"""
