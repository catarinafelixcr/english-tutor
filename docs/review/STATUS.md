# Where we are (updated by Claude after each task)

**Last update:** 2026-12-22

## Now

**2026-12-22 (Claude alone):** the voice engine starts. The first real test found a bug (faster-whisper 1.2.1 cannot
open files with av 19); fixed by reading the WAV in Python. 5 of 5 test sentences exact, about 2 s each. Waiting for
you: Read aloud with your own voice, the spoken job interview, the browser tests. Details:
`docs/review/2026-12-22-session.md`.

**2026-12-20 (Claude alone, 14:29 to at most 16:29):** Settings can put an old copy back (a safety copy of the data
first); Learn has "Explain it another way" (the AI explains the reviewed card again, saved, marked as not reviewed); the
graders ran again on their dev rows (each within one answer of the first run, no wrong answer called correct, in the
README); Progress has "before and after a lesson". Skipped, a question for you: switches to turn off the spelling and capitalization checks (an idea in Step 10):
in Writing, a text whose only mistake is a spelling slip would save no row at all, so it needs your rule first.
**Part 2, after your answers:** the Claude line removed from the history (force push with a lease, a backup tag, and
a commit-msg hook); the spelling and capital letter switches; the Portuguese trap whys in the code; learning note 021;
the old Part 4 items ticked; two charts on Progress (seconds per answer, AI requests per day). **Part 3:** faster-whisper and
the small model are installed (`models/`, never in git); Read aloud and a spoken turn are built. **Waiting for you:**
install the Microsoft Visual C++ Redistributable (x64), then the first real voice test. **Part 4:** learning note
022, the grader agreement chart; the queue has nothing left that does not need you (table in the session file). Details: `docs/review/2026-12-20-session.md`.

**2026-12-19, second part (Claude alone, 13:28 to at most 16:28):** question 14 (the 7-day rule works across exercise
types), **Step 5 Listening** (dictation and short texts), **Step 6 Translate** (both directions) and **Step 7 Review**
and **Step 8 Progress** and the typed conversation of **Step 9 Speaking** are
built, tested and pushed. The voice part needs a new library, so it waits for my OK. From **Step 10**: Settings,
the level test, automatic tests on GitHub and the README. Then Claude read the new code
again, fixed the bugs it found, and finished the tests of the database, score and review code. Next: what waits for me (the 5 points in the session file). Details:
`docs/review/2026-12-19-session-2.md`.

**2026-12-19: the 9 fixes of the browser test are built** (`docs/review/2026-12-19-session.md`): try-again explains
the first try (and a trap's reviewed why), Word order never uses gap-bank sentences, a hint check, a prompt shown in
Writing, the Practice choices closed, Learn's counts and mistakes, "Start practice" on Home. Open: OPEN_QUESTIONS #14
(Fix the error copies gap-bank sentences too) and #13 (where dictation sentences come from).

**2026-12-18: the Writing test is finished:** 19 of 20 texts right, 33 of 34 mistakes found, no invented mistake, the 7
perfect texts clean. The miss: "explained me the problem" was shown as "more natural", not as a mistake.
**Same day:** reviewed banks for adverb_position, inversion, mixed_conditionals and modals_deduction (30 each), no
Gemini.
**Refill, same day:** 57 requests, 41 good sentences kept (there_is_are has 9 more), 16 reported. past_continuous is
paused by rule d (all 12 sentences bad) and has no sentences now.
**past_continuous is back:** a reviewed bank of 30 (unfinished actions and state verbs), no Gemini.
**Same day:** a second refill (32 good sentences) and a reviewed bank for conditional_third (30): its Gemini trap
was often correct English too. Only 8 skills still use Gemini for Fill the gap, and their 95
unused sentences were all checked by Claude (0 more bad).
**Step 5 started:** the Listen button (Listen / Slowly) under the result in Practice, under the texts in Writing and
under the card examples in Learn; the voice (British or American) is on Home, Settings. Try it in your browser test.
**For you:** 65 trap explanations in European Portuguese to review (`docs/review/trap_whys_pt.md`), and your
browser test (`python -m scripts.run_test_app`). Writing waits for your browser
test. Details: `docs/review/2026-12-18-session.md`.

**2026-12-16: Step 4 (Writing) is built** (your request; your browser test of Step 3 is still open). Write a text, see
the mistakes marked and explained, write it again. The test with Gemini is NOT finished: 10 of 20 texts checked with the
final prompt (10 right, no invented mistake), the other 10 wait because Gemini was busy.
**Next task:** `python -m eval.run_writing_eval --max-requests 40 --resume`. Look first at w06, w08 and w18: the older
prompts missed one mistake in each.

**2026-12-16: verb to be has a reviewed bank** (30 sentences, no Gemini, `docs/review/fixed_bank_to_be.md`), so your
browser test can start: answer verb to be wrong 6 times (for example "have"), then open the lesson.
**Refill, same day:** Gemini busy, 47 requests for 6 good sentences; 28 skills still have only 1 to 4 unused ones.
**Done, same day:** reviewed banks for phrasal_verbs_common, false_friends, irregular_verbs,
dependent_prepositions, comparatives_superlatives, present_perfect_for_since,
conditional_second, common_collocations, prepositions_time, make_do, articles_a_an,
relative_pronouns, present_continuous, articles_no_article, prepositions_place,
present_perfect, phrasal_verbs_separable, wish, conditional_first, too_enough, present_simple and
indirect_questions (30 each), with no Gemini. 6 skills still have only 2 to 4 unused sentences.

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

2026-12-16: 145 (of 150): 47 two refills, 98 the Writing test (59 of them busy or too slow).
2026-12-15: 65 (of 150): the refills.
2026-12-14: 108 (of 150): 73 word-order experiment, 25 fix-the-error check, 10 fix-the-error gold rows.

## Open questions for Catarina

All in one file: `docs/review/OPEN_QUESTIONS.md`.
