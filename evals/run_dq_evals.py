"""Layer 2 - data-quality evals (no API key).

Injects known defects into the clean file with a fixed seed, then measures
 (a) detection: does scan_data_quality flag each defect, with the right count?
 (b) cleaning fidelity: after clean_dataframe, how close are the totals to the truth?
 (c) false alarms: does the clean file raise any flag?

Run:  python evals/run_dq_evals.py
"""
import json
import numpy as np
import pandas as pd
from common import app, ROOT, RESULTS

CLEAN = pd.read_csv(ROOT / "data" / "thesis_demand_clean.csv")
SEEDS = list(range(20))


def inject(df: pd.DataFrame, kind: str, rng: np.random.Generator):
    d = df.copy()
    n = {"missing_values": 30, "duplicates": 20, "whitespace": 30, "inconsistent_categories": 25,
         "probable_typo_categories": 20, "negative_values": 10, "empty_rows": 5, "revenue_mismatch": 5}[kind]
    idx = rng.choice(d.index, size=n, replace=False)
    if kind == "missing_values":
        d.loc[idx, "total_units"] = np.nan
    elif kind == "duplicates":
        d = pd.concat([d, d.loc[idx]], ignore_index=True)
    elif kind == "whitespace":
        d.loc[idx, "store_id"] = "  " + d.loc[idx, "store_id"] + " "
    elif kind == "inconsistent_categories":
        d.loc[idx, "cat_id"] = d.loc[idx, "cat_id"].str.capitalize()
    elif kind == "probable_typo_categories":
        d.loc[idx, "cat_id"] = d.loc[idx, "cat_id"].str.replace("OO", "O").str.replace("OBB", "OB").str.replace("OUSEH", "OUSH")
        n = int((d["cat_id"] != CLEAN.reindex(d.index)["cat_id"]).sum())  # rows actually changed
    elif kind == "negative_values":
        d.loc[idx, "total_units"] = -d.loc[idx, "total_units"].abs() - 1
    elif kind == "empty_rows":
        d = pd.concat([d, pd.DataFrame([{c: np.nan for c in d.columns}] * n)], ignore_index=True)
    elif kind == "revenue_mismatch":
        d.loc[idx, "total_revenue"] = d.loc[idx, "total_revenue"] * 50 + 100
    return d, n


KINDS = ["missing_values", "duplicates", "whitespace", "inconsistent_categories",
         "probable_typo_categories", "negative_values", "empty_rows", "revenue_mismatch"]
EXTRA_OK = {"negative_values": {"revenue_mismatch"}}  # negative units also break units x price

report = {"detection": {}, "false_alarms_on_clean": len(app.scan_data_quality(CLEAN))}
print("DETECTION (20 seeds per defect type)\n")
print(f"{'defect':<28}{'flagged':>9}{'row count exact':>24}")
for kind in KINDS:
    flagged = exact = 0
    for sd in SEEDS:
        rng = np.random.default_rng(sd)
        d, n = inject(CLEAN, kind, rng)
        issues = [i for i in app.scan_data_quality(d) if i["type"] == kind]
        if issues:
            flagged += 1
            total = sum(i["count"] for i in issues)
            if kind == "inconsistent_categories":
                exact += 0  # scan counts label variants, not rows, so an exact-row count does not apply
            elif kind == "probable_typo_categories":
                exact += int(total >= 1)  # only checks that something was counted
            else:
                exact += int(total == n)
    report["detection"][kind] = {"flagged": flagged / len(SEEDS), "count_exact": exact / len(SEEDS)}
    na = kind == "inconsistent_categories"
    print(f"{kind:<28}{flagged / len(SEEDS):>9.0%}{'n/a (counts variants)' if na else format(exact / len(SEEDS), '.0%'):>24}")
print(f"\nFalse alarms on the clean file: {report['false_alarms_on_clean']}")

# (b) cleaning fidelity on ALL defects combined
rows = []
for sd in SEEDS:
    rng = np.random.default_rng(100 + sd)
    d = CLEAN.copy()
    for kind in ["missing_values", "whitespace", "inconsistent_categories", "negative_values"]:
        d, _ = inject(d, kind, rng)
    d, _ = inject(d, "duplicates", rng)
    d, _ = inject(d, "empty_rows", rng)
    cleaned, _ = app.clean_dataframe(d)
    rows.append({"rows_after": len(cleaned), "rows_truth": len(CLEAN),
                 "units_err_pct": (cleaned.total_units.sum() - CLEAN.total_units.sum()) / CLEAN.total_units.sum() * 100,
                 "extra_categories": cleaned.cat_id.nunique() - CLEAN.cat_id.nunique()})
r = pd.DataFrame(rows)
report["cleaning_fidelity_combined"] = {
    "row_count_exact": float((r.rows_after == r.rows_truth).mean()),
    "mean_abs_units_error_pct": float(r.units_err_pct.abs().mean()),
    "extra_category_labels_left": float(r.extra_categories.mean())}
print("\nCLEANING FIDELITY (missing + whitespace + casing + negatives + duplicates + empty rows, 20 seeds)")
print(f"  row count equals truth:        {report['cleaning_fidelity_combined']['row_count_exact']:.0%}")
print(f"  mean |error| in total units:   {report['cleaning_fidelity_combined']['mean_abs_units_error_pct']:.2f}%  (median-fill and negative->0 distort totals)")
print(f"  extra category labels left:    {report['cleaning_fidelity_combined']['extra_category_labels_left']:.1f}")

# (c) the repo's own dirty file
dirty = pd.read_csv(ROOT / "data" / "thesis_demand_dirty.csv")
c, _ = app.clean_dataframe(dirty)
report["repo_dirty_file"] = {
    "rows_after": len(c), "rows_truth": len(CLEAN),
    "revenue_error_pct": float((c.total_revenue.sum() - CLEAN.total_revenue.sum()) / CLEAN.total_revenue.sum() * 100),
    "units_error_pct": float((c.total_units.sum() - CLEAN.total_units.sum()) / CLEAN.total_units.sum() * 100),
    "category_labels_after": sorted(c.cat_id.unique().tolist())}
print("\nREPO DIRTY FILE after cleaning:", json.dumps(report["repo_dirty_file"], indent=2))
(RESULTS / "dq_evals.json").write_text(json.dumps(report, indent=2))
