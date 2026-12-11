"""Tests for tutor/fix_error.py: fix the error, part 1 (copies of gap exercises with a confirmed trap, no AI)."""

import random

import pytest

from tutor import db, fix_error, fixed_bank
from tutor.schemas import Exercise, ProblemReport


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def make_gap_exercise(trap_confirmed=True, skill_id="present_simple", prompt_text="She ___ (go) to work by bus.",
                      expected_answer="goes", trap="go"):
    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2", prompt_text=prompt_text,
                    expected_answer=expected_answer, trap=trap, trap_why="She needs -s: she goes.",
                    trap_confirmed=trap_confirmed, model="gemini-test", prompt_version="gap_batch@test")


def count_fix_error_rows(database_path):
    with db.connect(database_path) as connection:
        return connection.execute("SELECT COUNT(*) FROM exercises WHERE exercise_type = 'fix_error'").fetchone()[0]


# ---------- the sentences ----------

def test_the_wrong_sentence_has_the_trap_and_no_clue():
    assert fix_error.make_wrong_sentence(make_gap_exercise()) == "She go to work by bus."


def test_the_right_sentence_has_the_expected_answer():
    assert fix_error.make_right_sentence(make_gap_exercise()) == "She goes to work by bus."


# ---------- find_gap_answer ----------

def test_the_gap_answer_is_cut_out_of_my_sentence():
    assert fix_error.find_gap_answer(make_gap_exercise(), "She goes to work by bus.") == "goes"


def test_the_final_full_stop_and_capital_letters_outside_the_gap_do_not_count():
    assert fix_error.find_gap_answer(make_gap_exercise(), "she goes to work by bus") == "goes"


def test_curly_apostrophes_are_read_as_straight_ones():
    exercise = make_gap_exercise(prompt_text="I ___ (not / like) coffee.", expected_answer="don't like",
                                 trap="no like")

    assert fix_error.find_gap_answer(exercise, "I don’t like coffee.") == "don't like"


def test_a_gap_answer_can_have_several_words():
    assert fix_error.find_gap_answer(make_gap_exercise(), "She often goes to work by bus.") == "often goes"


def test_a_change_outside_the_gap_gives_none():
    assert fix_error.find_gap_answer(make_gap_exercise(), "He go to work by bus.") is None


def test_deleting_the_gap_words_gives_none():
    assert fix_error.find_gap_answer(make_gap_exercise(), "She to work by bus.") is None


def test_a_gap_at_the_start_of_the_sentence_works():
    exercise = make_gap_exercise(skill_id="to_be", prompt_text="___ (I / be) 32 years old.", expected_answer="I am",
                                 trap="I have")

    assert fix_error.find_gap_answer(exercise, "I am 32 years old.") == "I am"


# ---------- grade_fix_error_answer ----------

def test_the_right_fix_is_graded_correct_by_code(database_path):
    exercise = make_gap_exercise()
    exercise_id = db.save_exercise(fix_error.make_fix_error_copy(exercise), database_path)

    result = fix_error.grade_fix_error_answer(exercise_id, exercise, "She goes to work by bus.", 1, 10,
                                              database_path=database_path)

    assert result.state == "correct"
    assert result.graded_by == "code"


def test_the_unchanged_sentence_is_the_trap_and_wrong_by_code(database_path):
    exercise = make_gap_exercise()
    exercise_id = db.save_exercise(fix_error.make_fix_error_copy(exercise), database_path)

    result = fix_error.grade_fix_error_answer(exercise_id, exercise, "She go to work by bus.", 1, 10,
                                              database_path=database_path)

    assert result.state == "wrong"
    assert result.graded_by == "code"


def test_a_change_outside_the_gap_saves_nothing(database_path):
    exercise = make_gap_exercise()
    exercise_id = db.save_exercise(fix_error.make_fix_error_copy(exercise), database_path)

    result = fix_error.grade_fix_error_answer(exercise_id, exercise, "He go to work by bus.", 1, 10,
                                              database_path=database_path)

    assert result is None
    assert len(db.get_attempts(None, database_path)) == 0


# ---------- which gap exercises can become a copy ----------

def test_an_unconfirmed_trap_cannot_become_a_copy():
    assert not fix_error.can_become_fix_error(make_gap_exercise(trap_confirmed=False))


