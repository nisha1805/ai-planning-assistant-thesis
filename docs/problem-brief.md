# Problem brief: Digital Colleague

Status: v1 | Owner: Swet Nisha | Date: 2026-11-30

## The problem

Planners and analysts who work with sales or demand data in spreadsheets spend their time on three things before they can decide anything: cleaning the file, finding the right cut of the data, and double-checking the numbers. An AI assistant can answer questions in plain English and remove most of that work, but only if the person can trust the answer. A confident wrong number in a planning meeting costs more than the time saved.

This project asks: **what does it take for a planner to trust an AI's numbers, and does the assistant still save time once that trust is built in?** It is the product version of my thesis research questions (RQ1: what builds manager trust in AI recommendations; RQ2: does AI-assisted planning improve efficiency).

## Who has the problem

| User | Situation | What they need |
| --- | --- | --- |
| Demand planner or analyst (primary) | Gets a messy CSV or Excel export and a question from a manager, needs an answer today | Fast, correct answers they can show their working for |
| Planning or supply-chain manager (secondary) | Reads the analyst's numbers and decides on them | A way to see where a number came from, and a warning when it is not backed up |

Evidence for this: 11 interviews and an 11-person consensus survey from my thesis (see [research evidence](research-evidence.md)). That evidence is self-reported, and the participants were a broad group of data-driven professionals, not only demand planners. I have not yet observed anyone using the tool on a task (see "How we will know it works").

## Current alternatives and where they fall short

| Alternative | Does well | Falls short |
| --- | --- | --- |
| Excel / pivot tables | Fully controllable, familiar | Slow for ad-hoc questions, manual cleaning, errors hide in formulas |
| BI dashboards | Good for fixed questions | Not for a new question on a new file |
| A general chatbot with the file attached | Fast, flexible | No visible calculation, can state numbers it did not compute, no data checks |

## What this product does differently

1. **Calculates, doesn't guess.** The model has to call analysis tools (top-N, trend, filter, compare, anomalies, forecast). Python does the arithmetic.
2. **Shows its working.** Every answer has a transparency log with the tool, the inputs, the result and a plain-English description of the calculation. Tools run an independent check on their own output (for example, the sum of the top groups against the raw total).
3. **Checks the answer against the log.** Every figure in the written answer must trace to a figure in the tool output, or the user gets a warning (see [evals](evals.md)).
4. **Checks the data first.** A data-quality scan flags missing values, duplicates, whitespace, inconsistent casing, probable typos in category labels, and revenue that does not equal units x price.
5. **Says how much to trust a forecast.** Confidence depends on both the amount of history and how well a straight line fits it.

## How we will know it works

| Metric | Baseline | Target | Status |
| --- | --- | --- | --- |
| Calculation accuracy against independent pandas ground truth | none | 100% | **Measured: 20/20** |
| Data-quality defect detection (8 defect types, injected) | none | at least 95% each | **Measured: 100% each, 0 false alarms on the clean file** |
| Guardrail catches an altered figure (5% or more off) | none | at least 90% | **Measured: 97 to 99%** |
| End-to-end answer correctness on 33 gold questions (live model) | none | at least 90% on answerable questions | **Not yet run** |
| Answers to unanswerable questions that invent no figures | none | 100% | **Not yet run** |
| Time to answer a planning question vs Excel | not yet measured | at least 3x faster | **Needs user test** |
| Planners who say they would act on an answer after viewing the log | none | at least 3 of 5 | **Needs user test** |

## Non-goals

- Replacing the planner's judgement. The assistant gives answers and shows its working; the person decides.
- Producing statistically rigorous forecasts. The forecast is a linear trend with an honest confidence label, not a demand model. (The semiconductor-specific forecasting work is a separate project, NorthStar.)
- Storing user data. Uploaded files stay in the session.
- Auto-correcting data it cannot be sure about. Typos and inconsistent revenue are flagged, not silently changed.

## Risks

| Risk | Mitigation | Status |
| --- | --- | --- |
| The model states a figure it did not calculate | Number-traceability guardrail; always-call-a-tool rule | Built and measured |
| Cleaning silently distorts the totals | Cleaning log shown to user; defects the cleaner cannot fix are flagged | Partly: median fill still shifts totals, see [failure modes](failure-modes.md) |
| Misleading confidence on forecasts | R-squared check downgrades confidence | Built |
| A confident answer to a question the data cannot answer | Prompt rule plus unanswerable questions in the eval | Eval written, not yet run live |
| Instructions hidden in a data file reach the model (prompt injection) | None yet | Open, see [failure modes](failure-modes.md) |

## Open questions

- Which 3 to 5 planners or analysts can run the user test? The thesis interviewees cannot be contacted again, so these must be new people. (Owner: Swet)
- Should the assistant ask a clarifying question before answering an ambiguous question, as one interviewee asked for? (Owner: Swet)
