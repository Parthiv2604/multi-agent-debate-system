"""Presentation helpers for the Streamlit interface."""
from ui.arena import STAGE_AGENT, render_arena_svg
from ui.components import (
    ACTIVITY_MESSAGES,
    EXAMPLES,
    agent_for_stage,
    render_argument_card,
    render_decision_report,
    render_landing,
    render_timeline,
)
from ui.theme import inject_theme

__all__ = [
    "ACTIVITY_MESSAGES",
    "EXAMPLES",
    "STAGE_AGENT",
    "agent_for_stage",
    "inject_theme",
    "render_arena_svg",
    "render_argument_card",
    "render_decision_report",
    "render_landing",
    "render_timeline",
]
