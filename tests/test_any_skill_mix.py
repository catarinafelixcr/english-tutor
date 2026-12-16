"""Tests for the any-skill mix in tutor/exercises.py (Step 3, Part 4): about 60% weak, 30% learning, 10% other."""

from datetime import datetime, timedelta, timezone

import pytest

from tutor import db, exercises, fixed_bank, llm, quality, skills
from tutor.schemas import Attempt, Exercise, ProblemReport

pytestmark = pytest.mark.real_any_skill_mix

NOW = datetime.now(timezone.utc)


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def fail_if_the_ai_is_called(*arguments, **keyword_arguments):
    raise AssertionError("the mix must not ask the AI here")


def save_stock_exercise(database_path, skill_id, sentence):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2", topic="daily life",
                        prompt_text=sentence, expected_answer="is", hint="A hint about the meaning.",
                        model="gemini-test")

    return db.save_exercise(exercise, database_path)


def make_weak(database_path, skill_id):
    # 5 wrong first answers: new → weak.
    for answer_number in range(5):
        exercise_id = save_stock_exercise(database_path, skill_id, "Weak " + str(answer_number) + " ___ here.")
        submission_id = db.new_submission_id()
        attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id=skill_id,
                          source="targeted", your_answer="x", verdict="wrong", error_type="grammar", try_number=1,
                          first_submission_id=submission_id, graded_by="code",
                          created_at=NOW - timedelta(minutes=answer_number + 1))
        db.save_attempt(attempt, database_path)


# ---------- the group ----------

@pytest.mark.parametrize("random_value, group", [(0.0, "weak"), (0.59, "weak"), (0.61, "learning"),
                                                 (0.89, "learning"), (0.95, "other")])
def test_the_groups_follow_the_weights(monkeypatch, random_value, group):
    monkeypatch.setattr(exercises.random, "random", lambda: random_value)
    skill_ids_by_group = {"weak": ["to_be"], "learning": ["past_simple"], "other": ["present_simple"]}

    assert exercises.choose_mix_group(skill_ids_by_group) == group


def test_an_empty_group_gives_its_share_to_the_others(monkeypatch):
    # No weak skill: learning 0.3 and other 0.1, so learning is 75% and other 25%.
    skill_ids_by_group = {"learning": ["past_simple"], "other": ["present_simple"]}

    monkeypatch.setattr(exercises.random, "random", lambda: 0.74)
    assert exercises.choose_mix_group(skill_ids_by_group) == "learning"

    monkeypatch.setattr(exercises.random, "random", lambda: 0.76)
    assert exercises.choose_mix_group(skill_ids_by_group) == "other"

    assert exercises.choose_mix_group({}) is None


@pytest.mark.parametrize("status, group", [("weak", "weak"), ("learning", "learning"), ("new", "other"),
                                           ("strong", "other")])
def test_the_status_gives_the_group(status, group):
    assert exercises.get_mix_group(status) == group


# ---------- the skill ----------

def test_the_weak_group_gives_my_weak_skill(database_path, monkeypatch):
    make_weak(database_path, "to_be")
    monkeypatch.setattr(exercises.random, "random", lambda: 0.0)

    assert exercises.choose_skill_for_any_skill("A2", None, database_path) == "to_be"


def test_a_skill_with_sentences_ready_comes_first_in_its_group(database_path, monkeypatch):
    save_stock_exercise(database_path, "there_is_are", "There ___ a cat here.")
    monkeypatch.setattr(exercises.random, "random", lambda: 0.99)

    # Everything is new ("other"): the ready skills are there_is_are and the 2 bank skills.
    ready_skill_ids = ["there_is_are"] + fixed_bank.FIXED_BANK_SKILL_IDS

    for repetition in range(10):
        assert exercises.choose_skill_for_any_skill("A2", None, database_path) in ready_skill_ids


def test_a_topic_never_gives_a_bank_skill(database_path, monkeypatch):
    monkeypatch.setattr(exercises.random, "random", lambda: 0.99)

    for repetition in range(30):
        assert exercises.choose_skill_for_any_skill("A2", "travel", database_path) not in \
            fixed_bank.FIXED_BANK_SKILL_IDS


