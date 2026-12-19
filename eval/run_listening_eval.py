"""Test the grader of the short texts (Listening, Step 5) with real Gemini. Nothing is saved in the database.

    python -m eval.run_listening_eval --max-requests 40 --split dev
    python -m eval.run_listening_eval --max-requests 20 --split dev --resume      only the answers without a result

The 27 dev answers are for work on the prompt; the 16 holdout answers are graded once, with the final prompt.
The gold verdicts (eval/gold_listening.json) are Claude's, written before Gemini graded anything. Agreement counts the
3 verdicts; "dangerous" = Gemini called a wrong answer correct. A complete run adds one line to eval/results.csv.
"""

import argparse
import json
import sys
import time
from datetime import datetime, timezone

import pandas as pd

from eval.run_eval import EVAL_FOLDER, RESULTS_COLUMNS, RESULTS_PATH
from scripts.refill_stock import count_log_lines
from tutor import listening, llm

GOLD_LISTENING_PATH = EVAL_FOLDER / "gold_listening.json"

# The free tier allows 15 requests a minute, so one request every 5 seconds is safe.
SECONDS_BETWEEN_REQUESTS = 5


def get_results_path(split):
    return EVAL_FOLDER / ("gemini_listening_results_" + split + ".csv")


def get_gold_rows(split):
    gold_rows = []

    for gold_row in json.loads(GOLD_LISTENING_PATH.read_text(encoding="utf-8")):
        if gold_row["split"] == split:
            gold_rows.append(gold_row)

    return gold_rows


def grade_rows(gold_rows, graded_rows, max_requests):
    log_lines_at_start = count_log_lines()
    graded_ids = []

    for graded_row in graded_rows:
        graded_ids.append(graded_row["row_id"])

    for gold_row in gold_rows:
        if gold_row["row_id"] in graded_ids:
            continue

        if count_log_lines() - log_lines_at_start + llm.MAX_REQUESTS_PER_BUDGET > max_requests:
            print("Stopped: the request cap")
            break

        time.sleep(SECONDS_BETWEEN_REQUESTS)

        try:
            verdict, reason, model, prompt_version = listening.grade_question_answer(
                gold_row["text"], gold_row["question"], gold_row["expected_answer"], gold_row["learner_answer"])
        except llm.AIError as error:
            print(gold_row["row_id"], type(error).__name__, error)
            continue

        graded_rows.append({"row_id": gold_row["row_id"], "learner_answer": gold_row["learner_answer"],
                            "gold_verdict": gold_row["gold_verdict"], "verdict": verdict, "reason": reason,
                            "model": model, "prompt_version": prompt_version})

    print("Requests used:", count_log_lines() - log_lines_at_start)

    return pd.DataFrame(graded_rows).sort_values("row_id", ignore_index=True)


def add_results_line(graded_table, agreement, split):
    ai_rows = graded_table[graded_table["model"].notna()]
    effort = llm.settings_for_task(llm.read_ai_settings(), "grade")["reasoning_effort"]
    results_line = {"date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "eval_set": "listening",
                    "model": ai_rows["model"].iloc[-1], "prompt_version": ai_rows["prompt_version"].iloc[-1],
                    "effort": effort, "split": split, "rows": len(graded_table), "agreement": agreement}
    pd.DataFrame([results_line], columns=RESULTS_COLUMNS).to_csv(RESULTS_PATH, mode="a", header=False, index=False,
                                                                 lineterminator="\n")


def main():
    parser = argparse.ArgumentParser(description="Test the listening grader on the gold answers.")
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--split", choices=["dev", "holdout"], required=True)
    parser.add_argument("--resume", action="store_true")
    arguments = parser.parse_args()
    results_path = get_results_path(arguments.split)
    graded_rows = []

    if arguments.resume and results_path.exists():
        graded_rows = pd.read_csv(results_path).to_dict("records")

    gold_rows = get_gold_rows(arguments.split)
    graded_table = grade_rows(gold_rows, graded_rows, arguments.max_requests)
    graded_table.to_csv(results_path, index=False, lineterminator="\n")

    same_verdict = graded_table["verdict"] == graded_table["gold_verdict"]
    dangerous = (graded_table["gold_verdict"] == "wrong") & (graded_table["verdict"] == "correct")
    agreement = float(same_verdict.mean())
    print("Agreement:", int(same_verdict.sum()), "of", len(graded_table), "- dangerous:", int(dangerous.sum()))
    print(graded_table[~same_verdict][["row_id", "learner_answer", "gold_verdict", "verdict", "reason"]].to_string())

    if len(graded_table) == len(gold_rows):
        add_results_line(graded_table, agreement, arguments.split)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
