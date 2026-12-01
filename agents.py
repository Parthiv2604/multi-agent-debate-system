"""The seven debate stages and the context each one may see (report Table 5.4)."""
from __future__ import annotations

from prompts import build_messages

# stage key -> label shown to the user and to the Judge, in execution order
STAGES = {
    "pro_opening": "Pro opening",
    "con_opening": "Con opening",
    "con_rebuttal": "Con response to Pro opening",
    "pro_rebuttal": "Pro response to Con opening",
    "pro_closing": "Pro closing",
    "con_closing": "Con closing",
    "judge_report": "Judge verdict",
}


def transcript(debate: dict) -> str:
    return "\n\n".join(
        f"[{label}]\n{debate[key]}"
        for key, label in STAGES.items()
        if key != "judge_report" and key in debate
    )


def messages_for(stage: str, d: dict) -> list:
    query = {"query": d["query"]}
    if stage == "judge_report":
        return build_messages("judge", "judge", {**query, "transcript": transcript(d)})

    side, kind = stage.split("_")
    other = "con" if side == "pro" else "pro"
    if kind == "opening":  # independent: neither side sees the other
        return build_messages(side, stage, query)
    if kind == "rebuttal":
        return build_messages(side, "rebuttal", {
            **query,
            "your_opening": d[f"{side}_opening"],
            "opposing_opening": d[f"{other}_opening"],
        })
    return build_messages(side, "closing", {
        **query,
        "your_opening": d[f"{side}_opening"],
        "your_rebuttal": d[f"{side}_rebuttal"],
        "opposing_rebuttal": d[f"{other}_rebuttal"],
    })
