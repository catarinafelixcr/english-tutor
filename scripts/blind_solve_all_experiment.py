"""Blind solver, variant "every natural answer" (2026-12-04), on the exercises of scripts/blind_solve_experiment.py.

    python -m scripts.blind_solve_all_experiment                  solve the exercises not solved yet, then the report
    python -m scripts.blind_solve_all_experiment --report-only    only the report, no AI request

The first version asks for ONE best answer (+ others). This variant asks for EVERY natural answer, best first.
Its rule: drop the exercise when a natural answer is not the expected or an accepted one (the sentence is ambiguous).

Same labels (bad = a bad_sentence report on #1-#119), same batches (one skill and level, at most 5, in id order),
so the two versions are measured on the same exercises. The report compares both, on the exercises both solved.
"""

import argparse
import sys
from pathlib import Path

from scripts import blind_solve_experiment as first_version
from tutor import blind_solve, db

DEFAULT_OUTPUT_PATH = Path("eval/experiments/blind_solve_all_2026-12-04.csv")

RESULT_COLUMNS = ["exercise_id", "skill_id", "level", "sentence", "instruction", "expected_answer",
                  "accepted_answers", "trap", "my_label", "natural_answers", "unaccepted_answers", "trap_listed",
                  "expected_listed", "model", "prompt_version"]


def make_result_row(exercise_id, exercise, label, solved_answer, model_returned, prompt_version):
    judgement = blind_solve.judge_natural_answers(exercise, solved_answer.natural_answers)

    return {"exercise_id": exercise_id, "skill_id": exercise.skill_id, "level": exercise.level,
            "sentence": exercise.prompt_text, "instruction": blind_solve.exercises.choose_gap_instruction(exercise),
            "expected_answer": exercise.expected_answer, "accepted_answers": " | ".join(exercise.accepted_answers),
            "trap": exercise.trap or "", "my_label": label,
            "natural_answers": " | ".join(solved_answer.natural_answers),
            "unaccepted_answers": " | ".join(judgement["unaccepted_answers"]),
            "trap_listed": judgement["trap_listed"], "expected_listed": judgement["expected_listed"],
            "model": model_returned, "prompt_version": prompt_version}


def judge_again(both_results, database_path):
    # The saved natural answers judged by the current blind_solve.judge_natural_answers(), with the exercise read
    # from the database. No AI request.
    unaccepted_now = []
    expected_listed_now = []

    for row_index, result_row in both_results.iterrows():
        exercise = db.get_exercise(int(result_row["exercise_id"]), database_path)
        judgement = blind_solve.judge_natural_answers(exercise, result_row["natural_answers"].split(" | "))
        unaccepted_now.append(" | ".join(judgement["unaccepted_answers"]))
        expected_listed_now.append(judgement["expected_listed"])

    both_results["unaccepted_now"] = unaccepted_now
    both_results["expected_listed_now"] = expected_listed_now

    return both_results


def read_both_versions(first_output_path, all_output_path, database_path=db.DEFAULT_DATABASE_PATH):
    # One row per exercise solved by BOTH versions, with one True/False column per drop rule.
    first_results = first_version.read_results(first_output_path)
    all_results = first_version.read_results(all_output_path, RESULT_COLUMNS)

    first_results["rule_a"] = ~first_version.to_true_false(first_results["solved"])
    first_results["rule_a_plus_extras"] = first_results["rule_a"] | (first_results["extra_answers"] != "")
    first_columns = first_results[["exercise_id", "rule_a", "rule_a_plus_extras", "solver_answer",
                                   "solver_other_answers"]]

    both_results = all_results.merge(first_columns, on="exercise_id", how="inner")

    # As run (the judgement saved in the CSV), and judged again with the CURRENT code (contractions: 2026-12-04).
    both_results["rule_all_as_run"] = both_results["unaccepted_answers"] != ""
    both_results = judge_again(both_results, database_path)
    both_results["rule_all"] = both_results["unaccepted_now"] != ""
    both_results["rule_all_or_missing"] = both_results["rule_all"] | ~both_results["expected_listed_now"]
    both_results["rule_a_or_all"] = both_results["rule_a"] | both_results["rule_all"]

    return both_results


RULE_NAMES = {
    "rule_a": "a (first version): its best answer is not accepted",
    "rule_a_plus_extras": "a + extras (first version): also another natural answer not accepted",
    "rule_all_as_run": "all (variant, as asked): a natural answer is not accepted",
    "rule_all": "all + contractions (variant): 'there's' = 'there is'",
    "rule_all_or_missing": "all + contractions + missing: also when no listed answer is accepted",
    "rule_a_or_all": "a or all: both versions together (2 requests per batch)",
}


def print_comparison(both_results):
    print("Exercises solved by both versions: " + str(len(both_results)))

    for rule_column in RULE_NAMES:
        first_version.print_summary(RULE_NAMES[rule_column], blind_solve.summarize_classifier(both_results,
                                                                                              rule_column))

    print("")
    print("Disagreements with my labels (variant all + contractions):")
    disagreements = both_results[both_results["rule_all"] != (both_results["my_label"] == "bad")]

    for row_index, result_row in disagreements.iterrows():
        solver_decision = "keeps"

        if result_row["rule_all"]:
            solver_decision = "drops"

        print("  #" + str(result_row["exercise_id"]) + " [" + result_row["my_label"] + ", variant "
              + solver_decision + "] " + result_row["sentence"] + " | expected: " + result_row["expected_answer"]
              + " | natural: " + result_row["natural_answers"] + " | not accepted: "
              + result_row["unaccepted_now"])


def main(arguments):
    parser = argparse.ArgumentParser(description="The blind solver, variant every natural answer.")
    parser.add_argument("--first-id", type=int, default=1)
    parser.add_argument("--last-id", type=int, default=119)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--first-output", type=Path, default=first_version.DEFAULT_OUTPUT_PATH)
    parser.add_argument("--max-requests", type=int, default=30)
    parser.add_argument("--pause-seconds", type=float, default=first_version.DEFAULT_PAUSE_SECONDS)
    parser.add_argument("--report-only", action="store_true")
    options = parser.parse_args(arguments)

    if not options.report_only:
        labelled_exercises = first_version.read_labelled_exercises(options.first_id, options.last_id,
                                                                   db.DEFAULT_DATABASE_PATH)
        batches = first_version.make_batches(labelled_exercises)
        print(str(len(labelled_exercises)) + " exercises in " + str(len(batches)) + " batches.")
        requests_sent = first_version.solve_batches(batches, options.output, options.max_requests,
                                                    options.pause_seconds, blind_solve.ask_solver_all,
                                                    make_result_row, RESULT_COLUMNS)
        print("Requests sent: " + str(requests_sent))

    print_comparison(read_both_versions(options.first_output, options.output))


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→": print() would crash (UnicodeEncodeError).
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
