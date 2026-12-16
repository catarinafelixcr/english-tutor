"""Test the Writing check with real Gemini on the 20 gold texts (Step 4). Nothing is saved in the database.

    python -m eval.run_writing_eval --max-requests 40
    python -m eval.run_writing_eval --max-requests 30 --resume      only the texts without a result

The gold labels (eval/gold_writing.json) are Claude's design: each text was written with these mistakes on purpose.
About one request per text. The answers go to eval/gemini_writing_results.json after EVERY text, so a stopped run loses
nothing. A complete run adds one line to eval/results.csv (agreement = texts with every mistake found and none
invented).
"""

import argparse
import json
import sys
from datetime import datetime, timezone

import pandas as pd

from eval.run_eval import EVAL_FOLDER, RESULTS_COLUMNS, RESULTS_PATH
from scripts.refill_stock import count_log_lines
from tutor import llm, prompts, writing, writing_eval

GOLD_WRITING_PATH = EVAL_FOLDER / "gold_writing.json"
WRITING_RESULTS_PATH = EVAL_FOLDER / "gemini_writing_results.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def check_one_text(gold_row):
    check, placed_mistakes, model, prompt_version = writing.ask_ai_for_check(
        gold_row["text"], "", gold_row["level"], prompts.DEFAULT_EXPLANATION_LANGUAGE)
    placed_mistakes = writing.fix_the_tags(gold_row["text"], placed_mistakes)
    natural_tips = writing.keep_good_tips(gold_row["text"], check.natural_tips, placed_mistakes)

    saved_mistakes = []
    saved_tips = []

    for placed_mistake in placed_mistakes:
        saved_mistakes.append(placed_mistake.mistake.model_dump())

    for natural_tip in natural_tips:
        saved_tips.append(natural_tip.model_dump())

    good_point = writing.choose_good_point(gold_row["text"], check, placed_mistakes)

    return {"model": model, "prompt_version": prompt_version,
            "score": writing_eval.score_text(gold_row, placed_mistakes), "mistakes": saved_mistakes,
            "natural_tips": saved_tips, "natural_text": check.natural_text, "good_point": good_point}


def add_results_line(results, summary):
    last_result = list(results.values())[-1]
    effort = llm.settings_for_task(llm.read_ai_settings(), "grade")["reasoning_effort"]
    results_line = {"date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "eval_set": "writing",
                    "model": last_result["model"], "prompt_version": last_result["prompt_version"], "effort": effort,
                    "split": "all", "rows": summary["texts"],
                    "agreement": summary["right_texts"] / summary["texts"]}
    pd.DataFrame([results_line], columns=RESULTS_COLUMNS).to_csv(RESULTS_PATH, mode="a", header=False, index=False,
                                                                 lineterminator="\n")


def main():
    parser = argparse.ArgumentParser(description="Test the Writing check on the gold texts.")
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--resume", action="store_true")
    arguments = parser.parse_args()
    results = {}

    if arguments.resume and WRITING_RESULTS_PATH.exists():
        results = read_json(WRITING_RESULTS_PATH)

    gold_rows = read_json(GOLD_WRITING_PATH)
    log_lines_at_start = count_log_lines()

    for gold_row in gold_rows:
        if gold_row["row_id"] in results:
            continue

        requests_used = count_log_lines() - log_lines_at_start

        if requests_used + llm.MAX_REQUESTS_PER_BUDGET > arguments.max_requests:
            print("Stopped: the request cap")
            break

        try:
            results[gold_row["row_id"]] = check_one_text(gold_row)
        except llm.AIError as error:
            print(gold_row["row_id"], type(error).__name__, error)
            continue

        write_json(WRITING_RESULTS_PATH, results)
        print(gold_row["row_id"], results[gold_row["row_id"]]["score"])

    scores = []

    for result in results.values():
        scores.append(result["score"])

    summary = writing_eval.summarize_scores(scores)
    print("Requests used:", count_log_lines() - log_lines_at_start)
    print(summary)

    if len(results) == len(gold_rows):
        add_results_line(results, summary)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
