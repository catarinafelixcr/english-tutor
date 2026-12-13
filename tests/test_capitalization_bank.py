"""Tests for the capitalization bank (tutor/capitalization_bank.py): only in fix the error, capital letters exact."""

import pytest

from tutor import capitalization_bank, db, fix_error, fixed_bank, grading, skills


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def save_first_copy(database_path, answer="Monday"):
    for exercise in capitalization_bank.get_capitalization_exercises():
        if exercise.expected_answer == answer:
            copy = fix_error.make_fix_error_copy(exercise)

            return db.save_exercise(copy, database_path), copy

    raise AssertionError("no item with the answer " + answer)


def get_saved_rows(database_path):
    with db.connect(database_path) as connection:
        return connection.execute("SELECT skill_id, source, verdict, graded_by, error_type FROM attempts").fetchall()


# ---------- the bank ----------

def test_the_bank_has_30_items_with_one_gap_each():
    assert len(capitalization_bank.CAPITALIZATION_BANK) == 30

    for item in capitalization_bank.CAPITALIZATION_BANK:
        assert item["sentence"].count("___") == 1
        assert item["kind"] in capitalization_bank.WHY_TEMPLATES


def test_every_trap_is_the_answer_in_small_letters_and_really_differs():
    for exercise in capitalization_bank.get_capitalization_exercises():
        assert exercise.trap == exercise.expected_answer.lower()
        assert exercise.trap != exercise.expected_answer
        assert exercise.trap_confirmed
        assert fix_error.can_become_fix_error(exercise)


def test_the_wrong_sentence_has_the_small_letter():
    exercise = capitalization_bank.get_capitalization_exercises()[0]

    assert fix_error.make_wrong_sentence(exercise) == "We have a team meeting every monday morning."


def test_capitalization_is_never_a_fill_the_gap_bank_skill():
    assert capitalization_bank.SKILL_ID not in fixed_bank.FIXED_BANK_SKILL_IDS
    assert capitalization_bank.SKILL_ID not in skills.get_fill_the_gap_skill_ids()


def test_the_bank_becomes_30_fix_the_error_copies(database_path):
    fix_error.save_missing_fix_error_exercises(database_path)

    with db.connect(database_path) as connection:
        copy_count = connection.execute("SELECT COUNT(*) FROM exercises WHERE exercise_type = 'fix_error' AND "
                                        "skill_id = 'capitalization'").fetchone()[0]
        gap_count = connection.execute("SELECT COUNT(*) FROM exercises WHERE exercise_type = 'gap' AND "
                                       "skill_id = 'capitalization'").fetchone()[0]

    assert copy_count == 30
    assert gap_count == 0


# ---------- grading: capital letters are compared exactly ----------

def test_the_capital_letter_is_correct_by_code(database_path):
    exercise_id, exercise = save_first_copy(database_path)

    result = fix_error.grade_fix_error_answer(exercise_id, exercise, "We have a team meeting every Monday morning.",
                                              1, 5.0, database_path)

    assert result.state == "correct"
    assert get_saved_rows(database_path) == [("capitalization", "targeted", "correct", "code", None)]


def test_the_small_letter_is_wrong_by_code_with_the_reviewed_why(database_path):
    exercise_id, exercise = save_first_copy(database_path)

    result = fix_error.grade_fix_error_answer(exercise_id, exercise, "We have a team meeting every monday morning.",
                                              1, 5.0, database_path)

    assert result.state == "wrong"
    assert result.graded_by == "code"
    assert result.why_wrong == exercise.trap_why
    assert get_saved_rows(database_path) == [("capitalization", "targeted", "wrong", "code", "spelling")]


def test_a_curly_apostrophe_in_i_m_is_still_correct(database_path):
    exercise_id, exercise = save_first_copy(database_path, "I'm")

    result = fix_error.grade_fix_error_answer(exercise_id, exercise, "My manager says I’m late too often.", 1, 5.0,
                                              database_path)

    assert result.state == "correct"


def test_other_skills_still_get_a_capitalization_slip_as_correct(database_path):
    # The exact comparison is only for the capitalization skill: "monday" in a gap exercise stays correct + a
    # detected capitalization row.
    exercise = capitalization_bank.get_capitalization_exercises()[0].model_copy()
    exercise.skill_id = "prepositions_time"
    exercise_id = db.save_exercise(exercise, database_path)

    result = grading.grade_gap_answer(exercise_id, exercise, "monday", 1, 5.0, database_path=database_path)

    assert result.state == "correct"
    assert result.detected_skill_id == "capitalization"
