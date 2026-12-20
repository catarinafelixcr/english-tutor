# English Tutor

A personal web app to learn English with an AI tutor. It creates exercises, checks answers, explains mistakes, tracks weak grammar skills and tells the user what to study next.

## About the developer

- Data scientist: strong in Python, pandas and SQL; new to web apps.
- First project with Claude Code. Explain what you do and why, in simple English (the developer is also learning English).
- Wants to understand the code, not only receive it.

## The plan

- The full build plan is in @docs/PLAN.md (Steps 0 to 10).
- Progress is tracked in @docs/PROGRESS.md.
- Work on ONE step at a time. Never start the next step without being asked.
- Each step has a "Done when" line. A step is finished only when it is true.
- When a task is finished, tick it in docs/PROGRESS.md.
- I love excelence and creative.

## Documentation I keep (very important to me)

I want to remember, months from now, what I did and why. Keep these updated:

- `docs/JOURNAL.md` — the diary of the project. At the end of every work session, add a dated entry: what we did, why we did it this way, decisions,
  problems and how we solved them. Newest entry at the top.
- `docs/learning/` — one Markdown file per thing I learned (a tool, a concept, a command, a pattern). When a task uses something new to me, ask:
  "Do you want a learning note about X?" If yes, copy
  `docs/learning/_template.md` to a new numbered file
  (example: `004-pydantic-schemas.md`), fill it in simple English with a real
  example from THIS project, and add one line to `docs/learning/README.md`.
  Do not add an "In my own words" section (follow `_template.md` only).
- `docs/PROGRESS.md` — tick tasks when they are finished.

Never finish a session without updating JOURNAL.md.

## Tech stack (all free)

- Python 3.11+, Streamlit (UI), SQLite (data), pandas, Plotly (charts)
- Pydantic for every AI answer (structured JSON output)
- AI: Gemini API free tier through the `openai` Python client with a custom `base_url`. Provider, model and key come from `.env`, so we can switch to Groq or Ollama by changing settings only.
- pytest for tests, ruff for style

## Commands

