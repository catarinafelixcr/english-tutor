"""Effort comparison for CREATING sentences, blind (PLAN.md Step 2 Part 4, "Effort comparison, blind"; 2026-12-10).

    python -m scripts.effort_create_experiment --max-requests 50

Two arms with the SAME skill and topic in each pair of batches: "low" and "default" (AI_REASONING_EFFORT_CREATE set
for the running process only: .env is not read or changed). The order of the arms changes from one pair to the next.
A copy of the real database, a request cap (the lines of logs/ai_log.jsonl), and a blind hand check with
scripts/blind_check.py. This script prints only counts, never a sentence next to its arm.
"""

import argparse
import os
import sys
import time
from pathlib import Path

import pandas as pd

from scripts import frames_experiment
from tutor import database_copy, db, exercises, llm, skills

OUTPUT_PATH = Path("eval/experiments/effort_create_2026-12-10.csv")
EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_effort_create.db"
EFFORT_SETTING = "AI_REASONING_EFFORT_CREATE"
ARMS = [("low", "low"), ("default", "")]

# 8 skills of different kinds and clue types (no bank skill), each with one fixed topic.
SKILL_TOPICS = [("past_simple", "travel"), ("present_perfect", "data science and work"),
                ("conditional_second", "daily life"), ("relative_pronouns", "meetings"),
                ("prepositions_time", "travel"), ("make_do", "daily life"),
                ("passive_voice", "data science and work"), ("modals_obligation", "meetings")]


def run_one_batch(arm, effort, skill_id, topic, batch_number, database_path, result_rows):
    os.environ[EFFORT_SETTING] = effort
    line_count_before = frames_experiment.count_log_lines(exercises.DROPPED_EXERCISES_LOG_PATH)
    level = skills.get_skill(skill_id)["level"]
    saved_exercises = exercises.create_gap_exercises(skill_id, level, topic, database_path)
    batch_rows = []

    for exercise, exercise_id in saved_exercises:
        batch_rows.append(frames_experiment.make_saved_row(skill_id, batch_number, exercise, exercise_id))

    for dropped_item in frames_experiment.read_new_dropped_items(line_count_before):
        batch_rows.append(frames_experiment.make_dropped_row(skill_id, batch_number, dropped_item))

    for row in batch_rows:
        row["arm"] = arm
        result_rows.append(row)

    print("Batch", batch_number, ":", len(saved_exercises), "saved")


def main(arguments):
    parser = argparse.ArgumentParser(description="Effort low against the default, for creating sentences.")
    parser.add_argument("--max-requests", type=int, required=True)
    options = parser.parse_args(arguments)

    database_copy.make_test_copy(db.REAL_DATABASE_PATH, EXPERIMENT_DATABASE_PATH)
    db.init_db(EXPERIMENT_DATABASE_PATH)
    log_lines_at_start = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH)
    result_rows = []
    batch_number = 0

    for pair_number, (skill_id, topic) in enumerate(SKILL_TOPICS):
        arms_in_order = ARMS

        if pair_number % 2 == 1:
            arms_in_order = [ARMS[1], ARMS[0]]

        for arm, effort in arms_in_order:
            requests_used = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start

            if requests_used + frames_experiment.MAX_REQUESTS_PER_BATCH > options.max_requests:
                print("Stopped: the request cap")
                break

            batch_number = batch_number + 1

            try:
                run_one_batch(arm, effort, skill_id, topic, batch_number, EXPERIMENT_DATABASE_PATH, result_rows)
            except llm.AIError as error:
                print("Batch", batch_number, ": no sentence (" + type(error).__name__ + ")")

            time.sleep(frames_experiment.PAUSE_SECONDS)

    pd.DataFrame(result_rows, columns=["arm"] + frames_experiment.RESULT_COLUMNS).to_csv(OUTPUT_PATH, index=False)
    print("Requests used:", frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start)
    print("Results (label them with scripts.blind_check first):", OUTPUT_PATH)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
