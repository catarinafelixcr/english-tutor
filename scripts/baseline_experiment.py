"""Baseline experiment for paused skills (2026-12-07, docs/review/paused_skills_2026-12-07.md, group 1 step 1).

    python -m scripts.baseline_experiment --skills present_simple there_is_are --rounds 3 --max-requests 48
        --output eval/experiments/baseline_group1_2026-12-07.csv

One arm, "current": the real prompt + the blind solver, with no change. It asks whether a skill paused by sentences
made BEFORE the solver is fine now. Everything happens on a copy of the real database (rule 11), with a request cap;
the hand check is blind (scripts/blind_check.py). A skill whose blind check gives under 30% bad comes back (my rule,
2026-12-07): its date goes into quality.SKILLS_CHECKED_AFTER_PAUSE.
"""

import argparse
import sys
from pathlib import Path

from scripts import arm_experiment
from tutor import db

EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_baseline.db"


def main(arguments):
    parser = argparse.ArgumentParser(description="Paused skills: the real prompt + the solver, with no change.")
    parser.add_argument("--skills", nargs="+", required=True)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--output", required=True)
    options = parser.parse_args(arguments)

    arms = [("current", None)]
    requests_used = arm_experiment.run_experiment(options.skills, arms, options.rounds, options.max_requests,
                                                  Path(options.output), EXPERIMENT_DATABASE_PATH)

    print("Requests used:", requests_used)
    print("Results (label them with scripts.blind_check first):", options.output)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