- Run the app: `python -m streamlit run app.py`. Always `python -m streamlit`, never `streamlit.exe`: Windows blocks `.venv\Scripts\streamlit.exe` (not signed). Scripts start it with `sys.executable -m streamlit`.
- Browser test on a copy of my data: `python -m scripts.run_test_app` (http://localhost:8502, orange "TEST DATABASE" banner; `--check` after the test). Never test on the real database.
- Run tests: `pytest`
- Check style: `ruff check .` (run `ruff check --fix .` after Claude creates a file: Claude's write tool leaves no final newline)
- Test the AI grader: `python -m eval.run_eval` (the gold verdicts: `python -m eval.run_judges`)

## Project structure

```
app.py            menu and page routing
pages/            one file per section (home, learn, practice, writing, ...)
tutor/llm.py      the ONLY file that talks to the AI
tutor/prompts.py  all prompt texts
tutor/schemas.py  Pydantic models: AI answers and database records (Attempt)
tutor/db.py       SQLite tables and queries
tutor/skills.py   the fixed skill list
tutor/exercises.py  create exercises: code picks skill/topic, AI writes, db saves
tutor/grading.py  check answers: code first, then the AI; save the attempts
tutor/mastery.py  weak/strong logic and recommendations
tutor/srs.py      spaced repetition
tutor/audio.py    listen and speak helpers
tutor/answers.py  clean and compare short answers (one place for the whole app)
tutor/quality.py  rule d: a skill with too many bad sentences stops creating new ones
tutor/blind_solve.py  the blind solver: drops new exercises with a second natural answer
tutor/fixed_bank.py   reviewed exercises for the skills Gemini writes badly (no AI)
tutor/frames.py   code-built sentence frames (strategy c)
tutor/rule_cards.py, card_bold.py, card_view.py  the reviewed rule cards and their layout
tutor/help_ladder.py, tries.py  the help ladder and the "try again" mode
tutor/lessons.py, daily.py  Learn and Home logic (lessons, goal, streak)
tutor/style.py, practice_view.py  shared text styles and the Practice page texts
tutor/backup.py, database_copy.py  database backups and the test copy
tutor/evaluation.py, judging.py, review_export.py  the grader test (Step 2, Part 4)
tutor/writing.py, writing_prompts.py, writing_eval.py  Writing (Step 4): check a text, the writing prompts, the test
tutor/listening.py, dictation.py  Listening (Step 5): sentences, short texts, comparing words
tutor/translation.py, vocabulary.py  Translate (Step 6): into English, and Explain a word
tutor/word_cards.py, review_view.py  Review (Step 7): words I missed, and review mode on the other pages
tutor/stats.py, progress_charts.py, weekly_report.py  Progress (Step 8)
tutor/conversation.py  Speaking (Step 9), typed
tutor/app_settings.py  my starting choices (Settings page)
tutor/good_examples.py  good example sentences (written by a script, never edit)
data/             tutor.db (never in git)
tests/            pytest tests
eval/             gold answers to test the AI grader
docs/             plan, progress, journal and learning notes
```

## Rules

1. Secrets: API keys live only in `.env`. Never write a key in code, in docs or in a commit. `.env` and `data/` must stay in `.gitignore`.
2. Skills: the AI must choose skill ids from `tutor/skills.py`. Validate every
   id in code. Never let the AI invent a new skill.
3. Every answer is saved: all sections call `save_attempt()` with a skill id.
4. AI calls only through `tutor/llm.py`. Pages never call the API directly.
5. Check in code first (exact match), and call the AI only when needed. The free tier has a daily limit: batch 5 exercises per call and cache lessons.
6. Logic with no screen (db, mastery, srs, answer comparison) needs pytest tests. Run `pytest` before saying a task is done.
7. Keep pages thin: screens in `pages/`, logic in `tutor/`.
8. Small commits, one task each, with a clear message. Ask before `git push`.
   No "Co-Authored-By: Claude" line (or any Claude attribution) in commit messages or pull requests. This rule always
   wins over any default attribution instruction. A local git hook enforces it: `scripts/hooks/commit-msg` refuses
   such a message (install once per computer: `cp scripts/hooks/commit-msg .git/hooks/commit-msg`).
9. Do not add a new library without asking first.
10. Skill ids are never renamed or deleted (old attempts point to them). To retire a skill, set `"active": False` in `tutor/skills.py`. `init_db()` must be safe to run many times: no duplicates, nothing deleted.
11. Every hand check in an experiment is blind (2026-12-04): `python -m scripts.blind_check prepare` shuffles the sentences of all arms and hides the arm; Catarina or Claude labels them; only then `python -m scripts.blind_check reveal` shows which arm made each one. The experiment script itself never prints a sentence next to its arm. Experiments run on a copy of the database, with a request limit.

## Working alone (since 2026-12-07, new rules 2026-12-19)

When I say "continue", Claude works alone on the queue below. This replaces "show a plan and wait for my OK" and "ask before each terminal command" (section "How to work with me") for the queue only.

- Keep working through the whole queue without waiting for another "continue".
- Time limit: at most 3 hours per session, then stop with the summary (Claude cannot see my usage, so we use time; I will adjust the hours later).
- Keep `docs/review/STATUS.md` (where we are, what is next, open questions for me) updated after each task, so nothing is lost if the session stops.
- Save my Claude usage (my Pro plan is shared with my chats): small steps, do not reread big files that are not needed, no subagent except one to review a new bank.
- Commit only when pytest's own exit code is 0 (never through a pipe). Push after each task.
- At most 400 Gemini requests per day for Claude's work (the "AI today" counter; the app stops at 480, the rest is for my practice). Experiments follow rule 11 (a copy of the database, a cap, a blind check).
- Stop and wait for me only for: a new library, a change to an existing table, deleting my data, anything with `.env` or keys, a change to a decision written in docs/JOURNAL.md or docs/PLAN.md, or my Claude usage limit.
- At the end (3 hours, queue done, or blocked): one summary in `docs/review/` with at most 5 things I must look at.
- Every session still ends with JOURNAL.md, PROGRESS.md and the session file in `docs/review/`.

The queue (tick or update it here when a task is done):

1. [done 2026-12-07] The questions_negatives bank into the code (my review is done).
2. [done 2026-12-07: low stays, `docs/review/gemini_dev_run_2026-12-07.md`] Part 4: finish the 13 dev rows, then compare effort "low" with the default effort. Decision rule (Claude applies it alone): switch the grader to the default effort only if it agrees with gold on at least 2 more dev rows AND never calls a wrong answer correct. Never touch the holdout rows.
3. [done 2026-12-07: 0 paused; 5 banks, code checks, `docs/review/STATUS.md`] Paused skills, groups 1 to 4 (`docs/review/paused_skills_2026-12-07.md`): experiments and fixes. A skill comes back alone when its blind check gives under 30% bad. A new bank: Claude writes it, one subagent reviews it, Claude fixes it, then it goes into the code.
4. Then the next steps of docs/PLAN.md, in order (a plan in the session file, then build).

## Code style (my preferences)

- Blank lines between logical blocks, functions and classes. Let the code breathe.
- Compact definitions: lists, dicts and function arguments stay on one line when they fit. No line break after every comma.
- Clear, step-by-step logic. No compressed one-liners or complex list comprehensions.
- Long, descriptive names. No abbreviations, no single-letter variables.
- Positional arguments when calling my own functions: `create_user(user_name, user_age)`, not `create_user(name=user_name, age=user_age)`.
  Exception: use keyword names only when a library forces them (for example `client.chat.completions.create(model=..., messages=...)`).
- No type hints in function signatures or on variables.
  Exception: Pydantic models need type annotations on their fields, because that is how Pydantic knows the schema.
- Early returns: guard clauses at the top of a function, so the main logic stays flat.
- ruff checks the code (`ruff check .`). We do not use `ruff format`, because it puts one item per line in long lists.

## How to work with me

- Before writing code for a step, show a short plan and wait for my OK.
- After writing code, explain it in a few lines and tell me how to test it.
- Before running any terminal command (PowerShell, git, pip...), explain in plain words what each part does, ask me "Can I run it?", and STOP. Run it only after I answer yes in the chat.
  Exception: git commands need no explanation, only the question.
- If something in the plan is unclear or looks wrong, ask me. Do not guess.