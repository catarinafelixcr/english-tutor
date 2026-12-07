# Where we are (updated by Claude after each task)

**Last update:** 2026-12-07 (evening)

## Now

Queue task 3, the paused skills: **0 paused** (13 this morning). Task 3 is done.

| Skill | Blind check 2026-12-07 | Result |
| --- | --- | --- |
| present_simple | 2 bad of 10 | back |
| there_is_are | 0 of 5 | back |
| conditional_first | 1 of 5 (my "can't be" accepted answer; fixed) | back |
| conditional_third | 1 of 6 | back |
| irregular_verbs | 0 of 5 | back |
| modals_base_verb | 0 of 5 | back |
| present_continuous | 4 of 8; with the new signal check 1 of 5 | back |
| adverb_position | 5 of 14, then 1 of 15 (6 of 29, 21%); the clue-rule arm 1 of 12, Gemini ignored the rule | back (no prompt change) |
| past_perfect | 1 of 2, then 1 of 2 (8 of 10 dropped) | a fixed bank of 30 (4 fixed in review) |

Files: `eval/experiments/baseline_group1*_2026-12-07.csv`, `eval/experiments/checks_group2_3*_2026-12-07.csv`.

## Done today (queue)

- Task 1: questions_negatives bank in the code (`856f7a7`).
- Task 2: Part 4, low against default effort: **low stays** (`cc346d6`).
- Task 3 (no-request parts):
  - code checks in every new batch (`9101be9`);
  - 3 new banks, each reviewed by one subagent and fixed: subject_pronouns (`bff5c06`, no trap), uncountable_nouns
    (`5bc0556`), future_forms (`1b2c3ae`, B1). A bank skill is never paused: 13 → 9 paused skills.

## Gemini requests used by Claude today

about 280 (Catarina's limit for today: 430).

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
