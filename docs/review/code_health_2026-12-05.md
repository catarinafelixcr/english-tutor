# Code health review (2026-12-05)

Claude read all the code in `tutor/`, `pages/`, `app.py`, `eval/run_eval.py`, the scripts (they all import without an
error), and the docs that describe the code (README, CLAUDE.md, PLAN.md, `.env.example`). Before: ruff clean,
1114 tests pass.

**Your rule for this task:** fix only clear bugs, each with a test. Everything else is in this file, for you to decide.

## 1. Bugs fixed today (each with a test, own commit)

| # | Where | The bug | What happens to you | Commit |
| --- | --- | --- | --- | --- |
| B1 | `tutor/fixed_bank.py`, `save_missing_bank_exercises()` | It read the saved versions with `get_exercises_by_model()`, which hides reported sentences. So it did not see a reported item, and saved it again as a new row with no report. | A bank sentence you report as bad **came back** (at the end of the order), so "it will not come back" was not true for the bank. | `47dcd6a` |
| B2 | `eval/run_eval.py`, `grade_gold_row()` | It sent `"en"` as the explanation language; Practice sends `"English"`. | Gemini on the gold file read "Write why_wrong ... in en.", a prompt Practice never sends. Part 4 would have measured a slightly different prompt. | `9444634` |

Your real data was checked (read only): no bank item was reported yet, and no Gemini eval run happened yet. Nothing to repair.

## 2. Possible bugs (not fixed: not clear, or very unlikely)

| # | Where | What can go wrong | My view |
| --- | --- | --- | --- |
| P1 | `exercises.find_ready_skill_ids()` + `fixed_bank.choose_next_bank_exercise()` | If you report all 30 items of a bank skill, "any skill" can still choose it, and the page gets a `ValueError` (not caught: an error page). | Very unlikely. Fix if you want: leave a bank skill out of the mix when its bank is empty. |
| P2 | `style.fill_the_gap()` vs `grading.build_sentence_with_answer()` | Two functions put an answer in the gap. The grading one also removes an old square-bracket clue `[send]`; the page one does not. An old exercise with `[...]` shows the clue inside the result sentence. | Only old exercises (new ones refuse square brackets). See D3. |
| P3 | `database_copy.summarize_test_database()` | `with sqlite3.connect(...)` does not close the connection (it only commits). On Windows the test file can stay locked a moment longer. | Harmless today. One line: close it like `db.connect()` does. |
| P4 | `llm.read_ai_settings()` | With no `AI_DAILY_LIMIT` in `.env`, every request fails with "AI_DAILY_LIMIT in .env must be a whole number". The comment in `describe_usage_today()` ("None when .env has no daily limit") and its `if settings["daily_limit"] is None` are never reached. | Behaviour is safe (the limit is required). Only the comment and the dead `if` are wrong. |

## 3. Repeated code (D = duplicate)

| # | Where | What is repeated | Suggestion |
| --- | --- | --- | --- |
| D1 | `fixed_bank.SAW_THE_ANSWER_HELP_LEVEL = 4` and `help_ladder.SHOW_ANSWER = 4` | The same number, two names. | Use `help_ladder.SHOW_ANSWER` (check first that the import makes no circle). |
| D2 | `mastery.find_early_bank_repeats()` and `mastery.find_early_bank_repeat()` | The same "seen less than 7 days ago" rule, written twice (all answers / one answer). | One helper that gives "days since last seen" per submission; both use it. |
| D3 | `style.fill_the_gap()` and `grading.build_sentence_with_answer()` | See P2. | One function in `tutor/answers.py` or `style.py`. |
| D4 | `practice_view.make_choices_title()` and `lessons.make_progress_text()` | The lesson counter text "sentence 2 of 5". `make_progress_text()` is used only by tests (see dead code). | Keep one. |
| D5 | `lessons.CATEGORY_NAMES` and `skills.make_category_title()` | Two ways to turn a category id into a title ("nouns_and_quantifiers" → "Nouns and quantifiers"). | Keep one. |
| D6 | `pages/home.py` and `pages/learn.py` | `make_skill_name_markdown()` (similar), and `st.session_state.get("practice_level") or "A2"` for the level. | A small helper in `tutor/lessons.py`. |
| D7 | `frames.POSSESSIVE_WHY_TEMPLATE` / `ADJECTIVE_WHY_TEMPLATE` and the same texts in `fixed_bank.py` | Two versions of the possessive and adjective whys. | See dead code E2. |

