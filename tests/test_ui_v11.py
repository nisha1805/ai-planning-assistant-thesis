"""Headless UI test (Streamlit AppTest). No API key: the chat history is pre-filled."""
import json
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
import app_thesis as app

ARGS = {"group_by": "cat_id", "metric": "total_revenue", "n": 3}


@pytest.fixture()
def at(tmp_path, monkeypatch):
    monkeypatch.setenv("DC_EVENT_LOG", "1")
    import event_log
    monkeypatch.setattr(event_log, "DEFAULT_PATH", tmp_path / "events.jsonl")
    df = pd.read_csv(app.SAMPLE_DATA_PATH)
    res = app.execute_tool("top_n_analysis", ARGS, df)
    t = AppTest.from_file(str(__import__("pathlib").Path(app.__file__)), default_timeout=60)
    t.session_state["df"] = df
    t.session_state["df_clean"] = None
    t.session_state["is_cleaned"] = False
    t.session_state["col_types"] = app.detect_column_types(df)
    t.session_state["chat_history"] = [
        {"role": "user", "content": "Top category?"},
        {"role": "assistant", "id": "abc123", "content": "FOODS leads.",
         "tool_calls": [{"tool": "top_n_analysis", "input": ARGS, "result": res}],
         "number_check": {"ok": True, "checked": 0, "unverified": [], "no_tool_called": False}},
    ]
    t.events = tmp_path / "events.jsonl"
    return t


def test_label_and_review_flow(at):
    at.run()
    assert not at.exception
    assert any("Calculation from your data" in c.value for c in at.caption)
    review_btn = next(b for b in at.button if b.key == "rev_btn_abc123")
    assert review_btn.disabled                      # no name yet
    at.text_input(key="rev_name_abc123").set_value("Test Reviewer").run()
    next(b for b in at.button if b.key == "rev_btn_abc123").click().run()
    assert any("Marked as reviewed by Test Reviewer" in s.value for s in at.success)
    events = [json.loads(l)["event"] for l in at.events.read_text().splitlines()]
    assert "answer_shown" in events and "answer_reviewed" in events
    assert events.count("answer_shown") == 1        # reruns do not double-count


def test_log_opened_event(at):
    at.run()
    at.toggle(key="log_abc123").set_value(True).run()
    events = [json.loads(l)["event"] for l in at.events.read_text().splitlines()]
    assert events.count("log_opened") == 1


def test_event_log_has_no_content(at):
    at.run()
    at.toggle(key="log_abc123").set_value(True).run()
    text = at.events.read_text()
    assert "FOODS" not in text and "Top category" not in text
