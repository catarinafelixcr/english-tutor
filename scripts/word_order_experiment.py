"""Word order made by Gemini: the experiment before a skill joins Practice (part 4 of the plan, 2026-12-14).

    python -m scripts.word_order_experiment --max-requests 40

Two batches for each word-order skill with no bank, on a COPY of the real database, with a request cap (the lines of
logs/ai_log.jsonl). Each batch = 1 create request + 1 blind solver request. Two arms for the blind check
(scripts/blind_check.py): "kept" (the items that would be saved) and "solver_dropped" (the items the blind solver
dropped), so the check also measures the solver. Items dropped by the code checks are listed but not labelled.
This script prints only counts, never a sentence next to its arm.
"""

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

from scripts import frames_experiment
from tutor import database_copy, db, fixed_bank, llm, skills, word_order, word_order_ai
from tutor.schemas import WordOrderRawItem

OUTPUT_PATH = Path("eval/experiments/word_order_ai_2026-12-14.csv")
EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_word_order.db"
BATCHES_PER_SKILL = 2
TOPICS = ["daily life", "data science and work", "travel", "meetings"]
RESULT_COLUMNS = ["arm", "status", "skill_id", "batch_number", "sentence", "expected_answer", "accepted_answers",
                  "hint", "reason", "hand_verdict", "hand_reason"]


def get_experiment_skill_ids():
    experiment_skill_ids = []

    for skill_id in word_order.get_word_order_skill_ids():
        if skill_id not in fixed_bank.FIXED_BANK_SKILL_IDS and skill_id not in word_order_ai.EXCLUDED_SKILL_IDS:
            experiment_skill_ids.append(skill_id)

    return experiment_skill_ids


def make_row(arm, status, skill_id, batch_number, item_fields, reason):
    raw_item = WordOrderRawItem(**item_fields)

    return {"arm": arm, "status": status, "skill_id": skill_id, "batch_number": batch_number,
            "sentence": word_order_ai.make_shown_words(raw_item), "expected_answer": raw_item.sentence,
            "accepted_answers": " | ".join(raw_item.other_orders), "hint": "", "reason": reason,
            "hand_verdict": "", "hand_reason": ""}


def run_one_batch(skill_id, topic, batch_number, result_rows):
    level = skills.get_skill(skill_id)["level"]
    saved_exercises, solver_dropped, code_dropped = word_order_ai.create_word_order_exercises(
        skill_id, level, topic, EXPERIMENT_DATABASE_PATH)

    for exercise, exercise_id in saved_exercises:
        item_fields = {"sentence": exercise.expected_answer, "other_orders": exercise.accepted_answers}
        result_rows.append(make_row("kept", "saved", skill_id, batch_number, item_fields, ""))

    # Both arms are labelled ("saved" is the status blind_check reads); the code-dropped items are not.
    for rejected_item in solver_dropped:
        result_rows.append(make_row("solver_dropped", "saved", skill_id, batch_number, rejected_item["item"],
                                    rejected_item["reason"]))

    for rejected_item in code_dropped:
        result_rows.append(make_row("code_dropped", "dropped", skill_id, batch_number, rejected_item["item"],
                                    rejected_item["reason"]))

    print("Batch", batch_number, ":", len(saved_exercises), "kept,", len(solver_dropped), "dropped by the solver,",
          len(code_dropped), "dropped by the code")


def main(arguments):
    parser = argparse.ArgumentParser(description="Word order made by Gemini, on a copy of the database.")
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--output", default=str(OUTPUT_PATH))
    parser.add_argument("--skills", nargs="*", default=None, help="only these skills (default: all of them)")
    parser.add_argument("--batches", type=int, default=BATCHES_PER_SKILL)
    options = parser.parse_args(arguments)

    database_copy.make_test_copy(db.REAL_DATABASE_PATH, EXPERIMENT_DATABASE_PATH)
    db.init_db(EXPERIMENT_DATABASE_PATH)
    word_order.save_missing_word_order_exercises(EXPERIMENT_DATABASE_PATH)
    log_lines_at_start = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH)
    result_rows = []
    batch_number = 0
    stopped = False

    skill_ids = get_experiment_skill_ids()

    if options.skills:
        skill_ids = options.skills

    for batch_round in range(options.batches):
        for skill_position, skill_id in enumerate(skill_ids):
            requests_used = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start

            if requests_used + frames_experiment.MAX_REQUESTS_PER_BATCH > options.max_requests:
                print("Stopped: the request cap")
                stopped = True
                break

            batch_number = batch_number + 1
            topic = TOPICS[(skill_position + batch_round) % len(TOPICS)]

            try:
                run_one_batch(skill_id, topic, batch_number, result_rows)
            except llm.AIError as error:
                print("Batch", batch_number, ": nothing saved (" + type(error).__name__ + ")")

            time.sleep(frames_experiment.PAUSE_SECONDS)

        if stopped:
            break

    output_path = Path(options.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(result_rows, columns=RESULT_COLUMNS).to_csv(output_path, index=False, encoding="utf-8")
    print("Requests used:", frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start)
    print("Results (label them with scripts.blind_check first):", output_path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
