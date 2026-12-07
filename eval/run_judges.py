"""The two blind judges of the gold file (Step 2, Part 4, built 2026-12-05). The logic is in tutor/judging.py.

Run it from the project folder, one step at a time:
    python -m eval.run_judges prepare                     no request: the blind input file for judge A
    python -m eval.run_judges check-a                     no request: checks judge A's answers
    python -m eval.run_judges judge-b --max-requests 60   judge B (Groq, JUDGE_AI_* in .env): one request per row
    python -m eval.run_judges judge-b --max-requests 60 --resume    continue a stopped judge B run
    python -m eval.run_judges compare                     no request: agreement numbers and the rows to replace
    python -m eval.run_judges finalize                    no request: writes gold_verdict where the labels agree

Since 2026-12-07 there is no Groq key: compare and finalize use the design label and judge A only, and use judge B
again as soon as eval/judges/gap_judge_b.csv exists.
Judge A is Claude in a fresh context (a subagent): it reads ONLY eval/judges/gap_judge_a_input.md and
eval/judges/judge_a_instructions.md, and writes eval/judges/gap_judge_a.csv. Neither judge sees the design label.
Judge B is a model of another family (Groq), through tutor/llm.py with its own settings (JUDGE_AI_* in .env): the
same log, retries and budgets as Gemini, and its own daily counter (the counter counts by model).
The cap counts the lines of logs/ai_log.jsonl (every request sent, retries included) and stops before a row that
could go over it (one row can use up to llm.MAX_REQUESTS_PER_BUDGET requests).
"""

import argparse
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from tutor import evaluation, judging, llm

EVAL_FOLDER = Path(__file__).resolve().parent
JUDGES_FOLDER = EVAL_FOLDER / "judges"
GOLD_PATH = EVAL_FOLDER / "gold_gap.csv"
JUDGE_A_INPUT_PATH = JUDGES_FOLDER / "gap_judge_a_input.md"
JUDGE_A_PATH = JUDGES_FOLDER / "gap_judge_a.csv"
JUDGE_B_PATH = JUDGES_FOLDER / "gap_judge_b.csv"
COMPARISON_PATH = JUDGES_FOLDER / "gap_comparison.md"

BUSY_ROWS_BEFORE_STOP = 3

# Groq's free plan allows about 30 requests a minute: a short pause keeps the run far under it.
PAUSE_SECONDS = 3


# ---------- files ----------

def read_csv_as_text(csv_path):
    return pd.read_csv(csv_path, dtype=str, keep_default_na=False)


def read_judge_table(judge_path, columns=judging.JUDGE_COLUMNS):
    if not Path(judge_path).exists():
        return judging.make_empty_judge_table(columns)

    return read_csv_as_text(judge_path)


def count_log_lines():
    # Read llm.LOG_PATH at each call (not as a default value), so a test can point it at a temporary log.
    log_path = llm.LOG_PATH

    if not log_path.exists():
        return 0

    with open(log_path, encoding="utf-8") as log_file:
        return len(log_file.readlines())


# ---------- prepare: the blind input of judge A ----------

def prepare(gold_path=GOLD_PATH, input_path=JUDGE_A_INPUT_PATH):
    gold_table = read_csv_as_text(gold_path)
    Path(input_path).parent.mkdir(parents=True, exist_ok=True)
    Path(input_path).write_text(judging.make_judge_a_input(gold_table), encoding="utf-8")
    print("Written:", input_path, "(" + str(len(gold_table)) + " rows, no design label)")


# ---------- check-a: judge A's answers ----------

def check_judge_a(gold_path=GOLD_PATH, judge_a_path=JUDGE_A_PATH):
    if not Path(judge_a_path).exists():
        print("No answers from judge A yet:", judge_a_path)
        return False

    problems = judging.check_judge_table(read_csv_as_text(gold_path), read_csv_as_text(judge_a_path))

    if len(problems) == 0:
        print("Judge A: every row has one valid answer.")
        return True

    print("Judge A has", len(problems), "problems:")

    for problem in problems:
        print("  ", problem)

    return False


# ---------- judge-b: Groq, one row per request ----------

