"""Fix the error from unconfirmed traps: the experiment before it joins Practice (2026-12-14).

    python -m scripts.fix_error_check_experiment --max-requests 24

On a COPY of the real database, with a request cap (the lines of logs/ai_log.jsonl): the blind fixer checks the
unconfirmed traps in batches of 5 (tutor/fix_error_check.py). Two arms for the blind check (scripts/blind_check.py):
"kept" (the sentences that would join Practice) and "dropped" (the ones the fixer dropped), so the check also
measures the fixer. This script prints only counts, never a sentence next to its arm.

    python -m scripts.fix_error_check_experiment --apply eval/experiments/fix_error_check_2026-12-14.csv

After the blind check, --apply puts the result into the REAL database with no request: a kept sentence labelled
good becomes a fix-the-error copy; every other sentence of the file is written as dropped (never asked again).
"""

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

from scripts import frames_experiment
from tutor import database_copy, db, fix_error, fix_error_check, grading, llm

OUTPUT_PATH = Path("eval/experiments/fix_error_check_2026-12-14.csv")
EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_fix_error_check.db"
REQUESTS_PER_BATCH = 3
RESULT_COLUMNS = ["arm", "status", "skill_id", "batch_number", "sentence", "expected_answer", "accepted_answers",
                  "hint", "reason", "hand_verdict", "hand_reason"]


def make_row(arm, skill_id, batch_number, exercise, reason):
    other_right_sentences = []

    for accepted_answer in exercise.accepted_answers:
        other_right_sentences.append(grading.build_sentence_with_answer(exercise.prompt_text, accepted_answer))

    return {"arm": arm, "status": "saved", "skill_id": skill_id, "batch_number": batch_number,
            "sentence": fix_error.make_wrong_sentence(exercise),
            "expected_answer": fix_error.make_right_sentence(exercise),
            "accepted_answers": " | ".join(other_right_sentences), "hint": "", "reason": reason,
            "hand_verdict": "", "hand_reason": ""}


def remove_old_dropped_file():
    dropped_file_path = fix_error_check.get_dropped_file_path(EXPERIMENT_DATABASE_PATH)

    if dropped_file_path.exists():
        dropped_file_path.unlink()


def apply_labels(results_path, database_path):
    # Returns (saved count, dropped count). A row is found again by its skill and its wrong sentence.
    result_table = pd.read_csv(results_path, keep_default_na=False)
    sources_by_key = {}

    for exercise in fix_error_check.get_unchecked_sources(database_path):
        sources_by_key[(exercise.skill_id, fix_error.make_wrong_sentence(exercise))] = exercise

    saved_count = 0
    dropped_count = 0

    for result_row in result_table.itertuples():
        exercise = sources_by_key.pop((result_row.skill_id, result_row.sentence), None)

        if exercise is None:
            continue

        if result_row.arm == "kept" and result_row.hand_verdict == "good":
            db.save_exercise(fix_error_check.make_checked_copy(exercise), database_path)
            saved_count = saved_count + 1
        else:
            reason = "blind check: " + result_row.arm + ", " + result_row.hand_verdict
            reason = reason + " (" + result_row.hand_reason + ")"
            fix_error_check.write_dropped(exercise, reason, database_path)
            dropped_count = dropped_count + 1

    return saved_count, dropped_count


def main(arguments):
    parser = argparse.ArgumentParser(description="The blind fixer on the unconfirmed traps, on a copy.")
    parser.add_argument("--max-requests", type=int)
    parser.add_argument("--output", default=str(OUTPUT_PATH))
    parser.add_argument("--apply", default=None, help="a labelled results file: put it into the real database")
    options = parser.parse_args(arguments)

    if options.apply:
        saved_count, dropped_count = apply_labels(Path(options.apply), db.REAL_DATABASE_PATH)
        print("Saved:", saved_count, "fix-the-error sentences; written as dropped:", dropped_count)
        return

    if options.max_requests is None:
        parser.error("--max-requests is needed for an experiment")

    database_copy.make_test_copy(db.REAL_DATABASE_PATH, EXPERIMENT_DATABASE_PATH)
    db.init_db(EXPERIMENT_DATABASE_PATH)
    remove_old_dropped_file()
    sources = fix_error_check.get_unchecked_sources(EXPERIMENT_DATABASE_PATH)
    print("Sentences to check:", len(sources))
    log_lines_at_start = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH)
    result_rows = []
    batch_number = 0

    for batch_start in range(0, len(sources), fix_error_check.BATCH_SIZE):
        requests_used = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start

        if requests_used + REQUESTS_PER_BATCH > options.max_requests:
            print("Stopped: the request cap")
            break

        batch_number = batch_number + 1
        batch_exercises = sources[batch_start:batch_start + fix_error_check.BATCH_SIZE]

        try:
            kept_exercises, dropped_exercises = fix_error_check.check_one_batch(batch_exercises,
                                                                                EXPERIMENT_DATABASE_PATH)
        except llm.AIError as error:
            print("Batch", batch_number, ": nothing saved (" + type(error).__name__ + ")")
            continue

        for exercise in kept_exercises:
            result_rows.append(make_row("kept", exercise.skill_id, batch_number, exercise, ""))

        for exercise, reason in dropped_exercises:
            result_rows.append(make_row("dropped", exercise.skill_id, batch_number, exercise, reason))

        print("Batch", batch_number, ":", len(kept_exercises), "kept,", len(dropped_exercises), "dropped")
        time.sleep(frames_experiment.PAUSE_SECONDS)

    output_path = Path(options.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(result_rows, columns=RESULT_COLUMNS).to_csv(output_path, index=False, encoding="utf-8")
    print("Requests used:", frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start)
    print("Results (label them with scripts.blind_check first):", output_path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
