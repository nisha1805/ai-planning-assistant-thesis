"""v1.1 evals - answer labels, review record, event log (no API key, free, deterministic).

1. Label coverage: label chosen from the tool that ran vs an independent mapping written here
   from the gold question TYPE (not from the app's tool-to-label table).
2. Record reproducibility: build a record for each gold calculation, save as JSON, reload,
   re-run on the same file. All results must reproduce.
3. Tamper detection: change one number in each saved record. Verification must fail.
4. Different-data detection: change one cell in the data. The fingerprint must differ.
5. Log privacy: write events for every question and answer. No content may appear in the file.

Run:  python evals/run_v11_evals.py
"""
import copy
import json
import tempfile
import pathlib
import pandas as pd
from common import app, GOLD, ROOT, RESULTS
from answer_labels import label_for_answer
from audit_record import build_record, record_to_json, verify_record, dataset_fingerprint
from event_log import log_event

df = pd.read_csv(ROOT / "data" / "thesis_demand_clean.csv")

# Independent expectation, by question type
EXPECTED = {"top_n": "Calculation from your data", "filter": "Calculation from your data",
            "compare": "Calculation from your data", "trend": "Calculation from your data",
            "anomaly": "Flag to review", "forecast": "Estimate, not a fact"}

calc_qs = [q for q in GOLD if "calc" in q]
out = {}

# 1 labels
lab_ok = 0
for q in calc_qs:
    s = q["calc"]
    tcs = [{"tool": s["tool"], "input": s["args"], "result": {}}]
    lab_ok += label_for_answer(tcs) == EXPECTED[q["type"]]
out["label_correct"] = f"{lab_ok}/{len(calc_qs)}"
no_tool = label_for_answer([]) == "No calculation run"
multi = label_for_answer([{"tool": "top_n_analysis"}, {"tool": "forecast_simple"}]) == "Estimate, not a fact"
out["label_edge_cases_ok"] = bool(no_tool and multi)

# 2-3 records
fp = dataset_fingerprint(df)
repro = tamper_caught = 0
for q in calc_qs:
    s = q["calc"]
    res = app.execute_tool(s["tool"], s["args"], df)
    calls = [{"tool": s["tool"], "input": s["args"], "result": res}]
    rec = json.loads(record_to_json(build_record(
        question=q["question"], answer="x", tool_calls=calls, number_check=None,
        label=EXPECTED[q["type"]], data_fingerprint=fp, n_rows=len(df), n_cols=df.shape[1],
        reviewer="Eval")))
    repro += verify_record(rec, df, app.execute_tool)["ok"]

    bad = copy.deepcopy(rec)

    def bump(o):
        """Change the first real number found; return True when done."""
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    o[k] = v + max(1, abs(v) * 0.01); return True
                if bump(v): return True
        elif isinstance(o, list):
            for i, v in enumerate(o):
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    o[i] = v + max(1, abs(v) * 0.01); return True
                if bump(v): return True
        return False
    assert bump(bad["calculations"][0]["result"]), q["id"]
    tamper_caught += not verify_record(bad, df, app.execute_tool)["ok"]
out["records_reproduced"] = f"{repro}/{len(calc_qs)}"
out["tampered_records_caught"] = f"{tamper_caught}/{len(calc_qs)}"

# 4 different data
d2 = df.copy(); d2.iloc[0, d2.columns.get_loc("total_revenue")] += 0.01
out["one_cell_change_changes_fingerprint"] = dataset_fingerprint(d2) != fp

# 5 privacy
tmp = pathlib.Path(tempfile.mkdtemp()) / "events.jsonl"
leaks = 0
for q in GOLD:
    log_event("answer_shown", "evalsession", path=tmp, answer_id=q["id"],
              label="Calculation from your data", question=q["question"],
              answer=f"The answer to {q['question']}", column="total_revenue", value=46547.05)
text = tmp.read_text()
for q in GOLD:
    leaks += q["question"] in text
leaks += ("46547" in text) + ("total_revenue" in text)
out["log_content_leaks"] = leaks
out["log_events_written"] = len(text.splitlines())

for k, v in out.items():
    print(f"{k:<40} {v}")
(RESULTS / "v11_evals.json").write_text(json.dumps(out, indent=2))
