"""Tests for the Review bugs found on 2026-12-19, reading the new code again. No AI."""

from datetime import datetime, timedelta, timezone

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from tutor import db, fixed_bank, lessons, srs
from tutor.schemas import Attempt, Exercise, ProblemReport

TWO_DAYS_AGO = datetime.now(timezone.utc) - timedelta(days=2)


@pytest.fixture
def database_path(tmp_path, monkeypatch, busy_ai):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)

    return test_database_path


@pytest.fixture
def opened_pages(monkeypatch):
    pages = []

    def remember_the_page(page_path):
        pages.append(page_path)
        st.stop()

    monkeypatch.setattr(st, "switch_page", remember_the_page)

    return pages


def save_gap(database_path, skill_id, number=1):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2", topic="travel",
                        sub_topic="a trip", prompt_text="Yesterday " + str(number) + " friends ___ (go) home.",
                        expected_answer="went", hint="They left.", model="gemini-fake", prompt_version="gap_batch@1")

    return db.save_exercise(exercise, database_path)


def save_answer(database_path, exercise_id, skill_id, verdict="wrong", answered_at=TWO_DAYS_AGO, section="practice"):
    error_type = None

    if verdict != "correct":
        error_type = "grammar"

    submission_id = db.new_submission_id()
    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section=section, skill_id=skill_id,
                      source="targeted", your_answer="goed", verdict=verdict, error_type=error_type,
                      graded_by="code", help_level=1, created_at=answered_at)
    db.save_attempts([attempt], database_path)

    return submission_id


def run_page(page_name, memory):
    page = AppTest.from_file(str(db.PROJECT_FOLDER / "pages" / page_name), default_timeout=30)

    for memory_key, value in memory.items():
        page.session_state[memory_key] = value

    return page.run()


# ---------- sentences that must never come back ----------

def test_an_old_sentence_of_a_bank_skill_comes_back_as_a_bank_sentence(database_path):
    old_id = save_gap(database_path, "adjective_position")
    submission_id = save_answer(database_path, old_id, "adjective_position")
    srs.refresh_reviews(database_path)
    srs.refresh_reviews(database_path)

    assert db.get_review(old_id, database_path) is None
    replacements = db.get_review_replacements(database_path)
    assert list(replacements) == [(submission_id, "adjective_position")]
    new_id = replacements[(submission_id, "adjective_position")]
    assert db.get_exercise(new_id, database_path).model == fixed_bank.BANK_MODEL
    assert db.get_review(new_id, database_path) is not None


def test_an_old_sentence_wrong_twice_gives_one_new_sentence(database_path):
    old_id = save_gap(database_path, "adjective_position")
    save_answer(database_path, old_id, "adjective_position", answered_at=TWO_DAYS_AGO - timedelta(days=3))
    save_answer(database_path, old_id, "adjective_position", section="review")
    srs.refresh_reviews(database_path)

    assert len(db.get_review_replacements(database_path)) == 1


def test_a_current_bank_sentence_comes_back_itself(database_path):
    bank_id = fixed_bank.get_current_bank_exercises("adjective_position", database_path)[0][0]
    save_answer(database_path, bank_id, "adjective_position")
    srs.refresh_reviews(database_path)

    assert db.get_review(bank_id, database_path) is not None
    assert db.get_review_replacements(database_path) == {}


def test_an_unanswered_replacement_that_became_old_is_replaced(database_path):
    old_id = save_gap(database_path, "adjective_position")
    text = Exercise(section="writing", skill_id="writing_general", level="A2", prompt_text="Write about a trip.")
    text_id = db.save_exercise(text, database_path)
    submission_id = save_answer(database_path, text_id, "adjective_position", section="writing")
    db.save_review_replacement(submission_id, "adjective_position", old_id, database_path)
    srs.refresh_reviews(database_path)

    new_id = db.get_review_replacements(database_path)[(submission_id, "adjective_position")]
    assert new_id != old_id
    assert db.get_review(old_id, database_path) is None
    assert db.get_review(new_id, database_path) is not None


def test_a_reported_old_sentence_gives_no_new_sentence(database_path):
    old_id = save_gap(database_path, "adjective_position")
    submission_id = save_answer(database_path, old_id, "adjective_position")
    db.save_problem_report(ProblemReport(exercise_id=old_id, submission_id=submission_id, kind="bad_sentence"),
                           database_path)
    srs.refresh_reviews(database_path)

    assert db.get_review_replacements(database_path) == {}