def report_every_bank_item(database_path, skill_id):
    for exercise_id, exercise in fixed_bank.get_bank_order(skill_id, database_path):
        report = ProblemReport(exercise_id=exercise_id, submission_id=db.new_submission_id(), kind="bad_sentence")
        db.save_problem_report(report, database_path)


def test_a_bank_with_every_item_reported_is_never_chosen(database_path, monkeypatch):
    # Code health P1 (2026-12-05): before the fix, "any skill" could choose this skill, and the page crashed with a
    # ValueError ("the fixed bank ... has no exercise left").
    report_every_bank_item(database_path, "possessive_pronouns")
    monkeypatch.setattr(exercises.random, "random", lambda: 0.99)

    for repetition in range(40):
        assert exercises.choose_skill_for_any_skill("A2", None, database_path) != "possessive_pronouns"

    assert "possessive_pronouns" not in exercises.find_ready_skill_ids("A2", None, database_path)


def test_a_paused_skill_is_never_chosen(database_path, monkeypatch):
    every_other_skill_id = []

    for skill in skills.get_fill_the_gap_skills_up_to_level("A2"):
        if skill["id"] != "to_be":
            every_other_skill_id.append(skill["id"])

    monkeypatch.setattr(quality, "find_paused_skill_ids", lambda database_path: every_other_skill_id)

    assert exercises.choose_skill_for_any_skill("A2", None, database_path) == "to_be"


def test_a_skill_above_my_level_is_never_chosen(database_path, monkeypatch):
    allowed_skill_ids = []

    for skill in skills.get_fill_the_gap_skills_up_to_level("A2"):
        allowed_skill_ids.append(skill["id"])

    for repetition in range(30):
        assert exercises.choose_skill_for_any_skill("A2", None, database_path) in allowed_skill_ids


# ---------- the next exercise ----------

def test_any_skill_can_give_a_bank_exercise_with_no_ai_request(database_path, monkeypatch):
    monkeypatch.setattr(llm, "ask", fail_if_the_ai_is_called)
    monkeypatch.setattr(exercises, "choose_skill_for_any_skill",
                        lambda level, topic, database_path: "possessive_pronouns")

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", None, None, database_path)

    assert exercise.skill_id == "possessive_pronouns"
    assert notice == ""


def test_a_mix_skill_with_one_sentence_is_not_refilled(database_path, monkeypatch):
    # The mix must not ask the AI more often than before: one sentence ready is enough.
    exercise_id = save_stock_exercise(database_path, "there_is_are", "There ___ a cat here.")
    monkeypatch.setattr(llm, "ask", fail_if_the_ai_is_called)
    monkeypatch.setattr(exercises, "refill_stock", fail_if_the_ai_is_called)
    monkeypatch.setattr(exercises, "choose_skill_for_any_skill", lambda level, topic, database_path: "there_is_are")

    chosen_exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", None, None, database_path)

    assert chosen_exercise_id == exercise_id


def test_a_busy_ai_falls_back_to_the_other_saved_sentences(database_path, monkeypatch):
    exercise_id = save_stock_exercise(database_path, "there_is_are", "There ___ a cat here.")

    def busy_refill(*arguments):
        raise llm.AIUnavailableError("busy")

    monkeypatch.setattr(exercises, "refill_stock", busy_refill)
    monkeypatch.setattr(exercises, "choose_skill_for_any_skill", lambda level, topic, database_path: "present_simple")

    chosen_exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", None, None, database_path)

    assert chosen_exercise_id == exercise_id
    assert notice == exercises.BUSY_STOCK_NOTICE


def test_a_busy_ai_with_no_saved_sentence_shows_the_error(database_path, monkeypatch):
    def busy_refill(*arguments):
        raise llm.AIUnavailableError("busy")

    monkeypatch.setattr(exercises, "refill_stock", busy_refill)
    monkeypatch.setattr(exercises, "choose_skill_for_any_skill", lambda level, topic, database_path: "present_simple")

    with pytest.raises(llm.AIUnavailableError):
        exercises.get_next_gap_exercise("A2", None, "travel", database_path)
