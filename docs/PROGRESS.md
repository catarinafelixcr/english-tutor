# Progress

Current step: **Step 2 - Practice** (started 2026-11-16)

Tick a task when it is finished. Write the date when a step is done.

## Step 0 - Setup

- [x] GitHub repo created (README, MIT license, Python .gitignore)
- [x] Virtual environment created
- [x] requirements.txt written and installed
- [x] Gemini API key created and tested (model gemini-3.5-flash-lite: 15 RPM, 500 RPD)
- [x] .env created, .env.example committed, .env and data/ in .gitignore
- [x] Folders created (pages, tutor, data, tests, eval, docs)
- [x] app.py shows the menu with one empty page per section
- [x] First commit pushed

Done when: the app opens in the browser with all menu items, and the repo is on GitHub.

Done on: 2026-11-16

## Step 1 - Foundation

- [x] Part 1: skill list (`tutor/skills.py`, 53 skills) with tests
- [x] Part 2: database (`tutor/db.py`, `Exercise` and `Attempt` models) with tests
- [x] Part 3: `GapExercise` schema and first prompt
- [x] Part 4: AI engine (`tutor/llm.py`), 429 experiment, request counter
- [x] Part 5: demo script (`scripts/step1_demo.py`), one skill per prompt, no repeated sentences

Done when: a small script asks the AI for one fill-the-gap sentence, gets a valid object with a skill id from your list, and saves it in the database.

Done on: 2026-11-16

## Step 2 - Practice

