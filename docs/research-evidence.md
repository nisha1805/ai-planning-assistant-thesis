# Research evidence: what planners said

This is the evidence behind the product's design. It comes from my MBA thesis (Macromedia University Munich, August 2026). It is **self-reported opinion, not measured behaviour**, and the limits are listed at the end.

## What was done

- **Round One:** 11 semi-structured interviews (25 to 50 minutes, May to July 2026) with professionals in product, program, engineering, data and security roles, across seven sectors and five countries. Anonymised as P1 to P11. Coded in MAXQDA 24 with Grounded Theory.
- **The app was the stimulus.** Participants used a working version of this app during the interview, not a description of it.
- **Round Two:** the same 11 people rated seven consensus statements on a five-point scale in an anonymous survey. Consensus threshold: 75% agree or strongly agree.

## Findings and what the product does about them

| What the panel said | Evidence | In the product |
| --- | --- | --- |
| Seeing how an answer was calculated is the main driver of trust (S1) | Most frequent code in Round One; 11 of 11 agreed in Round Two | **Built:** transparency log, tool self-checks, figure-traceability guardrail |
| The human keeps the accountability, whatever the accuracy (S2) | 11 of 11 agreed | **Partly:** the app recommends and never decides, but there is no explicit review or sign-off step |
| Trust depends on the task: high for data work, lower for strategic decisions (S3) | 10 of 11 agreed | **Partly:** forecast confidence label with fit check; answers are not labelled by stakes |
| Data preparation is the biggest time burden (S4) | 9 of 11 agreed | **Built:** data-quality scan and cleaning log. Time saved is **not yet measured** |
| Freed time goes to higher-value work (S5) | 11 of 11 agreed | **Out of scope for the app;** a question for the user test |
| Regulated industries need an auditable record before trusting a tool (S6) | 9 of 11 agreed; strongest in regulated sectors | **Not built here.** The Gatekeeper project has the audit trail |
| Data must be checked as reliable before any output is trusted | Raised by a small number of participants | **Built:** scan with typo and revenue-consistency checks |
| The AI should ask for missing information instead of answering from incomplete data | Raised by a small number of participants | **Not built.** The assistant states its assumption (prompt rule) but does not ask. Candidate next feature |
| The "Digital Colleague" name (S7) | 9 of 11 agreed; one preferred "AI Buddy" | Name kept |

Short quotes from the thesis, anonymised: P1 on transparency: "if I see how the calculation is done, it will definitely increase my confidence." P8 on stakes: "When I need to be 100 percent sure, I trust myself, honestly."

## I re-checked the Round Two numbers

The survey export (11 valid responses) reproduces every count in the thesis table: S1 11/11, S2 11/11, S3 10/11, S4 9/11, S5 11/11, S6 9/11, S7 9/11.

## Limits (these matter)

- **Self-reported.** Time savings and trust are what people said, not what they did. Nobody timed a task. The planned [user test](user-test/test-plan.md) measures behaviour and time.
- **Small and non-random:** 11 people recruited through networks and LinkedIn. Findings are analytically, not statistically, generalisable.
- **I built the stimulus and showed it myself,** which can inflate positive reactions. Two participants knew me personally. The Round Two survey was anonymous, which helps.
- **One coder,** no inter-rater check.
- **Public Kaggle data,** not real company planning data.
- **Different roles:** the sample is wider than demand planners, by design, so findings are about data-driven professionals in general.
