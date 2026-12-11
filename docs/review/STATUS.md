# Where we are (updated by Claude after each task)

**Last update:** 2026-12-11

## Now

**Last step (2026-12-11):** you said "continue" after the 4 questions of
`docs/review/2026-12-10-plan-two-exercise-types.md`, so Claude took its recommendations (yes to all 4; tell me if not).
Fix the error, part 1 is built (1a the logic, 1b the page): on the Practice page, "Exercise: Fix the error". The
sentence is a reviewed bank sentence with its trap; the box starts with the wrong sentence; I change the wrong words
and press Enter. Graded by the normal gap grading (the unchanged sentence = the trap, wrong by code). With "any skill"
a bank skill is chosen at random, at or below my level; the topic is not used. No AI. 30 tests.
To check in your browser test (`python -m scripts.run_test_app`): Practice → Fix the error.
Next "continue": part 2 of the plan (the fix-the-error grader prompt + 10 gold rows) is only needed for Gemini
sentences, so Claude proposes to go to part 3 first: word order from the bank sentences (no AI).
Step 3's "Done when" and Step 4 wait for your browser test.

## Done today (queue)

- Task 1: questions_negatives bank in the code (`856f7a7`).
- Task 2: Part 4, low against default effort: **low stays** (`cc346d6`).
- Task 3 (no-request parts):
  - code checks in every new batch (`9101be9`);
  - 3 new banks, each reviewed by one subagent and fixed: subject_pronouns (`bff5c06`, no trap), uncountable_nouns
    (`5bc0556`), future_forms (`1b2c3ae`, B1). A bank skill is never paused: 13 → 9 paused skills.

## Gemini requests used by Claude today

2026-12-11: 0 (of 150).

## Open questions for Catarina

- If you do NOT agree with the 4 recommendations of the plan (fix the error from confirmed traps; the box starts with
  the wrong sentence; a change outside the mistake / wrong words saves nothing; AI grading of the new types counts
  only after 10 gold rows at 90%), say so before part 1b.

## Next, with no answer needed

- Next day: task 3 experiments (54 requests, cap 108), then Part 4 prompt work on the dev rows (about 35 per run).
