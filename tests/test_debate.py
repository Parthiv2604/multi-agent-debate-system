"""Report Table 9.1. A fake model is used, so no key or quota is needed.
These tests check data flow and failure handling, not the quality of model replies."""
import pytest
import requests

from agents import STAGES
from config import Config, load_config
from controller import DebateFailed, run_debate
from formatter import parse_sections, parse_verdict, to_html, to_markdown
from llm_client import LLMError, OpenRouterClient
from ui.arena import render_arena_svg
from ui.components import render_argument_card

CONFIG = Config("test-key", ("a:free", "b:free"), ("a:free",))
QUERY = "Should our student team use Streamlit for a six-week prototype?"


class Response:
    def __init__(self, status=200, data=None):
        self.status_code, self._data = status, data

    def json(self):
        return self._data


def reply(text, finish="stop"):
    return Response(data={"choices": [{"message": {"content": text},
                                       "finish_reason": finish}]})


class Fake:
    """Returns a marked reply per call and records every prompt."""
    def __init__(self, verdict="Close", fail_at=None):
        self.calls, self.verdict, self.fail_at = [], verdict, fail_at

    def complete(self, messages, models, stage="", is_usable=bool):
        self.calls.append((stage, messages[1]["content"]))
        if stage == self.fail_at:
            raise LLMError("empty reply")
        text = (f"Verdict: {self.verdict}\nMain reasons: information is missing."
                if stage == "judge_report" else f"MARK-{stage} " + "x" * 90)
        assert is_usable(text)
        return text, models[0]

    def prompt(self, stage):
        return dict(self.calls)[stage]


@pytest.mark.parametrize("query", ["", "   \n "])
def test_tc01_empty_query_makes_no_call(query):
    fake = Fake()
    with pytest.raises(ValueError):
        run_debate(query, fake, CONFIG)
    assert fake.calls == []


def test_tc02_openings_are_independent():
    fake = Fake()
    run_debate(QUERY, fake, CONFIG)
    assert [s for s, _ in fake.calls] == list(STAGES)
    assert "MARK-" not in fake.prompt("pro_opening") + fake.prompt("con_opening")


def test_tc03_tc04_rebuttals_receive_opposing_opening_only():
    fake = Fake()
    run_debate(QUERY, fake, CONFIG)
    assert "MARK-pro_opening" in fake.prompt("con_rebuttal")
    assert "MARK-con_opening" in fake.prompt("pro_rebuttal")
    assert "MARK-con_rebuttal" not in fake.prompt("pro_rebuttal")


def test_tc05_judge_receives_all_stages():
    fake = Fake()
    debate = run_debate(QUERY, fake, CONFIG)
    for stage in list(STAGES)[:-1]:
        assert debate[stage] in fake.prompt("judge_report")


def test_tc06_bad_key_stops_at_first_call():
    calls = []

    def post(*args, **kwargs):
        calls.append(1)
        return Response(401, {"error": {"message": "bad key"}})

    with pytest.raises(DebateFailed) as info:
        run_debate(QUERY, OpenRouterClient("secret", post=post), CONFIG)
    assert len(calls) == 1 and "judge_report" not in info.value.debate
    assert "secret" not in str(info.value)


def test_tc07_missing_response_marks_incomplete_then_resumes():
    with pytest.raises(DebateFailed) as info:
        run_debate(QUERY, Fake(fail_at="pro_closing"), CONFIG)
    partial = info.value.debate
    assert info.value.stage == "pro_closing"
    with pytest.raises(ValueError):
        to_markdown(partial)
    fake = Fake()
    done = run_debate(QUERY, fake, CONFIG, previous=partial)
    assert [s for s, _ in fake.calls] == ["pro_closing", "con_closing", "judge_report"]
    assert "Judge verdict" in to_markdown(done)


def test_tc08_close_verdict_is_supported():
    debate = run_debate(QUERY, Fake(verdict="Close"), CONFIG)
    assert parse_verdict(debate["judge_report"]) == "Close"


@pytest.mark.parametrize("text,expected", [
    ("**Verdict:** Pro", "Pro"), ("## Verdict: Con", "Con"),
    ("I like both.", None), ("Verdict: Pro\nVerdict: Con", None),
])
def test_verdict_parsing(text, expected):
    assert parse_verdict(text) == expected


@pytest.mark.parametrize("first", [
    Response(429, {"error": {"message": "provider busy"}}),
    Response(404, {}), Response(200, {"error": {"code": 502, "message": "down"}}),
    reply(""), reply(None), reply("cut", finish="length"), requests.Timeout(),
])
def test_falls_back_to_next_model(first):
    queue = [first, reply("good answer")]

    def post(*args, **kwargs):
        item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    text, _ = OpenRouterClient("k", post=post).complete([], ("a:free", "b:free"))
    assert text == "good answer"