def test_a_trap_that_gives_the_right_sentence_cannot_become_a_copy():
    assert not fix_error.can_become_fix_error(make_gap_exercise(trap="Goes"))


def test_the_copy_has_its_own_type_and_model():
    copy = fix_error.make_fix_error_copy(make_gap_exercise())

    assert copy.exercise_type == "fix_error"
    assert copy.model == fix_error.FIX_ERROR_MODEL
    assert copy.prompt_text == "She ___ (go) to work by bus."


# ---------- save_missing_fix_error_exercises ----------

def test_every_bank_item_with_a_trap_gets_one_copy_and_a_second_run_adds_none(database_path):
    first_count = fix_error.save_missing_fix_error_exercises(database_path)
    second_count = fix_error.save_missing_fix_error_exercises(database_path)

    assert first_count > 0
    assert second_count == 0
    assert count_fix_error_rows(database_path) == first_count


def test_subject_pronouns_have_no_trap_so_no_copy(database_path):
    fix_error.save_missing_fix_error_exercises(database_path)

    assert db.get_unanswered_exercises("fix_error", "A2", "subject_pronouns", database_path=database_path) == []


def test_a_confirmed_gemini_exercise_gets_a_copy(database_path):
    db.save_exercise(make_gap_exercise(), database_path)
    fix_error.save_missing_fix_error_exercises(database_path)

    copies = db.get_unanswered_exercises("fix_error", "A2", "present_simple", database_path=database_path)

    assert len(copies) == 1


def test_a_gemini_exercise_reported_as_bad_gets_no_copy(database_path):
    exercise_id = db.save_exercise(make_gap_exercise(), database_path)
    db.save_problem_report(ProblemReport(exercise_id=exercise_id, submission_id="report-1", kind="bad_sentence"),
                           database_path)
    fix_error.save_missing_fix_error_exercises(database_path)

    assert db.get_unanswered_exercises("fix_error", "A2", "present_simple", database_path=database_path) == []


def test_an_old_gemini_sentence_of_a_bank_skill_gets_no_copy(database_path):
    old_exercise = make_gap_exercise(skill_id="possessive_pronouns", prompt_text="She broke ___ (her) arm.",
                                     expected_answer="her", trap="the")
    db.save_exercise(old_exercise, database_path)
    fix_error.save_missing_fix_error_exercises(database_path)

    copies = db.get_unanswered_exercises("fix_error", "A2", "possessive_pronouns", database_path=database_path)
    copy_sentences = []

    for exercise_id, exercise in copies:
        copy_sentences.append(exercise.prompt_text)

    assert "She broke ___ (her) arm." not in copy_sentences


def test_a_copy_is_never_read_as_a_bank_gap_item(database_path):
    fix_error.save_missing_fix_error_exercises(database_path)

    for exercise_id, exercise in fixed_bank.get_current_bank_exercises("possessive_pronouns", database_path):
        assert exercise.exercise_type == "gap"


# ---------- get_next_fix_error_exercise ----------

def test_the_next_exercise_is_a_fix_error_copy_of_the_chosen_skill(database_path):
    exercise_id, exercise = fix_error.get_next_fix_error_exercise("A2", "possessive_pronouns", database_path)

    assert exercise.exercise_type == "fix_error"
    assert exercise.skill_id == "possessive_pronouns"


def test_any_skill_takes_lower_levels_but_never_higher_ones(database_path):
    chosen_skill_ids = set()

    for seed in range(30):
        generator = random.Random(seed)
        exercise_id, exercise = fix_error.get_next_fix_error_exercise("A2", None, database_path, generator)
        chosen_skill_ids.add(exercise.skill_id)

    assert "past_perfect" not in chosen_skill_ids
    assert len(chosen_skill_ids) > 1


def test_a_b1_learner_can_get_an_a2_copy(database_path):
    exercise_id, exercise = fix_error.get_next_fix_error_exercise("B1", "possessive_pronouns", database_path)

    assert exercise.level == "A2"


def test_a_skill_with_no_copy_raises_the_no_sentences_error(database_path):
    with pytest.raises(fix_error.NoFixErrorSentencesError):
        fix_error.get_next_fix_error_exercise("A2", "subject_pronouns", database_path)
