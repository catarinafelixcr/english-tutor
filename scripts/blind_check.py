"""The blind hand check of an experiment (my rule, 2026-12-04, PLAN.md "Rules for every experiment").

    python -m scripts.blind_check prepare eval/experiments/time_words_2026-12-04.csv
    (label every row of the ..._blind.csv file: hand_verdict = good or bad, and a short hand_reason)
    python -m scripts.blind_check reveal eval/experiments/time_words_2026-12-04.csv

prepare: takes the SAVED sentences of the results file (all arms), shuffles them, and writes two files next to it:
  - ..._blind.csv: blind_id, the sentence, the expected and accepted answers, the hint, and two empty columns.
    No arm, no batch, no exercise id: nothing that tells which arm made a sentence.
  - ..._key.csv: blind_id → the row of the results file. Not opened until the labels are finished.
reveal: refuses to run while a label is missing; then writes the labels into the results file and prints the count
per arm. The person who labels must not open the results file or the key file before reveal.
"""

import random
import sys
from pathlib import Path

import pandas as pd

BLIND_COLUMNS = ["blind_id", "sentence", "expected_answer", "accepted_answers", "hint", "hand_verdict",
                 "hand_reason"]
HAND_VERDICTS = ["good", "bad"]


class BlindCheckError(Exception):
    """The blind check cannot go on (a file already labelled, or a missing label)."""


def get_blind_path(results_path):
    results_path = Path(results_path)

    return results_path.with_name(results_path.stem + "_blind.csv")


def get_key_path(results_path):
    results_path = Path(results_path)

    return results_path.with_name(results_path.stem + "_key.csv")


def read_results(results_path):
    results = pd.read_csv(results_path, dtype=str, keep_default_na=False)

    return results


def prepare(results_path, seed=None):
    # Writes the blind file and the key file. Returns the number of sentences to label.
    blind_path = get_blind_path(results_path)

    if blind_path.exists():
        raise BlindCheckError(str(blind_path) + " already exists: it may have labels. Delete it by hand first.")

    results = read_results(results_path)
    saved_row_numbers = list(results.index[results["status"] == "saved"])

    random_generator = random.Random(seed)
    random_generator.shuffle(saved_row_numbers)

    blind_rows = []
    key_rows = []

    for position, row_number in enumerate(saved_row_numbers):
        blind_id = position + 1
        result_row = results.loc[row_number]
        blind_rows.append({"blind_id": blind_id, "sentence": result_row["sentence"],
                           "expected_answer": result_row["expected_answer"],
                           "accepted_answers": result_row["accepted_answers"], "hint": result_row["hint"],
                           "hand_verdict": "", "hand_reason": ""})
        key_rows.append({"blind_id": blind_id, "row_number": row_number})

    pd.DataFrame(blind_rows, columns=BLIND_COLUMNS).to_csv(blind_path, index=False, encoding="utf-8")
    pd.DataFrame(key_rows, columns=["blind_id", "row_number"]).to_csv(get_key_path(results_path), index=False,
                                                                      encoding="utf-8")

    return len(blind_rows)


def check_labels(blind_table):
    missing_ids = []

    for blind_row in blind_table.to_dict("records"):
        if blind_row["hand_verdict"].strip().lower() not in HAND_VERDICTS:
            missing_ids.append(blind_row["blind_id"])

    if len(missing_ids) > 0:
        raise BlindCheckError("No good / bad label yet for blind ids: " + ", ".join(missing_ids))


def count_per_arm(results):
    # One row per arm: saved sentences, bad, good, bad rate (of the saved ones).
    saved_results = results[results["status"] == "saved"]
    summary_rows = []

    for arm, arm_rows in saved_results.groupby("arm"):
        bad_count = int((arm_rows["hand_verdict"] == "bad").sum())
        summary_rows.append({"arm": arm, "saved": len(arm_rows), "bad": bad_count,
                             "good": len(arm_rows) - bad_count, "bad_rate": bad_count / len(arm_rows)})

    return pd.DataFrame(summary_rows, columns=["arm", "saved", "bad", "good", "bad_rate"])


def reveal(results_path):
    # Writes the labels into the results file and returns the count per arm.
    blind_table = pd.read_csv(get_blind_path(results_path), dtype=str, keep_default_na=False)
    check_labels(blind_table)

    key_table = pd.read_csv(get_key_path(results_path), dtype=str, keep_default_na=False)
    row_number_by_blind_id = dict(zip(key_table["blind_id"], key_table["row_number"]))
    results = read_results(results_path)

    for blind_row in blind_table.to_dict("records"):
        row_number = int(row_number_by_blind_id[blind_row["blind_id"]])
        results.loc[row_number, "hand_verdict"] = blind_row["hand_verdict"].strip().lower()
        results.loc[row_number, "hand_reason"] = blind_row["hand_reason"]

    results.to_csv(results_path, index=False, encoding="utf-8")

    return count_per_arm(results)


def main(arguments):
    if len(arguments) != 2 or arguments[0] not in ["prepare", "reveal"]:
        print(__doc__)
        return

    command, results_path = arguments

    if command == "prepare":
        sentence_count = prepare(Path(results_path))
        print(sentence_count, "sentences to label in", get_blind_path(results_path))
        return

    print(reveal(Path(results_path)).to_string(index=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
