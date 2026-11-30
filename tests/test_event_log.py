import json
from event_log import log_event, summarize


def read(p):
    return [json.loads(l) for l in p.read_text().splitlines()]


def test_writes_allowed_event(tmp_path):
    p = tmp_path / "e.jsonl"
    assert log_event("answer_shown", "s1", path=p, answer_id="a1", label="Estimate, not a fact")
    assert read(p)[0]["event"] == "answer_shown"


def test_content_fields_are_dropped(tmp_path):
    p = tmp_path / "e.jsonl"
    log_event("answer_shown", "s1", path=p, answer_id="a1", question="secret question",
              answer="secret answer", column="salary", value=123456)
    text = p.read_text()
    assert "secret" not in text and "salary" not in text and "123456" not in text


def test_unknown_event_not_written(tmp_path):
    p = tmp_path / "e.jsonl"
    assert not log_event("free_text", "s1", path=p)
    assert not p.exists()


def test_env_switch_disables(tmp_path, monkeypatch):
    monkeypatch.setenv("DC_EVENT_LOG", "0")
    p = tmp_path / "e.jsonl"
    assert not log_event("answer_shown", "s1", path=p, answer_id="a1")
    assert not p.exists()


def test_unwritable_path_does_not_raise(tmp_path):
    f = tmp_path / "file"; f.write_text("x")
    assert log_event("answer_shown", "s1", path=f / "sub" / "e.jsonl") is False


def test_summary_rates(tmp_path):
    p = tmp_path / "e.jsonl"
    for i in range(4):
        log_event("answer_shown", "s", path=p, answer_id=f"a{i}")
    log_event("warning_shown", "s", path=p, answer_id="a0")
    log_event("log_opened", "s", path=p, answer_id="a1")
    log_event("answer_reviewed", "s", path=p, answer_id="a1")
    log_event("answer_reviewed", "s", path=p, answer_id="a2")
    s = summarize(p)
    assert s["answers_shown"] == 4 and s["log_opened_rate"] == 0.25
    assert s["warning_rate"] == 0.25 and s["reviewed_rate"] == 0.5
    assert s["reviewed_after_log_opened"] == "1 of 2"


def test_summary_of_missing_file(tmp_path):
    assert summarize(tmp_path / "none.jsonl")["answers_shown"] == 0