def save_judge_b_row(judge_b_table, result_row, judge_b_path):
    # Replaces the row's old result (if any) and writes the whole file again: nothing is lost if the run stops.
    other_rows = judge_b_table[judge_b_table["row_id"] != result_row["row_id"]]
    new_table = pd.concat([other_rows, pd.DataFrame([result_row], columns=judging.JUDGE_B_COLUMNS)],
                          ignore_index=True)
    new_table.to_csv(judge_b_path, index=False)

    return new_table


def find_rows_for_judge_b(gold_table, judge_b_table, resume):
    if not resume:
        return gold_table

    done_row_ids = set(judge_b_table.loc[judge_b_table["judge_verdict"] != "", "row_id"])

    return gold_table[~gold_table["row_id"].isin(done_row_ids)]


def judge_one_row(gold_row, settings):
    # Returns one result row (a dict). An error that only concerns this row is written in the row, not raised.
    result_row = {"row_id": gold_row["row_id"], "judge_verdict": "", "judge_detected_skill": "", "reason": "",
                  "model": settings["model"], "prompt_version": "",
                  "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "error": ""}

    try:
        judge_verdict, model_returned, prompt_version = judging.ask_judge_b(gold_row, settings)
    except (llm.AIUnavailableError, llm.AIInvalidAnswerError) as error:
        result_row["error"] = type(error).__name__ + ": " + str(error)
        return result_row

    result_row["judge_verdict"] = judge_verdict.verdict
    result_row["judge_detected_skill"] = judge_verdict.detected_skill_id
    result_row["reason"] = judge_verdict.reason
    result_row["model"] = model_returned
    result_row["prompt_version"] = prompt_version

    return result_row


def run_judge_b(max_requests, resume, gold_path=GOLD_PATH, judge_b_path=JUDGE_B_PATH, settings=None):
    # Returns the reason it stopped ("" = every row was judged). A refused request (the schema, the key, the
    # model) stops at once: retrying would never fix it.
    if settings is None:
        settings = llm.read_ai_settings(llm.JUDGE_SETTINGS_PREFIX)

    gold_table = read_csv_as_text(gold_path)
    judge_b_table = read_judge_table(judge_b_path, judging.JUDGE_B_COLUMNS)

    if Path(judge_b_path).exists() and not resume:
        return "the file " + str(judge_b_path) + " already exists: use --resume, or move it away"

    Path(judge_b_path).parent.mkdir(parents=True, exist_ok=True)
    rows_to_judge = find_rows_for_judge_b(gold_table, judge_b_table, resume)
    log_lines_at_start = count_log_lines()
    busy_rows_in_a_row = 0

    print("Judge B (" + settings["model"] + ") judges", len(rows_to_judge), "rows, at most", max_requests, "requests")

    for row_number, (row_index, gold_row) in enumerate(rows_to_judge.iterrows(), start=1):
        requests_used = count_log_lines() - log_lines_at_start

        if requests_used + llm.MAX_REQUESTS_PER_BUDGET > max_requests:
            return "the request cap (" + str(requests_used) + " of " + str(max_requests) + " used)"

        try:
            result_row = judge_one_row(gold_row, settings)
        except (llm.AIDailyLimitError, llm.AIConfigurationError, llm.AIRequestRejectedError) as error:
            return type(error).__name__ + ": " + str(error)

        judge_b_table = save_judge_b_row(judge_b_table, result_row, judge_b_path)
        print("  ", row_number, gold_row["row_id"], result_row["judge_verdict"] or result_row["error"])

        if result_row["error"] != "":
            busy_rows_in_a_row = busy_rows_in_a_row + 1
        else:
            busy_rows_in_a_row = 0

        if busy_rows_in_a_row >= BUSY_ROWS_BEFORE_STOP:
            return str(BUSY_ROWS_BEFORE_STOP) + " rows in a row with an error"

        time.sleep(PAUSE_SECONDS)

    return ""


# ---------- compare and finalize ----------

def describe_pair(numbers):
    return (numbers["first"] + " vs " + numbers["second"] + ": " + str(numbers["rows"]) + " rows | 3 verdicts "
            + evaluation.format_share(numbers["agreement_3"]) + " (kappa " + evaluation.format_kappa(numbers["kappa_3"])
            + ") | partial = wrong " + evaluation.format_share(numbers["agreement_2"]) + " (kappa "
            + evaluation.format_kappa(numbers["kappa_2"]) + ") | detected skill "
            + evaluation.format_share(numbers["detected_skill_agreement"]))


def make_comparison_report(comparison, label_sources):
    source_names = []

    for source_name, verdict_column, skill_column in label_sources:
        source_names.append(source_name)

    report_lines = ["# The judges of the gold file: comparison", "",
                    "Written by `python -m eval.run_judges compare`. Do not edit by hand.", "",
                    "Labels compared: " + ", ".join(source_names) + ".", "", "## Agreement", ""]

    for numbers in judging.compare_label_sources(comparison, label_sources):
        report_lines.append("- " + describe_pair(numbers))

    rows_to_replace = judging.find_rows_to_replace(comparison, label_sources)
    report_lines = report_lines + ["", "## Rows to replace (" + str(len(rows_to_replace)) + ")", "",
                                   "Every label must agree on the verdict and the detected skill; every other row "
                                   "is replaced (your rule, 2026-12-05).", "",
                                   "| row | skill | " + " | ".join(source_names) + " |",
                                   "| --- | --- |" + " --- |" * len(source_names)]

    for row_index, comparison_row in comparison.iterrows():
        if comparison_row["row_id"] not in rows_to_replace:
            continue

        cells = [comparison_row["row_id"], comparison_row["skill_id"]]

        for source_name, verdict_column, skill_column in label_sources:
            detected_skill = judging.clean_detected_skill(comparison_row[skill_column])
            cells.append((comparison_row[verdict_column] or "-") + " / " + detected_skill)

        report_lines.append("| " + " | ".join(cells) + " |")

    return "\n".join(report_lines) + "\n"


def load_comparison(gold_path=GOLD_PATH):
    # Returns the comparison table and the label sources to use (judge B only when it ran).
    # The judge paths are read at each call (not as default values), so a test can change them.
    judge_b_table = read_judge_table(JUDGE_B_PATH, judging.JUDGE_B_COLUMNS)
    comparison = judging.build_comparison_table(read_csv_as_text(gold_path), read_judge_table(JUDGE_A_PATH),
                                                judge_b_table)

    return comparison, judging.choose_label_sources(judge_b_table)


def compare(comparison_path=COMPARISON_PATH):
    comparison, label_sources = load_comparison()
    report_text = make_comparison_report(comparison, label_sources)
    Path(comparison_path).write_text(report_text, encoding="utf-8")
    print(report_text)


def finalize(gold_path=GOLD_PATH):
    # Refused while a judge in use has not answered every row: a missing answer is not an agreement.
    gold_table = read_csv_as_text(gold_path)
    comparison, label_sources = load_comparison(gold_path)

    for source_name, verdict_column, skill_column in label_sources:
        if (comparison[verdict_column] == "").any():
            print("Not finalized:", source_name, "is missing on some rows.")
            return False

    new_table = judging.apply_gold_verdicts(gold_table, comparison, label_sources)
    new_table.to_csv(gold_path, index=False)
    kept_count = int((new_table["gold_verdict"] != "").sum())
    print("Gold verdicts written:", kept_count, "rows kept,", len(new_table) - kept_count, "rows to replace.")

    return True


# ---------- main ----------

def main():
    parser = argparse.ArgumentParser(description="The two blind judges of the gold file.")
    parser.add_argument("step", choices=["prepare", "check-a", "judge-b", "compare", "finalize"])
    parser.add_argument("--max-requests", type=int, help="judge-b only: the most requests this run may send")
    parser.add_argument("--resume", action="store_true", help="judge-b only: only the rows with no verdict yet")
    arguments = parser.parse_args()

    if arguments.step == "prepare":
        prepare()
    elif arguments.step == "check-a":
        check_judge_a()
    elif arguments.step == "judge-b":
        if arguments.max_requests is None:
            print("judge-b needs --max-requests (the most requests this run may send).")
            return

        stop_reason = run_judge_b(arguments.max_requests, arguments.resume)
        print("Stopped:", stop_reason or "every row was judged")
    elif arguments.step == "compare":
        compare()
    elif arguments.step == "finalize":
        finalize()


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→".
    sys.stdout.reconfigure(encoding="utf-8")
    main()
