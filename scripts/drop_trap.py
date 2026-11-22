"""Drop the trap of one exercise after a hand review, when the trap is in fact a right answer.

Run it from the project folder:
    python -m scripts.drop_trap 96 --reason "I like to hear quiet music is correct English"

It changes the REAL database (data/tutor.db) and writes one "trap_dropped" line in logs/grading_problems.jsonl.
No AI request. The exercise stays in the stock, without a trap: my answers to it go to the AI grader.
Safe to run twice: a trap that is already gone is skipped, and nothing is logged again.
"""

import argparse
import sys

from tutor import db, grading


def main():
    parser = argparse.ArgumentParser(description="Drop the trap of one exercise.")
    parser.add_argument("exercise_id", type=int)
    parser.add_argument("--reason", required=True)
    arguments = parser.parse_args()

    db.init_db()
    exercise = db.get_exercise(arguments.exercise_id)

    if exercise is None:
        print("#" + str(arguments.exercise_id), "does not exist")
        return

    print("#" + str(arguments.exercise_id), exercise.skill_id, "|", exercise.prompt_text)
    print("     answer:", exercise.expected_answer, "| trap:", exercise.trap, "| confirmed:", exercise.trap_confirmed)

    if not exercise.trap:
        print("     no trap: nothing to drop")
        return

    reason = "hand review: " + arguments.reason
    grading.drop_trap_and_log(arguments.exercise_id, exercise, "", None, reason, db.DEFAULT_DATABASE_PATH)
    print("     trap dropped and logged")


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→": print() would crash (UnicodeEncodeError).
    sys.stdout.reconfigure(encoding="utf-8")
    main()
