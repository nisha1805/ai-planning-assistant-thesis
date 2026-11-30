"""Layer 3 - guardrail evals (no API key).

How good is check_numbers_traceable at telling a faithful sentence from an altered one?

 - Faithful: take real tool results, write the figures the way an LLM might (rounded,
   with $, %, k suffix) -> the guardrail should accept them (false-alarm rate).
 - Altered:  same sentences with the figure changed by +/-1%, 5%, 10%, 50% -> the
   guardrail should flag them (catch rate).

Run:  python evals/run_guardrail_evals.py
"""
import json
import random
import pandas as pd
from common import app, GOLD, ROOT, RESULTS
from guardrails import check_numbers_traceable

df = pd.read_csv(ROOT / "data" / "thesis_demand_clean.csv")
random.seed(7)


def leaves(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("verification", "historical", "trend", "confidence_note"):
                continue
            yield from leaves(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:3]):
            yield from leaves(v, f"{path}.{i}")
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        yield path, float(obj)


def fmt(v, is_pct):
    if is_pct:
        return f"{v:.1f}%"
    opts = [f"${v:,.0f}", f"{v:,.2f}", f"{v:,.0f}"]
    if abs(v) >= 1000:
        opts.append(f"${v / 1000:.1f}k")
    return random.choice(opts)


cases = []
for q in GOLD:
    if "calc" not in q:
        continue
    res = app.execute_tool(q["calc"]["tool"], q["calc"]["args"], df)
    tc = [{"tool": q["calc"]["tool"], "input": q["calc"]["args"], "result": res}]
    for path, v in leaves(res):
        pct = "pct" in path
        if abs(v) <= 10 and not pct:
            continue  # the guardrail ignores small bare counts by design
        cases.append((tc, v, pct))

report = {"n_cases": len(cases), "modes": {}}
print(f"{len(cases)} figures from real tool results\n")
for mode in ("none", "amounts", "all"):
    random.seed(7)
    faithful_ok = sum(check_numbers_traceable(f"The figure is {fmt(v, pct)}.", tc, derived=mode)["ok"]
                      for tc, v, pct in cases)
    rep = {"faithful_accepted": faithful_ok / len(cases), "catch_rate_by_change": {}}
    print(f"derived='{mode}'   faithful figures accepted: {faithful_ok}/{len(cases)} = {faithful_ok / len(cases):.0%}")
    line = []
    for delta in (0.01, 0.05, 0.10, 0.50):
        caught = 0
        for tc, v, pct in cases:
            altered = v * (1 + delta * random.choice([-1, 1]))
            caught += not check_numbers_traceable(f"The figure is {fmt(altered, pct)}.", tc, derived=mode)["ok"]
        rep["catch_rate_by_change"][f"{delta:.0%}"] = caught / len(cases)
        line.append(f"{delta:.0%}: {caught / len(cases):.0%}")
    print("   altered figure flagged -> " + "   ".join(line) + "\n")
    report["modes"][mode] = rep
(RESULTS / "guardrail_evals.json").write_text(json.dumps(report, indent=2))
