"""Layer 1 - calculation evals (no API key, free, deterministic).

Runs each analysis tool with the canonical arguments for a gold question and compares the
output with the independent pandas ground truth from build_gold.py.

Run:  python evals/run_calc_evals.py
"""
import json
import pandas as pd
from common import app, GOLD, ROOT, RESULTS, get_path, check_value

df = pd.read_csv(ROOT / "data" / "thesis_demand_clean.csv")
rows, passed, total = [], 0, 0
for q in GOLD:
    if "calc" not in q:
        continue
    spec = q["calc"]
    res = app.execute_tool(spec["tool"], spec["args"], df)
    fails = []
    for c in spec["checks"]:
        try:
            ok = check_value(get_path(res, c["path"]), c)
        except Exception as e:  # missing path counts as a failure
            ok = False
        if not ok:
            fails.append(c["path"])
    verified = res.get("verification", {}).get("passed", True) if isinstance(res, dict) else True
    ok_all = not fails and "error" not in res
    total += 1
    passed += ok_all
    rows.append({"id": q["id"], "tool": spec["tool"], "question": q["question"],
                 "pass": ok_all, "failed_checks": fails, "tool_self_verification_passed": verified})
    print(f"{'PASS' if ok_all else 'FAIL'}  {q['id']}  {spec['tool']:<22} {q['question']}"
          + (f"   <- {fails}" if fails else ""))

print(f"\nCalculation accuracy: {passed}/{total} = {passed / total:.0%}")
(RESULTS / "calc_evals.json").write_text(json.dumps({"passed": passed, "total": total, "rows": rows}, indent=2))
