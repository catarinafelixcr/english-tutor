"""Tests for tutor/sorting.py: Sort the sentences on Learn (saved as "study" rows, never scored). No AI."""

import random

import pytest

from tutor import db, exercises, mastery, sorting


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "tutor.db"
    db.init_db(path)

    return path


def test_every_pair_has_12_sentences_6_per_column_and_one_gap_each():
    for pair_id, pair in sorting.SORTING_PAIRS.items():
        columns = []

        for sentence, column_index in pair["items"]:
            assert sentence.count("___") == 1, sentence
            columns.append(column_index)

        assert len(pair["items"]) == 12, pair_id
        assert columns.count(0) == 6 and columns.count(1) == 6, pair_id


def test_a_round_has_8_sentences_half_from_each_column():
    item_indexes = sorting.choose_item_indexes("make_do", random.Random(1))
    items = sorting.SORTING_PAIRS["make_do"]["items"]
    columns = []

    for item_index in item_indexes:
        columns.append(items[item_index][1])

    assert len(item_indexes) == 8
    assert len(set(item_indexes)) == 8
    assert columns.count(0) == 4


def test_the_check_compares_my_column_with_the_key():
    results = sorting.check_sorting("much_many", [0, 1], ["much", "much"])

    assert results[0]["is_right"] is True
    assert results[1]["is_right"] is False
    assert results[1]["right_label"] == "many"


def test_the_lesson_skills_find_their_pair():
    assert sorting.find_pair_for_skill("past_simple") == "present_perfect_past_simple"
    assert sorting.find_pair_for_skill("to_be") is None


def test_study_answers_are_saved_but_never_change_the_mastery_score(database_path):
    # Rule 3 (every answer is saved) and my decision (b): a study row is never scored.
    results = sorting.check_sorting("much_many", [0, 1, 2, 3], ["many", "much", "many", "much"])

    sorting.save_sorting_answers("much_many", results, database_path)

    attempts = db.get_attempts(None, database_path)
    stats = mastery.load_skill_stats(database_path)
    much_many_stats = stats[stats["skill_id"] == "much_many"]

    assert len(attempts) == 4
    assert set(attempts["source"]) == {"study"}
    assert len(much_many_stats) == 0 or int(much_many_stats["answers"].iloc[0]) == 0


def test_a_sorting_sentence_is_saved_once_and_never_enters_the_practice_stock(database_path):
    results = sorting.check_sorting("for_since", [0], ["since"])

    sorting.save_sorting_answers("for_since", results, database_path)
    sorting.save_sorting_answers("for_since", results, database_path)

    saved = db.get_exercises_by_model("present_perfect_for_since", sorting.SORTING_MODEL, database_path)
    stock = exercises.get_usable_stock("A2", None, None, database_path)

    assert len(saved) == 1
    assert stock == []


def test_the_result_lines_show_the_right_column_and_my_wrong_choice():
    results = sorting.check_sorting("much_many", [1], ["much"])

    assert sorting.make_result_markdown(results[0]).endswith(":red[~~much~~] :green[**many**]")
    assert sorting.make_score_text(results).startswith("0 of 1 right.")
