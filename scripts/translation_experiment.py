"""Portuguese sentences to translate, made by Gemini: the experiment before they go into the app (Step 6, 2026-12-19).

    python -m scripts.translation_experiment --max-requests 12 --output eval/experiments/translation_2026-12-19.csv

2 batches per level on a COPY of the real database, with a request cap (the lines of logs/ai_log.jsonl). Every saved
item goes to a CSV to be labelled by hand (good / bad, "when in doubt, bad"). There is only one arm, so nothing has to
be hidden in the check.
"""

import argparse
from pathlib import Path

import pandas as pd

from scripts.refill_stock import count_log_lines
from tutor import database_copy, db, llm, skills, translation

EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_translation.db"
TOPICS_BY_LEVEL = {"A2": ["daily life", "travel"], "B1": ["meetings", "daily life"],
                   "B2": ["data science and work", "travel"], "C1": ["meetings", "data science and work"]}
RESULT_COLUMNS = ["number", "skill_id", "level", "topic", "portuguese", "english", "other_translations",
                  "hand_verdict", "hand_reason"]


def main():
    parser = argparse.ArgumentParser(description="Gemini sentences for Translate, on a database copy.")
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    database_copy.make_test_copy(db.REAL_DATABASE_PATH, EXPERIMENT_DATABASE_PATH)
    db.init_db(EXPERIMENT_DATABASE_PATH)
    log_lines_at_start = count_log_lines()
    result_rows = []
    dropped_reasons = []

    for level in skills.VALID_LEVELS:
        for topic in TOPICS_BY_LEVEL[level]:
            if count_log_lines() - log_lines_at_start >= arguments.max_requests:
                print("Stopped: the request cap is reached.")
                break

            try:
                saved_exercises, rejected_items = translation.create_translation_exercises(level, topic,
                                                                                           EXPERIMENT_DATABASE_PATH)
            except llm.AIError as error:
                print(level, topic, "AI error:", error)
                continue

            for exercise_id, exercise in saved_exercises:
                result_rows.append({"number": len(result_rows) + 1, "skill_id": exercise.skill_id, "level": level,
                                    "topic": topic, "portuguese": exercise.prompt_text,
                                    "english": exercise.expected_answer,
                                    "other_translations": " | ".join(exercise.accepted_answers),
                                    "hand_verdict": "", "hand_reason": ""})

            for rejected_item in rejected_items:
                dropped_reasons.append(level + ": " + rejected_item["reason"] + " - "
                                       + rejected_item["item"]["portuguese"])

            # Saved after every batch, so a stopped run loses nothing.
            pd.DataFrame(result_rows, columns=RESULT_COLUMNS).to_csv(arguments.output, index=False,
                                                                     lineterminator="\n")

    print("Requests:", count_log_lines() - log_lines_at_start)
    print("Saved:", len(result_rows), "- dropped by the code:", len(dropped_reasons))

    for dropped_reason in dropped_reasons:
        print("  ", dropped_reason)


if __name__ == "__main__":
    main()
