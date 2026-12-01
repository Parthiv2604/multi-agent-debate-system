"""SVG debate arena visualization driven by real stage state."""
from __future__ import annotations

from html import escape

STAGE_AGENT = {
    "pro_opening": "pro",
    "con_opening": "con",
    "con_rebuttal": "con",
    "pro_rebuttal": "pro",
    "pro_closing": "pro",
    "con_closing": "con",
    "judge_report": "judge",
}

# Paths that should animate while a stage is active.
ACTIVE_PATHS = {
    "pro_opening": ["pro-out"],
    "con_opening": ["con-out"],
    "con_rebuttal": ["pro-to-con", "con-out"],
    "pro_rebuttal": ["con-to-pro", "pro-out"],
    "pro_closing": ["pro-to-judge"],
    "con_closing": ["con-to-judge"],
    "judge_report": ["pro-to-judge", "con-to-judge", "judge-glow"],
}


def _node_class(agent: str, active: str | None, completed_agents: set[str]) -> str:
    classes = ["arena-node", agent]
    if active == agent:
        classes.append("active")
    elif agent in completed_agents:
        classes.append("done")
    else:
        classes.append("idle")
    return " ".join(classes)


def render_arena_svg(
    active_stage: str | None = None,
    completed_stages: list[str] | None = None,
    failed_stage: str | None = None,
) -> str:
    """Return HTML for the three-agent arena. State must reflect real progress."""
    completed = set(completed_stages or [])
    active_agent = STAGE_AGENT.get(active_stage) if active_stage else None
    completed_agents = {STAGE_AGENT[s] for s in completed if s in STAGE_AGENT}
    # Judge only lights when its stage starts or finishes.
    if "judge_report" not in completed and active_stage != "judge_report":
        completed_agents.discard("judge")

    paths = set(ACTIVE_PATHS.get(active_stage or "", []))
    status = "Deliberation idle"
    if failed_stage:
        status = f"Paused after failure at {escape(failed_stage.replace('_', ' '))}"
    elif active_stage:
        status = f"Active: {escape(active_stage.replace('_', ' '))}"
    elif "judge_report" in completed:
        status = "Verdict delivered"
    elif completed:
        status = f"{len(completed)} of 7 stages complete"

    def path_cls(name: str) -> str:
        return "path-flow active" if name in paths else "path-flow"

    pro_cls = _node_class("pro", active_agent, completed_agents)
    con_cls = _node_class("con", active_agent, completed_agents)
    judge_cls = _node_class("judge", active_agent, completed_agents)

    return f"""
<div class="arena-wrap" role="img" aria-label="Debate arena: {status}">
<svg class="arena-svg" viewBox="0 0 900 320" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="soft"><feGaussianBlur stdDeviation="6"/></filter>
    <linearGradient id="gpro" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#34d399"/><stop offset="100%" stop-color="#059669"/>
    </linearGradient>
    <linearGradient id="gcon" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#fb7185"/><stop offset="100%" stop-color="#e11d48"/>
    </linearGradient>
    <linearGradient id="gjudge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#c4b5fd"/><stop offset="100%" stop-color="#7c3aed"/>
    </linearGradient>
  </defs>

  <!-- communication paths -->
  <path class="{path_cls('pro-to-con')}" d="M210 150 C 320 90, 420 90, 520 150"
        fill="none" stroke="#94a3b8" stroke-width="2"/>
  <path class="{path_cls('con-to-pro')}" d="M520 170 C 420 230, 320 230, 210 170"
        fill="none" stroke="#94a3b8" stroke-width="2"/>
  <path class="{path_cls('pro-to-judge')}" d="M190 190 C 250 250, 330 275, 450 275"
        fill="none" stroke="#94a3b8" stroke-width="2"/>
  <path class="{path_cls('con-to-judge')}" d="M540 190 C 480 250, 570 275, 450 275"
        fill="none" stroke="#94a3b8" stroke-width="2"/>
  <path class="{path_cls('pro-out')}" d="M120 120 C 140 70, 180 55, 220 80"
        fill="none" stroke="#34d399" stroke-width="1.5"/>
  <path class="{path_cls('con-out')}" d="M610 120 C 590 70, 550 55, 510 80"
        fill="none" stroke="#fb7185" stroke-width="1.5"/>
  <circle class="{path_cls('judge-glow')}" cx="450" cy="275" r="46"
          fill="none" stroke="#8b5cf6" stroke-width="1.5"/>

  <!-- Pro -->
  <g class="{pro_cls}" transform="translate(120,110)">
    <circle class="pulse" cx="70" cy="50" r="54" fill="none" stroke="#34d399" stroke-width="2" opacity="0.5"/>
    <circle cx="70" cy="50" r="42" fill="url(#gpro)" opacity="0.95"/>
    <text x="70" y="46" text-anchor="middle" fill="#04140f" font-size="13" font-weight="700" font-family="DM Sans,sans-serif">PRO</text>
    <text x="70" y="64" text-anchor="middle" fill="#04140f" font-size="10" font-family="DM Sans,sans-serif">supports</text>
    <path class="check" d="M52 50 l10 10 18-20" fill="none" stroke="#ecfdf5" stroke-width="3"/>
  </g>

  <!-- Con -->
  <g class="{con_cls}" transform="translate(520,110)">
    <circle class="pulse" cx="70" cy="50" r="54" fill="none" stroke="#fb7185" stroke-width="2" opacity="0.5"/>
    <circle cx="70" cy="50" r="42" fill="url(#gcon)" opacity="0.95"/>
    <text x="70" y="46" text-anchor="middle" fill="#2a0610" font-size="13" font-weight="700" font-family="DM Sans,sans-serif">CON</text>
    <text x="70" y="64" text-anchor="middle" fill="#2a0610" font-size="10" font-family="DM Sans,sans-serif">challenges</text>
    <path class="check" d="M52 50 l10 10 18-20" fill="none" stroke="#fff1f2" stroke-width="3"/>
  </g>

  <!-- Judge -->
  <g class="{judge_cls}" transform="translate(380,230)">
    <circle class="pulse" cx="70" cy="45" r="48" fill="none" stroke="#a78bfa" stroke-width="2" opacity="0.5"/>
    <circle cx="70" cy="45" r="38" fill="url(#gjudge)" opacity="0.95"/>
    <text x="70" y="42" text-anchor="middle" fill="#1e1038" font-size="12" font-weight="700" font-family="DM Sans,sans-serif">JUDGE</text>
    <text x="70" y="58" text-anchor="middle" fill="#1e1038" font-size="10" font-family="DM Sans,sans-serif">evaluates</text>
    <path class="check" d="M54 45 l8 8 16-16" fill="none" stroke="#f5f3ff" stroke-width="3"/>
  </g>

  <text x="450" y="28" text-anchor="middle" fill="#93a4c3" font-size="12" font-family="DM Sans,sans-serif">{status}</text>
</svg>
</div>
"""
