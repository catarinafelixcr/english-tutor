# Where we are (updated by Claude after each task)

**Last update:** 2026-12-13

## Now

**2026-12-13** (you said "continue, do everything you can today"): word order, part 3 of the plan, is built. On the
Practice page, "Exercise: Word order": the words of a sentence in a mixed order (small letters, except "I" and names;
a question shows "?"), and I type the sentence. 43 reviewed bank sentences (adjective_position, questions_negatives),
each with every other natural order written by hand (`tutor/word_order.py`, `OTHER_NATURAL_ORDERS`, checked by one
reviewer subagent: 3 orders added). Graded by code: a listed order = correct; the same words in another order = wrong;
other words = nothing saved. No AI. 28 new tests.
Then part 5: **capitalization in Fix the error**: 30 sentences with one small-letter mistake (days, months, languages,
nationalities, I), written by Claude, reviewed by one subagent (4 fixes). For this skill only, capital letters are compared
exactly ("monday" = wrong, with the reviewed why). Never in fill the gap. 9 new tests.
To check in your browser test (`python -m scripts.run_test_app`): Practice → Word order, and Fix the error with
the skill "Capital letters" (or any skill).
Step 3's "Done when" and Step 4 wait for your browser test.
## Done today (queue)

- Task 1: questions_negatives bank in the code (`856f7a7`).
- Task 2: Part 4, low against default effort: **low stays** (`cc346d6`).
- Task 3 (no-request parts):
  - code checks in every new batch (`9101be9`);
  - 3 new banks, each reviewed by one subagent and fixed: subject_pronouns (`bff5c06`, no trap), uncountable_nouns
    (`5bc0556`), future_forms (`1b2c3ae`, B1). A bank skill is never paused: 13 → 9 paused skills.

## Gemini requests used by Claude today

2026-12-13: 0 (of 150).

## Open questions for Catarina

- If you do NOT agree with the 4 recommendations of the plan (fix the error from confirmed traps; the box starts with
  the wrong sentence; a change outside the mistake / wrong words saves nothing; AI grading of the new types counts
  only after 10 gold rows at 90%), say so before part 1b.

## Next, with no answer needed

- Next day: task 3 experiments (54 requests, cap 108), then Part 4 prompt work on the dev rows (about 35 per run).
