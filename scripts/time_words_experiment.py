"""Option (a) for questions_negatives (2026-12-04): a time-word rule for this skill only.

    python -m scripts.time_words_experiment --max-requests 12
    python -m scripts.blind_check prepare eval/experiments/time_words_2026-12-04.csv
    (label the blind file)
    python -m scripts.blind_check reveal eval/experiments/time_words_2026-12-04.csv

Experiment B showed why its sentences are bad: the tense is open ("Why ___ (you / show) this chart?" fits "are you
showing" and "did you show"). The "time_words" arm adds TIME_WORDS_RULE to the real prompt (inside this script
only); the "plain" arm is the real prompt. Saved in a copy of the database (data/experiment_time_words.db).
My rule: if the time-word arm is still over 30% bad, Claude writes the plan for a fixed bank and waits.
"""

import argparse
import sys
from pathlib import Path

from scripts import arm_experiment
from tutor import db

SKILL_ID = "questions_negatives"
OUTPUT_PATH = Path("eval/experiments/time_words_2026-12-04.csv")
EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_time_words.db"
VERSION_SUFFIX = "+time_words_a"
INSERT_BEFORE = "The typical mistake is only an illustration of the skill."

TIME_WORDS_RULE = """Extra rules for this skill:
- Every sentence has a time word or phrase, outside the brackets, that leaves only ONE natural tense: for a habit
  or a fact, words like every day, usually, often, on Mondays, every summer (present simple); for a finished time,
  words like yesterday, last week, two days ago, in 2020 (past simple).
- Never use now, right now, at the moment, today, tonight, this morning, this week or soon: they allow two tenses.
- The answer always uses do, does or did: a question (do / does / did + subject + base verb) or a negative
  (don't / doesn't / didn't + base verb). Never be + -ing, have + past participle, will, going to or a modal.
- signal: this time word or phrase.
- Mix questions and negatives.
"""


def make_time_words_block(skill_id):
    return TIME_WORDS_RULE


def main(arguments):
    parser = argparse.ArgumentParser(description="questions_negatives: the time-word rule against the real prompt.")
    parser.add_argument("--rounds", type=int, default=4)
    parser.add_argument("--max-requests", type=int, required=True)
    options = parser.parse_args(arguments)

    time_words_builder = arm_experiment.make_inserting_builder(make_time_words_block, INSERT_BEFORE, VERSION_SUFFIX)
    arms = [("time_words", time_words_builder), ("plain", None)]
    requests_used = arm_experiment.run_experiment([SKILL_ID], arms, options.rounds, options.max_requests,
                                                  OUTPUT_PATH, EXPERIMENT_DATABASE_PATH)

    print("Requests used:", requests_used)
    print("Results (do not open before the blind check):", OUTPUT_PATH)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
