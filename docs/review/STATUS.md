# Where we are (updated by Claude after each task)

**Last update:** 2026-12-10 (night)

## Now

Queue task 4, the open PLAN.md items that do not need your browser test. Done on 2026-12-10: the explanation review
(3 of 42 rules wrong or too strict) and the demo batch per clue type (14 good of 22; a too_enough code check).
Also done: the blind effort comparison for creating sentences (no clear difference: no change).
Experiment A2 done (`scripts/card_grade_experiment.py`, dev rows, 45 requests): with the rule card the grader
agrees with gold on 31 of 35, the real prompt on 33 of 35. The card makes it stricter; recommendation: do not add it.
The plan for the two more exercise types is written: `docs/review/2026-12-10-plan-two-exercise-types.md`.
Next: build part 1 (fix the error from confirmed traps, no AI) after your answers to its 4 questions.
Step 3's "Done when" and Step 4 wait for your browser test.

## Done today (queue)

- Task 1: questions_negatives bank in the code (`856f7a7`).
- Task 2: Part 4, low against default effort: **low stays** (`cc346d6`).
- Task 3 (no-request parts):
  - code checks in every new batch (`9101be9`);
  - 3 new banks, each reviewed by one subagent and fixed: subject_pronouns (`bff5c06`, no trap), uncountable_nouns
    (`5bc0556`), future_forms (`1b2c3ae`, B1). A bank skill is never paused: 13 → 9 paused skills.

## Gemini requests used by Claude today

2026-12-10: 107 (of 150).

## Open questions for Catarina

- The 4 questions at the end of `docs/review/2026-12-10-plan-two-exercise-types.md` (fix the error from
  confirmed traps; the answer box filled with the wrong sentence; word order with wrong words saves nothing; the
  AI grading of the new types counts only after 10 gold rows agree at 90%).

## Next, with no answer needed

- Next day: task 3 experiments (54 requests, cap 108), then Part 4 prompt work on the dev rows (about 35 per run).
