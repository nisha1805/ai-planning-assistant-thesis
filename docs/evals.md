# Evals

Four layers, from cheapest to most realistic. The first three need no API key and run in CI. All ground truth is computed independently of the app (plain pandas or numpy, or injected on purpose), so the app is not graded against itself.

| Layer | Script | Needs API key | What it measures |
| --- | --- | --- | --- |
| 1. Calculation | `evals/run_calc_evals.py` | No | Do the 7 analysis tools return the right numbers? 20 checks against pandas ground truth |
| 2. Data quality | `evals/run_dq_evals.py` | No | Are injected defects detected, and how close are totals after cleaning? 8 defect types x 20 seeds |
| 3. Guardrail | `evals/run_guardrail_evals.py` | No | Does the number-traceability check accept faithful figures and catch altered ones? 118 real figures |
| 4. End to end | `evals/run_e2e_evals.py` | Yes | Does the live assistant pick the right tool, report the right figure, stay traceable, decline unanswerable questions? 33 gold questions |

```
pip install -r requirements.txt -r requirements-dev.txt
python evals/build_gold.py          # regenerates evals/gold_questions.json
python evals/run_calc_evals.py
python evals/run_dq_evals.py
python evals/run_guardrail_evals.py
python evals/run_v11_evals.py
ANTHROPIC_API_KEY=... python evals/run_e2e_evals.py --repeat 3
```

## Results (30 November 2026)

**Layer 1, calculation: 20/20 (100%).** Top-N, filter, compare, trend, anomaly and forecast tools match independent pandas results. This is the expected result for simple arithmetic; the risk is in the layers around it.

**Layer 2, data quality.**

| Defect injected | Flagged | Count exact |
| --- | --- | --- |
| Missing values | 100% | 100% |
| Duplicate rows | 100% | 100% |
| Whitespace | 100% | 100% |
| Inconsistent casing | 100% | n/a (counts label variants, not rows) |
| Probable typos in category labels | 100% | counted, not checked for exactness |
| Negative values | 100% | 100% |
| Empty rows | 100% | 100% |
| Revenue not equal to units x price | 100% | 100% |

False alarms on the clean file: 0. After cleaning a file with six defect types combined, row count matched the truth in 20 of 20 runs and total units were off by 2.8% on average (median-fill and negative-to-zero change the totals). On the repo's own dirty file, after cleaning: 905 rows against 896 true rows (9 duplicates remain because they differ by a typo), 2 typo labels remain (flagged, not fixed), total revenue is 20.2% too high (eight revenue values are 50x their real size, flagged but not fixed, plus the 9 leftover duplicates), total units are 0.4% low.

**Layer 3, guardrail.** 118 of 118 faithful figures accepted (rounded, with $, % or k). Altered figures flagged: 92% at 1% change, 99% at 5%, 98% at 10%, 97% at 50%. The misses are coincidences where the altered value lands within rounding distance of another number in the same result.

**v1.1 checks (`run_v11_evals.py`).**

| Check | Result |
| --- | --- |
| Answer label vs an independent mapping by question type (20 calculations) | 20/20; no-tool and mixed-tool edge cases correct |
| Review record saved as JSON, reloaded, re-run on the same file | 20/20 reproduce |
| One number changed in each saved record | 20/20 caught |
| One cell changed in the data | Fingerprint changes |
| Event log fed every gold question, answer text, a column name and a value | 0 content leaks |

These are code checks. They show the record is consistent and the log is clean. They do not show that anyone finds the label or the review step useful.

**Layer 4, end to end: not yet run.** The runner is written and its scoring code was checked with a stub assistant. It needs a live run. I will publish the pass rates by question type and read every unanswerable, ambiguous and adversarial answer by hand.

## How to read these numbers

- The injected defects are synthetic and the dataset is small (896 rows, one retail source). Real files will break in ways these do not.
- Layer 3 measures the check on sentences built from tool output. It does not yet measure the check on real model answers; layer 4 does.
- The guardrail checks that figures match tool output. It does not check that the right tool was chosen, or that the words around the figure are true.
- Pass or fail for "declined" and "assumption" in layer 4 uses keyword matching. Those answers are marked for human review.
