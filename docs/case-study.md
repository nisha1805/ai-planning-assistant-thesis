# Case study: Digital Colleague

An AI planning assistant that answers questions about a data file and shows its working. Built from interview research, tested against independent ground truth, and honest about what is not done.

## The question
What makes a professional trust an AI's numbers enough to act on them, and can an assistant still save time once that trust is built in?

## What I learned first
I interviewed 11 professionals in seven sectors and five countries, using a working prototype as the stimulus, then ran a consensus survey with the same people. Findings that shaped the product:
- Seeing how an answer was calculated drives trust (11 of 11 agreed).
- The human keeps the accountability, whatever the accuracy (11 of 11).
- Trust depends on the task: people trust AI for data work more than for strategic judgment (10 of 11).
- Data preparation is the biggest time burden (9 of 11).

This is self-reported, from 11 non-random participants, and I built and presented the stimulus. Details: [research evidence](research-evidence.md).

## What I built
- The model calls analysis tools; Python does the arithmetic.
- Every answer comes with a transparency log and the tools' own consistency checks.
- A guardrail checks that every figure in the answer appears in the tool output.
- A data scan flags missing values, duplicates, typos and revenue that does not equal units x price.
- A forecast confidence label that reflects how well a line fits, not only how much history there is.

## How I tested it, and what I found
I measured against ground truth computed separately in pandas, and against defects I injected on purpose ([evals](evals.md)).
- Calculations: 20 of 20 correct.
- Injected data defects: all 8 types detected in 20 of 20 seeds, with no false alarms on the clean file.
- Guardrail: caught 92% of figures altered by 1% and 97 to 99% of those altered by 5% or more.

The testing also found problems in my own product ([failure modes](failure-modes.md)):
1. After my own cleaning step, a damaged file still had total revenue 20% too high, because eight values were 50x too large. The step now flags these instead of passing them silently.
2. The forecast said "Good confidence" for a series where a straight line explained about 7% of the variation. It now shows the fit and downgrades the label.
3. My first guardrail caught only about half of altered figures, because it accepted derived numbers. I made it strict and measured again.

## Decisions I made
- Flag what I cannot fix with certainty; do not change data silently.
- Prefer a visible false alarm to a quiet miss.
- Build the review and export record first, because the strongest evidence (11 of 11 and 9 of 11) points at accountability and auditability. The prioritisation is in [prioritisation.md](prioritisation.md).

## What is not done
- The live-model eval has not been run yet.
- Nobody has been observed using the tool on a task. The interviews tell me what people said, not what they do.
- Time saving is not measured.
- One interviewee wanted the assistant to ask for missing information; I have not built that, because the evidence is thin.

## Next
Review and export record, answer-type labels, event logging, then a user test with new participants. See the [roadmap](roadmap.md) and [PRD](prd.md).