- [x] Part 1: batches of 5 exercises per request, `exercise_type` column (first migration, with backup), stricter batch prompt (one clear signal, level vocabulary, meaning hints)
- [x] First thing next session: run `python -m scripts.step2_batch_demo present_simple` (signal + default effort, never tested for real: 2 tries today, both 503). Done: 0 of 5 weak, first try
- [x] Part 2: check answers (code first, then the AI), `GapGrade`, save attempts, exercise stock (never wait for a live request). Done 2026-11-16: 327 tests, grade demo 6/6 graded with the real AI
- [x] Part 3: the Practice page (fill the gap), with hint, skip, report a problem, no double save. Done 2026-11-16: 356 tests (11 page tests with AppTest), tested in the browser
- [ ] Part 3b: clue type per skill, `add_words`, trap + trap_why (database v3), known Portuguese traps, demo per clue type, level before skill, instruction line. Done 2026-11-19: all of these, plus confirmed traps (database v4), reviewed pair lists with a why (29 word_choice, 20 false_friends, 16 make_do), trap forms, gap_at_end; 539 tests. 2026-11-22: `apply_list_trap_whys` applied (7 changed, 5 old make_do exercises skipped for me to decide), demos for the 17 new word_choice pairs and 10 make_do pairs (28 exercises saved, 8 traps dropped by hand). Still open: the 5 skipped exercises (#77–#81), one make_do batch (mistake, phone call, noise, plans, the bed: 503 today) and subir (dropped by the code), my review of the `used_for` of the pairs whose trap was unsafe (see `docs/review/2026-11-22-session.md`), Gemini proposing new pairs (later)
- [x] Part 3c: rule cards, help ladder (the `help_level` column is already in database v4). 2026-11-22: help ladder done (`tutor/help_ladder.py`, More help button on the Practice page, help_level saved on every row; 578 tests). Rule cards: batch 1 (10 A2 skills) reviewed and in `tutor/rule_cards.py` (second session, 2026-11-22: the options step was removed, ladder 1 to 4); 2026-12-04: batches 2–5 reviewed and in the code (all 50 cards). Part 3c is complete; the "help_level 4 does not count" item belongs to Step 3 (mastery)
- [ ] Part 3d: "try again" mode. 2026-11-22: built (database v5 with `try_number` and `first_submission_id`, `tutor/tries.py`, the switch on the Practice page, on by default; 624 tests; learning note 014). Open: my test of "try again" in the browser
- [ ] Part 4: gold file (50 rows), `run_eval.py`, hand review of 20 exercises (4a done 2026-11-19: gold file committed, my verdicts in progress). 2026-12-03: `tutor/evaluation.py`, `python -m eval.run_eval` (`--no-ai`, `--resume`, `--make-split`) and `python -m scripts.export_reviews` built and tested, NOT run with Gemini. Open: my verdicts (empty in git: were they started on the old PC?), the split, the Gemini runs, the two hand reviews. 2026-12-05: my verdicts replaced by two blind judges (judge A a Claude subagent, judge B Groq) + the design label; built and tested (`tutor/judging.py`, `python -m eval.run_judges`), no judge request yet. 2026-12-07: no Groq key, so 2 labels (design + judge A, both Claude); judge A ran (43 of 50 agree, kappa 0.75); 7 rows to replace after my decision about "partial"; same day: the 7 rows replaced (strict rule), judge A round 2 agreed on all 7, **50 gold verdicts written**; split drawn once (seed 20261119: 35 dev, 15 holdout); Gemini on 22 of 35 dev rows: 90.9%, kappa 0.81 (`docs/review/gemini_dev_run_2026-12-07.md`). Next: the 13 dev rows left
- [x] Part 3c rule cards: batches 3, 4, 5 (cards 21–50, all B1–C1 skills) written for my review on 2026-12-03 (`docs/review/rule_cards_batch_3.md` to `_5.md`). Done 2026-12-04: batches 2–5 reviewed and in `tutor/rule_cards.py` (all 50 learning skills have a card)
- [ ] Part 5: Fix the error and Word order. 2026-12-11: fix the error part 1 (from the 220 bank sentences with a trap, no AI, `tutor/fix_error.py`) on the Practice page. 2026-12-13: word order part 3 (43 reviewed bank sentences with every natural order, graded by code, no AI, `tutor/word_order.py`). Capitalization in fix the error (30 reviewed sentences, capital letters compared exactly). 2026-12-14: Gemini word order (3 skills on after a blind experiment in 3 rounds, `tutor/word_order_ai.py`). Same day: fix the error for 34 more skills (unconfirmed Gemini traps checked by a blind fixer, 92 sentences, 3% bad in the blind check, `tutor/fix_error_check.py`). 2026-12-15: word order for have_something_done and too_enough (32 hand-written, reviewed sentences, `tutor/word_order_bank.py`). Open: new traps after today are not checked yet (run the experiment script again later)

Done when: you can do 20 sentences without an app error, every attempt is in the database with a skill tag, and the grader agrees with you on 45 of the 50 gold rows.

## Step 3 - Tutor brain, Learn and Home

(Swapped with Writing on 2026-11-19; older JOURNAL entries call it Step 4.) Started 2026-12-04.

- [x] Part 1: mastery scores and statuses per skill (`tutor/mastery.py`)
- [x] Part 2: recommend(), the "you must study X" box, the "seen" line
- [x] Part 3: the Learn page (reviewed card + my last mistakes + 5 sentences, no AI)
- [x] Part 4: Home (goal, streak, study first), the AI counter, the any-skill mix
- [x] A test database for browser tests (`python -m scripts.run_test_app`)
- [x] "Explain it another way" in Learn (2026-12-20, a "later" item): the AI explains the reviewed card again, saved so it is paid once
- [ ] My browser test (Step 2 and Step 3 together, on the test copy). 2026-12-15: Claude ran it with a script and a fake AI (no crash, 3 fixes, `docs/review/2026-12-15-session.md`); my own test is still open

Done when: you answer verb to be wrong 6 times on purpose, the app tells you to study it, the lesson uses your own mistakes, and Practice gives you more sentences about it.

## Step 3b - Look and feel (added 2026-12-04)

- [x] Design guide written: `docs/DESIGN.md` (waiting for my review, my browser-test notes and my answers to its 7 questions)
- [x] The base (theme, shared style helpers, a test with no emojis and no exclamation marks): part a, 2026-12-04
- [x] Practice (part b, 2026-12-04)
- [x] Learn (part c, 2026-12-04)
- [x] Home and the menu (part d, 2026-12-04)
- [x] Gemini's tone: calm and short, no exclamation marks, no praise words (part e, 2026-12-04, prompt `gap_grade@162efc`)
- [x] Q7, bold key words in the cards, with no word of the card text changed (2026-12-04; second version after my review: first time only, at most 4 per section; my check list `docs/review/card_bold_words.md`)
- [ ] My browser test with the checklist in `docs/review/2026-12-04-look-and-feel.md`, and my notes in DESIGN.md
- [ ] Q3, Q5, Q6 decided after the browser test

Done when: no emoji, no exclamation mark, no colour used for anything other than its one meaning, and in Practice the sentence is the first thing I see.

## Step 4 - Writing

Started 2026-12-16, at my request (my browser test of Steps 2 and 3 is still open).

- [x] The check: schema, prompt, quotes checked in code, corrected text built in code (`tutor/writing.py`)
- [x] The Writing page: marks, explanations, rewrite, writing prompts, report a problem
- [x] 20 gold texts (7 perfect) and `python -m eval.run_writing_eval`
- [x] The test with the final prompt: 19 of 20 texts right, 0 invented mistakes (2026-12-18; the miss: a mistake
  given as "more natural")
- [ ] My browser test of Writing
- [x] Trap whys in European Portuguese: 65 written 2026-12-18, reviewed by me 2026-12-20 (4 changes), in the code

Done when: a text with 3 mistakes creates 3 attempts with correct skill tags, and a perfect text gets no invented mistakes.

## Step 5 – Listening

Started 2026-12-18 (Claude alone, after "do everything you can"; my browser tests of Steps 2 to 4 are still open).

- [x] Part 1: the Listen button (`tutor/audio.py`): Listen and Slowly, British or American voice (a setting on Home),
  on Practice results, Writing texts and Learn examples. No library, no AI.
- [ ] My test in Chrome and in one other browser
- [x] Part 2: dictation (2026-12-19): the sentences (Gemini, only for dictation), the page, the Play count, the missed
  words
- [x] Part 3: a short text with one question (2026-12-19): gold file 15 of 16 on the unseen rows

## Step 6 - Translate

Started 2026-12-19 (Claude alone).

- [x] The sentences: one skill each (my weak skills first), reviewed by a second AI request
- [x] The grader: any words with the same meaning are right; gold file 25 of 25 dev, 10 of 10 unseen rows
- [x] The page: mine, corrected, natural, the reasons, Listen
- [x] The second direction, "Explain a word" (2026-12-19): gold file 23 of 24 dev, 14 of 15 unseen rows
- [ ] My browser test of Translate

## Step 7 - Review

Started 2026-12-19 (Claude alone).

- [x] The boxes (1, 3, 7, 14, 30 days), at most 20 a day, the Review page, the number on Home and in the menu
- [x] Writing and Translate mistakes come back as a new sentence of the same skill
- [x] The words missed in a dictation as word cards: I write a sentence with the word (`tutor/word_cards.py`)
- [ ] My browser test of Review

## Step 8 - Progress dashboard

Started 2026-12-19 (Claude alone).

- [x] The numbers (`tutor/stats.py`), 4 charts and lists, filters, level estimate, weekly report, export
- [x] Before and after a lesson (2026-12-20, a "later" chart)
- [ ] My browser test of Progress, and later with weeks of real answers

## Step 9 - Speaking and conversation

Started 2026-12-19 (Claude alone).

- [x] The conversation, typed: 5 scenes, no corrections during the talk, all mistakes and 3 expressions at the end
- [x] Voice to text and Read aloud (2026-12-20): faster-whisper small in `models/` (never in git), Read aloud with the card sentences, a spoken turn in the conversation. Real test 2026-12-22 (after the C++ runtime): 5 of 5 sentences exact; a fix for faster-whisper + av 19
- [ ] My browser test of Speaking

## Step 10 - Polish

Started 2026-12-19 (Claude alone).

- [x] Settings page, automatic tests on GitHub, README (what it does, how the tutor works, the grader numbers)
- [x] Level test (on Settings, no AI)
- [x] The tests for `db.py`, `mastery.py`, `srs.py` and `answers.py` finished (`tests/test_last_gaps.py`)
- [x] 3 screenshots in the README, and a block: a test can never use my Gemini requests
- [x] Restore a backup from the app (2026-12-20, Settings, with a safety copy first)
- [x] The graders again, dev rows of every section (2026-12-20): within one answer of the first run, in the README
- [x] Switches on Settings: spelling and capital letter slips shown but not saved (2026-12-20)
- [ ] Online version (optional)

## Notes

Write here anything you learned, problems you found, and decisions you made.

- 2026-12-22 (Claude alone): the first real voice test found a bug (faster-whisper 1.2.1 + av 19), fixed; 5 of 5 sentences exact. 1649 tests (`docs/review/2026-12-22-session.md`).
- 2026-12-20 (Claude alone): restore a copy, Explain it another way, the graders again (dev rows), before and after a lesson. 163 requests. 1624 tests (`docs/review/2026-12-20-session.md`).
- 2026-12-20 (part 2): the Claude line removed + a hook; switches; Portuguese trap whys; learning note 021; two charts. 1636 tests.
- 2026-12-20 (part 3): faster-whisper + the small model (486 MB, `models/`, ignored); Read aloud; a spoken conversation turn. 1643 tests.
- 2026-12-20 (part 4): learning note 022; the grader agreement chart. 1646 tests. The queue has nothing left that I do not have to decide.
- 2026-12-19: the 9 fixes of the browser test (by my reviewer), no Gemini (`docs/review/2026-12-19-session.md`).
- 2026-12-18: second refill (27 requests, 32 good, 29 reported) and a reviewed bank for conditional_third (30), `docs/review/fixed_bank_third_conditional.md`.
- 2026-12-18: a reviewed bank for past_continuous (30), no Gemini; the skill is back (`docs/review/fixed_bank_past_continuous.md`).
- 2026-12-18: refill, 57 requests: 41 good, 16 reported; past_continuous paused by rule d (12 of 12 bad).
- 2026-12-18: reviewed banks for mixed_conditionals and modals_deduction (30 + 30), no Gemini (`docs/review/fixed_bank_mixed_deduction.md`).
- 2026-12-18: reviewed banks for adverb_position and inversion (30 + 30), no Gemini (`docs/review/fixed_bank_adverb_inversion.md`).
- 2026-12-18: the Writing test finished: 19 of 20 texts right, 33 of 34 mistakes found, 0 invented (`docs/review/2026-12-18-session.md`).
- 2026-12-16: reviewed banks for present_simple and indirect_questions (30 + 30), no Gemini (`docs/review/fixed_bank_present_indirect.md`).
- 2026-12-16: reviewed banks for conditional_first and too_enough (30 + 30), no Gemini (`docs/review/fixed_bank_first_conditional_too_enough.md`).
- 2026-12-16: reviewed banks for phrasal_verbs_separable and wish (30 + 30), no Gemini (`docs/review/fixed_bank_separable_wish.md`).
- 2026-12-16: reviewed banks for prepositions_place and present_perfect (30 + 30), no Gemini (`docs/review/fixed_bank_place_perfect.md`).
- 2026-12-16: reviewed banks for present_continuous and articles_no_article (30 + 30), no Gemini (`docs/review/fixed_bank_continuous_no_article.md`).
- 2026-12-16: reviewed banks for articles_a_an and relative_pronouns (30 + 30), no Gemini (`docs/review/fixed_bank_articles_relatives.md`).
- 2026-12-16: reviewed banks for prepositions_time and make_do (30 + 30), no Gemini (`docs/review/fixed_bank_time_make_do.md`).
- 2026-12-16: reviewed banks for conditional_second and common_collocations (30 + 30), no Gemini (`docs/review/fixed_bank_conditional_collocations.md`).
- 2026-12-16: reviewed banks for comparatives_superlatives and present_perfect_for_since (30 + 30), no Gemini (`docs/review/fixed_bank_comparatives_for_since.md`).
- 2026-12-16: reviewed banks for irregular_verbs and dependent_prepositions (30 + 30), no Gemini (`docs/review/fixed_bank_irregular_prepositions.md`).
- 2026-12-16: reviewed banks for phrasal_verbs_common and false_friends (30 + 30), no Gemini (`docs/review/fixed_bank_phrasal_false_friends.md`).
- 2026-12-16: a reviewed bank for to_be (30), no Gemini, with a Portuguese clue: "(ter)". Enough sentences now for the Step 3 browser test. 1288 tests. Refill: 47 requests, Gemini busy, 6 good new sentences; 28 Gemini skills still have only 1 to 4.
- 2026-12-15: 4 more reviewed banks, no Gemini: modals_obligation (30), have_something_done (24), used_to (30), passive_reporting (24), `tutor/fixed_bank_more.py`. The stock of the Gemini skills is low: 29 of them have only 1 to 4 unused sentences at their own level.
- 2026-12-03: new stock in the new database (119 exercises, 27 reported, 9 traps dropped by Claude's hand review; MD1 batch done; subir still has no good exercise). Details: `docs/review/2026-12-03-session.md`.
- 2026-12-03: new computer, old database lost. Backup built (`tutor/backup.py`, `python -m scripts.backup_db`, automatic once a day when the app opens). `BACKUP_FOLDER` set to a folder in Google Drive for desktop (G:); the command works.
- 2026-12-03 (session 2, Claude alone): rule d (a skill with at least 3 bad sentences and a bad rate above 30% stops creating new ones), make_do noun check, the blind solver measured on the 119 labelled exercises. Details: `docs/review/2026-12-03-session-2.md`.
- 2026-12-04 (Claude alone): frames committed; experiment → subject_pronouns un-paused (2 of 10 bad), possessive_pronouns and adjective_position stay paused by hand (`quality.MANUALLY_PAUSED_SKILLS`); blind solver variant "every natural answer" kept (9 of 13 bad caught on the normal skills), not in Practice yet; `eval/review_good_examples_2026-12-04.csv` to mark. 797 tests. Details: `docs/review/2026-12-04-session.md`.
- 2026-12-04 (session 2): all 50 rule cards in the code; the blind solver in every Practice batch; second frames experiment failed for possessive_pronouns (11 of 15 bad) and adjective_position (3 of 9 bad), so these 2 skills now use a fixed bank of 30 reviewed exercises each, with no Gemini (my review of the 60 items done the same day); much_many clue always "(muito)"; A1 (the reviewed card under the result); a new Step 2 finish line (A1 + my browser test). Step 3 Part 1: `tutor/mastery.py` (scores and statuses, no AI); Part 2: recommend(), the study box, the "seen" line; Part 3: the Learn page (card + my mistakes + 5 sentences, no AI); Part 4: Home, the AI counter, the any-skill mix. 1015 tests. Waiting for my browser test (the Step 3 "Done when"). Details: `docs/review/2026-12-04-session-2.md`.
- 2026-12-04 (session 2, end): Step 3b parts a to e built; experiment B (the card in the creation prompt: no difference); every experiment hand check is now blind (`scripts/blind_check.py`); questions_negatives option (a) still 40% bad, so a fixed bank of 40 items is written for my review (not in the code); Q7 bold key words. 1114 tests.
- 2026-12-05 (Claude alone): code health review (2 bugs fixed), stock check (96 read: 14 bad, 14 doubtful), refill (78 requests, 81 new sentences: 13 bad, 10 doubtful), Part 4 built without any judge request. Database not changed except the refill. 1146 tests. Details: `docs/review/2026-12-05-session.md`.
- 2026-12-07 (Claude alone): judge A ran (7 disagreements, `docs/review/gold_disagreements_2026-12-07.md`); F1–F11 fixed; learning note 020. Windows now blocks a pandas file: app, pytest and database scripts do not run; today's Python changes wait uncommitted. Details: `docs/review/2026-12-07-session.md`.
- 2026-12-09: spelling bank (30 cognates) in the code; the plan for Sort the sentences. 1141 tests.
- 2026-12-07 (part 5): grader effort stays low (my rule); code checks for new batches; banks for subject_pronouns, uncountable_nouns, future_forms; 9 skills still paused (experiments tomorrow). 1136 tests.
- 2026-12-07 (part 4): CLAUDE.md "Working alone"; queue task 1 done: the questions_negatives bank (40 items) in the code. 1122 tests.
- 2026-12-07 (part 3): holdout split drawn once; Gemini 20 of 22 dev rows (37 of 40 requests); the 13 paused skills grouped (`docs/review/paused_skills_2026-12-07.md`). 1118 tests.
- 2026-12-07 (part 2): 50 gold verdicts; 51 sentences reported (13 skills now paused by rule d); P1–P3 fixed test-first, P4 not a bug; dead code and simple duplicates removed. 1116 tests.

**Next session**

Say "continue": Claude follows the queue in CLAUDE.md ("Working alone"). Next: task 2 (finish the 13 dev rows, then the effort comparison).
