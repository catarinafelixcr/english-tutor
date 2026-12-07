# Where we are (updated by Claude after each task)

**Last update:** 2026-12-07 (evening)

## Now

Queue task 3, the paused skills. The parts with no Gemini request are done. **9 skills are still paused**, and each
needs an experiment with requests, so they wait for a new day of budget (127 of 150 used today):

| Order | Experiment | Skills | Requests (cap) |
| --- | --- | --- | --- |
| 1 | Baseline: the real prompt + the solver, no change (`scripts/baseline_experiment.py`) | present_simple, present_continuous, there_is_are, adverb_position | 24 (48) |
| 2 | The new code checks, measured (already in Practice since `9101be9`) | conditional_first, conditional_third, past_perfect, irregular_verbs, modals_base_verb | 30 (60) |

Each: blind check by Claude; under 30% bad → the skill's date goes into `quality.SKILLS_CHECKED_AFTER_PAUSE` and it
comes back. Over 30%: step 2 of `docs/review/paused_skills_2026-12-07.md` (signal words; adverb clue rule).

## Done today (queue)

- Task 1: questions_negatives bank in the code (`856f7a7`).
- Task 2: Part 4, low against default effort: **low stays** (`cc346d6`).
- Task 3 (no-request parts):
  - code checks in every new batch (`9101be9`);
  - 3 new banks, each reviewed by one subagent and fixed: subject_pronouns (`bff5c06`, no trap), uncountable_nouns
    (`5bc0556`), future_forms (`1b2c3ae`, B1). A bank skill is never paused: 13 → 9 paused skills.

## Gemini requests used by Claude today

127 of 150.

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
