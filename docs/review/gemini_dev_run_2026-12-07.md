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

## Update (same day): all 35 dev rows, and low against the default effort

**Low effort, all dev rows** (3 more runs, the cap respected each time): 34 of 35 graded; g03 gave 2 invalid answers
twice more (a real grader failure: in Practice I would see "Try again"). **30 of 35 agree with gold** (counting g03
as a miss). Never a wrong answer called correct.

**Default effort** (`AI_REASONING_EFFORT_GRADE` empty for that run only, in the process environment; `.env` not read
or changed): 54 requests; 31 of 35 graded (g03 and g20: 2 invalid answers; g43 and g56: busy). **27 of 31 agree.**
Never a wrong answer called correct. Results: `eval/gemini_gap_verdicts_default_effort.csv`.

**Your decision rule** (CLAUDE.md, queue task 2): switch to the default effort only with at least 2 more agreeing dev
rows (32 or more) AND no wrong answer called correct. Default can reach at most 29 (27 + the 2 busy rows), so
**the grader stays on low.** I did not spend requests on the 2 busy rows: they cannot change the decision.

**The same 5 misses with both efforts** (all strict: a right answer graded down):

| Row | Learner wrote | Gold | Low | Default | Pattern |
| --- | --- | --- | --- | --- | --- |
| g02 | helped (every check-up) | correct | wrong | wrong | 2: another form the sentence allows |
| g03 | cleanes | correct + spelling | no verdict | no verdict | 1: a slip of another skill |
| g07 | losed | correct + irregular_verbs | wrong | wrong | 1 |
| g46 | was believed (the minister ... last night) | correct | wrong | wrong | 2 |
| g48 | does she speaks | correct + questions_negatives | partial | partial | 1 |

So more thinking does not fix them: the prompt does. That is PLAN.md, Part 4, "Improve the prompt ... until agreement
is 90% or more" (on the dev rows only), in queue task 4.

## Grader prompt experiment: a checklist before the verdict (same day, queue task 4)

`scripts/grade_prompt_experiment.py`: the real prompt (`gap_grade@162efc`, effort low) plus a short checklist before
the slip rules, put in for the run only (the real prompt is not changed). Dev rows only; the holdout is untouched.

| Version | Rows graded | Agree with gold | Kappa | Wrong answer called correct |
| --- | --- | --- | --- | --- |
| Real prompt (low) | 34 of 35 | 30 of 35 | 0.77 | 0 |
| Checklist a | 21 of 35 (stopped) | 19 of 21 | 0.82 | **1** (g15 "think" for "thing", called a spelling slip) |
| **Checklist b** | **35 of 35** | **33 of 35 (94.3%)** | **0.89** | **0** |

- Version a was stopped early: it made the worst kind of mistake (a wrong answer graded correct).
- Version b says a slip is only "wrong letters in THAT SAME word" or "a wrong irregular form of the right verb", and
  "a different real word (think for thing) is NOT a slip". It fixes g03 "cleanes", g07 "losed" and g46 "was
  believed", and keeps g15 wrong. It still misses g02 "helped" (another tense the sentence allows) and g48 "does she
  speaks" (graded wrong; gold: correct + questions_negatives). g08: verdict right, detected skill missed.
- Detected skill agreement: 33 of 35.

**For your decision:** put checklist b into the real grader prompt (a new prompt version)? It is above the 90% line
of PLAN.md on the dev rows, with no lenient mistake. If yes, the next steps are: (1) the 15 holdout rows ONCE with
the final prompt (about 15–20 requests), the number for "Done when"; (2) the 50-row number. Requests used: a 39,
b 44.

## Final (same day): checklist b in the real prompt, and the holdout ONCE

Your decision: yes to checklist b. The real grader prompt is now `gap_grade@118f33`. The 15 holdout rows were graded
once with it (`eval/gemini_gap_verdicts_holdout.csv`): **13 of 15 (86.7%, kappa 0.75)**, never a wrong answer called
correct. Misses: g34 "must have forgot" (partial; gold: correct + irregular_verbs) and g38 "take a decision" (wrong;
gold: correct, British English). **All 50 rows with the final prompt: 33 + 13 = 46 of 50 (92%).** The holdout is
used now: it is never graded again for prompt work.
