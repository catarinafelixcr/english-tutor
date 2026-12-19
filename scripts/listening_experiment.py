"""Listening sentences and texts made by Gemini: the experiment before they go into the app (Step 5, 2026-12-19).

    python -m scripts.listening_experiment --max-requests 20 --output eval/experiments/listening_2026-12-19.csv

For each level: 2 dictation batches and 2 batches of short texts, on a COPY of the real database, with a request cap
(the lines of logs/ai_log.jsonl). Every saved item goes to a CSV to be labelled by hand (good / bad, "when in doubt,
bad"). There is only one arm (the sentences that would be saved), so nothing has to be hidden in the check.
"""

import argparse
from pathlib import Path

import pandas as pd

from scripts.refill_stock import count_log_lines
from tutor import database_copy, db, listening, llm, skills

EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_listening.db"
TOPICS_BY_LEVEL = {"A2": ["daily life", "travel"], "B1": ["meetings", "daily life"],
                   "B2": ["data science and work", "travel"], "C1": ["meetings", "data science and work"]}
RESULT_COLUMNS = ["number", "mode", "level", "topic", "heard_text", "question", "expected_answer", "hand_verdict",
                  "hand_reason"]


def add_rows(mode, saved_exercises, result_rows):
    for exercise_id, exercise in saved_exercises:
        question = ""
        expected_answer = ""

        if mode == listening.TEXT_QUESTION:
            question = listening.split_question_prompt(exercise.prompt_text)[1]
            expected_answer = exercise.expected_answer

        result_rows.append({"number": len(result_rows) + 1, "mode": mode, "level": exercise.level,
                            "topic": exercise.topic, "heard_text": listening.get_heard_text(mode, exercise),
                            "question": question, "expected_answer": expected_answer, "hand_verdict": "",
                            "hand_reason": ""})


def main():
    parser = argparse.ArgumentParser(description="Gemini sentences and texts for Listening, on a database copy.")
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    database_copy.make_test_copy(db.REAL_DATABASE_PATH, EXPERIMENT_DATABASE_PATH)
    db.init_db(EXPERIMENT_DATABASE_PATH)
    log_lines_at_start = count_log_lines()
    create_functions = {listening.DICTATION: listening.create_dictation_exercises,
                        listening.TEXT_QUESTION: listening.create_text_exercises}
    result_rows = []
    dropped_reasons = []

    for level in skills.VALID_LEVELS:
        for topic in TOPICS_BY_LEVEL[level]:
            for mode, create_function in create_functions.items():
                if count_log_lines() - log_lines_at_start >= arguments.max_requests:
                    print("Stopped: the request cap is reached.")
                    break

                try:
                    saved_exercises, rejected_items = create_function(level, topic, EXPERIMENT_DATABASE_PATH)
                except llm.AIError as error:
                    print(level, topic, mode, "AI error:", error)
                    continue

                add_rows(mode, saved_exercises, result_rows)

                for rejected_item in rejected_items:
                    dropped_reasons.append(mode + " " + level + ": " + rejected_item["reason"])

                # Saved after every batch, so a stopped run loses nothing.
                pd.DataFrame(result_rows, columns=RESULT_COLUMNS).to_csv(arguments.output, index=False,
                                                                         lineterminator="\n")

    print("Requests:", count_log_lines() - log_lines_at_start)
    print("Saved:", len(result_rows), "- dropped by the code:", len(dropped_reasons))

    for dropped_reason in dropped_reasons:
        print("  ", dropped_reason)


if __name__ == "__main__":
    main()
