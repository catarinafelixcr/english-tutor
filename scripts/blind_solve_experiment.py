"""Experiment step 2 (2026-12-03): the blind solver on exercises I already labelled by hand.

    python -m scripts.blind_solve_experiment                  solve the exercises not solved yet, then the report
    python -m scripts.blind_solve_experiment --report-only    only the report, no AI request

Label: "bad" = the exercise has a bad_sentence report (my hand check of 2026-12-03), "good" = it has none.
One request per batch: the exercises of one skill and level, at most 5, in id order (like a real batch).
The results file is written after every request, so a stop (busy AI, request cap) loses nothing: run again.
"""

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

from tutor import blind_solve, db, llm

DEFAULT_OUTPUT_PATH = Path("eval/experiments/blind_solve_2026-12-03.csv")
BATCH_SIZE = 5
BUSY_STOPS_IN_A_ROW = 3

# Lite allows 15 requests a minute: without a pause, the first run of 2026-12-03 got 4 "busy" answers in a row.
DEFAULT_PAUSE_SECONDS = 5

RESULT_COLUMNS = ["exercise_id", "skill_id", "level", "sentence", "instruction", "expected_answer",
                  "accepted_answers", "trap", "my_label", "solver_answer", "solver_other_answers", "solved",
                  "answer_is_trap", "extra_answers", "trap_also_right", "model", "prompt_version"]

LABEL_SQL = """
SELECT exercises.id,
       EXISTS (SELECT 1 FROM problem_reports
               WHERE problem_reports.exercise_id = exercises.id AND problem_reports.kind = 'bad_sentence') AS is_bad
FROM exercises
WHERE exercises.section = 'practice' AND exercises.exercise_type = 'gap' AND exercises.id BETWEEN ? AND ?
ORDER BY exercises.id
"""


def read_labelled_exercises(first_id, last_id, database_path):
    # A list of (exercise id, Exercise, label).
    with db.connect(database_path) as connection:
        label_rows = connection.execute(LABEL_SQL, (first_id, last_id)).fetchall()

    labelled_exercises = []

    for exercise_id, is_bad in label_rows:
        label = "good"

        if is_bad:
            label = "bad"

        labelled_exercises.append((exercise_id, db.get_exercise(exercise_id, database_path), label))

    return labelled_exercises


def make_batches(labelled_exercises):
    # Groups of at most 5 exercises of the same skill and level, in id order.
    groups = {}

    for labelled_exercise in labelled_exercises:
        exercise = labelled_exercise[1]
        group_key = (exercise.skill_id, exercise.level)
        groups.setdefault(group_key, []).append(labelled_exercise)

    batches = []

    for group_key in sorted(groups):
        group = groups[group_key]

        for start in range(0, len(group), BATCH_SIZE):
            batches.append(group[start:start + BATCH_SIZE])

    return batches


def read_results(output_path, result_columns=RESULT_COLUMNS):
    if not output_path.exists():
        return pd.DataFrame(columns=result_columns)

    return pd.read_csv(output_path, keep_default_na=False)


def make_result_row(exercise_id, exercise, label, solved_answer, model_returned, prompt_version):
    judgement = blind_solve.judge_solved_answer(exercise, solved_answer)

    return {"exercise_id": exercise_id, "skill_id": exercise.skill_id, "level": exercise.level,
            "sentence": exercise.prompt_text, "instruction": blind_solve.exercises.choose_gap_instruction(exercise),
            "expected_answer": exercise.expected_answer, "accepted_answers": " | ".join(exercise.accepted_answers),
            "trap": exercise.trap or "", "my_label": label, "solver_answer": solved_answer.answer,
            "solver_other_answers": " | ".join(solved_answer.other_answers), "solved": judgement["solved"],
            "answer_is_trap": judgement["answer_is_trap"], "extra_answers": " | ".join(judgement["extra_answers"]),
            "trap_also_right": judgement["trap_also_right"], "model": model_returned,
            "prompt_version": prompt_version}


