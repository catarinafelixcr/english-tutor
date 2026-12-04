"""Choose the good example sentences of each skill (strategy b) and write them to tutor/good_examples.py.

Run it from the project folder:
    python -m scripts.choose_good_examples

No AI request; the database is only read. The rule is in tutor/review_export.py (choose_good_examples): a kept
exercise, checked by hand by Claude, with no other natural answer for the blind solver. Run it again after new
hand checks or solver runs: the file is written again from zero, and git shows what changed.
"""

import sys

from scripts.export_reviews import read_solver_findings
from tutor import db, review_export

OUTPUT_PATH = db.PROJECT_FOLDER / "tutor" / "good_examples.py"


def main():
    examples_table = review_export.make_good_examples_table(db.DEFAULT_DATABASE_PATH, read_solver_findings())
    chosen_table = review_export.choose_good_examples(examples_table)

    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as output_file:
        output_file.write(review_export.make_good_examples_module_text(chosen_table))

    print("Kept exercises:", len(examples_table), "| good examples:", len(chosen_table))

    for skill_id, skill_rows in chosen_table.groupby("skill_id"):
        print("  " + skill_id + ":", len(skill_rows))

    print("Written:", OUTPUT_PATH)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