def test_daily_limit_does_not_waste_more_requests():
    calls = []

    def post(*args, **kwargs):
        calls.append(1)
        return Response(429, {"error": {"message": "limit: free-models-per-day"}})

    with pytest.raises(LLMError, match="Daily free"):
        OpenRouterClient("k", post=post).complete([], ("a:free", "b:free"))
    assert len(calls) == 1


def test_paid_model_is_refused(monkeypatch):
    monkeypatch.setenv("MODELS", "openai/gpt-4o-mini")
    with pytest.raises(ValueError, match="not a free model"):
        load_config()


def test_on_event_lifecycle_and_durations():
    events = []
    debate = run_debate(QUERY, Fake(), CONFIG, on_event=events.append)
    types = [e["type"] for e in events]
    assert types.count("stage_started") == 7
    assert types.count("stage_completed") == 7
    assert "stage_failed" not in types
    assert set(debate["stage_durations"]) == set(STAGES)
    assert all(isinstance(v, float) for v in debate["stage_durations"].values())
    assert events[0]["stage"] == "pro_opening"
    assert events[-1]["type"] == "stage_completed"
    assert events[-1]["stage"] == "judge_report"
    assert "text" in events[-1] and "model" in events[-1]


def test_on_stage_legacy_callback_still_works():
    seen = []
    run_debate(QUERY, Fake(), CONFIG, on_stage=lambda s, label: seen.append(s))
    assert seen == list(STAGES)


def test_resume_emits_restored_then_remaining():
    with pytest.raises(DebateFailed) as info:
        run_debate(QUERY, Fake(fail_at="pro_closing"), CONFIG)
    partial = info.value.debate
    events = []
    run_debate(QUERY, Fake(), CONFIG, previous=partial, on_event=events.append)
    restored = [e for e in events if e["type"] == "stage_restored"]
    started = [e for e in events if e["type"] == "stage_started"]
    assert {e["stage"] for e in restored} == {
        "pro_opening", "con_opening", "con_rebuttal", "pro_rebuttal",
    }
    assert [e["stage"] for e in started] == [
        "pro_closing", "con_closing", "judge_report",
    ]


def test_stage_failed_event():
    events = []
    with pytest.raises(DebateFailed):
        run_debate(
            QUERY, Fake(fail_at="con_opening"), CONFIG, on_event=events.append,
        )
    assert any(e["type"] == "stage_failed" and e["stage"] == "con_opening"
               for e in events)


def test_parse_sections_and_html_report_escapes():
    text = (
        "Verdict: Pro\n\nMain reasons\nBecause A.\n\n"
        "Strongest supporting points\n- upside\n\n"
        "Strongest opposing points\n- risk\n\n"
        "Unresolved questions\nNeed runway data."
    )
    sections = parse_sections(text)
    assert "because a." in sections["main reasons"].lower()
    assert "upside" in sections["strongest supporting points"]
    debate = run_debate(QUERY, Fake(verdict="Pro"), CONFIG)
    debate["judge_report"] = text + "\n<script>alert(1)</script>"
    html = to_html(debate)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "Verdict: Pro" in html


def test_request_count_increments_per_attempt():
    queue = [
        Response(404, {}),
        reply("good answer that is long enough to pass"),
    ]

    def post(*args, **kwargs):
        return queue.pop(0)

    client = OpenRouterClient("k", post=post)
    client.complete([], ("a:free", "b:free"))
    assert client.request_count == 2


def test_ui_helpers_escape_html():
    card = render_argument_card(
        "pro_opening", "<img src=x onerror=alert(1)>", "m:free", 1.2,
    )
    assert "<img src=x" not in card
    assert "&lt;img" in card
    svg = render_arena_svg("pro_opening", ["pro_opening"])
    assert "arena-node" in svg and "active" in svg


def test_usage_guard_blocks_after_session_limit():
    from usage_guard import MAX_DEBATES_PER_SESSION, guard_may_start, mark_debate_started

    class S(dict):
        def __getattr__(self, k):
            return self.get(k)

        def __setattr__(self, k, v):
            self[k] = v

    state = S(running=False, debates_started=0, last_debate_started_at=0)
    assert guard_may_start(state) is None
    for _ in range(MAX_DEBATES_PER_SESSION):
        mark_debate_started(state)
    assert "limit" in (guard_may_start(state) or "").lower()


def test_load_config_reads_env(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("MODELS", "openrouter/free")
    cfg = load_config()
    assert cfg.api_key == "test-key"
    assert cfg.models == ("openrouter/free",)
