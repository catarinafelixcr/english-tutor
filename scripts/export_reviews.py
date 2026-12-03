"""Write the CSV files for my two hand reviews of Step 2, Part 4. No AI request; the database is only read.

Run it from the project folder:
    python -m scripts.export_reviews exercises        20 generated exercises: do they test the skill asked?
    python -m scripts.export_reviews explanations     20 AI explanations: is a rule or a grammar term wrong?
    python -m scripts.export_reviews exercises --seed 7

The files go to eval/ (review_exercises_<date>.csv, review_explanations_<date>.csv). An existing file is never
overwritten. Fill the empty columns in Excel, then write the counts in docs/JOURNAL.md.
"""

import argparse
import sys
from datetime import datetime, timezone

from tutor import db, review_export


def main():
    parser = argparse.ArgumentParser(description="Write the CSV for a hand review.")
    parser.add_argument("review", choices=["exercises", "explanations"])
    parser.add_argument("--seed", type=int, default=None, help="default: today's date as a number (20261203)")
    arguments = parser.parse_args()

    today_text = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    seed = arguments.seed

    if seed is None:
        seed = int(today_text.replace("-", ""))

    row_count = review_export.REVIEW_ROW_COUNT

    if arguments.review == "exercises":
        review_table = review_export.make_exercise_review_table(db.DEFAULT_DATABASE_PATH, row_count, seed)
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

    print("Written:", csv_path, "(" + str(len(review_table)), "rows, seed", str(seed) + ")")

    if len(review_table) < review_export.REVIEW_ROW_COUNT:
        print("Only", len(review_table), "rows exist so far: practise more and export again later for 20.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
