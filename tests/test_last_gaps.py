"""Tests for the last lines of db.py, mastery.py and srs.py that no other test ran (found on 2026-12-19). No AI."""

from datetime import datetime, timedelta, timezone

import pytest

from tutor import db, mastery, srs, word_order
from tutor.schemas import Attempt, Exercise

MONDAY = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)


# ---------- helpers ----------

@pytest.fixture
def database_path(tmp_path):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)

    return test_database_path


def save_practice_exercise(database_path, exercise_type, skill_id="past_simple", number=1):
    exercise = Exercise(section="practice", exercise_type=exercise_type, skill_id=skill_id, level="A2", topic="travel",
                        sub_topic="a trip", prompt_text="Yesterday " + str(number) + " friends ___ (go) home.",
                        expected_answer="went", hint="They left.", model="fake", prompt_version="gap_batch@1")

    return db.save_exercise(exercise, database_path)


def save_answer(database_path, exercise_id, verdict, answered_at=MONDAY, **changes):
    fields = {"submission_id": db.new_submission_id(), "exercise_id": exercise_id, "section": "practice",
              "skill_id": "past_simple", "source": "targeted", "your_answer": "goed", "verdict": verdict,
              "graded_by": "code", "help_level": 1, "created_at": answered_at}

    if verdict != "correct":
        fields["error_type"] = "grammar"

    fields.update(changes)
    db.save_attempts([Attempt(**fields)], database_path)

    return fields["submission_id"]


# ---------- db.py ----------

def test_the_database_path_can_come_from_the_environment():
    chosen_path = db.read_database_path({db.DATABASE_PATH_VARIABLE: " data/copy.db "})

    assert chosen_path.as_posix() == "data/copy.db"
    assert db.read_database_path({db.DATABASE_PATH_VARIABLE: "  "}) == db.REAL_DATABASE_PATH


def test_the_test_banner_follows_the_database_in_use(monkeypatch):
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", db.TEST_DATABASE_PATH)
    assert db.is_test_database()

    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", db.REAL_DATABASE_PATH)
    assert not db.is_test_database()


def test_a_list_trap_without_a_why_is_refused(database_path):
    exercise_id = save_practice_exercise(database_path, "gap")

    with pytest.raises(ValueError, match="trap_why"):
        db.set_list_trap_why(exercise_id, "  ", True, database_path)


def test_the_skills_of_one_exercise_type_have_no_duplicates(database_path):
    save_practice_exercise(database_path, "gap", "past_simple", 1)
    save_practice_exercise(database_path, "gap", "past_simple", 2)
    save_practice_exercise(database_path, "gap", "irregular_verbs", 3)
    save_practice_exercise(database_path, "fix_error", "to_be", 4)

    assert db.get_skill_ids_by_type("gap", database_path) == ["irregular_verbs", "past_simple"]
    assert db.get_skill_ids_by_type("word_order", database_path) == []


def test_the_last_first_try_ignores_later_tries_and_detected_mistakes(database_path):
    answered_id = save_practice_exercise(database_path, "gap", "past_simple", 1)
    never_answered_id = save_practice_exercise(database_path, "gap", "past_simple", 2)

    save_answer(database_path, answered_id, "correct", MONDAY)
    last_first_try_id = save_answer(database_path, answered_id, "wrong", MONDAY + timedelta(days=1), help_level=2)
    save_answer(database_path, answered_id, "correct", MONDAY + timedelta(days=2), try_number=2,
                first_submission_id=last_first_try_id)
    save_answer(database_path, answered_id, "correct", MONDAY + timedelta(days=3), source="detected")

    last_first_tries = db.get_last_first_tries([answered_id, never_answered_id], database_path)

    assert list(last_first_tries) == [answered_id]
    assert last_first_tries[answered_id]["verdict"] == "wrong"
    assert last_first_tries[answered_id]["help_level"] == 2


# ---------- mastery.py ----------

def test_an_answer_that_is_not_saved_is_not_an_early_repeat(database_path):
    attempts = db.get_attempts(None, database_path)

    assert mastery.find_early_bank_repeat(attempts, {}, "unknown") is None


def test_fix_the_error_graded_by_the_ai_says_it_does_not_count(database_path):
    exercise_id = save_practice_exercise(database_path, "fix_error")
    submission_id = save_answer(database_path, exercise_id, "wrong", graded_by="ai", model="fake",
                                prompt_version="gap_grade@1")

    messages = mastery.check_after_answer(submission_id, "past_simple", database_path, MONDAY)

    assert messages["seen_line"] == mastery.AI_NOT_COUNTED_LINE


# ---------- srs.py ----------

def test_a_wrong_answer_comes_back_tomorrow_and_a_learned_sentence_does_not(database_path):
    exercise_id = save_practice_exercise(database_path, "gap")
    assert srs.make_moved_text(exercise_id, database_path) == "Learned: it does not come back."

    save_answer(database_path, exercise_id, "wrong")
    srs.refresh_reviews(database_path)

    assert srs.make_moved_text(exercise_id, database_path) == "It comes back tomorrow."


def test_an_old_word_order_copy_of_a_gap_bank_sentence_is_retired(database_path):
    exercise_id = save_practice_exercise(database_path, "word_order")
    exercise = db.get_exercise(exercise_id, database_path)

    assert not srs.is_retired(exercise, {})

    old_copy = exercise.model_copy(update={"model": word_order.WORD_ORDER_MODEL,
                                           "expected_answer": list(word_order.OTHER_NATURAL_ORDERS)[0]})

    assert srs.is_retired(old_copy, {})


def test_a_capital_letter_mistake_gets_a_new_fix_the_error_sentence(database_path):
    unused_ids = srs.get_unused_sentences("capitalization", "C1", database_path)

    assert len(unused_ids) > 0
    assert db.get_exercise(unused_ids[0], database_path).exercise_type == "fix_error"


# ---------- the slip switches (2026-12-20) ----------

def test_a_switched_off_detected_slip_is_not_saved_but_a_targeted_row_is(tmp_path):
    database_path = tmp_path / "tutor.db"
    db.init_db(database_path)
    db.save_setting("check_spelling", "off", database_path)
    exercise = Exercise(section="practice", exercise_type="gap", skill_id="present_perfect", level="A2",
                        prompt_text="I have ___ (finish).", expected_answer="finished")
    exercise_id = db.save_exercise(exercise, database_path)
    submission_id = db.new_submission_id()
    shared_fields = {"submission_id": submission_id, "exercise_id": exercise_id, "section": "practice",
                     "your_answer": "finised", "graded_by": "ai", "model": "fake",
                     "prompt_version": "gap_grade@1"}
    targeted_row = Attempt(skill_id="present_perfect", source="targeted", verdict="correct", **shared_fields)
    slip_row = Attempt(skill_id="spelling", source="detected", verdict="wrong", error_type="spelling",
                       mistake_text="finised", correction="finished", **shared_fields)

    db.save_attempts([targeted_row, slip_row], database_path)

    assert list(db.get_attempts(None, database_path)["skill_id"]) == ["present_perfect"]

    # A list of slips only would save nothing: refused, never silently lost.
    other_fields = {**shared_fields, "submission_id": db.new_submission_id()}
    with pytest.raises(ValueError):
        db.save_attempts([Attempt(skill_id="spelling", source="detected", verdict="wrong", error_type="spelling",
                                  **other_fields)], database_path)
