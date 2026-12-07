# English Tutor

A personal web app to learn English with an AI tutor.

It creates exercises, checks answers, explains mistakes, finds weak grammar skills and then tells you what to study next.

**Status:** work in progress. Steps 0 to 3 and 3b are built (Practice, Learn, Home); Step 2 Part 4, the grader test, is in progress. See [docs/PLAN.md](docs/PLAN.md) for the full plan and [docs/PROGRESS.md](docs/PROGRESS.md) for progress.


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