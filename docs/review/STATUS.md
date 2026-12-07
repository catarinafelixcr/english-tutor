# Where we are (updated by Claude after each task)

**Last update:** 2026-12-07 (evening)

## Now

Queue task 4 (the plan is in `docs/review/2026-12-07-session.md`). Item 4, the grader prompt on the dev rows:
**checklist b gives 33 of 35 (94.3%, kappa 0.89), no wrong answer called correct** (real prompt: 30 of 35).
Waiting for your decision (below). Details: `docs/review/gemini_dev_run_2026-12-07.md`.

Queue task 3 is done: 0 skills paused (13 this morning).

## Done today (queue)

- Task 1: questions_negatives bank in the code (`856f7a7`).
- Task 2: Part 4, low against default effort: **low stays** (`cc346d6`).
- Task 3 (no-request parts):
  - code checks in every new batch (`9101be9`);
  - 3 new banks, each reviewed by one subagent and fixed: subject_pronouns (`bff5c06`, no trap), uncountable_nouns
    (`5bc0556`), future_forms (`1b2c3ae`, B1). A bank skill is never paused: 13 → 9 paused skills.

## Gemini requests used by Claude today

337 (Catarina's limit for today: 430).

## Open questions for Catarina

0. **Grader prompt:** put checklist b into the real grader prompt? Then the holdout ONCE (about 15–20 requests).
2. **The spelling skill:** its clue type is "portuguese", so its 5 exercises are translations ("(papel)" → paper,
   "(tarde)" → late): they test vocabulary, not spelling. Options: (a) clue type "none" with a sentence where the
   word is clear from the meaning and the trap is the misspelling ("recieve" for "receive"); (b) a fixed bank of words
   Portuguese speakers misspell (address, receive, necessary, which, until...); (c) leave it (spelling is still
   detected in every other exercise). Claude's view: (b), the same safe way as the other banks.
1. **The "sort into two columns" and "match sentence to rule" exercises (Step 3, queue task 4).** Two columns are a
   50% guess, like the options you removed on 2026-11-22 ("the step taught nothing"). Every answer must be saved
   (rule 3). Choose one:
   - (a) save them as attempts that do NOT count for mastery (a new `source` or section value; a Literal in the
     `Attempt` model, not a table change), and use copies of sentences so the stock is not used up;
   - (b) build them only as a study activity on the Learn page, saved but never scored;
   - (c) skip them (PLAN.md would change).
   Claude's view: (b).

## Next, with no answer needed

- Next day: task 3 experiments (54 requests, cap 108), then Part 4 prompt work on the dev rows (about 35 per run).
