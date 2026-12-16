# Where we are (updated by Claude after each task)

**Last update:** 2026-12-16

## Now

**2026-12-16: verb to be has a reviewed bank** (30 sentences, no Gemini, `docs/review/fixed_bank_to_be.md`), so your
browser test can start: answer verb to be wrong 6 times (for example "have"), then open the lesson.
**Refill, same day:** Gemini busy, 47 requests for 6 good sentences; 28 skills still have only 1 to 4 unused ones.
**Next task:** reviewed banks for phrasal_verbs_common and false_friends (1 sentence each), with no Gemini.

**2026-12-15, whole journey tested by a script:** each exercise type now offers only skills with sentences.
**New banks:** modals_obligation (30) and have_something_done (24), in Fill the gap and Fix the error, no Gemini
(`docs/review/fixed_bank_obligation_have_done.md`).
Also used_to (30) and passive_reporting (24) (`docs/review/fixed_bank_used_to_reporting.md`).

**2026-12-15:** Word order now also has too_enough and have_something_done: 32 sentences written by hand and reviewed
(`docs/review/word_order_bank.md`), no AI. Details: `docs/review/2026-12-15-session.md`.

**2026-12-14** (you: "do as much as you can"): **word order made by Gemini** is built and ON for 3 skills:
indirect_questions, adverb_position, phrasal_verbs_separable. Gemini writes the sentence and every other order; the
code refuses words and clauses that can move ("now", "please", "before I start"); a blind solver that sees only the
mixed words drops an item with an unlisted order; grading stays in code. A blind experiment in 3 rounds (73 requests)
decided which skills: under 30% bad, your rule for paused skills. have_something_done and too_enough stay off for Gemini;
inversion never (an inverted sentence has a normal order with the same words). Details:
`docs/review/2026-12-14-session.md`.

**2026-12-14, after "continue":** Fix the error now has sentences for 34 more skills: 92 Gemini gap sentences whose
trap nobody had confirmed, checked by a blind fixer (kept only when its one correction is the right sentence) and by
a blind hand check (3 bad of 95 kept). `tutor/fix_error_check.py`.

**New on Learn:** "Match each sentence to its rule" (tenses, conditionals, must / have to / can't), saved but never
scored, like Sort the sentences. Try it in your browser test (for example the lesson Past simple).

**Rule 4 is now in the code:** a Fix-the-error answer graded by the AI does not count for your score yet (a small
line under the result says so). Answers graded by code still count.

**2026-12-13:** word order from 43 bank sentences (no AI), and capital letters in Fix the error (30 sentences).

To check in your browser test (`python -m scripts.run_test_app`): Practice → Word order (Any skill, or Indirect
questions: a Gemini sentence), and Fix the error with the skill "Capital letters".
Step 3's "Done when" and Step 4 wait for your browser test.
## Done today (queue)

- Task 1: questions_negatives bank in the code (`856f7a7`).
- Task 2: Part 4, low against default effort: **low stays** (`cc346d6`).
- Task 3 (no-request parts):
  - code checks in every new batch (`9101be9`);
  - 3 new banks, each reviewed by one subagent and fixed: subject_pronouns (`bff5c06`, no trap), uncountable_nouns
    (`5bc0556`), future_forms (`1b2c3ae`, B1). A bank skill is never paused: 13 → 9 paused skills.

## Gemini requests used by Claude today

2026-12-16: 47 (of 150): two refills.
2026-12-15: 65 (of 150): the refills.
2026-12-14: 108 (of 150): 73 word-order experiment, 25 fix-the-error check, 10 fix-the-error gold rows.

## Open questions for Catarina

- Fix the error, 10 gold rows (`eval/gold_fix_error.csv`): the plan says a judge A (one Claude subagent) labels them
  blind before they become gold. CLAUDE.md allows a subagent only for a new bank. May I use one subagent for these
  10 rows? (Gemini today: 8 of 10 with my design labels, so the AI grades of fix the error do not count yet anyway.)

- Word order with Gemini is ON for 3 skills by the 30% rule (Claude's choice while you were away). To turn a skill off:
  remove it from `GEMINI_WORD_ORDER_SKILL_IDS` in `tutor/word_order_ai.py`.

- If you do NOT agree with the 4 recommendations of the plan (fix the error from confirmed traps; the box starts with
  the wrong sentence; a change outside the mistake / wrong words saves nothing; AI grading of the new types counts
  only after 10 gold rows at 90%), say so before part 1b.

## Next, with no answer needed

- Next day: task 3 experiments (54 requests, cap 108), then Part 4 prompt work on the dev rows (about 35 per run).
