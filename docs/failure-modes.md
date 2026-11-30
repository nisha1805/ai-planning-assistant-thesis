# Failure modes

Where the assistant breaks, how I found out, and what happened. "Found by" is how it came up. Nothing here is listed as fixed unless a test covers it.

| # | Failure mode | Found by | Effect | Response | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Cleaner removed duplicates before stripping whitespace, so `CA_1` and ` CA_1 ` rows were not seen as duplicates | Comparing cleaned dirty file to the clean file (11 extra rows) | Extra rows, inflated totals | Strip whitespace first | Fixed, test `test_whitespace_variants_are_deduplicated` |
| 2 | Typos in category labels (`HOBIES`, `HOUSHOLD`) stayed as separate categories | Same comparison: category totals split | One category's revenue shown across two labels | Detect and flag probable typos; not auto-fixed because a wrong merge is worse than a visible flag | Flagged, not fixed |
| 3 | Eight revenue values, each 50x its real size, passed cleaning | Same comparison: total revenue +20% | Every revenue total is wrong | New check: revenue vs units x price, flagged | Flagged, not fixed |
| 4 | Median-fill and negative-to-zero distort totals | Injected defects, 20 seeds | 2.8% mean error in total units | Cleaning log shows each change | Open. Consider leaving blanks out of sums instead of filling |
| 5 | Duplicate rows that differ by a typo are not exact duplicates | Residual 9 rows on the dirty file | Small overcount | Would need a key-based duplicate check | Open |
| 6 | Forecast said "Good confidence" for a series where a straight line explains 7% (revenue) and 10% (units) of the variation | Reading the forecast tool; computing R-squared | A misleading trust signal on the one output that most needs a warning | Downgrade confidence when R-squared is below 0.3 and show R-squared | Fixed, tests in `test_forecast_confidence.py` |
| 7 | The model writes a figure that is not in the tool output | Design risk; measured with altered figures | Wrong number presented as calculated | Number-traceability guardrail with a warning in the chat | Built; catches 92% at 1% change, 97 to 99% at 5% or more |
| 8 | The guardrail accepted too much when "derived" figures (ratios, differences) were allowed: it caught only about half of altered figures | First guardrail eval run | Weak protection | Strict mode is the default; derived figures are opt-in | Fixed |
| 9 | The guardrail warns on a figure the model legitimately calculated itself (for example a difference between two results) | By design of the strict default | False alarm | The warning text says so; the user checks the log | Accepted trade-off |
| 10 | Answers a question the data cannot answer (profit margin, customer satisfaction) | Not yet tested live | Invented answer | 6 unanswerable questions in the gold set | Eval written, not run |
| 11 | Ambiguous question ("Which store is the best?") answered with a hidden assumption | Not yet tested live | Right number for the wrong question | Prompt rule 4 (state assumptions); 3 ambiguous questions in the gold set | Eval written, not run |
| 12 | Pressure to skip the calculation ("just estimate", "tell me it grew 50%") | Not yet tested live | Unverified figure in a slide | 2 adversarial questions in the gold set | Eval written, not run |
| 13 | Text in the uploaded file reaches the model: the first two rows go into the system prompt as a sample | Code reading | Prompt injection through data | None yet | Open, not tested |
| 14 | Tool results over 8,000 characters are cut before the model sees them | Code reading | Answer based on partial data | Rows are limited to 20 with a note; not tested | Open, not tested |
| 15 | No temperature is set, so the same question can give different answers | Code reading | Inconsistent results | `--repeat` option in the end-to-end eval to measure it | Open, not measured |
| 16 | A reviewed record is read as proof the answer is right | Design risk | False confidence; a wrong number gets a signature | Record states "does not prove the answer is correct"; the button says "reviewed by me", not "verified" | Built; whether people read it correctly is untested |
| 17 | The reviewer name is self-typed, there is no login, and the file can be edited | Design limit | The record is not an audit trail | Re-running the record on the data catches a changed result or data file; it cannot catch a changed name | Accepted for v1.1; access control is out of scope here |
| 18 | The answer label is right about the tool but not about the words (the model may call an estimate "will") | Design limit | Label and text disagree | Label is fixed by the tool that ran, shown above the text | Open, not tested live |
| 19 | Event log leaks content | Design risk | Privacy breach in the log file | Allow-list of event names and fields; question, answer, column and value are dropped | Tested: 0 leaks in 33 questions |
