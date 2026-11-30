# PRD: Digital Colleague

Status: v1 (shipped as prototype) + v1.1 (planned) | Owner: Swet Nisha | Date: 2026-11-30

## 1. Problem statement
Professionals who make data-driven planning decisions spend much of their time preparing and checking data, and they will not act on an AI's numbers unless they can see how the numbers were produced. Full reasoning and alternatives: [problem-brief.md](problem-brief.md). Evidence: 11 interviews and an 11-person consensus survey ([research-evidence.md](research-evidence.md)). That evidence is self-reported.

## 2. Target user
Primary: a planner or analyst who gets a messy CSV or Excel file and a question from a manager, and needs an answer they can defend. Secondary: the manager who reads and acts on that answer. The interview sample was broader than demand planners (product, program, engineering, data, security roles), so the user definition is a working hypothesis to confirm in the user test.

## 3. Success metrics

| Metric | Baseline | Target | Status |
| --- | --- | --- | --- |
| Calculation accuracy against independent ground truth | none | 100% | Measured: 20/20 |
| Injected data defects detected | none | at least 95% per type | Measured: 100% per type, 0 false alarms |
| Altered figures in an answer flagged | none | at least 90% at 5% change or more | Measured: 97 to 99% |
| End-to-end correctness on 33 gold questions (live model) | none | at least 90% on answerable questions | Not yet run |
| Time to answer vs the user's usual tool | not measured | at least 3x faster | Needs user test |
| Users who would act on an answer after viewing the log | none | at least 3 of 5 | Needs user test |
| Answers confirmed after the user opened the log (v1.1) | none | to be set after the first sessions | Event logging built; no sessions yet |

## 4. Scope and requirements

**v1 (built):**
- Upload a CSV or Excel file; scan for missing values, duplicates, whitespace, casing, probable typos and revenue not equal to units x price; clean with a visible log.
- Answer plain-English questions by calling seven analysis tools; the model does not do the arithmetic.
- Show a transparency log for every answer, with each tool's own consistency check.
- Warn when a figure in the answer is not in the tool output.
- Forecast with a confidence label that reflects both history length and fit (R-squared).

**v1.1 (built 30 Nov 2026, tests and evals pass; not yet used by any person; priority order in [prioritisation.md](prioritisation.md)):**
1. **Review and export record.** The user marks an answer as reviewed (typing their name) and exports a record: timestamp, question, tools and inputs, results, answer text, warning status, and a SHA-256 fingerprint of the data file. Acceptance: re-running the recorded tool inputs on the same file reproduces the recorded results, checked by a test.
2. **Answer-type label.** Every answer carries one rule-based label by tool: "Calculation from your data" (top-N, filter, compare, trend, summary), "Flag to review" (anomalies), "Estimate, not a fact" (forecast). Acceptance: 100% of answers carry exactly one label, checked by a test. The label is a rule, not a model output.
3. **Event logging** (local, no data content): answer shown, log opened, warning shown, answer reviewed. Needed to measure the v1.1 metric above.

**Later:** clarifying questions before answering ambiguous requests; a pilot on real company data; a semiconductor-specific version (NorthStar).

## 5. Non-goals
- Deciding for the user. The assistant answers and shows its working; the human keeps accountability. (Interview finding: 11 of 11 agreed.)
- Rigorous demand forecasting. The forecast is a straight line with an honest confidence label.
- Login, access control or tamper-proof audit storage. The exported record is a local file, not an audit system. Gatekeeper covers an append-only audit trail.
- Storing the user's data. Files stay in the session.
- Fixing data it cannot be sure about. Typos and inconsistent revenue are flagged, not changed.

## 6. Risks and dependencies

| Risk | Mitigation | Status |
| --- | --- | --- |
| Model states a figure it did not calculate | Traceability guardrail | Built, measured |
| Cleaning distorts totals | Cleaning log; uncertain cases flagged | Partly; median fill still shifts totals by about 3% in tests |
| Users over-trust the answer-type label or the review step | Wording says "reviewed by you", not "verified"; test in the user test | Open |
| Instructions hidden in an uploaded file reach the model | None yet | Open |
| API cost of a public demo | Spend cap on the key | To do |
| Depends on the Anthropic API | Calculation layer works without the model; answers need it | Accepted |

## 7. Rollout plan
Phase 1: public repo with the documented prototype and a public demo with a capped API key. Phase 2: live-model eval, then v1.1 features behind tests. Phase 3: user test with new participants. Phase 4: decide on a real-data pilot only if the user test meets its targets. Rollback: take the demo down; the repo stays.

## 8. Open questions

| Question | Owner |
| --- | --- |
| Is the review step wanted, or does it feel like extra work? (user test) | Swet |
| Which 3 to 5 people run the user test? | Swet |
| Does a label by tool type match how people judge stakes? | Swet |
| Is R-squared below 0.3 the right threshold to downgrade forecasts? | Swet |
