"""Write the CSV files for my two hand reviews of Step 2, Part 4. No AI request; the database is only read.

Run it from the project folder:
    python -m scripts.export_reviews exercises        20 generated exercises: do they test the skill asked?
    python -m scripts.export_reviews explanations     20 AI explanations: is a rule or a grammar term wrong?
    python -m scripts.export_reviews exercises --seed 7
    python -m scripts.export_reviews good_examples    ALL kept exercises: mark the good examples (strategy b)

The files go to eval/ (review_exercises_<date>.csv, review_explanations_<date>.csv). An existing file is never
overwritten. Fill the empty columns in Excel, then write the counts in docs/JOURNAL.md.
"""

import argparse
import sys
from datetime import datetime, timezone

import pandas as pd

from tutor import blind_solve, db, review_export

# The blind solver's answers (variant "every natural answer", 2026-12-04): shown next to each exercise it saw.
SOLVER_RESULTS_PATH = db.PROJECT_FOLDER / "eval" / "experiments" / "blind_solve_all_2026-12-04.csv"


def read_solver_findings():
    # exercise_id → the solver's natural answers that the exercise does not accept, judged with the current code
    # (contractions included). Empty when the file does not exist.
    if not SOLVER_RESULTS_PATH.exists():
        return {}

    solver_results = pd.read_csv(SOLVER_RESULTS_PATH, keep_default_na=False)
    solver_findings = {}

    for row_index, result_row in solver_results.iterrows():
        exercise_id = int(result_row["exercise_id"])
        exercise = db.get_exercise(exercise_id)

        if exercise is None:
            continue

        judgement = blind_solve.judge_natural_answers(exercise, result_row["natural_answers"].split(" | "))
        solver_findings[exercise_id] = " | ".join(judgement["unaccepted_answers"])

    return solver_findings


def main():
    parser = argparse.ArgumentParser(description="Write the CSV for a hand review.")
    parser.add_argument("review", choices=["exercises", "explanations", "good_examples"])
    parser.add_argument("--seed", type=int, default=None, help="default: today's date as a number (20261203)")
    arguments = parser.parse_args()

    today_text = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    seed = arguments.seed

    if seed is None:
        seed = int(today_text.replace("-", ""))

    row_count = review_export.REVIEW_ROW_COUNT

    if arguments.review == "exercises":
        review_table = review_export.make_exercise_review_table(db.DEFAULT_DATABASE_PATH, row_count, seed)
    elif arguments.review == "good_examples":
        review_table = review_export.make_good_examples_table(db.DEFAULT_DATABASE_PATH, read_solver_findings())
    else:
        review_table = review_export.make_explanation_review_table(db.DEFAULT_DATABASE_PATH, row_count, seed)

    if len(review_table) == 0:
        print("Nothing to review yet in the database. No file written.")
        return

    csv_path = db.PROJECT_FOLDER / "eval" / ("review_" + arguments.review + "_" + today_text + ".csv")

    try:
        review_export.write_new_csv(review_table, csv_path)
    except FileExistsError as error:
        print(error)
        return

    # good_examples has every kept exercise, not a sample: no seed to show.
    if arguments.review == "good_examples":
        print("Written:", csv_path, "(" + str(len(review_table)), "rows)")
        return

    print("Written:", csv_path, "(" + str(len(review_table)), "rows, seed", str(seed) + ")")

    if len(review_table) < review_export.REVIEW_ROW_COUNT:
        print("Only", len(review_table), "rows exist so far: practise more and export again later for 20.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
