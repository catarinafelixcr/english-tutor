"""Tests for tutor/daily.py (Step 3, Part 4): answers per day, the daily goal and the streak."""

from datetime import date, datetime, timedelta, timezone

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from tests.test_llm import set_fake_environment
from tutor import audio, daily, db, llm, mastery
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


def test_the_ai_counter_is_hidden_without_a_limit(monkeypatch):
    # The real path: a .env with no AI_DAILY_LIMIT line (code health P4: the old test used a hand-made dict that
    # read_ai_settings() can never return).
    set_fake_environment(monkeypatch, {"AI_MODEL": "m", "AI_BASE_URL": "https://fake.example", "AI_API_KEY": "fake"})

    assert llm.describe_usage_today() is None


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


def test_the_home_warnings_are_skills_i_can_practise(database_path):
    stats = pd.DataFrame([
        {"skill_id": "irregular_verbs", "answers": 3, "score": 1.0, "status": "new", "last_answer": NOW,
         "warning": True},
        {"skill_id": "capitalization", "answers": 0, "score": 0.0, "status": "new", "last_answer": NOW,
         "warning": True},
        {"skill_id": "to_be", "answers": 6, "score": 0.5, "status": "weak", "last_answer": NOW, "warning": False},
    ], columns=mastery.STATS_COLUMNS)

    assert daily.find_warnings(stats, database_path, NOW) == [("irregular_verbs", 0)]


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


def get_daily_bar_text(page):
    return page.get("progress")[0].proto.text


def get_home_markdown(page):
    markdown_texts = []

    for markdown_element in page.markdown:
        markdown_texts.append(markdown_element.value)

    return " | ".join(markdown_texts)


def get_home_captions(page):
    caption_texts = []

    for caption in page.caption:
        caption_texts.append(caption.value)

    return " | ".join(caption_texts)


def test_home_with_no_answers(home_database):
    page = open_home_page()

    assert len(page.exception) == 0
    assert get_daily_bar_text(page) == "Today 0 / 15"
    assert "Streak: 0 days" in get_home_markdown(page)
    # No coloured box and no metric: a thin bar and plain lines (DESIGN.md, section 9).
    assert len(page.metric) == 0


def test_home_shows_my_weak_skill_with_study_now(home_database):
    for answer_number in range(5):
        save_wrong_answer(home_database, "to_be", answer_number)

    page = open_home_page()

    assert "Verb to be :blue-badge[A2]" in get_home_markdown(page)
    assert "needs work · 0 of 5 right" in get_home_captions(page)
    assert page.button(key="home_study_now").label == "Open the lesson"


def test_home_saves_a_new_daily_goal(home_database):
    page = open_home_page()
    page.number_input(key="home_goal").set_value(20)
    page.button(key="home_save_goal").click()
    page.run()

    assert daily.get_daily_goal(home_database) == 20
    assert get_daily_bar_text(page) == "Today 0 / 20"


def test_home_saves_the_voice_of_the_listen_buttons(home_database):
    page = open_home_page()

    assert page.radio(key="home_voice").value == "British"

    page.radio(key="home_voice").set_value("American")
    page.run()

    assert audio.get_voice(home_database) == "American"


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


def test_home_shows_the_small_mistakes_with_their_count(home_database):
    for answer_number in range(3):
        exercise = Exercise(section="practice", exercise_type="gap", skill_id="past_simple", level="A2",
                            prompt_text="Slip " + str(answer_number) + " ___.", expected_answer="wrote")
        exercise_id = db.save_exercise(exercise, home_database)
        submission_id = db.new_submission_id()
        attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice",
                          skill_id="irregular_verbs", source="detected", your_answer="writed", verdict="wrong",
                          error_type="grammar", try_number=1, first_submission_id=submission_id, graded_by="ai",
                          model="gemini-test", prompt_version="grade@test",
                          created_at=datetime.now(timezone.utc) - timedelta(hours=answer_number + 1))
        db.save_attempt(attempt, home_database)

    page = open_home_page()

    assert "Irregular verb forms :blue-badge[A2]" in get_home_markdown(page)
    assert "3 in the last 14 days" in get_home_captions(page)
    assert page.button(key="home_warning_irregular_verbs").label == "Practise 5 sentences"


@pytest.mark.parametrize("streak, text", [(0, "Streak: 0 days"), (1, "Streak: 1 day"), (4, "Streak: 4 days")])
def test_the_streak_text(streak, text):
    assert daily.make_streak_text(streak) == text


def test_home_has_a_start_practice_button_and_no_step_numbers(database_path, monkeypatch):
    # Browser test, 2026-12-19: one clear way in, and no developer text like "Review comes in Step 7".
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", database_path)
    page = open_home_page()
    captions = []

    for caption in page.caption:
        captions.append(caption.value)

    assert page.button(key="home_start_practice").label == "Start practice"
    assert "Step " not in " ".join(captions) + get_home_markdown(page)
