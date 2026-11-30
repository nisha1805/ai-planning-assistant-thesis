"""Review and export record for Digital Colleague.

Why: in the thesis, 11 of 11 participants said accountability stays with the human and 9 of 11
said regulated work needs an auditable record. This lets a person mark an answer as reviewed and
export a record they can keep.

What the record is: a local JSON file. It says who reviewed the answer, what was asked, which
calculations ran with which inputs and results, and a fingerprint of the data file used.
What it is NOT: proof that the answer is right, or a tamper-proof audit trail (no login, no
signature, no append-only storage; the Gatekeeper project covers that).

verify_record() re-runs the recorded calculations on a data file and checks that the results
reproduce, so a reader can confirm the record matches the data.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math

SCHEMA_VERSION = 1
STATEMENT = ("The named person states that they reviewed this answer. This record does not prove "
             "that the answer is correct.")


def _default(o):
    if hasattr(o, "item"):          # numpy scalars
        return o.item()
    if hasattr(o, "isoformat"):
        return o.isoformat()
    return str(o)


def _plain(obj):
    """Round-trip through JSON so numpy types and tuples become plain JSON values."""
    return json.loads(json.dumps(obj, default=_default))


def dataset_fingerprint(df) -> str:
    """SHA-256 of the dataframe as canonical CSV. Same data in, same fingerprint out."""
    return hashlib.sha256(df.to_csv(index=False).encode("utf-8")).hexdigest()


def build_record(*, question, answer, tool_calls, number_check, label,
                 data_fingerprint, n_rows, n_cols, reviewer, now=None) -> dict:
    reviewer = (reviewer or "").strip()
    if not reviewer:
        raise ValueError("A reviewer name is required.")
    now = now or dt.datetime.now(dt.timezone.utc)
    return _plain({
        "schema_version": SCHEMA_VERSION,
        "created_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "statement": STATEMENT,
        "reviewer": reviewer,
        "question": question,
        "answer": answer,
        "answer_type": label,
        "figure_check": number_check,
        "data": {"fingerprint_sha256": data_fingerprint, "rows": n_rows, "columns": n_cols},
        "calculations": [{"tool": tc["tool"], "input": tc["input"], "result": tc["result"]}
                         for tc in (tool_calls or [])],
    })


def record_to_json(record: dict) -> str:
    return json.dumps(record, indent=2, ensure_ascii=False)


def _same(a, b, rel=1e-9, abs_=1e-9) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=rel, abs_tol=abs_)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    return a == b


def verify_record(record: dict, df, execute) -> dict:
    """Re-run every recorded calculation on `df` and compare with the recorded results.

    `execute(tool_name, tool_input, df)` is the app's tool dispatcher; it is passed in so this
    module does not import the app.
    Returns {"data_matches": bool, "calls": [{"tool", "reproduced"}], "ok": bool}.
    """
    data_matches = dataset_fingerprint(df) == record["data"]["fingerprint_sha256"]
    calls = []
    for c in record["calculations"]:
        try:
            fresh = _plain(execute(c["tool"], c["input"], df))
            ok = _same(fresh, c["result"])
        except Exception:
            ok = False
        calls.append({"tool": c["tool"], "reproduced": ok})
    return {"data_matches": data_matches, "calls": calls,
            "ok": data_matches and all(x["reproduced"] for x in calls)}
