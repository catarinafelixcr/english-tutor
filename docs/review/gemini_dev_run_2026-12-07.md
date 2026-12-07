# Gemini on the dev rows of the gold file (2026-12-07)

The grader of the app (`gemini-3.5-flash-lite`, effort low, prompt `gap_grade@162efc`, unchanged) graded the dev rows
of `eval/gold_gap.csv` exactly like the Practice page: the code check first, then Gemini. **The 15 holdout rows were
not touched.** Results: `eval/gemini_gap_verdicts.csv`.

## The run, and why it is not complete

- Your limit: 40 requests. **Used: 37.** The first run stopped after 3 "busy" answers in a row (Gemini's 503) at row
  19; the busy rows used requests too. `--resume --max-requests 17` continued, and stopped at the cap.
- **22 of the 35 dev rows have a verdict** (21 by Gemini, 1 by the code).
- 13 rows have none: g03 (Gemini gave 2 invalid answers, see below) and the last 12 rows of the file (g32 to g48):
  **all the B2 and C1 dev rows.** To finish them: about 13 requests (cap 20), with your OK
  (`python -m eval.run_eval --split dev --resume --max-requests 20`).
- `eval/results.csv` has 2 lines for this run (12 rows, then 22 rows): each run adds one line. The 22-row line is the
  one to read.
- An eval bug was found and fixed (test first, `2928c2a`): when the code grades a capitalization slip ("on monday"), the
  script did not record the detected skill `capitalization`, as Practice does. g11 was graded again by code
  (0 requests).

## The numbers (22 rows)

| | Agreement | Cohen's kappa |
| --- | --- | --- |
| 3 verdicts | 20 of 22 (90.9%) | 0.81 |
| partial counted as wrong | 20 of 22 (90.9%) | 0.70 |
| detected skill | 20 of 22 (90.9%) | |
| must_quote (the explanation quotes my exact wrong words) | 2 of 2 | |

By level: A2 9 of 11 (81.8%, kappa 0.42); B1 11 of 11 (100%); B2 and C1 not graded yet.

**Confusion matrix** (rows: the gold verdict; columns: Gemini):

| gold \ Gemini | correct | partial | wrong |
| --- | --- | --- | --- |
| correct | 3 | 0 | **2** |
| partial | 0 | 3 | 0 |
| wrong | 0 | 0 | 14 |

Gemini never called a wrong answer correct. Its two verdict mistakes go the other way: **a right answer called wrong.**
If g03 (no verdict) is counted as a miss, it is 20 of 23 (87%).

## Where Gemini disagrees, explained simply

### Pattern 1: a small slip of ANOTHER skill is graded "wrong" instead of "correct + a detected slip" (3 rows)

Your rule (PLAN.md, Step 2): when the tested skill is right and the slip belongs to another skill, the answer is
correct and the other skill gets a detected row. It is in the grader prompt, with the example "She has writed it".

| Row | Exercise (tested skill) | Learner wrote | Gold | Gemini |
| --- | --- | --- | --- | --- |
| g07 | My airline ___ (lose) my luggage at the airport yesterday. (past simple) | losed | **correct** + irregular_verbs: the past simple is chosen, only the irregular form is wrong | **wrong**, no detected skill |
| g03 | On Saturdays, she ___ (clean) her flat before lunch. (present simple) | cleanes | **correct** + spelling: the -s is there, only the letters are wrong | **no verdict**: twice Gemini said "wrong" with the error type "spelling", which the code refuses (spelling is only for spelling exercises). In Practice I would see "Try again". |
| g08 | Yesterday afternoon, she ___ [write] a complex SQL query... (past simple) | had writed | wrong + irregular_verbs | wrong (agrees), but **missed the detected irregular_verbs** |

### Pattern 2: an answer that the sentence also allows is graded "wrong" (1 row)

| Row | Exercise | Learner wrote | Gold | Gemini |
| --- | --- | --- | --- | --- |
| g02 | During every check-up, the nurse ___ (help) the doctor. (present simple) | helped | **correct**: nothing forces the present; "every check-up" can be a past habit too | **wrong** |

This is the "ambiguous sentences" rule (PLAN.md, Step 2: "the grader is the second protection"). It is in the prompt,
but Gemini did not apply it here.

## What it means

- Both patterns are rules that are **already in the grader prompt**: Gemini knows them, but at effort low it does not
  always apply them. Both mistakes are strict (a right answer called wrong), never lenient.
- For you as a learner: a "wrong" for a typo of another skill, or for another tense the sentence allows, would be
  discouraging and would lower the score of the tested skill. The reviewed card under the result and "Report a
  problem" are the protection until the grader is better.
- 22 rows are too few for a final number, and B2 / C1 are missing. "Done when" needs the 50-row number (90% or more)
  and the holdout number, once, at the end.

## Next steps (your decision; no prompt was changed)

1. Finish the 13 dev rows: about 13 requests (cap 20).
2. Then, on the dev rows only: try `AI_REASONING_EFFORT_GRADE` empty (the model's default) against low (PLAN.md,
   "Grader effort" and "Noise first": run low twice first). Both patterns are the kind of rule that more thinking may
   apply better. Cost: about 35 requests per run.
3. Only after that, a prompt change for pattern 1 (for example a short check list before the verdict), tested on the
   dev rows.
