"""Tests for tutor/evaluation.py: agreement, kappa, confusion matrix, levels, holdout split."""

import pandas as pd
import pytest

from tutor import evaluation


def make_table(gold_verdicts, other_verdicts, levels=None):
    row_count = len(gold_verdicts)

    if levels is None:
        levels = ["A2"] * row_count

    return pd.DataFrame({"row_id": [f"g{number:02d}" for number in range(1, row_count + 1)], "level": levels,
                         "gold_verdict": gold_verdicts, "design_verdict": other_verdicts})


# ---------- cleaning ----------

@pytest.mark.parametrize("raw_value, clean_value", [("correct", "correct"), (" Wrong ", "wrong"), ("", ""),
                                                     (None, ""), (float("nan"), ""), ("PARTIAL", "partial")])
def test_clean_verdict(raw_value, clean_value):
    assert evaluation.clean_verdict(raw_value) == clean_value


def test_a_typo_in_a_verdict_is_refused():
    with pytest.raises(ValueError, match="unknown verdict"):
        evaluation.clean_verdict("corect")


def test_partial_counts_as_wrong_with_two_verdicts():
    assert evaluation.to_two_verdicts("partial") == "wrong"
    assert evaluation.to_two_verdicts("wrong") == "wrong"
    assert evaluation.to_two_verdicts("correct") == "correct"


# ---------- agreement and kappa ----------

def test_agreement_counts_equal_verdicts():
    agreement = evaluation.calculate_agreement(["correct", "wrong", "partial", "wrong"],
                                               ["correct", "wrong", "wrong", "correct"])

    assert agreement == 0.5


def test_agreement_with_no_rows_is_none():
    assert evaluation.calculate_agreement([], []) is None


def test_kappa_of_a_perfect_agreement_is_one():
    verdicts = ["correct", "wrong", "partial", "wrong"]

    assert evaluation.calculate_cohen_kappa(verdicts, verdicts, evaluation.VERDICTS) == pytest.approx(1.0)


def test_kappa_by_hand():
    # 10 rows. Grader 1: 6 correct, 4 wrong. Grader 2: 5 correct, 5 wrong. They agree on 7 rows (4 + 3).
    # Chance = 0.6 x 0.5 + 0.4 x 0.5 = 0.5. Kappa = (0.7 - 0.5) / (1 - 0.5) = 0.4
    first_verdicts = ["correct"] * 6 + ["wrong"] * 4
    second_verdicts = ["correct"] * 4 + ["wrong"] * 2 + ["wrong"] * 3 + ["correct"]

    agreement = evaluation.calculate_agreement(first_verdicts, second_verdicts)
    kappa = evaluation.calculate_cohen_kappa(first_verdicts, second_verdicts, evaluation.TWO_VERDICTS)

    assert agreement == pytest.approx(0.7)
    assert kappa == pytest.approx(0.4)


def test_kappa_can_be_negative():
    # They never agree: worse than chance.
    kappa = evaluation.calculate_cohen_kappa(["correct", "wrong"], ["wrong", "correct"], evaluation.TWO_VERDICTS)

    assert kappa < 0


def test_kappa_is_none_when_both_graders_use_one_label():
    # Chance agreement is 1, so kappa divides by 0: it cannot be calculated.
    kappa = evaluation.calculate_cohen_kappa(["correct"] * 3, ["correct"] * 3, evaluation.VERDICTS)

    assert kappa is None


# ---------- comparing two graders ----------

def test_rows_without_a_verdict_are_left_out():
    table = make_table(["correct", "", "wrong", None], ["correct", "wrong", "", "wrong"])

    numbers = evaluation.compare_two_graders(table, "gold_verdict", "design_verdict")

    assert numbers["rows"] == 1
    assert numbers["agreement_3"] == 1.0


def test_partial_against_wrong_is_a_disagreement_with_3_verdicts_and_an_agreement_with_2():
    table = make_table(["partial", "correct"], ["wrong", "correct"])

    numbers = evaluation.compare_two_graders(table, "gold_verdict", "design_verdict")

    assert numbers["agreement_3"] == 0.5
    assert numbers["agreement_2"] == 1.0


def test_no_verdicts_at_all_gives_empty_numbers():
    table = make_table(["", ""], ["correct", "wrong"])

    numbers = evaluation.compare_two_graders(table, "gold_verdict", "design_verdict")

    assert numbers["rows"] == 0
    assert numbers["agreement_3"] is None
    assert numbers["kappa_3"] is None


def test_confusion_matrix_shows_every_label():
    matrix = evaluation.make_confusion_matrix(["correct", "wrong", "wrong"], ["correct", "partial", "wrong"])

    assert list(matrix.index) == evaluation.VERDICTS
    assert list(matrix.columns) == evaluation.VERDICTS
    assert matrix.loc["correct", "correct"] == 1
    assert matrix.loc["wrong", "partial"] == 1
    assert matrix.loc["wrong", "wrong"] == 1
    assert matrix.loc["partial", "partial"] == 0
    assert int(matrix.to_numpy().sum()) == 3


