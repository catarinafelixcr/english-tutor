"""Report exercises as bad sentences after a hand review, so they leave the stock and never come back.

Run it from the project folder:
    python -m scripts.report_bad_sentences 70 80 81 --comment "Demo review 2026-11-19"

It changes the REAL database (data/tutor.db). No AI request.
Safe to run twice: an exercise that already has a bad_sentence report is skipped.
"""

import argparse
import sys

from tutor import db
from tutor.schemas import ProblemReport

READ_EXERCISE_SQL = "SELECT id, skill_id, prompt_text, expected_answer, trap FROM exercises WHERE id = ?"


def read_exercise(exercise_id):
    # One exercise as a dict, or None if the id does not exist.
    with db.connect(db.DEFAULT_DATABASE_PATH) as connection:
        exercise_row = connection.execute(READ_EXERCISE_SQL, (exercise_id,)).fetchone()

    if exercise_row is None:
        return None

    column_names = ["id", "skill_id", "sentence", "expected_answer", "trap"]

    return dict(zip(column_names, exercise_row))


def find_reported_exercise_ids():
    # The ids of every exercise that already has a bad_sentence report.
    reports_table = db.get_problem_reports()
    bad_sentence_reports = reports_table[reports_table["kind"] == "bad_sentence"]

    return set(bad_sentence_reports["exercise_id"])


def report_one_exercise(exercise_id, comment, reported_exercise_ids):
    exercise = read_exercise(exercise_id)

    if exercise is None:
        print("#" + str(exercise_id), "does not exist: skipped")
        return

    print("#" + str(exercise_id), exercise["skill_id"], "|", exercise["sentence"])
    print("     answer:", exercise["expected_answer"], "| trap:", exercise["trap"])

    if exercise_id in reported_exercise_ids:
        print("     already reported: skipped")
        return

    # A script has no exercise on screen, so each report gets a new submission id (no attempt uses it).
    report = ProblemReport(exercise_id=exercise_id, submission_id=db.new_submission_id(), kind="bad_sentence",
                           comment=comment)
    db.save_problem_report(report)
    print("     reported")


def main():
    parser = argparse.ArgumentParser(description="Report exercises as bad sentences.")
    parser.add_argument("exercise_ids", nargs="+", type=int)
    parser.add_argument("--comment", default="")
    arguments = parser.parse_args()

    db.init_db()
    reported_exercise_ids = find_reported_exercise_ids()

    for exercise_id in arguments.exercise_ids:
        report_one_exercise(exercise_id, arguments.comment, reported_exercise_ids)


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→": print() would crash (UnicodeEncodeError).
    sys.stdout.reconfigure(encoding="utf-8")
    main()
