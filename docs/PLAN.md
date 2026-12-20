# AI English Tutor - Build Plan

Nov 13, 2026 · @Catarina Cruz

## The app in one page

The app is one website with a menu on the left, and each menu item is one way to study. Every section saves your answers in the same database, so the tutor knows your weak points in all of them.

| Section | What you do | What the AI does | Built in |
| --- | --- | --- | --- |
| Home | See today's plan: reviews due, your weak topic, your daily goal | Chooses today's exercises for you | Step 3 |
| Learn | Read a short lesson on one grammar topic, then answer 5 sentences about it | Writes the lesson and starts with your weakest topics | Step 3 |
| Practice | Fill the gap, fix the error, put words in order | Creates the sentences, checks your answer, explains the rule | Step 2 |
| Writing | Write a sentence, an email or a chat message | Lists each mistake with the fix and the reason | Step 4 |
| Listening | Hear a sentence and type what you heard | Compares word by word and shows what you missed | Step 5 |
| Translate | Read a sentence in your language and write it in English | Judges the meaning, not the exact words | Step 6 |
| Review | Repeat sentences you got wrong, on a schedule | Chooses what is due today | Step 7 |
| Progress | See charts of your accuracy by topic and over time | Writes a weekly report | Step 8 |
| Speaking | Read a sentence aloud or role-play a conversation | Turns your voice into text and corrects it | Step 9 |

I assumed your first language is Portuguese. If it is another language, only the Translate section and the explanation language change.

## What makes it good for really learning

The app teaches well only if it follows these seven rules, so every step below is built around them.

1. **One fixed list of skills.** About 40 grammar and vocabulary skills, each with a level (A2 to C1). Examples: verb to be, present perfect, articles, prepositions of time, phrasal verbs. The AI must choose a tag from this list and never invent new ones. Without this rule the app cannot count your mistakes by topic.
2. **Every answer is saved.** Each attempt stores the skill, the section, your answer, the verdict, the type of error and the date. This table is the heart of the app.
3. **Mastery score per skill.** Accuracy over your last 10 attempts on that skill. Below 60% with at least 5 attempts means weak. Above 85% means strong.
4. **"You must study X."** When a skill is weak, Home shows it first, Learn opens a lesson about it, and Practice gives you more sentences on it.
5. **You type first.** Typing the answer from memory teaches more than choosing from options, so typing is the main way to answer. Help comes only after I tried, one step at a time (hint, rule, answer), and an answer I saw does not count for mastery (changed 2026-11-19, help ladder in Step 2 Part 3c). Options (multiple choice) were a help step until 2026-11-22: with 2 options the answer was too easy to guess, so they were removed.
6. **Mistakes come back.** A wrong sentence returns after 1, 3, 7, 14 and 30 days. A second mistake sends it back to day 1.
7. **The AI grader is tested.** An AI can grade wrongly. You keep a file of 50 answers that you graded by hand and measure how often the AI agrees. Aim for 90% or more before you trust it.

A good daily session is 15 minutes: reviews due first, then 5 sentences on your weakest skill, then something new.

## Free tech stack

Everything below costs nothing, and the main version runs on your own computer with no limits. I chose Python and Streamlit because you are a data scientist; the plan also works with another framework.

