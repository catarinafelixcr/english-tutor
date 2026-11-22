"""Give the OLD exercises made from a reviewed pair the pair's reviewed "why" as trap_why (Step 2, Part 3b, step F).

Run it from the project folder:
    python -m scripts.apply_list_trap_whys            shows what it would change (nothing is saved)
    python -m scripts.apply_list_trap_whys --apply    saves the changes in data/tutor.db

No AI request. New exercises get the reviewed why when they are saved (exercises.py); this script is only for the
ones saved before. An exercise whose pair cannot be found (no pair, or two possible pairs) is skipped and printed,
so I can decide by hand. Safe to run twice: an exercise that already has its pair's why is not changed again.
"""

import argparse
import sys

from tutor import db, exercises, skills


def apply_to_one_exercise(exercise_id, exercise, apply_changes):
    # Returns "changed", "same" or "skipped".
    word_trap = exercises.find_word_trap_for_exercise(exercise)

    if word_trap is None:
        print("#" + str(exercise_id), "SKIPPED (no single pair found) | trap:", exercise.trap, "|",
              exercise.prompt_text)
        return "skipped"

    # Only a safe pair confirms the trap (2026-11-22). An unsafe pair changes the text only, and a trap already
    # confirmed (by my hand check or the AI) stays confirmed.
    confirm_the_trap = word_trap["safe"]

    if exercise.trap_why == word_trap["why"] and (exercise.trap_confirmed or not confirm_the_trap):
        return "same"

    print("#" + str(exercise_id), exercise.skill_id, "| trap:", exercise.trap, "| pair:", word_trap["portuguese"],
          "→", word_trap["answer"], "| safe pair:", confirm_the_trap)
    print("     old:", exercise.trap_why)
    print("     new:", word_trap["why"])

    if apply_changes:
        db.set_list_trap_why(exercise_id, word_trap["why"], confirm_the_trap)

    return "changed"


def main():
    parser = argparse.ArgumentParser(description="Give old list exercises their reviewed trap_why.")
    parser.add_argument("--apply", action="store_true", help="save the changes (without it: only show them)")
    arguments = parser.parse_args()

    db.init_db()
    outcome_counts = {"changed": 0, "same": 0, "skipped": 0}

    for skill_id in skills.WORD_TRAPS:
        for exercise_id, exercise in db.get_exercises_with_a_trap(skill_id):
            outcome = apply_to_one_exercise(exercise_id, exercise, arguments.apply)
            outcome_counts[outcome] = outcome_counts[outcome] + 1

    print()
    print("Changed:", outcome_counts["changed"], "| already right:", outcome_counts["same"], "| skipped:",
          outcome_counts["skipped"])

    if not arguments.apply:
        print("Nothing was saved. Run again with --apply to save.")


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→": print() would crash (UnicodeEncodeError).
    sys.stdout.reconfigure(encoding="utf-8")
    main()
