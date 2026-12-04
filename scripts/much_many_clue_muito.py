"""Change the clue of the much_many sentences still in the stock to "(muito)" (my rule, 2026-12-04).

    python -m scripts.much_many_clue_muito

"(muitos)" or "(muitas)" says plural, which gives "many" away. New sentences get "(muito)" from the code
(frames.make_clue_always_muito); this script fixes the ones saved before. Only sentences never answered change: a
saved attempt keeps the sentence I saw. A backup of the database is made first. No AI request.
"""

import sys

from tutor import db, frames, skills


def main():
    db.init_db()
    backup_path = db.back_up_database(db.DEFAULT_DATABASE_PATH)
    print("Backup:", backup_path)
    changed_count = 0

    for level in skills.VALID_LEVELS:
        for exercise_id, exercise in db.get_unanswered_exercises("gap", level, "much_many"):
            sentence_with_muito = frames.make_clue_always_muito(exercise.prompt_text)

            if sentence_with_muito == exercise.prompt_text:
                continue

            db.set_exercise_prompt_text(exercise_id, sentence_with_muito)
            changed_count = changed_count + 1
            print("#" + str(exercise_id), exercise.prompt_text, "→", sentence_with_muito)

    print("Changed:", changed_count)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
