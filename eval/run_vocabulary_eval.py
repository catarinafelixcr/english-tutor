"""Test the grader of "Explain a word" with real Gemini on the gold answers (Step 6). Nothing is saved.

    python -m eval.run_vocabulary_eval --max-requests 40 --split dev
    python -m eval.run_vocabulary_eval --max-requests 30 --split holdout

The gold labels (eval/gold_vocabulary.json) are Claude's, written before Gemini graded anything. The holdout words are
graded once, with the final prompt. "Dangerous" = a wrong answer called correct; "invented" = a correct answer called
wrong or partial.
"""

import argparse
import json
import sys
import time
from datetime import datetime, timezone

import pandas as pd

from eval.run_eval import EVAL_FOLDER, RESULTS_COLUMNS, RESULTS_PATH
from eval.run_listening_eval import SECONDS_BETWEEN_REQUESTS
from scripts.refill_stock import count_log_lines
from tutor import llm, vocabulary
from tutor.schemas import Exercise

GOLD_VOCABULARY_PATH = EVAL_FOLDER / "gold_vocabulary.json"


def get_gold_rows(split):
    gold_rows = []

    for gold_row in json.loads(GOLD_VOCABULARY_PATH.read_text(encoding="utf-8")):
        if gold_row["split"] == split:
            gold_rows.append(gold_row)

    return gold_rows


def grade_one_row(gold_row):
    exercise = Exercise(section="translate", skill_id=vocabulary.SKILL_ID, level=gold_row["level"],
                        prompt_text=vocabulary.make_prompt_text(gold_row["sentence"], gold_row["expression"]),
                        expected_answer=gold_row["meaning"], accepted_answers=gold_row["other_meanings"])
    verdict, difference, model, prompt_version = vocabulary.ask_ai_for_grade(gold_row["learner_answer"], exercise)

    return {"row_id": gold_row["row_id"], "expression": gold_row["expression"],
            "learner_answer": gold_row["learner_answer"], "gold_verdict": gold_row["gold_verdict"], "verdict": verdict,
            "is_right": verdict == gold_row["gold_verdict"], "difference": difference, "model": model,
            "prompt_version": prompt_version}


def add_results_line(graded_table, split):
    effort = llm.settings_for_task(llm.read_ai_settings(), "grade")["reasoning_effort"]
    results_line = {"date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "eval_set": "vocabulary",
                    "model": graded_table["model"].iloc[-1], "prompt_version": graded_table["prompt_version"].iloc[-1],
                    "effort": effort, "split": split, "rows": len(graded_table),
                    "agreement": float(graded_table["is_right"].mean())}
    pd.DataFrame([results_line], columns=RESULTS_COLUMNS).to_csv(RESULTS_PATH, mode="a", header=False, index=False,
                                                                 lineterminator="\n")


def main():
    parser = argparse.ArgumentParser(description="Test the Explain a word grader on the gold answers.")
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--split", choices=["dev", "holdout"], required=True)
    parser.add_argument("--resume", action="store_true")
    arguments = parser.parse_args()
    results_path = EVAL_FOLDER / ("gemini_vocabulary_results_" + arguments.split + ".csv")
    gold_rows = get_gold_rows(arguments.split)
    log_lines_at_start = count_log_lines()
    graded_rows = []
    graded_ids = []

    if arguments.resume and results_path.exists():
        graded_table = pd.read_csv(results_path, keep_default_na=False)
        graded_rows = graded_table.to_dict("records")
        graded_ids = list(graded_table["row_id"])

    for gold_row in gold_rows:
        if gold_row["row_id"] in graded_ids:
            continue

        if count_log_lines() - log_lines_at_start + llm.MAX_REQUESTS_PER_BUDGET > arguments.max_requests:
            print("Stopped: the request cap")
            break

        time.sleep(SECONDS_BETWEEN_REQUESTS)

        try:
            graded_rows.append(grade_one_row(gold_row))
        except llm.AIError as error:
            print(gold_row["row_id"], type(error).__name__, error)
            continue

        pd.DataFrame(graded_rows).to_csv(results_path, index=False, lineterminator="\n")

    graded_table = pd.DataFrame(graded_rows)
    was_called_correct = graded_table["verdict"] == "correct"
    should_be_correct = graded_table["gold_verdict"] == "correct"
    print("Requests used:", count_log_lines() - log_lines_at_start)
    print("Right:", int(graded_table["is_right"].sum()), "of", len(graded_table), "- dangerous:",
          int((was_called_correct & ~should_be_correct).sum()), "- invented:",
          int((~was_called_correct & should_be_correct).sum()))
    columns = ["row_id", "expression", "learner_answer", "gold_verdict", "verdict", "difference"]
    print(graded_table[~graded_table["is_right"]][columns].to_string())

    if len(graded_table) == len(gold_rows):
        add_results_line(graded_table, arguments.split)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