## 4. Dead code (E)

| # | What | Used by |
| --- | --- | --- |
| E1 | `db.get_tries()`, `db.count_lesson_events()`, `lessons.make_progress_text()` | Only tests. `count_lesson_events` will be useful for the Step 8 chart; the other two can go. |
| E2 | The possessive_pronouns and adjective_position frames in `tutor/frames.py` | Practice never reaches them since these skills use the fixed bank (`refill_stock()` refuses them). Only the old experiment scripts. Keep them as a record, or remove them with the tests. |
| E3 | `blind_solve.ask_solver()` + `judge_solved_answer()` (first version of the solver) | Kept on purpose so the 2026-12-03 experiment can be re-run (the docstring says so). Fine. |
| E4 | `style.LEVEL_BADGE_COLORS["A1"]` | The app has no A1 level. Harmless. |
| E5 | `llm.describe_usage_today()`: `if settings["daily_limit"] is None` | See P4. |

## 5. Docs that no longer match the code

| # | File | What it says | The truth |
| --- | --- | --- | --- |
| F1 | `README.md` | "Status: work in progress (Step 0 – Setup)." | Steps 0 to 3 are built, Step 3b too. The README has no feature list yet (Step 10 job). |
| F2 | `CLAUDE.md`, Commands | "Test the AI grader: `python eval/run_eval.py`" | That command fails (`tutor` cannot be imported from inside `eval/`). The right one is `python -m eval.run_eval` (its own docstring and PLAN.md say so). |
| F3 | `CLAUDE.md`, Commands; `scripts/run_test_app.py` docstring | "red TEST DATABASE banner" | Orange since Step 3b part a. |
| F4 | `CLAUDE.md`, Project structure | Lists 12 files in `tutor/` | `tutor/` has 30 files now: answers, blind_solve, fixed_bank, frames, quality, rule_cards, card_bold, card_view, help_ladder, tries, lessons, daily, style, practice_view, backup, database_copy, review_export, evaluation, good_examples are missing. |
| F5 | `tutor/blind_solve.py` docstring | "Not used by the Practice page yet" | It runs on every new batch since 2026-12-04 (session 2). |
| F6 | `.env.example` | "solve: the blind solver of new exercises (experiment of 2026-12-03)" | It is part of every batch now. Also: "run: `python scripts/check_ai.py`" works, but every other script is run with `python -m scripts.…`. |
| F7 | `tutor/prompts.py` | "English until Step 3 adds the selector" (DEFAULT_EXPLANATION_LANGUAGE) | Step 3 added the selector; your decision: only the cards follow it, the grader stays in English. |
| F8 | `docs/PLAN.md`, Steps 0 and 1 | Every box is `[ ]` | They are all built (PROGRESS.md is ticked). Step 2 has a note about this; Steps 0 and 1 do not. |
| F9 | `docs/PLAN.md`, Step 2 Part 3c | `[ ] Step 3 mastery: an answer I saw (help_level 4) does not count ...` | Built in `mastery.keep_counted_answers()` (help level 4 left out; old rows read as 1). The "goes to Review" half waits for Step 7. |
| F10 | `docs/PLAN.md`, Step 2 "Ambiguous sentences" | `[ ]` | The grader rule is in the prompt ("If the sentence also allows another form ... it is correct"); only the gold rows are missing (Part 4). |
| F11 | `db.get_exercise()` comment | "For scripts (drop_trap.py)" | Learn uses it too (`lessons.get_recent_mistakes`). |
| F12 | `scripts/frames_experiment.py` | Saves into the REAL database | Written before rule 11 (2026-12-04: experiments run on a copy). Do not re-run it as it is. |

I did not change any of these: the docs are yours, and the plan files record your decisions. If you say yes, I can
fix F1 to F7 and F11 in one small commit (no code behaviour changes), and tick F8 to F10 in PLAN.md.

## 6. What looks healthy

- One way into the database (`db.connect()`), foreign keys on, writes in transactions, double-save protection with
  `BEGIN IMMEDIATE`.
- One way to the AI (`llm.ask()`), every request logged and counted, budgets shared by the calls of one task.
- Pages are thin: logic is in `tutor/`, and the tests cover it (1116 tests after today's two fixes).
- No key in the code or the docs (searched every file in git for `AI_API_KEY=` with a value, for Google keys "AIza..." and Groq keys "gsk_...": none).
