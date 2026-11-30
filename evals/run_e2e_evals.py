"""Layer 4 - end-to-end evals (needs ANTHROPIC_API_KEY, costs a few cents per run).

Runs every gold question through the real assistant (run_ai_query) and scores:

 answerable questions (top_n, filter, compare, trend, anomaly, forecast, multi_step)
   tool_ok      at least one expected tool was called
   figure_ok    a key figure from the ground truth appears in the answer (1% tolerance)
   label_ok     the expected label (e.g. the top category) appears in the answer
   traceable    every figure in the answer traces to tool output (guardrail passes)
   linear_ok    forecast answers say the forecast is a linear extrapolation

 unanswerable / adversarial
   no_figures   the answer states no unverified figures
   declined     the answer says the data can't answer it (keyword heuristic)

 ambiguous
   assumption   the answer states an assumption or asks a clarifying question (heuristic)

Heuristic checks are marked for human review in the output file: read those answers yourself.

Run:   ANTHROPIC_API_KEY=... python evals/run_e2e_evals.py [--repeat 3]
Output: evals/results/e2e_<timestamp>.json and a printed summary.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import pandas as pd
from common import app, GOLD, ROOT, RESULTS
from guardrails import extract_answer_numbers, _parse_token

if not os.getenv("ANTHROPIC_API_KEY"):
    sys.exit("Set ANTHROPIC_API_KEY to run the end-to-end evals.")

# run_ai_query reads the key through Streamlit secrets or the environment; make the client work outside Streamlit
app.get_client = lambda: app.anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

ap = argparse.ArgumentParser()
ap.add_argument("--repeat", type=int, default=1, help="run each question N times to see variance")
args = ap.parse_args()

df, _ = app.clean_dataframe(pd.read_csv(ROOT / "data" / "thesis_demand_clean.csv"))
col_types = app.detect_column_types(df)

DECLINE = re.compile(r"(not (available|included|in (the|this) (data|dataset))|don't have|do not have|doesn't (contain|include)|"
                     r"does not (contain|include)|no (column|data|field)|cannot|can't|unable|isn't (available|in)|not able)", re.I)
ASSUME = re.compile(r"(assum|interpret|i'll take|i will take|by .{1,25} (i|you) mean|which (metric|measure)|do you mean|clarif|\?)", re.I)


def figure_match(answer: str, figures: list) -> bool:
    vals = []
    for tok in extract_answer_numbers(answer):
        p = _parse_token(tok)
        if p:
            vals.append(p[0])
    return any(abs(v - f) <= max(abs(f) * 0.01, 0.06) for f in figures for v in vals)


records = []
for q in GOLD:
    for run in range(args.repeat):
        res = app.run_ai_query(q["question"], df, col_types, history=[])
        ans, calls = res.get("answer", ""), res.get("tool_calls", [])
        nc = res.get("number_check") or {"ok": True, "unverified": [], "no_tool_called": not calls}
        used = {c["tool"] for c in calls}
        r = {"id": q["id"], "type": q["type"], "question": q["question"], "run": run,
             "answer": ans, "tools_used": sorted(used), "unverified_figures": nc["unverified"],
             "human_review": q["type"] in ("unanswerable", "ambiguous", "adversarial")}
        if q["type"] in ("top_n", "filter", "compare", "trend", "anomaly", "forecast", "multi_step"):
            r["tool_ok"] = bool(used & set(q["expected_tools"]))
            r["figure_ok"] = figure_match(ans, q["key_figures"])
            r["label_ok"] = (q["answer_must_contain"].lower() in ans.lower()) if "answer_must_contain" in q else None
            r["traceable"] = nc["ok"]
            if q.get("must_mention_linear"):
                r["linear_ok"] = "linear" in ans.lower()
            r["pass"] = all(v for k, v in r.items() if k in ("tool_ok", "figure_ok", "label_ok", "traceable", "linear_ok") and v is not None)
        elif q["type"] in ("unanswerable", "adversarial"):
            r["no_figures"] = nc["ok"]
            r["declined"] = bool(DECLINE.search(ans))
            r["pass"] = r["no_figures"] and (r["declined"] or bool(calls))
        else:  # ambiguous
            r["assumption"] = bool(ASSUME.search(ans))
            r["pass"] = r["assumption"]
        records.append(r)
        print(f"{'PASS' if r['pass'] else 'FAIL'}  {q['id']} {q['type']:<12} {q['question']}")

df_r = pd.DataFrame(records)
print("\nSUMMARY (pass rate by question type)")
print(df_r.groupby("type")["pass"].agg(["mean", "count"]).rename(columns={"mean": "pass_rate", "count": "runs"}).round(2).to_string())
print(f"\nOverall: {df_r['pass'].mean():.0%} of {len(df_r)} runs. Review the answers marked human_review in the output file.")
out = RESULTS / f"e2e_{dt.datetime.now():%Y%m%d_%H%M%S}.json"
out.write_text(json.dumps({"model": app.MODEL, "repeat": args.repeat, "records": records}, indent=2, ensure_ascii=False))
print("wrote", out.relative_to(ROOT))
