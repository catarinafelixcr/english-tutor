"""Tests for tutor/review_export.py: the CSV files of my two hand reviews."""

import pandas as pd
import pytest

from tutor import db, review_export
from tutor.schemas import Attempt, Exercise


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "tutor.db"
    db.init_db(path)

    return path


def save_gap_exercise(database_path, number):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id="to_be", level="A2", topic="travel",
                        prompt_text="Sentence number " + str(number) + " ___ here.", expected_answer="is",
                        accepted_answers=["'s"], hint="where it is")

    return db.save_exercise(exercise, database_path)


def save_attempt(database_path, exercise_id, verdict, graded_by, source="targeted", explanation="Quote. Why. Rule."):
    error_type = None
    mistake_text = None

    if verdict != "correct":
        error_type = "grammar"
        mistake_text = "are"

    model_name = None
    prompt_version = None

    if graded_by == "ai":
        model_name = "fake-test-model"
        prompt_version = "fake_prompt@000000"

    attempt = Attempt(submission_id=db.new_submission_id(), exercise_id=exercise_id, section="practice",
                      skill_id="to_be", source=source, your_answer="are", verdict=verdict, error_type=error_type,
                      explanation=explanation, mistake_text=mistake_text, graded_by=graded_by, model=model_name,
                      prompt_version=prompt_version)
    db.save_attempt(attempt, database_path)


def test_exercise_review_has_20_rows_and_empty_columns_to_fill(database_path):
    for number in range(30):
        save_gap_exercise(database_path, number)

    review_table = review_export.make_exercise_review_table(database_path, seed=5)

    assert len(review_table) == 20
    assert list(review_table["exercise_id"]) == sorted(review_table["exercise_id"])
    assert set(review_table["tests_the_skill"]) == {""}
    assert set(review_table["skill_name"]) == {"Verb to be"}
    assert set(review_table["accepted_answers"]) == {"'s"}


def test_the_same_seed_gives_the_same_rows(database_path):
    for number in range(30):
        save_gap_exercise(database_path, number)

    first_table = review_export.make_exercise_review_table(database_path, seed=5)
    second_table = review_export.make_exercise_review_table(database_path, seed=5)
    other_table = review_export.make_exercise_review_table(database_path, seed=6)

    assert list(first_table["exercise_id"]) == list(second_table["exercise_id"])
    assert list(first_table["exercise_id"]) != list(other_table["exercise_id"])


def test_fewer_than_20_exercises_gives_all_of_them(database_path):
    for number in range(4):
        save_gap_exercise(database_path, number)

    assert len(review_export.make_exercise_review_table(database_path)) == 4


def test_explanation_review_keeps_only_targeted_ai_rows_that_are_wrong_or_partial(database_path):
    exercise_id = save_gap_exercise(database_path, 1)
    save_attempt(database_path, exercise_id, "wrong", "ai")
    save_attempt(database_path, exercise_id, "partial", "ai")
    save_attempt(database_path, exercise_id, "correct", "ai", explanation="")
    save_attempt(database_path, exercise_id, "wrong", "code")
    save_attempt(database_path, exercise_id, "wrong", "ai", source="detected")

    review_table = review_export.make_explanation_review_table(database_path)

    assert list(review_table["verdict"]) == ["wrong", "partial"]
    assert "sentence" in review_table.columns
    assert set(review_table["something_wrong"]) == {""}


def test_a_review_file_is_never_overwritten(tmp_path):
    csv_path = tmp_path / "review.csv"
    table = review_export.choose_sample(pd.DataFrame({"a": [1, 2]}), 20, 0)

    review_export.write_new_csv(table, csv_path)
    csv_path.write_text("my review")

    with pytest.raises(FileExistsError):
        review_export.write_new_csv(table, csv_path)

    assert csv_path.read_text() == "my review"
