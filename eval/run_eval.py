"""Test Gemini, the grader of the app, against the gold file (Step 2, Part 4).

The gold verdict (gold_verdict) is the design label, kept only where both blind judges agree with it
(tutor/judging.py, eval/run_judges.py). Gemini is compared with the gold verdict (the number for "Done when"), and,
for information, with the design label and with each judge.

Run it from the project folder:
    python -m eval.run_eval --no-ai                 no AI request: the comparison with the results already saved
    python -m eval.run_eval --max-requests 40        Gemini grades the rows of the split, then everything is compared
    python -m eval.run_eval --resume                 continue a stopped Gemini run (only the rows without a verdict)
    python -m eval.run_eval --split holdout          the holdout rows (ONCE, at the end, with the final prompt)
    python -m eval.run_eval --make-split    draw the dev / holdout split ONCE, when the gold verdicts are final

Gemini grades each row exactly like the Practice page: the code check first (an exact match is correct with no
request), then the AI grader. Its verdicts go to a results file (eval/gemini_gap_verdicts.csv by default), saved
after EVERY row, so a stopped run loses nothing: --resume continues it. A run without --resume never overwrites a
results file: give a new one with --results.

Each run with Gemini and the gold verdicts adds one line to eval/results.csv (date, eval set, model, prompt version,
effort, split, rows, agreement, kappa). The file goes in git; the Step 8 chart reads it.
About 50 rows = about 50 requests (fewer: exact matches need none; more: a retry can add one).
A Gemini run needs --max-requests (added 2026-12-07): it counts the lines of logs/ai_log.jsonl (every request sent,
retries included) and stops before a row that could go over the cap (one row can use llm.MAX_REQUESTS_PER_BUDGET).
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from tutor import evaluation, grading, llm, prompts
from tutor.schemas import Exercise

EVAL_FOLDER = Path(__file__).resolve().parent
GOLD_PATH = EVAL_FOLDER / "gold_gap.csv"
# Fix the error (2026-12-14): its AI grading is the gap grading of the words where the gap was, so its gold file has
# the same columns (learner_answer = those words; the whole sentence I wrote is in notes).
GOLD_FIX_ERROR_PATH = EVAL_FOLDER / "gold_fix_error.csv"
JUDGE_A_PATH = EVAL_FOLDER / "judges" / "gap_judge_a.csv"
JUDGE_B_PATH = EVAL_FOLDER / "judges" / "gap_judge_b.csv"
DEFAULT_GEMINI_PATH = EVAL_FOLDER / "gemini_gap_verdicts.csv"
RESULTS_PATH = EVAL_FOLDER / "results.csv"

GEMINI_COLUMNS = ["row_id", "gemini_verdict", "gemini_detected_skill", "gemini_mistake_text", "graded_by", "model",
                  "prompt_version", "effort", "time_utc", "error"]
RESULTS_COLUMNS = ["date_utc", "eval_set", "model", "prompt_version", "effort", "split", "rows", "agreement",
                   "kappa", "agreement_2", "kappa_2"]

GRADERS = [("gold", "gold_verdict", "gold_detected_skill"), ("design", "design_verdict", "design_detected_skill"),
           ("judge A", "judge_a_verdict", "judge_a_detected_skill"),
           ("judge B", "judge_b_verdict", "judge_b_detected_skill"),
           ("Gemini", "gemini_verdict", "gemini_detected_skill")]

# Gemini is compared with each of the others; the judges with each other are in eval/run_judges.py.
GEMINI_GRADER = GRADERS[-1]

# Stop a Gemini run after this many rows in a row with a "busy" error.
BUSY_ROWS_BEFORE_STOP = 3


# ---------- reading the files ----------

def read_csv_as_text(csv_path):
    # Every cell as text, empty cells as "": nothing is turned into a number or NaN by surprise.
    return pd.read_csv(csv_path, dtype=str, keep_default_na=False)


def read_gemini_results(gemini_path):
    if not Path(gemini_path).exists():
        return pd.DataFrame(columns=GEMINI_COLUMNS)

    return read_csv_as_text(gemini_path)


def read_judge_results(judge_path):
    # A judge's file (row_id, judge_verdict, judge_detected_skill, ...), or an empty table before the judge ran.
    if not Path(judge_path).exists():
        return pd.DataFrame(columns=["row_id", "judge_verdict", "judge_detected_skill"])

    return read_csv_as_text(judge_path)


def add_judge_columns(eval_table, judge_table, verdict_column, skill_column):
    judge_part = judge_table[["row_id", "judge_verdict", "judge_detected_skill"]].rename(
        columns={"judge_verdict": verdict_column, "judge_detected_skill": skill_column})

    return eval_table.merge(judge_part, on="row_id", how="left")


def build_eval_table(gold_table, judge_a_table, judge_b_table, gemini_table):
    # One row per gold row, with every grader side by side. A missing grader = empty cells.
    eval_table = add_judge_columns(gold_table, judge_a_table, "judge_a_verdict", "judge_a_detected_skill")
    eval_table = add_judge_columns(eval_table, judge_b_table, "judge_b_verdict", "judge_b_detected_skill")
    gemini_part = gemini_table[["row_id", "gemini_verdict", "gemini_detected_skill", "gemini_mistake_text"]]
    eval_table = eval_table.merge(gemini_part, on="row_id", how="left")

    # astype(object): a column with only missing cells is a float column, and pandas will not put "" in it.
    return eval_table.astype(object).fillna("")


def choose_default_split(gold_table):
    # Before the split is drawn, every row is used. After it, the default is "dev": the holdout must be asked for.
    split_values = gold_table["split"].str.strip()

    if (split_values == "").all():
        return "all"

    return "dev"


# ---------- grading one row with Gemini ----------

def make_exercise_from_gold_row(gold_row):
    # The gold row as an Exercise, so the app's own grading code can grade it.
    accepted_text = gold_row["accepted_answers"].strip()

    if accepted_text == "":
        accepted_answers = []
    else:
        accepted_answers = json.loads(accepted_text)

    return Exercise(section="practice", exercise_type="gap", skill_id=gold_row["skill_id"], level=gold_row["level"],
                    prompt_text=gold_row["sentence"], expected_answer=gold_row["expected_answer"],
                    accepted_answers=accepted_answers)


def read_grade_effort():
    # The effort the grader uses, for the results file: AI_REASONING_EFFORT_GRADE, or the general one if missing.
    settings = llm.read_ai_settings()

    return settings["model"], settings["reasoning_effort_by_task"]["grade"]


def grade_gold_row(gold_row, model_asked, effort):
    # Returns one results row (a dict). Like the Practice page: code check first, then the AI.
    # Raises the AI errors that must stop the whole run (daily limit, configuration).
    exercise = make_exercise_from_gold_row(gold_row)
    learner_answer = gold_row["learner_answer"]
    now_text = datetime.now(timezone.utc).isoformat(timespec="seconds")
    result_row = {"row_id": gold_row["row_id"], "gemini_verdict": "", "gemini_detected_skill": "",
                  "gemini_mistake_text": "", "graded_by": "", "model": "", "prompt_version": "", "effort": effort,
                  "time_utc": now_text, "error": ""}

    code_result, matched_answer = grading.check_answer_in_code(learner_answer, exercise)

    if code_result != grading.NO_MATCH:
        result_row["gemini_verdict"] = "correct"
        result_row["graded_by"] = "code"

        # Like Practice: a small letter where a capital is needed is correct + a detected capitalization row.
        if code_result == grading.CAPITALIZATION_SLIP:
            result_row["gemini_detected_skill"] = "capitalization"

        return result_row

    # The same explanation language as the Practice page, so the gold file tests the exact Practice prompt.
    try:
        grade, model_returned, prompt_version = grading.ask_ai_for_grade(gold_row["row_id"], exercise,
                                                                         learner_answer,
                                                                         prompts.DEFAULT_EXPLANATION_LANGUAGE)
    except (llm.AIUnavailableError, llm.AIInvalidAnswerError, llm.AIRequestRejectedError) as error:
        result_row["error"] = type(error).__name__ + ": " + str(error)
        result_row["model"] = model_asked
        return result_row

    detected_skill = ""

    if grade.detected_mistake is not None:
        detected_skill = grade.detected_mistake.skill_id

    result_row["gemini_verdict"] = grade.verdict
    result_row["gemini_detected_skill"] = detected_skill
    result_row["gemini_mistake_text"] = grade.mistake_text or ""
    result_row["graded_by"] = "ai"
    result_row["model"] = model_returned
    result_row["prompt_version"] = prompt_version

    return result_row


def find_rows_to_grade(gold_rows, gemini_table, resume):
    # Without --resume: every row. With --resume: the rows with no Gemini verdict yet (an error is graded again).
    if not resume:
        return gold_rows

    done_row_ids = set(gemini_table.loc[gemini_table["gemini_verdict"] != "", "row_id"])

    return gold_rows[~gold_rows["row_id"].isin(done_row_ids)]


def save_gemini_result(gemini_table, result_row, gemini_path):
    # Replaces the row's old result (if any) and writes the whole file again: nothing is lost if the run stops.
    other_rows = gemini_table[gemini_table["row_id"] != result_row["row_id"]]
    new_table = pd.concat([other_rows, pd.DataFrame([result_row], columns=GEMINI_COLUMNS)], ignore_index=True)
    new_table.to_csv(gemini_path, index=False)

    return new_table


def count_log_lines():
    # Read llm.LOG_PATH at each call (not as a default value), so a test can point it at a temporary log.
    if not llm.LOG_PATH.exists():
        return 0

    with open(llm.LOG_PATH, encoding="utf-8") as log_file:
        return len(log_file.readlines())


def run_gemini(gold_rows, gemini_table, gemini_path, resume, grade_function=grade_gold_row, max_requests=None):
    # Grades the rows one by one. Returns (the new Gemini table, the reason it stopped early or "").
    # max_requests None = no cap (tests only: main() always gives one).
    model_asked, effort = read_grade_effort()
    rows_to_grade = find_rows_to_grade(gold_rows, gemini_table, resume)
    busy_rows_in_a_row = 0
    log_lines_at_start = count_log_lines()

    print("Gemini grades", len(rows_to_grade), "rows (model", model_asked + ", effort", repr(effort) + ")")

    for row_number, (row_index, gold_row) in enumerate(rows_to_grade.iterrows(), start=1):
        requests_used = count_log_lines() - log_lines_at_start

        if max_requests is not None and requests_used + llm.MAX_REQUESTS_PER_BUDGET > max_requests:
            return gemini_table, "the request cap (" + str(requests_used) + " of " + str(max_requests) + " used)"

        try:
            result_row = grade_function(gold_row, model_asked, effort)
        except (llm.AIDailyLimitError, llm.AIConfigurationError) as error:
            return gemini_table, type(error).__name__ + ": " + str(error)

        gemini_table = save_gemini_result(gemini_table, result_row, gemini_path)
        print("  ", row_number, gold_row["row_id"], result_row["gemini_verdict"] or result_row["error"])

        if result_row["error"].startswith("AIUnavailableError"):
            busy_rows_in_a_row = busy_rows_in_a_row + 1
        else:
            busy_rows_in_a_row = 0

        if busy_rows_in_a_row >= BUSY_ROWS_BEFORE_STOP:
            return gemini_table, "the AI was busy " + str(BUSY_ROWS_BEFORE_STOP) + " rows in a row"

    return gemini_table, ""


# ---------- the report ----------

def describe_pair(numbers):
    return (str(numbers["rows"]) + " rows | 3 verdicts: " + evaluation.format_share(numbers["agreement_3"])
            + " (kappa " + evaluation.format_kappa(numbers["kappa_3"]) + ") | partial = wrong: "
            + evaluation.format_share(numbers["agreement_2"]) + " (kappa "
            + evaluation.format_kappa(numbers["kappa_2"]) + ")")


def check_quotes(eval_table):
    # Rows with must_quote: does Gemini's mistake_text contain my exact wrong words? Returns (passed, rows).
    quote_rows = eval_table[(eval_table["must_quote"].str.strip() != "") & (eval_table["gemini_verdict"] != "")]
    quote_rows = quote_rows[quote_rows["gemini_verdict"] != "correct"]
    passed_count = 0

    for row_index, quote_row in quote_rows.iterrows():
        if quote_row["must_quote"].strip().lower() in quote_row["gemini_mistake_text"].lower():
            passed_count = passed_count + 1

    return passed_count, len(quote_rows)


def print_report(eval_table, split_name):
    print()
    print("=== Gold file:", len(eval_table), "rows, split:", split_name, "===")

    for grader_name, verdict_column, skill_column in GRADERS:
        graded_count = int((eval_table[verdict_column].str.strip() != "").sum())
        print("  ", grader_name + ":", graded_count, "rows graded")

    sure_table = evaluation.keep_sure_rows(eval_table)
    gemini_name, gemini_column, gemini_skill_column = GEMINI_GRADER

    for other_name, other_column, other_skill_column in GRADERS[:-1]:
        all_numbers = evaluation.compare_two_graders(eval_table, other_column, gemini_column)
        sure_numbers = evaluation.compare_two_graders(sure_table, other_column, gemini_column)
        skill_numbers = evaluation.compare_detected_skills(eval_table, other_skill_column, gemini_skill_column,
                                                           other_column, gemini_column)

        print()
        print(other_name, "vs", gemini_name)
        print("   all rows:   ", describe_pair(all_numbers))
        print("   sure = yes: ", describe_pair(sure_numbers))
        print("   detected skill:", evaluation.format_share(skill_numbers["agreement"]), "of",
              skill_numbers["rows"], "rows")

    print_details(eval_table, "gold_verdict", "gemini_verdict", "gold", "Gemini")

    passed_count, quote_row_count = check_quotes(eval_table)

    if quote_row_count > 0:
        print()
        print("Gemini quotes my exact words (must_quote):", passed_count, "of", quote_row_count, "rows")


def print_details(eval_table, first_column, second_column, first_name, second_name):
    first_verdicts, second_verdicts = evaluation.keep_rows_graded_by_both(eval_table, first_column, second_column)

    if len(first_verdicts) == 0:
        return

    print()
    print("Confusion matrix:", first_name, "(rows) vs", second_name, "(columns)")
    print(evaluation.make_confusion_matrix(first_verdicts, second_verdicts).to_string())
    print()
    print("Per level:", first_name, "vs", second_name)
    by_level = evaluation.compare_by_level(eval_table, first_column, second_column)

    for row_index, level_row in by_level.iterrows():
        print("  ", level_row["level"], "|", level_row["rows"], "rows |",
              evaluation.format_share(level_row["agreement_3"]), "| kappa",
              evaluation.format_kappa(level_row["kappa_3"]), "| partial = wrong:",
              evaluation.format_share(level_row["agreement_2"]))


def get_eval_set_name(gold_path):
    # "gold_gap.csv" → "gap", "gold_fix_error.csv" → "fix_error".
    return Path(gold_path).stem.removeprefix("gold_")


def get_judge_paths(eval_set_name):
    # The judges ran only on the gap gold file. Another set has none yet (an empty table, like before a judge ran).
    if eval_set_name == "gap":
        return JUDGE_A_PATH, JUDGE_B_PATH

    return (EVAL_FOLDER / "judges" / (eval_set_name + "_judge_a.csv"),
            EVAL_FOLDER / "judges" / (eval_set_name + "_judge_b.csv"))


def make_results_line(eval_table, gemini_table, split_name, eval_set_name="gap"):
    # One line for eval/results.csv: Gemini against the GOLD verdicts. None when there is nothing to compare.
    numbers = evaluation.compare_two_graders(eval_table, "gold_verdict", "gemini_verdict")

    if numbers["rows"] == 0:
        return None

    ai_rows = gemini_table[gemini_table["graded_by"] == "ai"]
    model_names = sorted(set(ai_rows["model"]))
    prompt_versions = sorted(set(ai_rows["prompt_version"]))
    efforts = sorted(set(gemini_table["effort"]))

    return {"date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "eval_set": eval_set_name,
            "model": " / ".join(model_names), "prompt_version": " / ".join(prompt_versions),
            "effort": " / ".join(efforts), "split": split_name, "rows": numbers["rows"],
            "agreement": numbers["agreement_3"], "kappa": numbers["kappa_3"], "agreement_2": numbers["agreement_2"],
            "kappa_2": numbers["kappa_2"]}


def append_results_line(results_line, results_path=RESULTS_PATH):
    write_header = not Path(results_path).exists()
    pd.DataFrame([results_line], columns=RESULTS_COLUMNS).to_csv(results_path, mode="a", header=write_header,
                                                                 index=False)


# ---------- the split ----------

def make_split_in_gold_file(gold_path=GOLD_PATH):
    # Draws the dev / holdout split ONCE and writes it in the gold file. Refused if any row already has a split.
    gold_table = read_csv_as_text(gold_path)

    if (gold_table["split"].str.strip() != "").any():
        print("The gold file already has a split. It is drawn only once (PLAN.md): nothing changed.")
        return False

    gold_table["split"] = evaluation.make_holdout_split(gold_table)
    gold_table.to_csv(gold_path, index=False)
    print("Split written:", int((gold_table["split"] == "dev").sum()), "dev,",
          int((gold_table["split"] == "holdout").sum()), "holdout")

    return True


# ---------- main ----------

def main():
    parser = argparse.ArgumentParser(description="Test Gemini against the gold verdicts of the gold file.")
    parser.add_argument("--no-ai", action="store_true", help="no AI request: use the results already saved")
    parser.add_argument("--resume", action="store_true", help="continue a Gemini run (rows without a verdict)")
    parser.add_argument("--split", choices=["all", "dev", "holdout"], help="default: all before the split, then dev")
    parser.add_argument("--gold", default=str(GOLD_PATH), help="the gold file (default: gold_gap.csv)")
    parser.add_argument("--results", default=None, help="the Gemini results file")
    parser.add_argument("--make-split", action="store_true", help="draw the dev / holdout split once, then stop")
    parser.add_argument("--max-requests", type=int, help="a Gemini run: the most requests it may send (required)")
    arguments = parser.parse_args()

    if arguments.make_split:
        try:
            make_split_in_gold_file()
        except ValueError as error:
            print("No split:", error)
        return

    gold_path = Path(arguments.gold)
    eval_set_name = get_eval_set_name(gold_path)
    gold_table = read_csv_as_text(gold_path)
    split_name = arguments.split or choose_default_split(gold_table)
    gold_rows = evaluation.keep_split(gold_table, split_name)

    if len(gold_rows) == 0:
        print("No row in the split", repr(split_name) + ". Draw the split first, or use --split all.")
        return

    gemini_path = DEFAULT_GEMINI_PATH

    if arguments.results is not None:
        gemini_path = Path(arguments.results)
    elif eval_set_name != "gap":
        gemini_path = EVAL_FOLDER / ("gemini_" + eval_set_name + "_verdicts.csv")

    gemini_table = read_gemini_results(gemini_path)

    if not arguments.no_ai:
        if arguments.max_requests is None:
            print("A Gemini run needs --max-requests (the most requests it may send). Nothing was graded.")
            return

        if gemini_path.exists() and not arguments.resume:
            print("The results file", gemini_path, "already exists. Use --resume to continue it, or --results with",
                  "a new file name. Nothing was graded.")
            return

        gemini_table, stop_reason = run_gemini(gold_rows, gemini_table, gemini_path, arguments.resume,
                                               grade_gold_row, arguments.max_requests)

        if stop_reason:
            print("Stopped early:", stop_reason, "| run again with --resume to continue.")

    judge_a_path, judge_b_path = get_judge_paths(eval_set_name)
    eval_table = build_eval_table(gold_rows, read_judge_results(judge_a_path), read_judge_results(judge_b_path),
                                  gemini_table)
    print_report(eval_table, split_name)

    if arguments.no_ai:
        return

    results_line = make_results_line(eval_table, gemini_table, split_name, eval_set_name)

    if results_line is None:
        print("Not added to results.csv: no row has both a gold verdict and Gemini's.")
        return

    append_results_line(results_line)
    print("Added to", RESULTS_PATH.name + ".")


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→": print() would crash (UnicodeEncodeError).
    sys.stdout.reconfigure(encoding="utf-8")
    main()
