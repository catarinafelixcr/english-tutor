"""Tests for tutor/daily.py (Step 3, Part 4): answers per day, the daily goal and the streak."""

from datetime import date, datetime, timedelta, timezone

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from tutor import daily, db, llm, mastery
from tutor.schemas import Attempt, Exercise

# 2026-12-04 12:00 UTC = 12:00 in Lisbon (winter time).
NOW = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def save_answers(database_path, answered_at, count, try_number=1, source="targeted"):
    for answer_number in range(count):
        exercise = Exercise(section="practice", exercise_type="gap", skill_id="to_be", level="A2",
                            prompt_text="Sentence " + answered_at.isoformat() + str(answer_number) + " ___.",
                            expected_answer="am")
        exercise_id = db.save_exercise(exercise, database_path)
        submission_id = db.new_submission_id()
        first_submission_id = submission_id

        # A later try is linked to the submission of try 1.
        if try_number > 1:
            first_submission_id = db.new_submission_id()

        attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id="to_be",
                          source=source, your_answer="am", verdict="correct", try_number=try_number,
                          first_submission_id=first_submission_id, graded_by="code",
                          created_at=answered_at + timedelta(seconds=answer_number))
        db.save_attempt(attempt, database_path)


# ---------- the daily goal ----------

def test_the_daily_goal_starts_at_15_and_can_change(database_path):
    assert daily.get_daily_goal(database_path) == 15

    daily.save_daily_goal(20, database_path)
    daily.save_daily_goal(25, database_path)

    assert daily.get_daily_goal(database_path) == 25


@pytest.mark.parametrize("goal", [0, -3, 201])
def test_a_goal_out_of_range_is_refused(database_path, goal):
    with pytest.raises(ValueError):
        daily.save_daily_goal(goal, database_path)


def test_a_broken_saved_goal_gives_the_default(database_path):
    db.save_setting(daily.DAILY_GOAL_SETTING_KEY, "lots", database_path)

    assert daily.get_daily_goal(database_path) == 15


# ---------- answers per day ----------

def test_only_first_targeted_tries_count_as_answers(database_path):
    save_answers(database_path, NOW, 3)
    save_answers(database_path, NOW, 2, try_number=2)
    save_answers(database_path, NOW, 4, source="detected")

    assert daily.get_today_numbers(database_path, NOW)["answers_today"] == 3


def test_answers_are_counted_in_lisbon_days(database_path):
    # 23:30 UTC on 1 July = 00:30 on 2 July in Lisbon (summer time).
    save_answers(database_path, datetime(2026, 7, 1, 23, 30, tzinfo=timezone.utc), 2)

    answers_by_day = daily.count_answers_by_day(db.get_attempts(None, database_path))

    assert answers_by_day == {"2026-07-02": 2}


# ---------- the streak ----------

def make_answers_by_day(counts_by_days_ago, today):
    answers_by_day = {}

    for days_ago, count in counts_by_days_ago.items():
        answers_by_day[(today - timedelta(days=days_ago)).isoformat()] = count

    return answers_by_day


@pytest.mark.parametrize("counts_by_days_ago, streak", [
    ({}, 0),
    ({0: 15}, 1),
    ({0: 15, 1: 15, 2: 20}, 3),
    # Today not reached yet: the streak up to yesterday is not broken.
    ({0: 4, 1: 15, 2: 15}, 2),
    # A missed day breaks it.
    ({0: 15, 2: 15}, 1),
    ({1: 14, 2: 15}, 0),
])
def test_the_streak(counts_by_days_ago, streak):
    today = date(2026, 12, 4)

    assert daily.compute_streak(make_answers_by_day(counts_by_days_ago, today), 15, today) == streak


def test_today_numbers(database_path):
    daily.save_daily_goal(2, database_path)
    save_answers(database_path, NOW - timedelta(days=1), 2)
    save_answers(database_path, NOW, 3)

    assert daily.get_today_numbers(database_path, NOW) == {"answers_today": 3, "goal": 2, "streak": 2,
                                                           "goal_reached": True}


