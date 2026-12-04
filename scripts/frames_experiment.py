"""Frames experiment (2026-12-04): batches for the skills with code-built frames (tutor/frames.py).

    python -m scripts.frames_experiment
    python -m scripts.frames_experiment --skills possessive_pronouns adjective_position --batches 3
        --output eval/experiments/frames_v2_2026-12-04.csv --max-requests 25

Since 2026-12-04 (session 2) every batch also goes through the blind solver (exercises.drop_ambiguous_items), so a
batch is 2 requests; the items the solver drops are in the CSV too (status "dropped", with its reason).
--max-requests counts the lines of logs/ai_log.jsonl (every request sent, retries included) and stops before a
batch that could go over the cap (a batch can use up to 4 requests).

Before the frames, these 3 skills had 14 bad sentences of 14. This script asks for BATCHES_PER_SKILL batches per
skill, saves the good exercises in the REAL database (like Practice does), and writes every item to a CSV: the
saved ones (with their exercise id) and the ones the code dropped (with the reason). The CSV has two empty columns,
hand_verdict and hand_reason, for the hand check.

It uses about 6 AI requests (more if an answer is invalid). A pause between requests, and a stop after
BUSY_STOPS_IN_A_ROW busy answers in a row.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

from tutor import db, exercises, frames, llm, skills

OUTPUT_PATH = Path("eval/experiments/frames_2026-12-04.csv")
BATCHES_PER_SKILL = 2
AI_LOG_PATH = Path("logs/ai_log.jsonl")

# The most requests one batch can use (llm.MAX_REQUESTS_PER_BUDGET: the create request and the solver share it).
MAX_REQUESTS_PER_BATCH = 4
PAUSE_SECONDS = 5
BUSY_STOPS_IN_A_ROW = 3

RESULT_COLUMNS = ["skill_id", "batch_number", "status", "exercise_id", "sentence", "expected_answer",
                  "accepted_answers", "trap", "trap_why", "hint", "drop_reason", "hand_verdict", "hand_reason"]


def count_log_lines(log_path):
    if not log_path.exists():
        return 0

    with open(log_path, encoding="utf-8") as log_file:
        return len(log_file.readlines())


def read_new_dropped_items(line_count_before):
    # The lines create_gap_exercises() added to the dropped log during this batch.
    log_path = exercises.DROPPED_EXERCISES_LOG_PATH

    if not log_path.exists():
        return []

    with open(log_path, encoding="utf-8") as log_file:
        log_lines = log_file.readlines()[line_count_before:]

    dropped_items = []

    for log_line in log_lines:
        dropped_items.append(json.loads(log_line))

    return dropped_items


def make_saved_row(skill_id, batch_number, exercise, exercise_id):
    return {"skill_id": skill_id, "batch_number": batch_number, "status": "saved", "exercise_id": exercise_id,
            "sentence": exercise.prompt_text, "expected_answer": exercise.expected_answer,
            "accepted_answers": json.dumps(exercise.accepted_answers, ensure_ascii=False), "trap": exercise.trap,
            "trap_why": exercise.trap_why, "hint": exercise.hint, "drop_reason": "", "hand_verdict": "",
            "hand_reason": ""}


def make_dropped_row(skill_id, batch_number, dropped_item):
    item = dropped_item["item"]

    return {"skill_id": skill_id, "batch_number": batch_number, "status": "dropped", "exercise_id": "",
            "sentence": item.get("sentence", ""), "expected_answer": item.get("expected_answer", ""),
            "accepted_answers": json.dumps(item.get("accepted_answers", []), ensure_ascii=False),
            "trap": item.get("trap", ""), "trap_why": item.get("trap_why", ""), "hint": item.get("hint", ""),
            "drop_reason": dropped_item["reason"], "hand_verdict": "", "hand_reason": ""}


def run_one_batch(skill_id, batch_number, result_rows):
    level = skills.get_skill(skill_id)["level"]
    topic = exercises.choose_random_topic()
    line_count_before = count_log_lines(exercises.DROPPED_EXERCISES_LOG_PATH)

    print("Batch", batch_number, "of", skill_id, "(" + level + "), topic:", topic)
    saved_exercises = exercises.create_gap_exercises(skill_id, level, topic)

    for exercise, exercise_id in saved_exercises:
        result_rows.append(make_saved_row(skill_id, batch_number, exercise, exercise_id))
        print("  saved   #" + str(exercise_id), exercise.prompt_text, "→", exercise.expected_answer)

    for dropped_item in read_new_dropped_items(line_count_before):
        result_rows.append(make_dropped_row(skill_id, batch_number, dropped_item))
        print("  dropped", dropped_item["item"].get("sentence", ""), "|", dropped_item["reason"])


def main(arguments):
    parser = argparse.ArgumentParser(description="Batches for the skills with code-built frames.")
    parser.add_argument("--skills", nargs="+", default=frames.FRAMED_SKILL_IDS)
    parser.add_argument("--batches", type=int, default=BATCHES_PER_SKILL)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--max-requests", type=int, default=None)
    options = parser.parse_args(arguments)

    db.init_db()
    result_rows = []
    busy_in_a_row = 0
    log_lines_at_start = count_log_lines(AI_LOG_PATH)
    stopped = False

    for skill_id in options.skills:
        for batch_number in range(1, options.batches + 1):
            if busy_in_a_row >= BUSY_STOPS_IN_A_ROW:
                print("Stopped: the AI was busy", busy_in_a_row, "times in a row.")
                stopped = True

            requests_used = count_log_lines(AI_LOG_PATH) - log_lines_at_start

            if options.max_requests is not None and requests_used + MAX_REQUESTS_PER_BATCH > options.max_requests:
                print("Stopped: the next batch could go over the cap (" + str(requests_used) + " used of "
                      + str(options.max_requests) + ").")
                stopped = True

            if stopped:
                break

            try:
                run_one_batch(skill_id, batch_number, result_rows)
                busy_in_a_row = 0
            except llm.AIUnavailableError as error:
                busy_in_a_row = busy_in_a_row + 1
                print("  busy:", error)
            except llm.AIError as error:
                print("  AI error (" + type(error).__name__ + "):", error)

            # Written after every batch, so a stop loses nothing.
            options.output.parent.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(result_rows, columns=RESULT_COLUMNS).to_csv(options.output, index=False, encoding="utf-8")
            time.sleep(PAUSE_SECONDS)

        if stopped:
            break

    print("Requests used:", count_log_lines(AI_LOG_PATH) - log_lines_at_start)
    print("Results:", options.output)


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→": print() would crash (UnicodeEncodeError).
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