def solve_batches(batches, output_path, max_requests, pause_seconds, ask_function=blind_solve.ask_solver,
                  make_row_function=make_result_row, result_columns=RESULT_COLUMNS):
    # Returns the number of requests sent. ask_function, make_row_function and result_columns: the solver variant
    # (scripts/blind_solve_all_experiment.py passes its own).
    results = read_results(output_path, result_columns)
    solved_ids = set(results["exercise_id"].astype(int))
    requests_sent = 0
    busy_in_a_row = 0

    for batch in batches:
        batch_ids = []
        exercise_list = []

        for labelled_exercise in batch:
            batch_ids.append(labelled_exercise[0])
            exercise_list.append(labelled_exercise[1])

        if set(batch_ids) <= solved_ids:
            continue

        if requests_sent >= max_requests:
            print("Stopped: the request cap (" + str(max_requests) + ") is reached. Run again later.")
            break

        if requests_sent > 0:
            time.sleep(pause_seconds)

        budget = llm.make_normal_budget()

        try:
            solved_answers, model_returned, prompt_version = ask_function(exercise_list, budget)
        except (llm.AIDailyLimitError, llm.AIConfigurationError, llm.AIRequestRejectedError) as error:
            requests_sent = requests_sent + llm.MAX_REQUESTS_PER_BUDGET - budget.requests_left
            print("Stopped: " + str(error))
            break
        except llm.AIError as error:
            requests_sent = requests_sent + llm.MAX_REQUESTS_PER_BUDGET - budget.requests_left
            busy_in_a_row = busy_in_a_row + 1
            print("Batch " + str(batch_ids) + " not solved: " + str(error))

            if busy_in_a_row >= BUSY_STOPS_IN_A_ROW:
                print("Stopped: " + str(BUSY_STOPS_IN_A_ROW) + " batches in a row failed. Run again later.")
                break

            continue

        requests_sent = requests_sent + llm.MAX_REQUESTS_PER_BUDGET - budget.requests_left
        busy_in_a_row = 0
        new_rows = []

        for labelled_exercise, solved_answer in zip(batch, solved_answers):
            exercise_id, exercise, label = labelled_exercise
            new_rows.append(make_row_function(exercise_id, exercise, label, solved_answer, model_returned,
                                              prompt_version))

        results = pd.concat([results, pd.DataFrame(new_rows, columns=result_columns)], ignore_index=True)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        results.to_csv(output_path, index=False)
        print("Solved " + str(batch_ids) + " (requests so far: " + str(requests_sent) + ")")

    return requests_sent


def to_true_false(column):
    return column.astype(str).str.lower() == "true"


def format_share(share):
    if share is None:
        return "-"

    return str(round(share * 100)) + "%"


def print_summary(rule_name, summary):
    print("")
    print(rule_name)
    print("  bad dropped " + str(summary["bad_dropped"]) + " | bad kept " + str(summary["bad_kept"])
          + " | good dropped " + str(summary["good_dropped"]) + " | good kept " + str(summary["good_kept"]))
    print("  caught " + format_share(summary["caught"]) + " of the bad | false drops "
          + format_share(summary["false_drops"]) + " of the good | precision " + format_share(summary["precision"]))
    print("  bad rate " + format_share(summary["bad_rate_before"]) + " before -> "
          + format_share(summary["bad_rate_after"]) + " after")


def print_report(output_path):
    results = read_results(output_path)

    if len(results) == 0:
        print("No results yet.")
        return

    results["solved"] = to_true_false(results["solved"])
    results["answer_is_trap"] = to_true_false(results["answer_is_trap"])
    results["trap_also_right"] = to_true_false(results["trap_also_right"])
    results["rule_a"] = ~results["solved"]
    results["rule_a_plus_extras"] = results["rule_a"] | (results["extra_answers"] != "")

    print("Exercises solved: " + str(len(results)))
    print_summary("Rule a (drop when the best answer is not accepted):",
                  blind_solve.summarize_classifier(results, "rule_a"))
    print_summary("Rule a + extras (also drop when another natural answer is not accepted):",
                  blind_solve.summarize_classifier(results, "rule_a_plus_extras"))

    print("")
    print("Disagreements with my labels (rule a):")
    disagreements = results[results["rule_a"] != (results["my_label"] == "bad")]

    for row_index, result_row in disagreements.iterrows():
        solver_decision = "keeps"

        if result_row["rule_a"]:
            solver_decision = "drops"

        print("  #" + str(result_row["exercise_id"]) + " [" + result_row["my_label"] + ", solver " + solver_decision
              + "] " + result_row["sentence"] + " | expected: " + result_row["expected_answer"] + " | solver: "
              + result_row["solver_answer"] + " / others: " + result_row["solver_other_answers"])

    print("")
    print("Trap signals (the solver's answer is the trap, or it lists the trap as also right):")
    trap_rows = results[results["answer_is_trap"] | results["trap_also_right"]]

    for row_index, result_row in trap_rows.iterrows():
        print("  #" + str(result_row["exercise_id"]) + " trap: " + result_row["trap"] + " | solver: "
              + result_row["solver_answer"] + " / " + result_row["solver_other_answers"])


def main(arguments):
    parser = argparse.ArgumentParser(description="The blind solver on exercises labelled by hand.")
    parser.add_argument("--first-id", type=int, default=1)
    parser.add_argument("--last-id", type=int, default=119)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--max-requests", type=int, default=28)
    parser.add_argument("--pause-seconds", type=float, default=DEFAULT_PAUSE_SECONDS)
    parser.add_argument("--report-only", action="store_true")
    options = parser.parse_args(arguments)

    if not options.report_only:
        labelled_exercises = read_labelled_exercises(options.first_id, options.last_id, db.DEFAULT_DATABASE_PATH)
        batches = make_batches(labelled_exercises)
        print(str(len(labelled_exercises)) + " exercises in " + str(len(batches)) + " batches.")
        requests_sent = solve_batches(batches, options.output, options.max_requests, options.pause_seconds)
        print("Requests sent: " + str(requests_sent))

    print_report(options.output)


if __name__ == "__main__":
    main(sys.argv[1:])
