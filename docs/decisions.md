# Decision log

## 2026-11-30: Check the answer against the calculation log
- Context: the system prompt tells the model to cite numbers from tool output, but nothing checked it.
- Decision: add `guardrails.py`. Every figure in an answer must appear in the tool output, or the chat shows a warning. No tool call plus figures in the answer also warns.
- Evidence: first version allowed derived figures (differences, ratios) and caught only about half of altered figures. Strict matching with rounding-aware tolerance catches 92% at a 1% change and 97 to 99% at 5% or more. Strict is now the default.
- Trade-off: a figure the model calculates itself (for example a difference) triggers a warning. I chose a visible false alarm over a quiet miss.

## 2026-11-30: Flag data problems the cleaner cannot fix with certainty
- Context: on the dirty file, the cleaner left typo categories and eight revenue values that are 50x their real size, and total revenue was 20% too high.
- Decision: add two scan checks (probable typo labels, revenue vs units x price) that flag but do not change the data. A wrong automatic merge would be harder to notice than a visible flag.
- Also fixed: whitespace is stripped before de-duplication.

## 2026-11-30: Forecast confidence must reflect fit, not only history length
- Context: 13 months of history gave "Good confidence" although a straight line explained about 7 to 10% of the variation.
- Decision: compute R-squared, show it, and downgrade confidence one level below 0.3.
- Open: 0.3 is my threshold, not a standard. I will revisit it once planners say how they read the label.

## 2026-11-30: Build the review and export record and answer-type labels before anything else
- Context: the thesis survey shows 11 of 11 agreeing that accountability stays with the human, 9 of 11 that regulated work needs an auditable record, and 10 of 11 that trust depends on the task.
- Decision: v1.1 is the review and export record, answer-type labels and local event logging. Clarifying questions wait: two coded segments and one interviewee are thin evidence for a medium-sized build.
- Scores and reasoning: [prioritisation.md](prioritisation.md). The scores are my judgment, not measurements.
- Open: whether people want a review step at all. The user test will show.
