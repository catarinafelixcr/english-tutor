# English Tutor

A personal web app to learn English with an AI tutor.

It creates exercises, checks answers, explains mistakes, finds weak grammar skills and then tells you what to study next.

**Status:** work in progress. See [docs/PLAN.md](docs/PLAN.md) for the full plan and [docs/PROGRESS.md](docs/PROGRESS.md) for progress.


## What you can do

| Section | What you do |
| --- | --- |
| Learn | Read a reviewed grammar card, see your own mistakes, practise 5 sentences |
| Practice | Fill the gap, fix the error, put words in order |
| Writing | Write a text; every mistake comes with the fix and the reason |
| Listening | Type what you hear, or answer a question about a short text |
| Translate | Translate from Portuguese, or explain an English word in Portuguese |
| Speaking | Read a sentence aloud and see the words the app understood, or have a conversation in a scene (typed or spoken); the corrections come at the end. Voice to text runs on your computer (faster-whisper; on Windows it needs the Microsoft Visual C++ Redistributable) |
| Review | Your mistakes come back after 1, 3, 7, 14 and 30 days |
| Progress | What to study next, your accuracy per week and per level, a map of all skills |


Home says what to do today (the pictures use a test database with invented answers):

![Home: the daily goal, the reviews due and the skill to study first](docs/images/home.png)

A sentence in Practice, inside a lesson:

![Practice: a sentence with a gap, the answer box and a help button](docs/images/practice.png)

Progress:

![Progress: the numbers of the week, what to study next and the accuracy per week](docs/images/progress.png)


## How the tutor works

- **A fixed list of skills.** Every exercise and every mistake has one skill from a list of about 50 (A2 to C1). The AI can only choose from this list, so mistakes can be counted.
- **Mastery.** The score of a skill is the accuracy of the last 10 answers. Only the first try counts, help counts as half, and an answer you were shown does not count. Under 60% the skill needs work; over 85%, with 10 answers, it is strong.
- **Spaced repetition.** A right review moves a sentence to the next box (3, 7, 14, 30 days). A wrong one starts again tomorrow.
- **The code decides, the AI helps.** An exact answer never goes to the AI. When the AI is needed, it lists the mistakes and the code makes the verdict from the list.
- **The graders are tested.** Each AI grader is measured on answers that were labelled before it saw them. Part of them (the "unseen" rows) is graded only once, with the final prompt:

| Grader | Unseen answers right | All measured rows | Second run, dev rows (2026-12-20) |
| --- | --- | --- | --- |
| Fill the gap | 13 of 15 | 46 of 50 | 32 of 35 (first run 33) |
| Writing | no unseen part | 19 of 20 texts | 20 of 20 texts |
| A short text (Listening) | 15 of 16 | 39 of 43 | 24 of 27 (same) |
| Translate | 10 of 10 | 35 of 35 | 25 of 25 (same) |
| Explain a word | 14 of 15 | 37 of 39 | 23 of 24 (same) |

The second run grades the same dev rows again with the same prompts (the unseen rows are never graded twice). It shows
how much a grader changes from one run to the next: at most one answer. No grader ever called a wrong answer correct.

The sets are small and the labels were made by another AI model (Claude), not by a teacher, so these numbers are a first check, not a proof.


## Tech stack

Python, Streamlit, SQLite, pandas, Plotly, Pydantic. The AI is the Gemini API free tier, called through the `openai` Python client, so the provider can be changed in `.env`.


## Run it

```bash
python -m venv .venv
.venv\Scripts\activate          # on Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # then write your own API key in .env
python -m streamlit run app.py
```

Always start Streamlit with `python -m streamlit`, never with `streamlit.exe`: Windows (Smart App Control) can block `.venv\Scripts\streamlit.exe` because it is not signed, while `python.exe` is.

To try the app without touching your real data: `python -m scripts.run_test_app` (a checked copy of the database, on http://localhost:8502, with a "TEST DATABASE" banner).

## goals

works with claude code and learn about him + in final have a plataform to learn english on a free way :)

## License

MIT