# ---------- the AI counter ----------

def test_the_ai_counter_uses_the_real_stop_point(monkeypatch):
    monkeypatch.setattr(llm, "count_requests_today", lambda model, now=None: 37)
    settings = {"model": "gemini-test", "daily_limit": 500, "daily_limit_margin": 20}

    assert llm.describe_usage_today(settings) == {"used": 37, "stop_at": 480}


def test_the_ai_counter_is_hidden_without_a_limit():
    assert llm.describe_usage_today({"model": "gemini-test", "daily_limit": None, "daily_limit_margin": 20}) is None


def test_the_ai_counter_is_hidden_without_settings(monkeypatch):
    def no_settings():
        raise llm.AIConfigurationError("empty")

    monkeypatch.setattr(llm, "read_ai_settings", no_settings)

    assert llm.describe_usage_today() is None


@pytest.mark.parametrize("used, near_the_limit", [(37, False), (431, False), (432, True), (480, True)])
def test_the_ai_usage_text(used, near_the_limit):
    assert daily.make_ai_usage_text({"used": used, "stop_at": 480}) == ("AI today: " + str(used) + " / 480",
                                                                         near_the_limit)


def test_no_usage_no_text():
    assert daily.make_ai_usage_text(None) is None


def test_the_home_warnings_are_skills_i_can_practise():
    stats = pd.DataFrame([
        {"skill_id": "irregular_verbs", "answers": 3, "score": 1.0, "status": "new", "last_answer": NOW,
         "warning": True},
        {"skill_id": "capitalization", "answers": 0, "score": 0.0, "status": "new", "last_answer": NOW,
         "warning": True},
        {"skill_id": "to_be", "answers": 6, "score": 0.5, "status": "weak", "last_answer": NOW, "warning": False},
    ], columns=mastery.STATS_COLUMNS)

    assert daily.find_warning_skill_ids(stats) == ["irregular_verbs"]


# ---------- the Home page ----------

HOME_PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "home.py")


@pytest.fixture
def home_database(database_path, monkeypatch):
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", database_path)

    return database_path


def open_home_page():
    page = AppTest.from_file(HOME_PAGE_PATH, default_timeout=15)
    page.run()

    return page


def test_home_with_no_answers(home_database):
    page = open_home_page()

    assert len(page.exception) == 0
    assert page.metric[0].value == "0 / 15"
    assert page.metric[1].value == "0 days"


def test_home_shows_my_weak_skill_with_study_now(home_database):
    for answer_number in range(5):
        save_wrong_answer(home_database, "to_be", answer_number)

    page = open_home_page()
    markdown_texts = []

    for markdown_element in page.markdown:
        markdown_texts.append(markdown_element.value)

    assert "**Verb to be** · Weak · 0% in your last 5 answers" in markdown_texts
    assert page.button(key="home_study_now").label == "Study now"


def test_home_saves_a_new_daily_goal(home_database):
    page = open_home_page()
    page.number_input(key="home_goal").set_value(20)
    page.button(key="home_save_goal").click()
    page.run()

    assert daily.get_daily_goal(home_database) == 20
    assert page.metric[0].value == "0 / 20"


def save_wrong_answer(database_path, skill_id, answer_number):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2",
                        prompt_text="Wrong " + str(answer_number) + " ___.", expected_answer="am")
    exercise_id = db.save_exercise(exercise, database_path)
    submission_id = db.new_submission_id()
    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id=skill_id,
                      source="targeted", your_answer="x", verdict="wrong", error_type="grammar", try_number=1,
                      first_submission_id=submission_id, graded_by="code",
                      created_at=datetime.now(timezone.utc) - timedelta(minutes=answer_number + 1))
    db.save_attempt(attempt, database_path)
