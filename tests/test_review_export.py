"""Tests for tutor/review_export.py: the CSV files of my hand reviews."""

import pandas as pd
import pytest

from tutor import db, review_export
from tutor.schemas import Attempt, Exercise, ProblemReport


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

    review_table = review_export.make_exercise_review_table(database_path, 20, 5)

    assert len(review_table) == 20
    assert list(review_table["exercise_id"]) == sorted(review_table["exercise_id"])
    assert set(review_table["tests_the_skill"]) == {""}
    assert set(review_table["skill_name"]) == {"Verb to be"}
    assert set(review_table["accepted_answers"]) == {"'s"}


def test_the_same_seed_gives_the_same_rows(database_path):
    for number in range(30):
        save_gap_exercise(database_path, number)

    first_table = review_export.make_exercise_review_table(database_path, 20, 5)
    second_table = review_export.make_exercise_review_table(database_path, 20, 5)
    other_table = review_export.make_exercise_review_table(database_path, 20, 6)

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


# ---------- good examples (strategy b, 2026-12-04) ----------

def report_bad_sentence(database_path, exercise_id):
    report = ProblemReport(exercise_id=exercise_id, submission_id=db.new_submission_id(), kind="bad_sentence")
    db.save_problem_report(report, database_path)


def test_good_examples_has_every_kept_exercise_and_no_reported_one(database_path):
    exercise_ids = []

    for number in range(25):
        exercise_ids.append(save_gap_exercise(database_path, number))

    report_bad_sentence(database_path, exercise_ids[3])

    examples_table = review_export.make_good_examples_table(database_path)

    # Not a sample of 20: every kept exercise.
    assert len(examples_table) == 24
    assert exercise_ids[3] not in list(examples_table["exercise_id"])
    assert list(examples_table.columns) == review_export.GOOD_EXAMPLES_COLUMNS


def test_good_examples_has_the_skill_the_clue_and_empty_columns_to_fill(database_path):
    save_gap_exercise(database_path, 1)

    example_row = review_export.make_good_examples_table(database_path).iloc[0]

    assert example_row["skill_name"] == review_export.skills.get_skill("to_be")["name"]
    assert example_row["clue_type"] == review_export.skills.get_gap_clue("to_be")
    assert example_row["accepted_answers"] == "'s"
    assert example_row["good_example"] == ""
    assert example_row["notes"] == ""


def test_good_examples_shows_what_the_solver_found(database_path):
    first_id = save_gap_exercise(database_path, 1)
    second_id = save_gap_exercise(database_path, 2)
    third_id = save_gap_exercise(database_path, 3)

    solver_findings = {first_id: "was | will be", second_id: ""}
    examples_table = review_export.make_good_examples_table(database_path, solver_findings)
    findings_by_id = dict(zip(examples_table["exercise_id"], examples_table["solver_also_natural"]))

    assert findings_by_id[first_id] == "was | will be"
    assert findings_by_id[second_id] == ""
    assert findings_by_id[third_id] == review_export.NOT_CHECKED_BY_SOLVER


def test_good_examples_are_grouped_by_skill(database_path):
    later_exercise = Exercise(section="practice", exercise_type="gap", skill_id="much_many", level="A2",
                              topic="travel", prompt_text="How ___ money?", expected_answer="much", hint="money")
    db.save_exercise(later_exercise, database_path)
    save_gap_exercise(database_path, 1)

    examples_table = review_export.make_good_examples_table(database_path)

    assert list(examples_table["skill_id"]) == ["much_many", "to_be"]


# ---------- good examples chosen by the code (2026-12-04) ----------

def make_examples_table(rows):
    # rows: (exercise_id, skill_id, sentence, expected_answer, solver_also_natural)
    table_rows = []

    for exercise_id, skill_id, sentence, expected_answer, solver_also_natural in rows:
        table_rows.append({"exercise_id": exercise_id, "skill_id": skill_id, "sentence": sentence,
                           "expected_answer": expected_answer, "solver_also_natural": solver_also_natural})

    return pd.DataFrame(table_rows)


def test_a_good_example_is_hand_checked_and_clean_for_the_solver():
    examples_table = make_examples_table([
        (1, "to_be", "I ___ tired.", "am", ""),                           # good
        (2, "to_be", "She ___ late.", "is", "was"),                       # the solver found another answer
        (3, "to_be", "We ___ here.", "are", review_export.NOT_CHECKED_BY_SOLVER),
        (200, "to_be", "They ___ out.", "are", ""),                       # never checked by hand
    ])

    chosen_table = review_export.choose_good_examples(examples_table, [1, 2, 3])

    assert list(chosen_table["exercise_id"]) == [1]


def test_the_hand_checked_ids_are_the_two_checked_sets():
    assert 1 in review_export.HAND_CHECKED_EXERCISE_IDS
    assert 119 in review_export.HAND_CHECKED_EXERCISE_IDS
    assert 120 not in review_export.HAND_CHECKED_EXERCISE_IDS
    assert 153 in review_export.HAND_CHECKED_EXERCISE_IDS
    assert 154 not in review_export.HAND_CHECKED_EXERCISE_IDS


def test_the_good_examples_module_is_valid_python_grouped_by_skill():
    examples_table = make_examples_table([
        (5, "to_be", "It's ___ \"big\" day.", "a", ""),
        (1, "much_many", "How ___ (muito) people?", "many", ""),
    ])

    module_text = review_export.make_good_examples_module_text(examples_table)
    module_namespace = {}
    exec(module_text, module_namespace)

    assert module_namespace["GOOD_EXAMPLES"] == {
        "much_many": [{"exercise_id": 1, "sentence": "How ___ (muito) people?", "expected_answer": "many"}],
        "to_be": [{"exercise_id": 5, "sentence": "It's ___ \"big\" day.", "expected_answer": "a"}],
    }