# ---------- leaving a review halfway ----------

def test_start_practice_on_home_leaves_the_review(database_path, opened_pages):
    page = run_page("home.py", {"practice_review_id": 5})
    page.button(key="home_start_practice").click().run()

    assert opened_pages == ["pages/practice.py"]
    assert page.session_state["practice_review_id"] is None


def test_a_lesson_never_shows_the_review_that_was_on_screen(database_path):
    review_id = save_gap(database_path, "past_simple", 1)
    save_answer(database_path, review_id, "past_simple")
    lesson_sentence_id = save_gap(database_path, "past_simple", 2)
    save_gap(database_path, "past_simple", 3)
    save_gap(database_path, "past_simple", 4)
    page = run_page("practice.py", {"practice_lesson": lessons.start_lesson("past_simple", "new")})
    assert page.session_state["practice_exercise_id"] == lesson_sentence_id

    # The choices stay the same, so only the review itself tells the page to load another sentence.
    page.session_state["practice_review_id"] = review_id
    page.run()
    assert page.session_state["practice_exercise"].section == "review"
    page.session_state["practice_review_id"] = None
    page.run()

    assert not page.exception
    assert page.session_state["practice_exercise"].section == "practice"
    assert page.session_state["practice_exercise_id"] != review_id


def test_a_review_left_halfway_never_becomes_a_normal_sentence(database_path):
    review_id = save_gap(database_path, "past_simple", 1)
    save_answer(database_path, review_id, "past_simple")
    save_gap(database_path, "past_simple", 2)
    chosen_filters = ("gap", None, "A2", None)
    page = run_page("practice.py", {"practice_review_id": review_id})
    page.session_state["practice_filters"] = chosen_filters
    page.session_state["practice_review_id"] = None
    page.run()

    assert not page.exception
    assert page.session_state["practice_filters"] == chosen_filters
    assert page.session_state["practice_exercise"].section == "practice"


def test_a_review_opens_fresh_when_the_same_sentence_is_still_in_the_memory(database_path, opened_pages):
    exercise_id = save_gap(database_path, "past_simple")
    save_answer(database_path, exercise_id, "past_simple")
    page = run_page("review.py", {"practice_exercise_id": exercise_id})
    page.button(key="review_start").click().run()

    assert page.session_state["practice_review_id"] == exercise_id
    assert page.session_state["practice_exercise_id"] is None


# ---------- a review for later (the AI is busy, or I want to think) ----------

def save_two_due_gaps(database_path):
    due_ids = []

    for number in [1, 2]:
        exercise_id = save_gap(database_path, "past_simple", number)
        save_answer(database_path, exercise_id, "past_simple")
        due_ids.append(exercise_id)

    return due_ids


def test_later_goes_to_the_next_review_and_saves_nothing(database_path, opened_pages):
    first_id, second_id = save_two_due_gaps(database_path)
    page = run_page("practice.py", {"practice_review_id": first_id})
    page.button(key="practice_review_id_later").click().run()

    assert opened_pages == ["pages/review.py"]
    assert page.session_state["review_later_ids"] == [first_id]
    assert len(db.get_attempts(None, database_path)) == 2

    page = run_page("review.py", {"review_later_ids": [first_id], "review_continue": True})
    assert page.session_state["practice_review_id"] == second_id


def test_when_only_later_ones_are_left_the_page_stops_and_start_opens_them(database_path, opened_pages):
    due_ids = save_two_due_gaps(database_path)
    page = run_page("review.py", {"review_later_ids": due_ids, "review_continue": True})

    assert not page.exception
    assert opened_pages == []
    assert "2 sentences to review." in page.markdown[0].value

    page.button(key="review_start").click().run()
    assert page.session_state["practice_review_id"] == due_ids[0]
    assert page.session_state["review_later_ids"] == []


def test_skip_after_a_busy_checker_goes_to_the_next_review(database_path, opened_pages):
    first_id, second_id = save_two_due_gaps(database_path)
    page = run_page("practice.py", {"practice_review_id": first_id})
    page.text_input[0].set_value("has gone")
    page.button(key="practice_check").click().run()
    page.button(key="practice_skip").click().run()

    assert opened_pages == ["pages/review.py"]
    assert page.session_state["review_later_ids"] == [first_id]
