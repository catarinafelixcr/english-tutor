# Where we are (updated by Claude after each task)

**Last update:** 2026-12-07 (evening)

## Now

Queue task 3, the paused skills: **8 still paused** (conditional_first, conditional_third, past_perfect,
irregular_verbs, modals_base_verb, present_continuous, there_is_are, adverb_position).

- 2026-12-07, baseline (the real prompt + the solver, 18 requests): **present_simple 2 bad of 10 → back**
  (`quality.SKILLS_CHECKED_AFTER_PAUSE`); present_continuous 4 bad of 8 → stays paused (next: the signal-word check,
  step 2 of group 1). File: `eval/experiments/baseline_group1_2026-12-07.csv`.
- Next "continue" (new day of budget): the baseline for there_is_are and adverb_position (about 12 requests), then
  the measured code checks of groups 2 and 3 (about 30), then present_continuous step 2.

## Done today (queue)

- Task 1: questions_negatives bank in the code (`856f7a7`).
- Task 2: Part 4, low against default effort: **low stays** (`cc346d6`).
- Task 3 (no-request parts):
  - code checks in every new batch (`9101be9`);
  - 3 new banks, each reviewed by one subagent and fixed: subject_pronouns (`bff5c06`, no trap), uncountable_nouns
    (`5bc0556`), future_forms (`1b2c3ae`, B1). A bank skill is never paused: 13 → 9 paused skills.

## Gemini requests used by Claude today

145 of 150 (127 + 18 for the baseline).

## Open questions for Catarina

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
