"""Local event logging for Digital Colleague.

Purpose: measure whether the transparency log and the review step are used, so the product metrics
in the PRD can be reported. Events go to a local JSONL file only. Nothing is sent anywhere.

Privacy by design: only allow-listed event names and fields are written. The question, the answer,
column names and data values are never logged. Disable completely with DC_EVENT_LOG=0.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib

EVENTS = {"answer_shown", "log_opened", "warning_shown", "answer_reviewed", "record_exported"}
FIELDS = {"answer_id", "label", "tools", "n_tool_calls", "unverified_count", "no_tool_called"}
DEFAULT_PATH = pathlib.Path(__file__).resolve().parent / "logs" / "events.jsonl"


def _clean(value):
    if isinstance(value, (bool, int)):
        return value
    if isinstance(value, str):
        return value[:80]
    if isinstance(value, (list, tuple)):
        return [str(v)[:40] for v in value][:10]
    return None


def log_event(name: str, session_id: str, path=None, **fields) -> bool:
    """Append one event. Returns True if written. Never raises: logging must not break the app."""
    if os.getenv("DC_EVENT_LOG") == "0" or name not in EVENTS:
        return False
    row = {"t": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "session": session_id, "event": name}
    for k, v in fields.items():
        if k in FIELDS and _clean(v) is not None:
            row[k] = _clean(v)
    try:
        p = pathlib.Path(path) if path else DEFAULT_PATH
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return True
    except OSError:
        return False


def summarize(path=None) -> dict:
    """Product metrics from the log. Rates are shares of answers shown."""
    p = pathlib.Path(path) if path else DEFAULT_PATH
    rows = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()] if p.exists() else []
    shown = {(r["session"], r.get("answer_id")) for r in rows if r["event"] == "answer_shown"}
    opened = {(r["session"], r.get("answer_id")) for r in rows if r["event"] == "log_opened"} & shown
    warned = {(r["session"], r.get("answer_id")) for r in rows if r["event"] == "warning_shown"} & shown
    reviewed_rows = [r for r in rows if r["event"] == "answer_reviewed"]
    reviewed = {(r["session"], r.get("answer_id")) for r in reviewed_rows} & shown
    first_open = {}
    for r in rows:
        if r["event"] == "log_opened":
            first_open.setdefault((r["session"], r.get("answer_id")), r["t"])
    reviewed_after_log = {k for k in reviewed if k in first_open and first_open[k] <= min(
        r["t"] for r in reviewed_rows if (r["session"], r.get("answer_id")) == k)}
    exported = {(r["session"], r.get("answer_id")) for r in rows if r["event"] == "record_exported"} & shown
    n = len(shown)
    rate = lambda x: round(len(x) / n, 3) if n else None
    return {"answers_shown": n, "log_opened_rate": rate(opened), "warning_rate": rate(warned),
            "reviewed_rate": rate(reviewed),
            "reviewed_after_log_opened": f"{len(reviewed_after_log)} of {len(reviewed)}",
            "exported_rate": rate(exported)}
