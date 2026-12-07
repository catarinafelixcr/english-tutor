"""adverb_position: the clue gives the verb already in the right tense (2026-12-07, group 1 step 2 of
docs/review/paused_skills_2026-12-07.md). Two arms: "clue_rule" (this rule) and "plain" (the real prompt).

    python -m scripts.adverb_clue_experiment --rounds 3 --max-requests 30

Why: the bad adverb_position sentences had an open tense ("This program ___ (find / always) wrong numbers": always
finds / always found). The skill is the POSITION of the adverb, so the clue gives the verb in its tense, and only the
order is left to the learner. The real prompt is never changed (rule for every experiment): the arm's block is put in
for one batch only (scripts/arm_experiment.py). A copy of the database, a request cap, a blind hand check.
"""

import argparse
import sys
from pathlib import Path

from scripts import arm_experiment
from tutor import db

SKILL_ID = "adverb_position"
OUTPUT_PATH = Path("eval/experiments/adverb_clue_2026-12-07.csv")
EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_adverb_clue.db"
VERSION_SUFFIX = "+adverb_clue_a"
INSERT_BEFORE = "The typical mistake is only an illustration of the skill."

ADVERB_CLUE_RULE = """Extra rules for this skill:
- The words in brackets are the verb ALREADY in its correct form and the adverb, in the wrong order or in any
  order: (finds / always), (have / never / been). The learner only puts the words in the right order.
- The expected answer is exactly these words in the right order: always finds, have never been.
- Never give the base form of the verb in brackets: the tense is not part of this exercise.
- Use present simple, past simple or present perfect, with a time word that fits the form (every day, yesterday,
  ever / never with the present perfect).
"""


def make_adverb_clue_block(skill_id):
    return ADVERB_CLUE_RULE


def main(arguments):
    parser = argparse.ArgumentParser(description="adverb_position: the verb already in its form in the clue.")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--max-requests", type=int, required=True)
    options = parser.parse_args(arguments)

    clue_builder = arm_experiment.make_inserting_builder(make_adverb_clue_block, INSERT_BEFORE, VERSION_SUFFIX)
    arms = [("clue_rule", clue_builder), ("plain", None)]
    requests_used = arm_experiment.run_experiment([SKILL_ID], arms, options.rounds, options.max_requests,
                                                  OUTPUT_PATH, EXPERIMENT_DATABASE_PATH)

    print("Requests used:", requests_used)
    print("Results (do not open before the blind check):", OUTPUT_PATH)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
