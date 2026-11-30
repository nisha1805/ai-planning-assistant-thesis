# Digital Colleague: AI Planning Assistant

An AI assistant that reads a sales or demand file, cleans it, answers plain-English questions about it, and shows how every number was calculated. Built to test one question: **what makes a planner trust an AI's numbers?**

MBA thesis proof of concept, Macromedia University Munich. Research questions: RQ1 what builds manager trust in AI recommendations, RQ2 does AI-assisted planning improve efficiency.

**Status: working prototype, tested on one public dataset.** Backed by interview research (11 people, self-reported); no observed-behaviour test yet. The live-model evaluation and the user test are the next steps (see [What is not done yet](#what-is-not-done-yet)).

**Case study:** [one-page story](docs/case-study.md) · [PRD](docs/prd.md) · [roadmap](docs/roadmap.md) · [prioritisation](docs/prioritisation.md) · [research evidence](docs/research-evidence.md)

## The problem

Planners spend their time cleaning files, finding the right cut of the data and double-checking numbers. A chatbot can answer faster, but a confident wrong number in a planning meeting costs more than the time saved. Full write-up: [problem brief](docs/problem-brief.md).

## The research behind it

The design follows my MBA thesis: 11 interviews with professionals in seven sectors, where the app itself was shown, and a follow-up survey where all seven statements reached consensus (81.8 to 100% agreement). The strongest finding: people trust an AI's numbers when they can see how they were calculated, and they keep the accountability themselves. Details, what the product does about each finding, and the limits (self-reported, small, I built the stimulus): [research evidence](docs/research-evidence.md).

## What it does

- **Cleans first.** Scans the file for missing values, duplicates, whitespace, inconsistent casing, probable typos in category labels and revenue that does not equal units x price. It fixes what is safe and only flags what is not.
- **Answers by calculating.** The model must call one of seven analysis tools (top-N, trend, filter and aggregate, compare groups, anomalies, forecast, data summary). Python does the arithmetic, not the model.
- **Shows its working.** Each answer has a transparency log: the tool, its inputs, the result, a plain-English description, and an independent check of the result (for example, the grouped sum against the raw total).
- **Checks the answer against the log.** Every figure in the written answer must appear in the tool output. If not, the chat shows a warning next to the answer.
- **Labels every answer.** One rule-based label per answer: "Calculation from your data", "Flag to review" or "Estimate, not a fact". The label comes from the tool that ran, not from the model.
- **Review and export (v1.1).** A person types their name and marks an answer as reviewed. They can download a JSON record: question, answer, tools, inputs, results, a fingerprint of the data file and a timestamp. It records that someone reviewed the answer. It does not prove the answer is right, and it is not a tamper-proof audit trail (no login, no signature).
- **Local event log (v1.1).** Counts when answers are shown, logs opened, warnings shown and answers reviewed, so the product metrics can be measured. It never stores questions, answers, column names or values. Off with `DC_EVENT_LOG=0`. Stays on your machine.
- **Is honest about forecasts.** Confidence depends on how much history there is and on how well a straight line fits it.
- **Planning brief.** One click runs several analyses and writes a short ranked brief with recommended actions.

## How I check it

Four layers of evals, all against ground truth computed independently of the app. Details and caveats: [docs/evals.md](docs/evals.md).

| Layer | Result (30 Nov 2026) |
| --- | --- |
| Calculation accuracy, 20 checks against pandas | 20 of 20 |
| Data-quality detection, 8 defect types x 20 seeds, injected | 100% flagged for each; 0 false alarms on the clean file |
| Guardrail on 118 real figures | 100% of faithful figures accepted; altered figures flagged 92% (1% change), 99% (5%), 98% (10%), 97% (50%) |
| v1.1: answer labels vs an independent mapping | 20 of 20 correct |
| v1.1: review records reproduce on the same file | 20 of 20; 20 of 20 tampered records caught; a one-cell data change changes the fingerprint |
| v1.1: event log content leaks | 0 (every question and figure checked) |
| End to end on 33 gold questions with the live model | Not run yet |

What the evals found and what I did about it is in [docs/failure-modes.md](docs/failure-modes.md) and the [decision log](docs/decisions.md). The main findings:

- After the app's own cleaning, the repo's dirty file still had total revenue 20% too high (eight values were 50x too large) and two typo categories. These are now flagged.
- The forecast called 13 months of history "Good confidence" although a straight line explained only 7 to 10% of the variation. It now shows R-squared and downgrades the label.
- My first guardrail accepted derived figures and caught only about half of altered ones. Strict matching is now the default.

## What is not done yet

- Live-model evaluation (layer 4). The runner is written, and I have not yet run it.
- A user test that observes 3 to 5 people on real tasks. The thesis evidence is what people said; nobody has been timed yet. Plan: [user test](docs/user-test/test-plan.md).
- v1.1 is tested in code and in a headless UI test. No person has used the review step yet, so I do not know whether people want it or read the labels. The user test will show.
- Clarifying questions: one interviewee wanted the AI to ask for missing information. The assistant states an assumption but does not ask.
- Defences against instructions hidden in an uploaded file, and a check on very large tool results ([failure modes 13 and 14](docs/failure-modes.md)).
- Median-fill and negative-to-zero still shift totals by about 3% on average in my tests.
- The forecast is a straight line, not a demand model. Domain-specific forecasting is a separate project.

## Run it

```
pip install -r requirements.txt
streamlit run app_thesis.py
```

Add `ANTHROPIC_API_KEY` to a `.env` file or to Streamlit secrets. Sample data: a 13-month extract of the public Walmart M5 demand dataset (Kaggle) in `data/`: `thesis_demand_clean.csv` and a deliberately damaged copy, `thesis_demand_dirty.csv`.

Tests and evals:

```
pip install -r requirements-dev.txt
python -m pytest -q tests
python evals/run_calc_evals.py
python evals/run_dq_evals.py
python evals/run_guardrail_evals.py
python evals/run_v11_evals.py
ANTHROPIC_API_KEY=... python evals/run_e2e_evals.py --repeat 3
```

## Honesty notes

- Public data only. Nothing from any employer.
- I built this with Claude as a coding assistant. I chose the design and the evals, and I report only numbers I can reproduce with the scripts above.
- Research tool, not for commercial use, and not a substitute for a planner's judgement.