| Part | Choice | Why | Limit to know |
| --- | --- | --- | --- |
| App and screens | Streamlit (Python) | You write only Python, and charts are easy | None when it runs on your computer |
| AI model, offline backup | Ollama on your computer | Free forever, private, works offline | Needs about 8 GB of free memory for a good model. Pick a current Qwen or Gemma model of 8 to 12 billion parameters from the Ollama library |
| AI model, backup | [Groq](https://console.groq.com/docs/rate-limits) free plan | Fast, and works if your computer is slow | The docs table shows about 30 requests a minute and 1,000 a day for the main chat models. Your account's limits page has the exact numbers |
| AI model, main | [Gemini API](https://ai.google.dev/gemini-api/docs/rate-limits) free tier | Good quality | Google does not publish the free numbers on its docs page. You see them in AI Studio |
| Listening (text to voice) | The browser's built-in voice (Web Speech API) | No install, no key | Voice quality depends on the browser. Piper is a free offline upgrade |
| Speaking (voice to text) | faster-whisper on your computer | Free and offline | Slow on old computers. Groq also offers Whisper: the docs table shows 2,000 requests a day |
| Database | SQLite | One file, no server, perfect with pandas | One user only, which is what you need |
| Charts | Plotly | Interactive charts inside Streamlit | None |
| Code and tests | GitHub and GitHub Actions | Free for public repos | None for this project |
| Online version (optional) | [Streamlit Community Cloud](https://docs.streamlit.io/streamlit-community-cloud/get-started/manage-your-app) | Deploys from your GitHub repo | The app sleeps after 12 hours without visits. Ollama cannot run there, so the online version must use Groq or Gemini. Do not count on the SQLite file surviving a restart |

Free limits change often, so write the AI part so that you can switch provider by changing one setting. Step 1 does this.

## Build order

The dashboard screen comes late (Step 8), but saving the data starts in Step 1. Charts need weeks of answers to show anything, and the "you must study X" tutor uses the same data much earlier.

1. **Step 0 – Setup.** Repo, tools, empty app that opens in the browser.
2. **Step 1 – Foundation.** The AI engine, the database and the skill list.
3. **Step 2 – Practice.** Fill the gap, with every answer saved. This is the first version you can study with.
4. **Step 3 – Tutor brain.** Weak topics, "you must study X", lessons, Home page.
5. **Step 4 – Writing.** Check my sentence.
6. **Step 5 – Listening.** Listen button everywhere, plus dictation.
7. **Step 6 – Translate.**
8. **Step 7 – Review.** Spaced repetition of your mistakes.
9. **Step 8 – Progress.** Dashboard and weekly report.
10. **Step 9 – Speaking.** Voice input and conversation role-play.
11. **Step 10 – Polish.** Tests, README, optional online version.

Use the app every day from Step 2. Each step ends with a "Done when" line: do not start the next step before it is true.

**Rules for every experiment** (2026-12-04)

- The hand check is blind: a script (`scripts/blind_check.py`) shuffles the sentences of all arms and hides the arm. I or Claude label them (good / bad, "when in doubt, bad"). Only then the script shows which arm made each one, and counts per arm. The experiment script never prints a sentence next to its arm.
- An experiment runs on a copy of the database, never on my real one, so a sentence from an unreviewed prompt never reaches my stock.
- An experiment has a request limit, and stops at it even when it is not finished.
- An experiment never changes the real prompt: it reports what it found and what it recommends, and I decide.

## Step 0 – Setup

You finish this step with an empty app running on your computer and the code on GitHub.

(Steps 0 and 1 were built in November 2026 but never ticked here; ticked on 2026-12-07, code health review F8. PROGRESS.md has the details.)

- [x] Create a public GitHub repo, for example `english-tutor`, with a README, an MIT license and a Python `.gitignore`.
- [x] Install Python 3.11 or newer and create a virtual environment (`python -m venv .venv`).
- [x] Create `requirements.txt` with: `streamlit`, `openai`, `pydantic`, `pandas`, `plotly`, `python-dotenv`, `pytest`.
- [x] Create a free Gemini API key in Google AI Studio, write down your daily limit for the Flash model, and test the key with one English question.
- [x] Optional backup for days you hit the Gemini limit: install Ollama with one model, or create a free Groq key.
- [x] Create `.env` for keys and settings, add `.env` and `data/` to `.gitignore`, and commit a `.env.example` without real keys.
- [x] Create the folders below.
- [x] Write `app.py` with a title and the left menu (`st.navigation`), one empty page per section.
- [x] Run `streamlit run app.py` and make the first commit.

```text
english-tutor/
  app.py                 # menu and page routing
  pages/                 # one file per section: home, learn, practice, ...
  tutor/
    llm.py               # talks to the AI model
    prompts.py           # all prompt texts in one place
    schemas.py           # Pydantic models for AI answers
    db.py                # SQLite tables and queries
    skills.py            # the fixed skill list
    mastery.py           # weak/strong logic, recommendations
    srs.py               # spaced repetition
    audio.py             # listen and speak helpers
  data/                  # tutor.db lives here (not in git)
  tests/
  eval/                  # gold answers to test the AI grader
```

**Done when:** the app opens in your browser with all menu items, and the repo is on GitHub.

## Step 1 – Foundation: AI engine, database, skill list

This step has no screen to show, but every later step depends on it.

**AI engine (`tutor/llm.py`)**

- [x] Write one function `ask(prompt, schema)` that sends a prompt and returns a validated Pydantic object.
- [x] Use the `openai` Python client with a configurable `base_url`, so the same code talks to Gemini, Groq or Ollama.
- [x] Read the provider, model name and key from `.env`.
- [x] Ask for structured output with the Pydantic schema (`parse()` with `response_format`, documented by Gemini as beta). Always validate with Pydantic too. On a validation error, retry once. If Gemini rejects the schema in a real test, switch to JSON mode plus validation.
- [x] Test if the schema can limit `skill_id` to an enum of the active skill ids. If Gemini accepts it, use it. Keep the code validation in all cases.
- [x] On a rate-limit error (HTTP 429): if the local counter already reached `AI_DAILY_LIMIT`, or the error says it is the daily quota, stop at once with a clear message. Otherwise retry at most 2 times: after 2 s, then 4 s. If the error body gives a wait time (`retryDelay`), use it. If the wait is longer than about 10 seconds, do not wait: raise an error that says how many seconds to wait.
- [x] A 503 (UNAVAILABLE, "high demand") is handled like a per-minute 429. Retries have a total time budget: stop when about 20 seconds have passed since the first request (counting the next wait), and raise `AIUnavailableError`. Timeouts are not retried.
- [x] The code that reads error bodies accepts both formats (a list with one item, and a plain dict), with a test for each. An error it cannot read becomes `AIUnavailableError`, with the full body in the log. It must never crash.
- [x] Settings in `.env`: `AI_TIMEOUT_SECONDS=30`, `AI_REASONING_EFFORT=low` (empty = Gemini's default).
- [x] Create the client with `max_retries=0` (the `openai` client retries 429 twice by itself by default, which our log and counter would not see) and the timeout from `AI_TIMEOUT_SECONDS`. A timeout becomes `AIUnavailableError`.
- [x] A wrong key or a wrong model name raises `AIConfigurationError` with the message "check your key and model in .env" (Google can answer a bad key with 400, not only 401/403).
- [x] Any other 400 raises `AIRequestRejectedError`: "the app sent a request Google refused, see the log". It is never retried, because retrying later would never fix it.
- [x] When the error says "wait N seconds", the exception also carries the number as a value (`retry_after_seconds`), so a page can use it.
- [x] Log the token counts (`usage`) when Gemini returns them.
- [x] Experiments before writing `llm.py` (`scripts/part4_experiments.py`): E1 `parse()` with `GapExercise`; E2 `skill_id` as an enum; E3 the model name returned; E4 `reasoning_effort="low"` vs default, 3 requests each; E5 the 429 experiment; E6 a wrong key; E7 a wrong model name. Write the results in docs/JOURNAL.md.
- [x] 429 experiment: send 6 tiny requests in one minute to `gemini-3.8-flash` (5 RPM, its own quota, not Lite's) to see the real error body. Write what we learn in docs/JOURNAL.md.
- [x] Save every request to `logs/ai_log.jsonl` (one JSON per line): UTC time, model asked (from `.env`), model returned (from Gemini's answer; if different, ignoring a `models/` prefix, mark it as a warning), prompt version, prompt, answer, full error body. Never the API key, and a test proves it. `logs/` is in `.gitignore`.
- [x] The `model` column in `exercises` and `attempts` saves the model returned, because that model really did the work.
- [x] Write `count_requests_today(model)`: requests made today for one model, from the log. The day starts at midnight `America/Los_Angeles` (Gemini resets RPD then), using `zoneinfo` + `tzdata`. It is an estimate: it does not see requests made outside this app. It counts every request sent, including failed ones and retries (one log line = one request sent).
- [x] Read the daily limit from `.env`: `AI_DAILY_LIMIT=500`, the real number from the AI Studio rate limit page for `gemini-3.5-flash-lite`. The app stops a little before it: `AI_DAILY_LIMIT_MARGIN=20`, because the counter does not see requests made outside `llm.py` (scripts, experiments, AI Studio). Failed requests use quota too (seen in AI Studio after E5).

**Skill list (`tutor/skills.py`)**

- [x] Write the fixed list of about 40 skills. Each one has an id, a name, a level and a category: `to_be | Verb to be | A2 | verbs`.
- [x] Cover these categories: verb tenses, modals, articles, prepositions, pronouns, comparatives, conditionals, passive voice, word order, phrasal verbs, collocations, spelling.
- [x] Add one short example of a typical mistake for each skill. The AI uses it to choose the right tag.
- [x] Each skill has an `active` flag. Skill ids are never renamed or deleted; a retired skill gets `active: False`.
- [x] Add 4 extra skills: `writing_general`, `listening`, `speaking` (category `general`) and `spelling` (a normal skill).

**Database (`tutor/db.py`, SQLite)**

- [x] Table `skills`: id, name, level, category, active.
- [x] Table `exercises`: id, section, skill\_id, level, topic, sub\_topic, prompt text, expected answer (can be empty, for free Writing texts), accepted answers (a JSON list, `[]` when none), hint, model, prompt version, created date. Accepted answers and hint are needed by the code check, the hint button (Step 2) and Review (Step 7).
- [x] Table `attempts`: id, submission\_id, exercise\_id (required), section, skill\_id, source, your answer, verdict (correct, partial, wrong), error type (grammar, vocabulary, spelling, word order, naturalness), explanation, mistake text, correction, hint used, seconds taken, graded by, model, prompt version, date.
- [x] `source`: "targeted" = the exercise was made to test this skill; "detected" = a mistake the exercise did not target (for example in free writing). Only targeted attempts count for mastery (Step 3).
- [x] `submission_id`: all rows from one answer share it (a `uuid`). We count answers by submission, not by row.
- [x] `mistake_text` and `correction` (both optional): the exact wrong part I wrote, and the right form (or the natural version). For fill the gap: my answer and the expected answer. For Writing: the wrong fragment and its fix. No third "corrected answer" column.
- [x] `graded_by`: "code" or "ai". When the code grades, model and prompt version stay empty.
- [x] `prompt_version`: automatic, the prompt name + a short hash of the prompt TEMPLATE (before level, topic and skill list are inserted). A test: the same template with different values gives the same version.
- [x] An attempt is a Pydantic model `Attempt` with `Literal` values for section, verdict, error type, source and graded by. `save_attempt(attempt)` receives the model.
- [x] Table `reviews`: exercise\_id, box number, due date.
- [x] Table `lessons`: skill\_id, lesson text, date.
- [x] Table `lesson_events`: skill\_id, opened\_at (UTC). One row each time I open a lesson in Learn (Step 3). The Step 8 chart "before and after a lesson" needs it.
- [x] One `connect()` function opens every connection with `PRAGMA foreign_keys = ON` (SQLite turns it off by default).
- [x] All dates in UTC, ISO format (`2026-11-16T21:04:05+00:00`). Steps 3 and 7 convert to `Europe/Lisbon` to count days.
- [x] `init_db()` is safe to run many times: `CREATE TABLE IF NOT EXISTS`, insert-or-update skills, never deletes. It stops with an error if a skill id in the database is missing from `skills.py`. It sets `PRAGMA user_version = 1`; write migrations only when a later step needs a new column.
- [x] Write the helper functions `save_exercise()`, `save_attempt()`, `get_attempts()` (returns a pandas DataFrame) and `init_db()`.
- [x] Write pytest tests with a temporary database: save one attempt and read it back; an unknown exercise\_id is refused; an unknown skill\_id is refused; `init_db()` twice gives no duplicates; a skill missing from `skills.py` raises an error.

- [x] `GapExercise` checks: one `___`, expected answer not empty, a fill-the-gap skill id, hint not empty, the hint does not contain the expected answer or an accepted answer (whole words), accepted answers with no empty items, no duplicates and not the expected answer.
- [x] The demo script chooses ONE random A2 fill-the-gap skill in code and passes it to the prompt (the AI does not choose the skill). It also accepts a skill id: `python -m scripts.step1_demo present_simple`.
- [x] The AI returns a `GapExerciseDraft` (sentence, expected answer, accepted answers, hint). The code adds `skill_id` and `level` to build the `GapExercise`.
- [x] The prompt gets ONE skill: name, typical mistake (only an illustration: do not reuse its sentence or words), `tag_when` (the line is left out when the skill has none), a sub-topic and the last 5 sentences on that skill to avoid.
- [x] A sentence identical (after normalizing) to one already saved for that skill is an invalid answer: `llm.ask()` retries once.
- [x] `choose_random_skill(level)` picks a fill-the-gap skill at or below the level.

**Done when:** a small script asks the AI for one fill-the-gap sentence, gets a valid object with a skill id from your list, and saves it in the database.

## Step 2 - Practice (fill the gap)

This is the first version you can really study with, and it copies the page I built for you in this chat.

**Create sentences** (the items below were built in Steps 1 and 2 but never ticked: checked against the code and the tests on 2026-12-04)

- [x] Write the Pydantic schema `GapExercise`: sentence with `___`, expected answer, other accepted answers, skill id, hint, level. (Done in Step 1, Part 3 and 5.)
- [x] The CODE chooses the skill, never the AI: my choice in the skill selector, or the tutor's choice (Step 3). The prompt gets ONE skill (with its typical mistake and `tag_when`); the AI only writes the sentences. For variety, the code also sends a random sub-topic and the last few sentences on that skill, to avoid. (Found in the Step 1 experiments: when the AI chose, it always wrote "My brother usually ___ (wake) up".)
- [x] Write the prompt in `prompts.py`. It receives the level, the topic, the sub-topic, ONE skill and the sentences to avoid, and returns 5 exercises. Fill the gap never uses `capitalization` (the code check ignores capital letters, so it could never be wrong), and the skill selector does not show it for fill the gap. The caller passes only skills at or below the requested level. (The old "check each `exercise.level`" is obsolete since Step 1 Part 5: the AI does not return the level, the code adds it.)
- [x] Each exercise of a batch gets its own random sub-topic (5 different situations of the topic). The hint is about the MEANING of the sentence, never the grammar rule or the tense (the Step 1 hints named the rule).
- [x] `signal` field (2026-11-16): the AI writes the exact words of the sentence that make the tested form the only natural answer. The code checks it is not empty, appears in the sentence (whole words), and is not the gap or the verb in brackets. No database column: the AI log keeps it.
- [x] Check each exercise in code: exactly one `___`, a skill id that exists, an answer that is not empty. Drop the bad ones.
- [x] Validate each exercise of a batch alone: the AI returns a list of raw items (same fields, no checks), then the code validates each item with the strict `GapExerciseDraft`. Drop and log the invalid ones (`logs/dropped_exercises.jsonl`), keep the rest. Two equal sentences in one batch: the second is dropped. 0 valid items = an invalid answer, so `llm.ask()` retries once. (With `list[GapExerciseDraft]`, one bad item would fail the whole batch.)
- [x] Save the good ones in `exercises` and avoid sentences you already saw.
- [x] New column `exercise_type` in `exercises`: `gap`, `fix_error` or `word_order` (empty for other sections). It is required for Practice exercises.
- [x] First migration (database version 1 → 2): adds `exercise_type` and sets the old Practice rows to `gap`. Before ANY migration runs, `init_db()` copies `data/tutor.db` to `data/backups/tutor_before_v2_<UTC time>.db`. No copy for a new database or one already up to date. A test upgrades a real version-1 database.
- [x] Use saved exercises first: exercises that were created but never answered are shown before the app asks the AI for new ones.
- [x] Exercise stock (2026-11-16, to build in Part 2, after a day with 8 × 503 "high demand" out of 12 requests): Practice never depends on a live request to show the next exercise. It keeps a stock of unused exercises in the database (`get_unanswered_exercises()`). When the stock for a skill is below 3, it creates a new batch. If the AI is busy, I keep practising from the stock and see a small notice, not an error. Only an EMPTY stock with a busy AI shows a message (with a "Try again" button). To decide in Part 2: a refill while the stock is not empty should not make me wait for the full retry budget (about 20 s).
- [x] Add selectors for level and topic (daily life, data science and work, travel, meetings).
- [x] Add a skill selector: one skill from the list, grouped by category, or "any skill". Skills of the category `general` are not in it. When I choose a skill, the level selector starts at the skill's level: I can choose a higher level, not a lower one.

**Check answers**

- [x] First check in code: if your answer equals the expected answer or an accepted one (ignore capital letters and spaces), it is correct. No AI call needed.
- [x] Capitalization in code: if my answer equals the expected answer except for capital letters, and the expected answer has a capital where I wrote a small letter (monday vs Monday), save the targeted attempt as correct and add one detected attempt for `capitalization` (same submission\_id), with a short reminder on screen. No AI call.
- [x] Otherwise ask the AI. Schema `GapGrade`: verdict, error type, explanation, corrected sentence, other good answers, memory tip.
- [x] Tell the AI to accept any answer a native speaker would use, and to explain why your answer does not work.
- [x] Grammar right but spelling wrong ("have finised"): save two attempts with the same submission\_id. One targeted, the exercise skill, verdict correct; one detected, skill `spelling`, verdict wrong. A wrong irregular form ("writed", "have went") is a grammar mistake, not spelling. Write this rule clearly in the grader prompt.
- [x] Verdicts in fill the gap (my rule, 2026-11-16):
  - correct = the answer fits. A spelling slip is correct + a detected `spelling` row.
  - partial = I applied half of the tested rule and did not try the other half: "has finish" for present perfect (no past form at all).
  - wrong = I did not apply the tested rule.
  - If the slip belongs to ANOTHER skill of the list, the tested skill is correct and that skill gets a detected wrong row: "writed" in a past simple exercise = `past_simple` correct + `irregular_verbs` wrong; "have went" in a present perfect exercise = `present_perfect` correct (I used have + a past form) + `irregular_verbs` wrong. When the exercise tests `irregular_verbs` itself, "writed" is simply wrong.
- [x] `GapGrade` has one optional `detected_mistake`: skill id (from the list, checked in code), error type, mistake text, correction. Spelling is `skill_id = spelling`.
- [x] On screen: green = correct (a spelling or capitalization slip adds a small reminder); yellow "Almost" = tested skill correct + a detected grammar mistake; yellow "Partly right" = partial; red = wrong.
- [x] Every explanation of a wrong or partial answer has 3 parts, in this order: (a) quote what I wrote, (b) why it is wrong in this sentence, (c) the rule in one line with the correct form. No general grammar text that ignores my answer.
- [x] The 3 parts are 3 fields in `GapGrade`: `mistake_text`, `why_wrong`, `rule`. `mistake_text` is the same value saved in the `mistake_text` column; Writing (Step 4) uses the same field and the same check.
- [x] The 3 fields are required when the verdict is wrong or partial, and empty when it is correct. For a correct answer that differs from the expected one, one short line in the optional field `note` confirms it is also right.
- [x] Ambiguous sentences (2026-11-16): when my answer is natural in the sentence but different from the expected one (for example another tense that the sentence allows), the verdict is correct, with the "also right" note. The prompt rule ("one clear signal, only the tested form fits") cannot remove every ambiguous sentence, so the grader is the second protection. Write this rule in the grader prompt, and add gold rows for it. (2026-12-07: the rule is in the grader prompt; the gold file has rows for it, g02 and g46. Gemini graded both wrong on 2026-12-07: the prompt work of Part 4 must fix it.)
- [x] Code check: `mistake_text` must appear in the full sentence with my answer inserted (not only in my answer). Ignore capital letters, quote marks, apostrophe styles (' and ’) and extra spaces.
- [x] If the check fails: retry once at most. If it fails again, use my answer as `mistake_text`, show the explanation, and log the case. Never block me.
- [x] `why_wrong` and `rule` follow my explanation language setting (English by default until Step 3 adds the selector). `mistake_text` is never translated or changed.
- [x] In the database, the 3 parts are joined into the `explanation` column.
- [x] Tone: kind and encouraging, explain the reason (often the Portuguese structure behind the mistake). The verdict stays strict.
- [x] One slip, one skill (2026-11-16, after the grade demo: "writed" was a wrong verdict AND a detected irregular_verbs row). The detected mistake cannot quote the same words as the main mistake. Checked in code (`grading.py`), with an explicit "She has writed it" example in the prompt. One retry (the same retry as the quotes, one note per problem). If it happens again: keep the main verdict, drop the detected row, log it. Never count one slip against two skills.
- [x] `note` (2026-11-16): the code ignores it unless the verdict is correct (wrong and partial have the 3 parts), and does not show it when there is a detected slip (the reminder is enough).
- [x] A total ceiling per graded answer (2026-11-16): about 4 requests and 20 seconds, counting the quote retry (`RequestBudget` in `llm.py`, shared by the calls).
- [x] `corrected_sentence` check (2026-11-16): my sentence with each quote replaced by its correction must give `corrected_sentence`. If not, it is only logged (`logs/grading_problems.jsonl`), never retried.
- [x] Show the result in green, yellow or red, with the rule and the corrected sentence.
- [x] Add a hint button. Save if you used it.
- [x] "Report a problem" on the result box (2026-11-16): "the sentence is bad" or "the grade is wrong", with an optional comment. Saved in a new table `problem_reports` (exercise id, submission id, kind, my answer, comment, date; one row per answer and kind). A new table needs no migration: `CREATE TABLE IF NOT EXISTS` adds it to an old database. A sentence reported as bad leaves the stock.
- [x] "Skip: this sentence is bad" before answering (2026-11-16): saves a `bad_sentence` report (my answer empty, the submission id reserved for that exercise, no attempt) and takes the sentence out of the stock. A bad sentence is often impossible to answer.
- [x] One answer is never saved twice (2026-11-16): the page reserves one `submission_id` per exercise on screen. `grade_gap_answer()` stops before the AI call if it is already saved, and `save_attempts()` checks again under a write lock (`BEGIN IMMEDIATE`). Tests: the same answer twice, and two gradings at the same moment.
- [x] Save every attempt with `save_attempt()`, including the seconds you took.

**Part 3b: better exercises and a clearer page (2026-11-19, after using the Practice page)**

- [x] A clue type per skill (`skills.GAP_CLUES`): `base_word` (go), `words` (he / ask), `portuguese` (perder), `add_words` (last week → "last week", life → "Life") or `none`. No "choice" clue: two options in brackets are a 50% guess. The prompt gets only the block of the skill's clue; the code checks the brackets. (Found: 5 of 5 `word_choice` exercises tested tenses, because the prompt spoke only about verb forms and time words.)
- [x] `add_words` for articles and prepositions of time and place: their right answer is often "no word", which an empty gap cannot say. The answer must end with the words in brackets (capital letters ignored).
- [x] `trap` and `trap_why` in every new exercise (database version 3): the wrong answer a Portuguese speaker would most likely write, and why it is wrong. The trap must be clearly wrong (not half right, not a spelling slip, not another skill). If my answer is the trap, the code grades it wrong with `trap_why`, with no AI request.
- [x] Known Portuguese → English traps (`skills.WORD_TRAPS`) for `word_choice` and `false_friends`: the code gives the prompt one pair per exercise. A pair can have `also_right` answers (costume → habit, also custom).
- [x] Safe pairs (2026-11-22, after 8 of 28 demo traps were correct English: a stricter `used_for` is not enough). Every pair has `safe`, default False. A safe pair's trap is confirmed from the start (graded by code, no AI). An unsafe pair's trap gets the reviewed why but starts unconfirmed: the AI checks it once, and if it says "wrong" the trap is confirmed and keeps the reviewed why. **Rule: a pair becomes safe only with at least 3 hand-checked exercises, 0 dropped, and my OK.** On 2026-11-22 no pair qualifies. A trap I checked by hand stays confirmed, whatever its pair (a hand check is better evidence than the AI).
- [x] About 30 `word_choice` pairs (tirar, marcar, acabar de, fazer anos...), reviewed by me before they join the list. (Done 2026-11-19: 29 pairs, each with a reviewed why.)
- [ ] Later: in about 1 of 5 `word_choice` exercises, Gemini may propose a NEW pair. That exercise is not saved to the stock; the pair goes to `eval/trap_candidates.csv`, and I approve it before it joins the list.
- [ ] Later (Step 4, Writing): `word_choice` mistakes detected in Writing become trap candidates too.
- [x] One demo batch per clue type with real Gemini, compared with the first demo (13 good of 29). (2026-12-10: **14 good of 22**, with the solver and the code checks; none 3/3, portuguese 4/4, base_word 3/5, words 2/5 (too_enough wrote as ... as: a new code check), add_words 2/5 (British "in reception", "in Oxford Street" fit too). `eval/experiments/clue_types*_2026-12-10.csv`.)
- [x] Level before skill: the skill list shows the skills of the chosen level first (without the level), then the lower levels with their level. Higher skills are hidden.
- [x] One instruction line above the answer box, from the clue type ("Write the verb in brackets in the correct form"). It describes the task, not the rule.

**Part 3c: rule cards and the help ladder**

- [x] A rule card for each of the 50 learning skills (the 49 fill-the-gap skills plus `capitalization`; not `writing_general`, `listening` or `speaking`): what it is, when to use it, 2 examples, the comparison with Portuguese, and the typical mistake, in English and European Portuguese. Claude writes them in batches of about 10 skills; I review each batch before the next. A Portuguese tense name is never said to equal an English one when the meaning differs ("pretérito perfeito composto" is not the present perfect). A Gemini script stays an idea for skills added later.
- [x] The help ladder, one step at a time: (1) I type; (2) hint; (3) "What rule is this?" (skill name + the start of the card); (4) show the answer, which I then type. The highest step used is saved with the attempt (`help_level` 1 to 4, database version 4). A step the exercise cannot offer is skipped (no hint → from 1 to 3).
- [x] Options removed (2026-11-22, after my test in the browser): with only the expected answer and the trap, I almost always guessed the answer, so the step taught nothing. The trap is still used for code grading.
- [x] Rule cards: batches of 10 go first to `docs/review/rule_cards_batch_N.md`; only after my OK do they go into `tutor/rule_cards.py`.
- [x] Step 3 mastery: an answer I saw (help_level 4) does not count and goes to Review like a wrong one. Rows saved before 2026-11-22 have no help_level: read them as 1 (no help). (The mastery half is built in `mastery.keep_counted_answers()`; the "goes to Review" half waits for Step 7.)

**Part 3d: "Try again" mode (2026-11-22)**

- [x] A switch on the Practice page, "Try again mode", on by default. When it is on and my answer is wrong or partial, the app shows only "Not right yet. Try again." (wrong) or "Partly right. Try again." (partial): no explanation, no hint, no answer. I get 3 tries in all. A right try shows the full result at once. After the 3rd try that is not right, the full explanation of that try.
- [x] Between tries I see my earlier answers (only the words). The same answer as an earlier try is not sent again (no AI request).
- [x] The help ladder works between tries, and each try saves its own help_level. "Show the answer" ends the tries: I type the answer once and the exercise is finished.
- [x] Database version 5: `attempts.try_number` (1 to 3) and `attempts.first_submission_id` (the submission of try 1, which links the tries). Each try is its own submission, so the double-save protection works for each one. Old rows: try 1, linked to themselves. Backup and a migration test.
- [x] "The grade is wrong" covers every try of the exercise (one report per try submission).
- [x] Extra AI cost: a wrong try needs the AI to say wrong or partial, unless it is a confirmed trap or a repeated answer; a right try is usually an exact match. Normal case: at most 2 extra requests per exercise (a quote retry can add one more per try). The session counter's "correct" also means right at the first try.

**Part 3e: a fixed bank for two skills (2026-12-04)**

- [x] possessive_pronouns and adjective_position stop using Gemini: after 4 tries (prompt rules, two kinds of code frames), each fix moved the problem somewhere else. Instead, a fixed bank of 30 exercises per skill in `tutor/fixed_bank.py` (like `WORD_TRAPS`), first written for my review in `docs/review/fixed_bank_possessives_adjectives.md`. The traps are confirmed from the start (graded by code). The old Gemini sentences of these 2 skills never come back.
- [x] My review of the 60 bank items (and the 4 doubts at the end of the review file). Done 2026-12-04 with a reviewer: a / an accepted where natural ("broke a leg"), a why for voice and breath, 3 adjective items changed. Each item has its own version: a changed item is saved as a new exercise, and its old text is never shown again.
- [x] The order of a bank: first the items never answered; when all were answered, first the ones I got wrong (the first try was wrong or partial, or I saw the answer), then the ones answered longest ago. The item I answered last never comes straight back.
- [x] With "any skill", a bank skill is chosen as often as any other skill (not by the size of its stock).
- [x] much_many: the clue is always "(muito)", never "(muitos)" / "(muitas)" / "(muita)": the plural gives "many" away. The prompt says it, and the code writes "(muito)" if the AI did not. The sentences in the stock were changed too (after a backup).

**Part 3f: the reviewed rule card under the result (2026-12-04, "A1")**

- [x] Under the full result, a closed box "The rule (reviewed): {skill}" with the whole card and the line "If the explanation above disagrees with it, the card is right" (+ how to report a wrong grade). Wrong or partial: the tested skill, plus the detected skill if it is a different one. Almost, or correct with a slip: only the detected skill. Correct with no slip: no card. Never between tries. No AI request.

**Two more exercise types (same page, same grading code)** — later / in parallel (2026-12-04), not needed to finish Step 2

- [x] Fix the error (find the wrong word and fix it): the AI writes a sentence with one mistake, and you rewrite it correctly. (2026-12-11: copies of gap exercises with a confirmed trap, `tutor/fix_error.py`; 2026-12-14: Gemini gap sentences with an unconfirmed trap, checked by a blind fixer, 92 kept after a blind check with 3% bad, `tutor/fix_error_check.py`.)
- [x] `capitalization` is available in Fix the error (for example "on monday i speak english"). For this skill only, the code check compares capital letters exactly. (2026-12-13: a bank of 30 reviewed sentences, one small-letter mistake each (days, months, languages, nationalities, I), `tutor/capitalization_bank.py`; never in fill the gap.)
- [x] Word order: the AI writes the correct sentence, the CODE shuffles its words (never in an accepted order), and you type the sentence. (2026-12-13: 43 bank sentences, `tutor/word_order.py`; 2026-12-14: Gemini sentences for indirect_questions, adverb_position and phrasal_verbs_separable after a blind experiment, `tutor/word_order_ai.py`, `docs/review/2026-12-14-session.md`; 2026-12-15: 32 hand-written sentences for too_enough and have_something_done, `tutor/word_order_bank.py`. Graded by code. 2026-12-19, my browser test: the 43 gap-bank copies are no longer used, because I remember those sentences from Fill the gap.) Word tiles (build the sentence by clicking the words) only as a help step (2026-11-19). To decide again before building them: the options step was removed on 2026-11-22 because it gave the answer away, and tiles may do the same.
- [x] Word order skills: the `word_order` category plus `too_enough`, `phrasal_verbs_separable` and `have_something_done`, in one helper `get_word_order_skill_ids()` with a test. When a sentence has two correct orders, both are saved (expected answer + accepted answers). (2026-12-13: built, `word_order.get_word_order_skill_ids()`.)

**Test the grader** ("Part 4") — later / in parallel (2026-12-04), not needed to finish Step 2. The verdicts will not come from me (I cannot judge English well enough yet): see Claude's proposal in `docs/review/2026-12-04-session-2.md` (a verdict by design, two blind judges, disagreements discussed in Portuguese), to be discussed before building.

**How the gold verdicts are made (my answers of 2026-12-05).** The items below that say "my verdict" now mean the gold verdict.

- [x] The gold file has the design label (`design_verdict`, `design_detected_skill`, `design_reason`: Claude's verdict when it wrote the row, from the old `gold_gap_claude.csv`) and empty gold columns (`gold_verdict`, `gold_detected_skill`, `sure`).
- [x] Judge A: Claude in a fresh context (one subagent), blind: it reads only `eval/judges/gap_judge_a_input.md` (the rules and the rows, no design label). Its instructions: `eval/judges/judge_a_instructions.md`.
- [x] Judge B: a model of another family, Groq (`JUDGE_AI_*` in `.env`, my own key; never Gemini), through `llm.py` (task `judge`, the same log and budgets), one row per request, with a request cap. Same rules text as judge A (`prompts.JUDGE_GAP_RULES_TEMPLATE`).
- [x] A row is kept only when the design label and both judges agree on the verdict AND the detected skill; then `gold_verdict` = that label and `sure` = yes. Every other row is replaced by a new, clearer row (nobody can check a disputed row). Code: `tutor/judging.py`; command line: `python -m eval.run_judges prepare | check-a | judge-b --max-requests N | compare | finalize`.
- [x] Run judge A and judge B (with my OK and the request count), compare, finalize. (2026-12-07: no Groq account, so judge A only: 43 of 50 agreed with the design label, kappa 0.75. Judge B can run later.)
- [x] Replace the disputed rows (same level and kind of answer), and judge only the new rows again (a second round). (2026-12-07: 7 rows replaced with the strict "partial" rule; all 7 agreed; 50 gold verdicts written. `docs/review/gold_disagreements_2026-12-07.md`.)
- [x] Then the holdout split (`--make-split`), and Gemini on the dev rows. (2026-12-07: the split is drawn, seed 20261119, never again; Gemini graded 22 of 35 dev rows within the 40-request limit: 90.9%, kappa 0.81. The 13 rows left need about 13 requests.)

- [x] (2026-12-20, bookkeeping: done as `eval/gold_gap.csv`, 50 rows; the verdicts come from the design label and judge A, my decision of 2026-12-05.) Create `eval/gold_gap.csv` with 50 rows: sentence, expected answer, a learner answer, and the verdict you decide by hand. Include tricky cases: synonyms, spelling mistakes, a correct answer that is different from the expected one. Include 2–3 typo cases ("finised": grammar correct + spelling) and 2–3 wrong irregular forms ("writed": grammar wrong). Add 5 rows that check the explanation: it must contain my exact wrong words.
- [x] (2026-12-20, bookkeeping: replaced on 2026-12-05 by `gold_verdict`, `gold_detected_skill`, `sure`, filled by the agreement of the design label and judge A; 7 partial rows.) Gold file rules (2026-11-16): Claude writes the 50 rows with my verdict EMPTY. At least 10 rows use my real mistakes (JOURNAL.md and the `typical_mistake` examples). About 8 partial rows, with "has finish" and "have went" both in. Columns: sentence, expected answer, accepted answers, learner answer, `my_verdict`, `my_detected_skill`, `sure` (yes/no), `must_quote`, notes. I fill `my_verdict`, `my_detected_skill` and `sure`.
- [x] (2026-12-20, bookkeeping: became the design label, `design_verdict` in `eval/gold_gap.csv`.) Claude writes its own verdicts in `eval/gold_gap_claude.csv` (same row ids, one short reason each), at the same time as the gold file. I do not open it until my verdicts are finished.
- [x] (2026-12-20, bookkeeping: it compares gold, design, judge A, judge B and Gemini in pairs, all rows and `sure = yes`, 3 verdicts and partial = wrong, and the detected skill.) `run_eval.py` compares three graders (me, Claude, Gemini) in pairs, on all rows and on `sure = yes` rows only. It reports agreement with 3 verdicts, with partial counted as wrong, and on the detected skill. "Done when" uses Gemini against MY verdicts; rows with `sure = no` are discussed first.
- [x] (2026-12-20, bookkeeping: 15 A2, 15 B1, 12 B2, 8 C1; `run_eval.py` reports each level.) Levels (2026-11-19): the app is for anyone, and my level will go up, so the gold file tests the grader at every level: 15 A2, 15 B1, 12 B2, 8 C1. My real mistakes are in the A2 and B1 rows. `run_eval.py` reports agreement per level, with the number of rows for each.
- [x] (2026-12-20, bookkeeping: drawn 2026-12-07, seed 20261119, 35 dev and 15 holdout, graded once: 13 of 15.) Holdout (2026-11-19): a `split` column, 35 dev rows and 15 holdout rows, drawn once at random AFTER my verdicts are filled, with each of my verdict types in both (fixed seed, never drawn again). Prompt work uses only the dev rows. The holdout rows are graded once, at the end, with the final prompt: that number goes in docs/JOURNAL.md, next to the 50-row number for "Done when".
- [x] Noise first (2026-11-19): before comparing efforts, run `low` twice on the dev rows and report the difference. An effort difference smaller than it means nothing. (2026-12-20, after the comparison: the second run gave 32 of 35, the first 33 of 35, so the noise is about 1 row.)
- [x] (2026-12-20, bookkeeping: done, learning note 020.) Cohen's kappa next to every agreement % (agreement corrected for chance).
- [x] (2026-12-20, bookkeeping: done, with the confusion matrix.) Write `eval/run_eval.py` (run with `python -m eval.run_eval`). It grades all rows with the AI and prints the agreement and a confusion matrix.
- [x] (2026-12-20, bookkeeping: done, all five eval sets write to it.) `run_eval.py` appends each run to `eval/results.csv`: date (UTC), eval set (gap, writing, translate), model, prompt version, number of rows, agreement. The file goes in git. The Step 8 chart "grader agreement per prompt version" reads it.
- [x] Improve the prompt, or change the model, until agreement is 90% or more. (2026-12-07: checklist b in the grader prompt, `gap_grade@118f33`, my decision. Dev 33 of 35 (94.3%, kappa 0.89); holdout ONCE 13 of 15 (86.7%, kappa 0.75); **all 50 rows: 46 of 50 (92%)**; never a wrong answer called correct. Details: `docs/review/gemini_dev_run_2026-12-07.md`.)
- [x] (2026-12-10, Claude: 42 explanations of the final grader read; 0 wrong grammar terms; 3 rules wrong or too strict, "we do not take a decision" (wrong: British English), "every check-up shows the present", "already + past simple is wrong" (too strict); 2 small Portuguese mistakes. Details in docs/JOURNAL.md.) Explanation review (2026-11-16): besides the gold verdicts, I read the explanations of about 20 graded answers and mark any rule or grammar term that may be wrong (example from the grade demo: "present continuous" for "have been living"). Count them and write the number in docs/JOURNAL.md.
- [x] (2026-12-20, bookkeeping: done on 2026-12-07, low stays, `docs/review/gemini_dev_run_2026-12-07.md`.) Grader effort (2026-11-16): run the gold file with the grader on `low` effort and on the default effort, and compare the agreement. `AI_REASONING_EFFORT_GRADE` changes only in `.env`.
- [x] Reasoning effort per task (2026-11-16): `llm.ask()` receives a task ("create" or "grade"). The values live in `.env` (`AI_REASONING_EFFORT_CREATE`, `AI_REASONING_EFFORT_GRADE`), never in code, so changing provider still needs only settings. Every log line saves the task and the effort used.
- [x] (2026-12-10, Claude labels, blind: default 6 bad of 33 (18%), low 6 bad of 28 (21%): no clear difference, so no change. `scripts/effort_create_experiment.py`, `eval/experiments/effort_create_2026-12-10.csv`, 41 requests.) Effort comparison, blind (can run over two days): 40 exercises made with `low` and 40 with the default, 8 batches each, the SAME skills and topics in both groups. Claude gives me one file with the 80 sentences mixed, without effort or batch. I mark each one good or weak. Claude reveals the groups only after I finish. Only a clear difference counts (small samples, random AI).
- [x] Review 20 generated exercises by hand and count how many really test the skill that was asked. (2026-12-07, Claude: **19 of 20**, a random sample with seed 20261207 from the 125 stock sentences, banks left out. The miss: every `spelling` exercise is a translation with a Portuguese clue, "(papel)" → paper, so it tests vocabulary, not spelling. Question for me in `docs/review/STATUS.md`.) The AI returns a `GapExerciseDraft` and the code adds `skill_id` and `level`, so this is the only check that the AI wrote about the right skill. Write the number in docs/JOURNAL.md.

**Done when (changed 2026-12-04):**

1. A1 is built (Part 3f): done on 2026-12-04.
2. My browser test passes:
   - possessive_pronouns and adjective_position come from the bank: "the" (or the Portuguese order) is graded by code with the reviewed why, and "a" / "an" is accepted where the bank allows it;
   - a wrong answer shows the closed "The rule (reviewed)" card; an "Almost" shows only the detected skill's card;
   - a much_many sentence shows "(muito)";
   - I practise 20 sentences with no app error, and every attempt is in the database with a skill tag.

The old line ("the grader agrees with you on 45 of the 50 gold rows") moves to Part 4 below.

**Later / in parallel (2026-12-04): not needed to finish Step 2, done when there is time, also during Step 3**

- Part 4, test the grader (the whole "Test the grader" list above), with the new way to grade the gold file.
- The two more exercise types (fix the error, word order).
- Experiment B: the rule card in the creation prompt, on the 3 skills with the highest bad rate (at least 5 reviewed sentences in the current prompt version, no bank skill), numbers shown to me before any request. **Done 2026-12-04** (20 requests): only questions_negatives qualified; with and without the card, 6 good of 15 each. Recommendation: do not add the card; fix the open tense of questions_negatives (`docs/review/2026-12-04-look-and-feel.md`).
- Experiment A2: the rule card in the grader prompt, measured with the gold file (after Part 4). **Done 2026-12-10** (45 requests, dev rows): with the card 31 of 35, the real prompt 33 of 35; the card makes the grader stricter. Recommendation: do not add it.
- The open items of Part 3b (one demo batch per clue type; Gemini proposing new word_choice pairs; Writing mistakes as trap candidates, in Step 4).
- The ambiguous sentences item: the grader rule is in the prompt; its gold rows belong to Part 4.

## Step 3 – Tutor brain, Learn and Home

This step adds the part you asked for: the app tells you what to study and teaches it. (Swapped with Writing on 2026-11-19: I need rules and lessons before free writing. Older notes in docs/JOURNAL.md call this step "Step 4".)

**Mastery (`tutor/mastery.py`, plain pandas, no AI)**

- [x] Write `skill_stats()`: for each skill, the number of attempts, accuracy over the last 10 attempts, and the date of the last attempt. Count a partial answer as half.
- [x] Give each skill a status: new (under 5 attempts), weak (under 60%), learning (60 to 85%), strong (over 85%). Decided 2026-12-04: strong also needs at least 10 counted answers (5 right answers can be luck or easy sentences); exactly 60% and exactly 85% are learning. Built in `tutor/mastery.py` (Part 1).
- [x] Only targeted attempts count for the mastery score. Detected attempts are a warning signal.
- [x] Only the FIRST try counts for mastery (`try_number = 1`, Step 2 Part 3d). A wrong first try goes to Review (Step 7) even when a later try is right. Tries 2 and 3 are kept for a chart: how often I get it right on the second try.
- [x] A REPEATED fixed-bank item (Step 2 Part 3e) counts for mastery only if I last saw it 7 or more days ago (decided 2026-12-04): sooner, I might remember the sentence, not the rule. The first time always counts. (2026-12-19: "saw it" means in ANY exercise type: Fill the gap, Fix the error, Word order.)
- [x] Show it (decided 2026-12-04, built in Step 3 Part 2): when a bank answer does not count because I saw the item less than 7 days ago, a small line under the result: "Seen 3 days ago: this answer does not count for your score." Otherwise I may think the score is broken.
- [x] Help (decided 2026-12-04): a right answer after help level 2 or 3 (hint or rule) counts as half, like partial. Help level 4 (I saw the answer) does not count.
- [x] Reported attempts do not count (decided 2026-11-16): every attempt on an exercise reported as `bad_sentence` (by exercise id), and every attempt of an answer reported as `wrong_grade` (by submission id), is left out of the mastery score, whatever the verdict. The rows stay in the database; only `mastery.py` leaves them out (`problem_reports`, Step 2 Part 3).
- [x] Write `recommend()`: return the 3 weakest skills. Start with the ones at or below your level, because basics like verb to be matter most. `writing_general`, `listening` and `speaking` are never recommended as grammar skills. `spelling` is a normal skill.
- [x] Detected mistakes become visible: if a skill gets 3 detected mistakes in 14 days, Home suggests 5 targeted sentences on it. Naturalness rows do not count for this rule. (Part 1 computes the warning, `skill_stats()` column `warning`; Home shows it in Part 4.) Home shows it (Part 4): "Small mistakes that come back", with "Practise 5 sentences".
- [x] Test: naturalness rows never change the mastery score and never create a warning.
- [x] Write tests with fake attempts to check the statuses.
- [x] Tests for reported attempts: a wrong attempt on a `bad_sentence` exercise does not lower the score; a correct one does not raise it; an answer reported as `wrong_grade` is left out (all its rows), but other answers on the same exercise still count; the reported rows are still in `attempts`.

**"You must study X" message**

- [x] After each answer in Practice (and in Writing, once Step 4 exists), check the skill. If it just became weak, show a box: "You missed verb to be in 6 of your last 10 answers. Study it now?" with a button to the lesson. Built 2026-12-04 (Part 2) with my rule: the box appears when the tested skill is weak after the answer (new → weak too) and was not shown for that skill today; a skill that stays weak gets one reminder per day. Text: "**Verb to be** is weak: 40% in your last 10 answers. Study it now?" The button opens Learn with the skill.
- [x] Show the message once per skill per day, so it does not annoy you. (table `notices_shown`, Lisbon days.)

**Learn section**

- [x] Show all skills grouped by category, each with its status color. Weak ones first. (Part 3, 2026-12-04: "Study first" = recommend(), then each category in a box; the status is a coloured word with the score.)
- [x] The lesson (decided 2026-12-04): the reviewed rule card + my own last 5 mistakes on that skill (from the database) + 5 sentences, all by code, with NO AI lesson. The cards are reviewed; an AI lesson would not be. Built in Part 3 (`tutor/lessons.py`, `pages/learn.py`).
- [x] Later: an optional "Explain it another way" button that asks the AI (it receives the card and my mistakes). Until then the `lessons` table stays unused. (2026-12-20, `tutor/other_explanation.py`: one picture, the steps, 3 new examples, why my mistakes are wrong; saved in `lessons`, so one text is paid once; marked "not reviewed, the card is right". Claude read 16 texts: after a stricter prompt, 0 wrong rules in the last 9.)
- [x] Save one row in `lesson_events` each time I open a lesson.
- [x] Under the lesson, give 5 fill-the-gap sentences only on that skill. Use the code from Step 2. (Part 3: they run on the Practice page in a lesson mode, "Lesson: sentence 2 of 5", with the same tries, help and grading.)
- [x] At the end, show the score and the new status of the skill.
- [x] Match each sentence to its rule (2026-11-19): a few sentences and a few rules; I connect each sentence to the rule it uses. (2026-12-14: on the Learn page of 11 skills, 3 groups (tenses, conditionals, must / have to / can't), 42 sentences written by Claude and reviewed by one subagent (3 fixes); saved as study rows and never scored, like Sort the sentences; `tutor/matching.py`.)
- [x] (2026-12-07, my decision (b): a study activity on the Learn page, saved but NEVER scored for mastery, because two columns are a 50% guess; built 2026-12-09, `tutor/sorting.py`, 4 pairs, 48 reviewed sentences, `source` = study) Sort sentences into two columns (2026-11-19), for skills that look alike (present perfect / past simple, make / do, will / going to): each sentence goes in the column of the form it needs.
- [x] Add a selector for the explanation language (Portuguese or English). (Part 3: on Learn; for now only the reviewed cards follow it, in Learn and in Practice; the grader's explanation stays English.)

**Home page**

- [x] Show today's plan: reviews due (ready for Step 7), your weakest skill with a "Study now" button, and the daily goal: 15 answers to start, changeable in the settings (decided 2026-12-04). (Part 4, 2026-12-04: the goal is saved in a new `settings` table; Reviews due is a line until Step 7.)
- [x] Show the streak: days in a row with the goal reached. (Part 4: today counts once the goal is reached; before that the streak up to yesterday is shown.)
- [x] Show the AI usage of today in the menu, with the REAL stop point (decided 2026-12-04): "AI today: 37 / 480", that is `AI_DAILY_LIMIT` minus `AI_DAILY_LIMIT_MARGIN`. Turn it orange near the limit. (Part 4: orange from 90% of the stop point; hidden when .env has no limit.)
- [x] Make Practice choose skills in a smart way: about 60% weak skills, 30% learning, 10% new or strong. (Part 4: "Any skill" chooses a group, then a skill with sentences ready; a busy AI falls back to the other saved sentences. It replaces the Part 3e bank choice.)

**Done when:** you answer verb to be wrong 6 times on purpose, the app tells you to study it, the lesson uses your own mistakes, and Practice gives you more sentences about it.

## Step 3b – Look and feel (added 2026-12-04)

The app works, but it is not intuitive and it does not help memory enough. It must feel like a good grammar book (English Grammar in Use), not like an AI app. The design guide is `docs/DESIGN.md`: I review it, add my notes from the browser test, and then it is built page by page. Only what Streamlit already has, no new library.

- [ ] DESIGN.md reviewed by me, with my browser-test notes and answers to its questions. (2026-12-04: Q1 and Q2 answered by me, Q3, Q5, Q6, Q7 Claude's choices for my review, Q4 the font to try.)
- [x] The base: the theme (`.streamlit/config.toml`), the shared style helpers, and a test with no emojis and no exclamation marks in the app texts. (Part a, 2026-12-04: `tutor/style.py`, `tests/test_style.py`; the TEST DATABASE banner is orange.)
- [x] Practice: type, then level, then skill; the sentence and the answer box first, the rest closed; wrong and right forms with typography; the status-change line. (Part b, 2026-12-04.)
- [x] Learn: statuses as words, the card like a book page, my mistakes in the same style as the results. (Part c, 2026-12-04. Q7, the bold key words: built 2026-12-04 in `tutor/card_bold.py`, the card text unchanged; my check list is `docs/review/card_bold_words.md`.)
- [x] Home and the menu: the thin daily bar, the quiet AI counter. (Part d, 2026-12-04.)
- [x] The grader prompt tone (only with my OK, question Q1 of DESIGN.md). (Part e, 2026-12-04: `gap_grade@5192a2` → `gap_grade@162efc`.)

**Done when:** I find no emoji, no exclamation mark, and no colour used for anything other than its one meaning, and in Practice the sentence is the first thing I see.

## Step 4 – Writing (check my sentence)

Here you write freely and the AI finds every mistake, so one text can create several rows in the database. (Swapped with the Tutor brain on 2026-11-19. Older notes in docs/JOURNAL.md call this step "Step 3".)

(Built 2026-12-16. Different from the list: the code, not the AI, makes the verdict and the corrected text; "praise" is a
neutral line "What works"; the writing prompts are a fixed list; 20 gold texts, 7 of them correct.)

- [x] Add a text box and a "Check" button. Limit the text to about 150 words to keep answers fast.
- [x] Write the schema `WritingCheck`: verdict, corrected text, more natural version, praise, and a list of mistakes. Each mistake has the wrong part, the fix, the reason, the skill id and the error type.
- [x] Write the prompt. The AI must keep your meaning, correct only real errors, and choose skill ids from your list.
- [x] Show your text with the wrong parts in red and the fixes in green.
- [x] Show the corrected text and the more natural version below.
- [x] Naturalness: when a sentence is correct but a native speaker would say it differently, save it with error type `naturalness`, verdict correct, source detected, and the closest skill (if nothing fits, `word_choice`). It never lowers the mastery score. Save my sentence + the natural version, so Review (Step 7) can bring these "expressions to learn" back.
- [x] Each checked text creates one row in `exercises` (section writing, prompt text = the writing prompt or your text, expected answer empty), so every attempt has an exercise\_id.
- [x] Save one attempt per mistake, verdict wrong, with its skill id and source "detected". For a text with no mistakes, save one correct attempt with the skill `writing_general`. All rows of one text share the same submission\_id.
- [x] Add a "Give me a writing prompt" button that uses your level and topic.
- [x] Add a "Try again" button: you rewrite the text without looking at the fix, and the AI checks it again.
- [x] Add 15 rows to the gold file for writing. Include 5 correct texts, to check that the AI does not invent mistakes.
- [x] Trap whys in European Portuguese (2026-11-19, do not build before; 2026-12-20: 65 texts reviewed by me with 4 changes, in `tutor/trap_whys_pt.py`, shown in Practice and Review when the language is Portuguese): each pair in `skills.WORD_TRAPS` has a reviewed English `why`. It needs a pt-PT version too, so the trap explanation follows the explanation language setting (Step 3). Reviewed by me, like the English texts.

**Done when:** a text with 3 mistakes creates 3 attempts with correct skill tags, and a perfect text gets no invented mistakes.

## Step 5 – Listening

You add a Listen button to every English sentence in the app, then a dictation exercise.

**Listen button (`tutor/audio.py`)**

- [x] Write `listen_button(text)`: a small HTML block (`st.components.v1.html`) with a button that calls the browser's `speechSynthesis` with an English voice.
- [x] Add a speed option: normal and slow (rate 0.7). (2026-12-18: two buttons, "Listen" and "Slowly".)
- [x] Add a voice option: American or British English, from the voices the browser offers. (2026-12-18: a setting on
  Home, British by default; when the browser has no voice of that kind, another English voice reads.)
- [x] Put the button on corrected sentences in Practice and Writing, and on lesson examples in Learn. (2026-12-18:
  Practice under the result sentence, Writing in "The corrected text" and "A more natural version", Learn under each
  English example of the card.)
- [ ] Test in Chrome and in one other browser. Some browsers have few voices.

**Dictation**

- [x] The AI writes a sentence for your level and topic. The app hides the text and shows only Play and Play slow.
  (2026-12-19: 6 sentences per request, only for dictation, never a bank sentence; `tutor/listening.py`.)
- [x] You type what you hear and press Check. (2026-12-19)
- [x] Compare in code with `difflib`, word by word: correct words in green, wrong or missing words in red. Ignore capital letters and punctuation. (2026-12-18, `tutor/dictation.py`: colours as in DESIGN.md: right words in normal ink, my wrong or extra words red and struck through, the right or missing words green.)
- [x] Score = percentage of correct words. 100% is correct, 80% or more is partial, less is wrong. (2026-12-18: right words / the longer of the two word lists, so extra words lower it too.)
- [x] Count how many times you pressed Play and save it with the attempt. (2026-12-19: a Streamlit component, no library;
  a new table `listening_results`.)
- [x] Save the attempt with the skill `listening` and the list of words you missed. These words become vocabulary to review.
  (2026-12-19)
- [x] Add a second mode: listen to a short text of 3 sentences and answer one question about it. The AI grades the answer.
  (2026-12-19: the AI says which facts I gave, the code makes the verdict. Gold file: 24 of 27 dev rows, 15 of 16 holdout
  rows, no wrong answer called correct.)

**Done when:** every English sentence in the app has a Listen button, and a dictation shows exactly which words you missed.

Upgrade for later: if the browser voice sounds bad, create the audio in Python with Piper (free, offline) and play it with `st.audio`.

## Step 6 – Translate

You read a sentence in Portuguese and write it in English, and the AI judges the meaning.

(Built 2026-12-19. Different from the list: the code chooses the skill, and the code makes the verdict.)

- [x] Write the schema `TranslationExercise`: Portuguese sentence, one good English translation, main skill id, level.
- [x] Write the prompt. Ask for sentences where Portuguese speakers often make mistakes in English: false friends, "have" for age, missing subject, prepositions.
  (A second AI request reviews every new sentence: without it 32% were bad, with it 14%.)
- [x] Write the schema `TranslationGrade`: verdict, meaning is correct (yes or no), list of mistakes with skill ids, your sentence corrected, the most natural version.
- [x] Tell the AI to accept any translation with the same meaning and correct grammar, and to keep your words when they are right.
- [x] Show the three versions together: yours, corrected, natural. Add the Listen button.
- [x] Save attempts like in Writing: one per mistake, with its skill id. (The tested skill is one targeted row. Another
  meaning: a detected `word_choice` row and no targeted row, because it does not show if I know the rule.)
- [x] Add a second direction for vocabulary: one English word or expression in a sentence, and you explain it in Portuguese.
  (2026-12-19, "Explain a word", `tutor/vocabulary.py`: saved as study, never in a mastery score; wrong ones come back in
  Review.)
- [x] Add 15 translation rows to the gold file. (35 rows: 25 of 25 dev, 10 of 10 holdout.) Include correct translations that use different words from the expected one.

**Done when:** a correct translation with different words gets "correct", and a translation with the wrong meaning gets "wrong" with a clear reason.

## Step 7 – Review (spaced repetition)

Your mistakes come back on a schedule until you know them, and this is what makes the learning stay.

(Built 2026-12-19. The schedule is computed from the saved answers each time, so a reported answer leaves it too.)

- [x] Write `tutor/srs.py` with the box system: box 1 returns after 1 day, box 2 after 3, box 3 after 7, box 4 after 14, box 5 after 30.
- [x] When an answer is wrong or partial in any section, add the exercise to `reviews` in box 1, due tomorrow. This includes a submission where only a DETECTED row is wrong ("writed": past simple correct, irregular verbs wrong), otherwise that mistake would never come back.
- [x] In Review, show the exercises due today, oldest first. Use the same screen and grading as the original section.
- [x] Correct answer: move up one box and set the new due date. Wrong answer: back to box 1.
- [x] After a correct answer in box 5, mark the exercise as learned and remove it from the reviews.
- [x] For Writing and Translate mistakes, do not repeat your old text. Ask the AI for a new fill-the-gap sentence on the same skill and the same kind of mistake.
  (2026-12-19: an unused sentence of the same skill, from the bank or the stock, with no new AI request. The same SKILL,
  not always the same kind of mistake. No unused sentence: the mistake waits until there is one.)
- [x] Add the vocabulary you missed in Listening as flashcards: the word, and you type a sentence with it.
  (2026-12-19, `tutor/word_cards.py`: at most 2 words per dictation, never small words like "the" or "was".)
- [x] Limit reviews to 20 a day, so a bad week does not create a mountain.
- [x] Never bring back an exercise I reported as a bad sentence (`problem_reports`, kind `bad_sentence`, Step 2 Part 3).
- [x] Show the number of reviews due on Home and next to the menu item.
- [x] Write tests for the box moves and the due dates.

**Done when:** a sentence you get wrong today appears in Review tomorrow, and moves to 3 days after you get it right.

## Step 8 – Progress (dashboard)

By now you have weeks of real answers, so the charts show something true.

(Built 2026-12-19. Different from the list: the statuses are steps of ink blue, not red and green, because DESIGN.md
keeps red and green for the wrong and the right form. Speed charts: none yet, so their rule waits.)

- [x] Top row with four numbers: answers this week, accuracy this week, current streak, skills that are strong.
- [x] Filters: period, section, level.
- [x] Level estimate: show the highest level where at least 70% of the skills are strong. Call it an estimate, because it is not an official test.
- [x] Weekly report button: send this week's numbers to the AI and ask for 5 lines. What improved, what is still weak, and one plan for next week.
- [x] Export button: download all attempts as CSV, to analyze in a notebook.

**Rules for every chart**

- [x] All calculations live in `tutor/stats.py` as functions that return DataFrames, with pytest tests on fake data. Pages only draw.
- [x] One definition of accuracy, the same as mastery: targeted attempts only, partial = 0.5, counted by `submission_id`. Naturalness rows never count.
- [x] Every chart shows the number of answers behind it. Fewer than 5 answers = grey, with "not enough data yet".
- [x] Days, weeks and hours use Europe/Lisbon time.
- [x] (2026-12-20: in `stats.seconds_by_skill()`, LONGEST_SECONDS = 180.) Speed charts (seconds per answer) leave out answers that took more than about 3 minutes: I probably left the page. The database keeps the real seconds; only the chart filters them (2026-11-16).
- [x] Status colors always come with a text label.
- [x] One line under each chart says what to do next.

**First version: 4 charts**

- [x] Accuracy by CEFR level (A2, B1, B2, C1): the average of the skill accuracies in each level, so skills I practise more do not weigh more.
- [x] Skill map: all skills grouped by category, colored by status (new, weak, learning, strong), with a mark on skills that have detected warnings. A click opens the skill in Learn.
- [x] Accuracy per week: one line for new exercises, one for reviews, with bars for the number of answers. Weeks with fewer than 10 answers are grey.
- [x] Top 10 mistake patterns in the last 30 days: skill, number of mistakes (targeted wrong + detected), and my 2 latest examples as `mistake_text` → `correction`.
- [x] "Expressions to learn" is a separate list, not part of the top 10.

**Ideas for later charts (do not build in the first version)**

- [ ] Mistakes by category and by error type (grammar, vocabulary, spelling, word order, naturalness).
- [ ] Bar chart: accuracy per skill, sorted from weakest to strongest, colored by status.
- [ ] Calendar heatmap: answers per day, to see your habit.
- [ ] One skill over time.
- [ ] Skills by status per week (how many weak, learning, strong).
- [x] Before and after a lesson: accuracy on a skill in the 10 answers before and the 10 after I studied it in Learn. (2026-12-20: the FIRST time I opened the lesson, newest 10 skills, grey under 5 answers on a side.)
- [ ] Accuracy by hour of the day.
- [x] Seconds per answer by skill. (2026-12-20: the median, Practice and Review only, the 10 slowest skills.)
- [ ] Hint use by skill.
- [ ] Reviews by box.
- [ ] Accuracy in Review by days since last seen.
- [x] Grader agreement per prompt version. (2026-12-20: complete runs of `eval/results.csv`, unseen runs as diamonds, the 90% line; in a closed box at the bottom of Progress.)
- [x] AI requests per day against the limit. (2026-12-20: Gemini days in Los Angeles time, the last 30, a line at the stop point.)

**Done when:** you open Progress and can say in 10 seconds which skill to study next and whether this week was better than the last.

## Step 9 – Speaking and conversation

This is the hardest step technically, so it comes after everything else works.

**Voice to text**

- [x] Record your voice in the page with `st.audio_input`. (2026-12-20: built and tested with a fake model; the first real test waits for the Microsoft Visual C++ Redistributable on this computer.)
- [x] Add `faster-whisper` to `requirements.txt` and write `transcribe(audio)` in `audio.py` with a small English model. (2026-12-20: built and tested with a fake model; the first real test waits for the Microsoft Visual C++ Redistributable on this computer.)
- [ ] Add a setting to use Groq's Whisper instead, for a slow computer. (Waits: no Groq account yet.)

**Read aloud**

- [x] Show a sentence. You read it aloud, and the app transcribes your voice. (2026-12-20: built and tested with a fake model; the first real test waits for the Microsoft Visual C++ Redistributable on this computer.)
- [x] Compare the transcription with the sentence, word by word. Use the same code as dictation. (2026-12-20: built and tested with a fake model; the first real test waits for the Microsoft Visual C++ Redistributable on this computer.)
- [x] Show the words the app did not understand. Add the Listen button so you can hear them and try again. (2026-12-20: built and tested with a fake model; the first real test waits for the Microsoft Visual C++ Redistributable on this computer.)
- [x] Save the attempt with the skill `speaking` and the list of difficult words. (2026-12-20: built and tested with a fake model; the first real test waits for the Microsoft Visual C++ Redistributable on this computer.)
- [x] Tell yourself the limit in the page: this checks if your speech is understandable, not your accent sound by sound. (2026-12-20: built and tested with a fake model; the first real test waits for the Microsoft Visual C++ Redistributable on this computer.)

**Conversation role-play** (built typed on 2026-12-19, `tutor/conversation.py`; speaking a turn waits for the voice part)

- [x] Offer scenes: job interview, daily stand-up, explaining a model to a manager, restaurant, airport.
- [x] Build a chat with `st.chat_message` and `st.chat_input`. You can type your turn (speaking it: not yet).
- [x] The AI plays the other person, uses your level, and keeps each turn short (2 or 3 sentences).
- [x] During the chat the AI does not correct you, so the conversation feels real.
- [x] After 8 to 10 turns, press "Finish". The AI reads all your turns and returns the list of mistakes, like in Writing, plus 3 useful expressions you could have used.
- [x] Save one attempt per mistake with its skill id. Wrong ones go to Review.
- [x] Add the Listen button to each AI turn.

**Done when:** you can finish a spoken job-interview scene of 8 turns and get a list of your mistakes at the end.

## Step 10 – Polish, tests, README, online version

The app already works, and this step makes it solid and good to show on your GitHub profile.

**Quality**

- [x] Add a level test for new users: 20 sentences from A2 to C1, and the app sets the starting level. (2026-12-19, on
  Settings, `tutor/level_test.py`: 5 per level, it stops at the first level with fewer than 4 right.)
- [x] Add a Settings page: level, topics, explanation language, daily goal, AI provider, voice. (2026-12-19: level, card
  language, goal, voice, "make a copy now". Not the AI provider: it lives in `.env`. Not the topic: each page has it.)
- [x] Idea: switches in Settings to turn off some detected checks for a while (capitalization, spelling), for example when typing fast on a phone. Default: all on. When a switch is off, those mistakes are not saved as detected attempts. (2026-12-20: built; my rule: a Writing or Speaking text whose only mistakes are switched-off slips saves one correct general row. The slip is still shown.)
- [x] Add a button to back up the database file and one to restore it. (2026-12-20: Settings, "Put an old copy back"; the data as it is now is first saved in `data/backups/`.)
- [x] Show a clear message when the AI is not available, and let Review work with saved exercises without the AI.
  (2026-12-19: exact answers and known traps need no AI; for the others, "Later" goes to the next review.)
- [ ] Cache AI answers that do not change (lessons, exercises already created) to save requests.
- [x] Run the gold file again for all sections and write the agreement numbers in the README. (2026-12-20: the dev rows only, never the unseen ones; every grader within one answer of its first run, no wrong answer called correct; `eval/reruns/`.)

**Code**

- [x] Finish the tests for `db.py`, `mastery.py`, `srs.py` and the answer comparison code. (2026-12-19: the lines no test
  ran were measured, then tested, `tests/test_last_gaps.py`.)
- [x] Add a GitHub Actions workflow that runs `pytest` on every push. (2026-12-19, `.github/workflows/tests.yml`)
- [x] Add `ruff` for code style.

**README**

- [x] Write what the app does, with 3 screenshots or a short GIF. (2026-12-19)
- [x] Write how to install and run it in 5 commands.
- [x] Explain the tutor logic: skill list, mastery score, spaced repetition, grader evaluation. This part shows your data science work.

**Online version (optional)**

- [ ] Deploy to Streamlit Community Cloud from the repo, with Groq or Gemini as the AI.
- [ ] Put the API key in the Streamlit secrets, never in the code.
- [ ] Move the data to a free hosted database, because the SQLite file may not survive a restart there. Check the current free plans of hosted Postgres or SQLite services before you choose.
- [ ] Add a simple password, so other people do not spend your free AI requests.

**Done when:** a friend can clone the repo, follow the README, and study in 10 minutes.

## Risks and later ideas

Four things can make the app teach badly, and each has a fix in the plan.

| Risk | What happens | Fix |
| --- | --- | --- |
| The AI grades wrongly | You learn a wrong rule | The gold file and the 90% target (Steps 2, 4, 6). A small local model may fail this test: then use a bigger model or Groq |
| The AI uses wrong skill tags | The tutor recommends the wrong topic | Fixed skill list, validation in code, and tags checked in the gold file |
| Free limits change | The online AI stops working | Ollama or Groq as a backup, and the provider set in one setting |
| You stop using it | No learning | Short daily goal, streak, and a limit of 20 reviews a day |

**Ideas for later**

- [ ] Paste an article or an email, and the AI creates exercises from it.
- [ ] **A long text with several gaps** (my idea, 2026-12-07; after the queue in CLAUDE.md). A text of 5 to 8 sentences on one topic, with 5 to 8 gaps of the same skill or of related skills. I type each word. The word list (each word used once) is NOT shown at first: it is a help step, like the hint, and using it is saved as the help level of every gap answered after it.
  - Mastery: each gap is one attempt of its skill (targeted, saved with `save_attempt()`), graded like a normal gap (code first, then the AI). A gap answered after the word list was shown counts as half (like help levels 2 and 3), because choosing from a list is easier than typing from memory (my rule of 2026-11-22: a 50% guess teaches nothing). A wrong gap goes to Review like a wrong sentence.
  - Quality: the same pipeline as the gap sentences (the code chooses the skill, the AI writes, the code checks each gap, the blind solver answers each gap blind, a blind hand check in experiments). An ambiguous gap is filled in by the code with its expected word (it becomes normal text), and the text is kept as long as at least 4 gaps remain; below 4 gaps the whole text is dropped (my rule, 2026-12-07).
  - Dragging words needs a new library: when we get there, Claude proposes options (for example: click a word, then click a gap; or a select box per gap, only in the help step).
- [ ] **Reading** (my idea, 2026-12-07, replaces "short texts with questions"; after the queue). A longer text at my level (150 to 300 words; topics from my life: work, data science, travel), then 3 to 5 questions. Click a word to save it as vocabulary (Review, Step 7).
  - Questions: typed answers about the meaning (who, what, why), not multiple choice (a guess teaches little).
  - Mastery: reading comprehension is not a grammar skill, so these answers are saved under a new general skill `reading` (like `listening`, category general) and never change a grammar skill's score. A grammar mistake in my typed answer is saved as a detected attempt of its skill, like in Writing, so it can warn me but never lowers the mastery score of a targeted skill.
  - Quality of the texts: the code chooses the level, the topic and the length; the AI writes the text AND, for each question, the answer and the sentence of the text that proves it. The code checks that the proving sentence is really in the text. A second blind AI answers the questions from the text alone: a question it answers differently is ambiguous and dropped (like the blind solver). A level check: Claude (or a script) labels a sample of texts as too easy / right / too hard, blind, before the section opens.
  - Quality of the grading: a gold file for reading (about 20 answers per level, right, partly right and wrong, with the same blind-judge method as the gap gold file), the grader measured with agreement and Cohen's kappa before I trust it.
- [ ] Replace the box system with a model that predicts when you will forget each skill, trained on your own attempts.
- [ ] Pronunciation practice for difficult sounds, with minimal pairs (ship and sheep).
- [ ] Exam mode for IELTS or TOEFL writing tasks.
- [ ] "Is this sentence correct?" (2026-11-19): I say yes or no, and fix it when it is wrong.
- [ ] "Rewrite this sentence in another tense" (2026-11-19): for example, from present simple to past simple.

## Sources

Read on 13 November 2026.

- [Groq rate limits](https://console.groq.com/docs/rate-limits)
- [Gemini API rate limits](https://ai.google.dev/gemini-api/docs/rate-limits)
- [Streamlit Community Cloud: manage your app](https://docs.streamlit.io/streamlit-community-cloud/get-started/manage-your-app)
