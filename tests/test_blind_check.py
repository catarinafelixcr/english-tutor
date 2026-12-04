"""The blind hand check (scripts/blind_check.py): no arm in the blind file, and no reveal before every label."""

import pandas as pd
import pytest

from scripts import blind_check


def write_results(folder):
    results_path = folder / "experiment.csv"
    results = pd.DataFrame([
        {"arm": "rule", "batch_number": "1", "status": "saved", "exercise_id": "10", "sentence": "A ___.",
         "expected_answer": "a", "accepted_answers": "[]", "hint": "h", "hand_verdict": "", "hand_reason": ""},
        {"arm": "plain", "batch_number": "2", "status": "saved", "exercise_id": "11", "sentence": "B ___.",
         "expected_answer": "b", "accepted_answers": "[]", "hint": "h", "hand_verdict": "", "hand_reason": ""},
        {"arm": "plain", "batch_number": "2", "status": "dropped", "exercise_id": "", "sentence": "C ___.",
         "expected_answer": "c", "accepted_answers": "[]", "hint": "h", "hand_verdict": "", "hand_reason": ""},
        {"arm": "rule", "batch_number": "1", "status": "saved", "exercise_id": "12", "sentence": "D ___.",
         "expected_answer": "d", "accepted_answers": "[]", "hint": "h", "hand_verdict": "", "hand_reason": ""},
    ])
    results.to_csv(results_path, index=False)

    return results_path


def label_all(results_path, verdict_by_sentence):
    blind_path = blind_check.get_blind_path(results_path)
    blind_table = pd.read_csv(blind_path, dtype=str, keep_default_na=False)

    for row_index in blind_table.index:
        blind_table.loc[row_index, "hand_verdict"] = verdict_by_sentence[blind_table.loc[row_index, "sentence"]]

    blind_table.to_csv(blind_path, index=False)


def test_the_blind_file_has_only_saved_sentences_and_no_arm(tmp_path):
    results_path = write_results(tmp_path)

    assert blind_check.prepare(results_path, 7) == 3

    blind_table = pd.read_csv(blind_check.get_blind_path(results_path))

    assert list(blind_table.columns) == blind_check.BLIND_COLUMNS
    assert sorted(blind_table["sentence"]) == ["A ___.", "B ___.", "D ___."]


def test_reveal_refuses_a_missing_label(tmp_path):
    results_path = write_results(tmp_path)
    blind_check.prepare(results_path, 7)

    with pytest.raises(blind_check.BlindCheckError):
        blind_check.reveal(results_path)


def test_reveal_puts_each_label_on_its_own_row_and_counts_per_arm(tmp_path):
    results_path = write_results(tmp_path)
    blind_check.prepare(results_path, 7)
    label_all(results_path, {"A ___.": "good", "B ___.": "Bad", "D ___.": "bad"})

    summary = blind_check.reveal(results_path)
    results = pd.read_csv(results_path, dtype=str, keep_default_na=False)

    assert list(results["hand_verdict"]) == ["good", "bad", "", "bad"]
    assert summary.to_dict("records") == [
        {"arm": "plain", "saved": 1, "bad": 1, "good": 0, "bad_rate": 1.0},
        {"arm": "rule", "saved": 2, "bad": 1, "good": 1, "bad_rate": 0.5},
    ]


def test_prepare_never_overwrites_a_blind_file(tmp_path):
    results_path = write_results(tmp_path)
    blind_check.prepare(results_path, 7)

    with pytest.raises(blind_check.BlindCheckError):
        blind_check.prepare(results_path, 7)