def test_agreement_per_level_has_every_level_with_its_row_count():
    table = make_table(["correct", "wrong", "correct", "partial"], ["correct", "correct", "correct", "wrong"],
                       ["A2", "A2", "B1", "C1"])

    by_level = evaluation.compare_by_level(table, "gold_verdict", "design_verdict").set_index("level")

    assert list(by_level.index) == evaluation.LEVELS
    assert by_level.loc["A2", "rows"] == 2
    assert by_level.loc["A2", "agreement_3"] == 0.5
    assert by_level.loc["B1", "agreement_3"] == 1.0
    assert by_level.loc["B2", "rows"] == 0
    # A level with no rows has no agreement (pandas shows None as NaN in a number column).
    assert pd.isna(by_level.loc["B2", "agreement_3"])
    assert by_level.loc["C1", "agreement_2"] == 1.0


def test_detected_skill_agreement_treats_empty_as_none():
    table = make_table(["correct", "correct", "wrong"], ["correct", "correct", "wrong"])
    table["gold_detected_skill"] = ["spelling", "", None]
    table["design_detected_skill"] = ["spelling", "irregular_verbs", ""]

    numbers = evaluation.compare_detected_skills(table, "gold_detected_skill", "design_detected_skill", "gold_verdict",
                                                 "design_verdict")

    assert numbers["rows"] == 3
    assert numbers["agreement"] == pytest.approx(2 / 3)


def test_keep_sure_rows():
    table = make_table(["correct", "wrong", "wrong"], ["correct", "wrong", "wrong"])
    table["sure"] = ["yes", "no", " YES "]

    assert list(evaluation.keep_sure_rows(table)["row_id"]) == ["g01", "g03"]


def test_keep_split():
    table = make_table(["correct", "wrong", "wrong"], ["correct", "wrong", "wrong"])
    table["split"] = ["dev", "holdout", None]

    assert len(evaluation.keep_split(table, "all")) == 3
    assert list(evaluation.keep_split(table, "dev")["row_id"]) == ["g01"]
    assert list(evaluation.keep_split(table, "holdout")["row_id"]) == ["g02"]


# ---------- the holdout split ----------

def make_fifty_rows():
    # 25 correct, 15 wrong, 10 partial (about the gold file's plan).
    verdicts = ["correct"] * 25 + ["wrong"] * 15 + ["partial"] * 10

    return make_table(verdicts, [""] * 50)


def test_holdout_has_15_rows_and_every_verdict_in_both_splits():
    table = make_fifty_rows()

    split = evaluation.make_holdout_split(table)

    assert (split == "holdout").sum() == 15
    assert (split == "dev").sum() == 35

    for verdict in evaluation.VERDICTS:
        splits_of_verdict = set(split[table["gold_verdict"] == verdict])
        assert splits_of_verdict == {"dev", "holdout"}


def test_holdout_is_proportional():
    table = make_fifty_rows()

    split = evaluation.make_holdout_split(table)
    holdout_verdicts = table.loc[split == "holdout", "gold_verdict"].value_counts()

    # 15/50 of 25, 15, 10 = 7.5, 4.5, 3: rounded and adjusted to a total of 15.
    assert holdout_verdicts["partial"] == 3
    assert holdout_verdicts["correct"] + holdout_verdicts["wrong"] == 12


def test_holdout_is_the_same_every_time():
    table = make_fifty_rows()

    first_split = evaluation.make_holdout_split(table)
    second_split = evaluation.make_holdout_split(table)

    assert first_split.equals(second_split)


def test_another_seed_gives_another_holdout():
    table = make_fifty_rows()

    first_split = evaluation.make_holdout_split(table, "gold_verdict", 15, 1)
    second_split = evaluation.make_holdout_split(table, "gold_verdict", 15, 2)

    assert not first_split.equals(second_split)


def test_holdout_needs_every_verdict_filled():
    table = make_fifty_rows()
    table.loc[3, "gold_verdict"] = ""

    with pytest.raises(ValueError, match="no verdict yet"):
        evaluation.make_holdout_split(table)


def test_holdout_refuses_a_verdict_with_one_row():
    table = make_table(["correct"] * 10 + ["partial"], [""] * 11)

    with pytest.raises(ValueError, match="cannot be in both splits"):
        evaluation.make_holdout_split(table, "gold_verdict", 3)


def test_format_numbers():
    assert evaluation.format_share(0.9) == "90.0%"
    assert evaluation.format_share(None) == "-"
    assert evaluation.format_kappa(0.612) == "0.61"
    assert evaluation.format_kappa(None) == "-"
