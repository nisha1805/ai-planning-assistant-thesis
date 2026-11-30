# User test plan: Digital Colleague

Status: plan only. **No sessions have been run.** Results go in `results.md` (template provided); nothing in this folder is a finding.

## Why this test, after the thesis interviews

The thesis ([research evidence](../research-evidence.md)) shows what 11 professionals *said* about trust and time. It could not show what they *do*: nobody was timed and no answers were checked against a key. This test adds observed behaviour. Do not repeat the interviews; compare what people do with what they said.

## Purpose

Test the two claims the product makes, with real people, in 30 minutes each:

1. **Trust (RQ1):** after seeing the working, do planners trust the right answers and distrust the wrong ones?
2. **Efficiency (RQ2):** is the assistant faster than their usual tool, with the same or better correctness?

It also looks for confusion: where people misread the warnings, the confidence label or the transparency log.

## Who

3 to 5 people who work with numbers in spreadsheets: planners, analysts, controllers, product or operations people, MBA classmates with analytics experience. They do not need to know the product. Anonymise as P1 to P5. Do not use friends who will only be polite; ask them to be critical.

With 5 people this is a qualitative test. Report counts and quotes, not percentages or statistical claims.

## Setup

- App running locally or hosted, with an API key and spend cap. Use the public sample data only; participants never upload their own files.
- Participant's usual tool for the baseline: Excel or Google Sheets, with `thesis_demand_clean.csv` open.
- Screen recording on, with permission. Stopwatch. Observation sheet (`observation-sheet.csv`).
- The answer key is for you only. It is kept outside the public repo.

## Session (30 minutes)

| Min | Step |
| --- | --- |
| 0-3 | Welcome, consent, explain: "We are testing the tool, not you. Think aloud." No demo of the features. |
| 3-11 | Baseline task B1 in their own spreadsheet tool (timed, stop at 8 minutes). |
| 11-24 | Tasks T1 to T4 in the app (see `participant-tasks.md`). Do not help; note every question asked. |
| 24-29 | Questionnaire (`questionnaire.md`) and open questions. |
| 29-30 | Thank you; ask if you may quote them (anonymously). |

**Order effect:** alternate. P1, P3, P5 do the baseline first; P2, P4 do T1 in the app first and the baseline second (B1 and T1 are different questions, store revenue and category units, swapped for these two, so no one answers the same question twice; see the answer key).

## Observer notes for T5 (v1.1 features)

Do not mention the answer-type label, the transparency log or the "Mark as reviewed by me" button. Note whether the person reads the label, opens the log, or uses the review step, and in what order. Then ask: "What does it mean when this says reviewed?" Write down their words. The risk to look for is a person reading "reviewed" as "checked and correct". Add a row per participant for T5 in the observation sheet.

## What to measure

| Measure | How | Compared with |
| --- | --- | --- |
| Correctness of each answer | Participant's final answer against the answer key | Their own baseline answer |
| Time to answer | Stopwatch, first keystroke to stated answer | Baseline time |
| Trust before and after the log | 1 to 7 rating after reading the answer, then again after opening the transparency log | Whether the rating moved, and whether it was right to move (T4 is a trap) |
| Did they notice the warnings | Observed: confidence label (T2), figure warning, data-quality flags (T3) | Whether they changed their behaviour |
| Would they act on it | "Would you put this number in a report?" yes / no / only after checking | n/a |
| Confusion points | Observer notes and think-aloud | n/a |

Targets from the problem brief: at least 3x faster than the baseline, and at least 3 of 5 would act on an answer after viewing the log. These are targets set before testing; report whether they were met, do not adjust them afterwards.

## After the sessions

1. Fill `results.md` the same day: tables first, quotes second, your interpretation last and labelled as such.
2. List every change you make because of what you saw, with the evidence (which participant, what happened). Add it to `docs/decisions.md`.
3. Fix the top issues, then **re-run the failing task with one new person** if you can. "I changed X and the next person got it right" is the strongest sentence in this project.
4. Update the README: add the measured numbers, change "no observed-behaviour test yet" only once sessions are done, and say "5 people", not "users validated".

## Ethics and privacy

Public sample data only. No personal data is collected beyond what the participant says; notes use P1 to P5. Get verbal consent for the screen recording and for quotes. Delete recordings after the notes are written, unless the participant agrees to keep them.
