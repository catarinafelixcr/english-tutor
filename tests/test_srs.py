"""Tests for Review (Step 7): tutor/srs.py, the mastery rule for reviews, and the pages. No AI."""

from datetime import datetime, timedelta, timezone

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from tutor import db, listening, mastery, srs
from tutor.schemas import Attempt, Exercise, ProblemReport

MONDAY = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)


# ---------- helpers ----------

@pytest.fixture
def database_path(tmp_path, monkeypatch):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)

    return test_database_path


def save_gap(database_path, skill_id="past_simple", level="A2", number=1):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level=level, topic="travel",
                        sub_topic="a trip", prompt_text="Yesterday " + str(number) + " friends ___ (go) home.",
                        expected_answer="went", hint="They left.", model="fake", prompt_version="gap_batch@1")

    return db.save_exercise(exercise, database_path)


def save_answer(database_path, exercise_id, verdict, answered_at=MONDAY, **changes):
    fields = {"submission_id": db.new_submission_id(), "exercise_id": exercise_id, "section": "practice",
              "skill_id": "past_simple", "source": "targeted", "your_answer": "goed", "verdict": verdict,
              "graded_by": "code", "help_level": 1, "created_at": answered_at}
    fields.update(changes)
    db.save_attempts([Attempt(**fields)], database_path)

    return fields["submission_id"]


def read_review(database_path, exercise_id):
    srs.refresh_reviews(database_path)

    return db.get_review(exercise_id, database_path)


# ---------- the boxes ----------

def test_a_mistake_comes_back_the_next_day():
    assert srs.replay_events([(MONDAY, False, False)]) == (1, "2026-12-15")


def test_right_reviews_move_up_the_boxes_until_learned():
    events = [(MONDAY, False, False)]
    answered_at = MONDAY
    expected_boxes = {2: 3, 3: 7, 4: 14, 5: 30}

    for box, day_count in expected_boxes.items():
        answered_at = answered_at + timedelta(days=40)
        events.append((answered_at, True, True))
        assert srs.replay_events(events) == (box, (answered_at + timedelta(days=day_count)).date().isoformat())

    events.append((answered_at + timedelta(days=40), True, True))
    assert srs.replay_events(events) is None


def test_a_wrong_review_goes_back_to_box_one():
    events = [(MONDAY, False, False), (MONDAY + timedelta(days=1), True, True),
              (MONDAY + timedelta(days=4), False, True)]

    assert srs.replay_events(events) == (1, "2026-12-19")


def test_a_right_answer_outside_review_moves_nothing():
    assert srs.replay_events([(MONDAY, True, False)]) is None
    assert srs.replay_events([(MONDAY, False, False), (MONDAY, True, False)]) == (1, "2026-12-15")


def test_the_day_is_the_lisbon_day():
    # 23:30 UTC on 1 July is already 2 July in Lisbon (summer time).
    assert srs.make_due_date(datetime(2026, 7, 1, 23, 30, tzinfo=timezone.utc), 1) == "2026-07-03"


# ---------- which answers come back ----------

def test_wrong_and_partial_come_back_and_right_does_not(database_path):
    wrong_id = save_gap(database_path, number=1)
    partial_id = save_gap(database_path, number=2)
    right_id = save_gap(database_path, number=3)
    save_answer(database_path, wrong_id, "wrong", error_type="grammar")
    save_answer(database_path, partial_id, "partial", error_type="grammar")
    save_answer(database_path, right_id, "correct")

    assert read_review(database_path, wrong_id) == (1, "2026-12-15")
    assert read_review(database_path, partial_id) == (1, "2026-12-15")
    assert read_review(database_path, right_id) is None


def test_a_detected_mistake_brings_the_sentence_back(database_path):
    exercise_id = save_gap(database_path)
    submission_id = save_answer(database_path, exercise_id, "correct")
    detected = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice",
                       skill_id="irregular_verbs", source="detected", your_answer="goed", verdict="wrong",
                       error_type="grammar", graded_by="code", created_at=MONDAY)

    # The same answer saved in two steps only in this test: save_attempts() refuses a second save on purpose.
    with db.connect(database_path) as connection:
        connection.execute("DELETE FROM attempts")

    targeted = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice",
                       skill_id="past_simple", source="targeted", your_answer="goed", verdict="correct",
                       graded_by="code", created_at=MONDAY)
    db.save_attempts([targeted, detected], database_path)

    assert read_review(database_path, exercise_id) == (1, "2026-12-15")


def test_an_answer_i_saw_comes_back_and_a_later_try_does_not_help(database_path):
    seen_id = save_gap(database_path, number=1)
    save_answer(database_path, seen_id, "correct", help_level=4)
    tried_id = save_gap(database_path, number=2)
    first_id = save_answer(database_path, tried_id, "wrong", error_type="grammar")
    save_answer(database_path, tried_id, "correct", try_number=2, first_submission_id=first_id)

    assert read_review(database_path, seen_id) == (1, "2026-12-15")
    assert read_review(database_path, tried_id) == (1, "2026-12-15")


def test_reported_answers_and_sentences_never_come_back(database_path):
    bad_id = save_gap(database_path, number=1)
    wrong_grade_id = save_gap(database_path, number=2)
    bad_submission = save_answer(database_path, bad_id, "wrong", error_type="grammar")
    wrong_grade_submission = save_answer(database_path, wrong_grade_id, "wrong", error_type="grammar")
    assert read_review(database_path, bad_id) is not None

    db.save_problem_report(ProblemReport(exercise_id=bad_id, submission_id=bad_submission, kind="bad_sentence"),
                           database_path)
    db.save_problem_report(ProblemReport(exercise_id=wrong_grade_id, submission_id=wrong_grade_submission,
                                         kind="wrong_grade"), database_path)

    assert read_review(database_path, bad_id) is None
    assert read_review(database_path, wrong_grade_id) is None


def test_study_activities_never_come_back(database_path):
    exercise_id = save_gap(database_path)
    save_answer(database_path, exercise_id, "wrong", section="learn", source="study", error_type="grammar")

    assert read_review(database_path, exercise_id) is None


# ---------- due today ----------

def test_due_reviews_are_the_oldest_first_and_at_most_twenty_a_day(database_path):
    exercise_ids = []

    for number in range(25):
        exercise_id = save_gap(database_path, number=number)
        save_answer(database_path, exercise_id, "wrong", MONDAY - timedelta(days=number), error_type="grammar")
        exercise_ids.append(exercise_id)

    srs.refresh_reviews(database_path)
    tuesday = MONDAY + timedelta(days=1)
    due_ids = srs.get_due_exercise_ids(database_path, tuesday)

    assert len(due_ids) == 20
    assert due_ids[0] == exercise_ids[-1]

    save_answer(database_path, due_ids[0], "correct", tuesday, section="review")
    srs.refresh_reviews(database_path)

    assert srs.count_reviews_done_today(database_path, tuesday) == 1
    assert len(srs.get_due_exercise_ids(database_path, tuesday)) == 19
    assert due_ids[0] not in srs.get_due_exercise_ids(database_path, tuesday)
    # The next day, 20 again (here only 24 are left in all).
    assert len(srs.get_due_exercise_ids(database_path, tuesday + timedelta(days=1))) == 20


def test_nothing_is_due_on_the_day_of_the_mistake(database_path):
    exercise_id = save_gap(database_path)
    save_answer(database_path, exercise_id, "wrong", error_type="grammar")
    srs.refresh_reviews(database_path)

    assert srs.get_due_exercise_ids(database_path, MONDAY) == []
    assert srs.get_due_exercise_ids(database_path, MONDAY + timedelta(days=1)) == [exercise_id]


# ---------- Writing and Translate: a new sentence ----------

def save_text(database_path, prompt_text="Write about your trip."):
    exercise = Exercise(section="writing", skill_id="writing_general", level="A2", topic="travel",
                        prompt_text=prompt_text)

    return db.save_exercise(exercise, database_path)


def save_text_mistake(database_path, exercise_id):
    return save_answer(database_path, exercise_id, "wrong", section="writing", source="detected",
                       error_type="grammar", your_answer="I goed home.")


def test_a_writing_mistake_comes_back_as_a_new_sentence(database_path):
    text_id = save_text(database_path)
    gap_id = save_gap(database_path)
    submission_id = save_text_mistake(database_path, text_id)

    assert read_review(database_path, text_id) is None
    assert db.get_review(gap_id, database_path) == (1, "2026-12-15")

    # Again: the same sentence, not one more.
    srs.refresh_reviews(database_path)
    assert db.get_review_replacements(database_path) == {(submission_id, "past_simple"): gap_id}


def test_two_mistakes_never_share_a_sentence_and_wait_when_there_is_none(database_path):
    gap_id = save_gap(database_path)
    first_id = save_text_mistake(database_path, save_text(database_path, "One."))
    second_id = save_text_mistake(database_path, save_text(database_path, "Two."))
    srs.refresh_reviews(database_path)

    assert db.get_review_replacements(database_path) == {(first_id, "past_simple"): gap_id}

    new_gap_id = save_gap(database_path, number=2)
    srs.refresh_reviews(database_path)

    assert db.get_review_replacements(database_path)[(second_id, "past_simple")] == new_gap_id


def test_a_bank_skill_gets_a_bank_sentence(database_path):
    text_id = save_text(database_path)
    save_answer(database_path, text_id, "wrong", section="writing", source="detected", error_type="grammar",
                skill_id="to_be")
    srs.refresh_reviews(database_path)
    replacement_ids = list(db.get_review_replacements(database_path).values())

    assert len(replacement_ids) == 1
    assert db.get_exercise(replacement_ids[0], database_path).skill_id == "to_be"


def test_a_naturalness_tip_is_not_a_mistake(database_path):
    save_gap(database_path)
    save_answer(database_path, save_text(database_path), "correct", section="writing", source="detected",
                error_type="naturalness")
    srs.refresh_reviews(database_path)

    assert db.get_review_replacements(database_path) == {}


# ---------- mastery ----------

def test_a_review_within_seven_days_does_not_count_for_mastery(database_path):
    exercise_id = save_gap(database_path)
    save_answer(database_path, exercise_id, "wrong", MONDAY, error_type="grammar")
    save_answer(database_path, exercise_id, "correct", MONDAY + timedelta(days=1), section="review")
    save_answer(database_path, exercise_id, "correct", MONDAY + timedelta(days=9), section="review")

    stats = mastery.load_skill_stats(database_path, MONDAY + timedelta(days=10))
    past_simple = stats[stats["skill_id"] == "past_simple"].iloc[0]

    assert past_simple["answers"] == 2


# ---------- the texts ----------

def test_next_review_texts():
    assert srs.make_next_review_text(None, MONDAY).startswith("A sentence you get wrong")
    assert srs.make_next_review_text("2026-12-15", MONDAY) == "The next one comes tomorrow."
    assert srs.make_next_review_text("2026-12-26", MONDAY) == "The next one comes on 26 December."
    assert srs.make_next_review_text("2026-12-14", MONDAY).startswith("That is enough for today")


# ---------- the pages ----------

def run_page(page_name, memory=None):
    page = AppTest.from_file(str(db.PROJECT_FOLDER / "pages" / page_name), default_timeout=30)

    for memory_key, value in (memory or {}).items():
        page.session_state[memory_key] = value

    return page.run()


@pytest.fixture
def opened_pages(monkeypatch):
    # The page test runs one page alone, so a switch is only written down.
    pages = []

    def remember_the_page(page_path):
        pages.append(page_path)
        st.stop()

    monkeypatch.setattr(st, "switch_page", remember_the_page)

    return pages


def save_due_gap(database_path):
    exercise_id = save_gap(database_path)
    save_answer(database_path, exercise_id, "wrong", datetime.now(timezone.utc) - timedelta(days=2),
                error_type="grammar")

    return exercise_id


def test_review_page_with_nothing_due(database_path):
    page = run_page("review.py")

    assert not page.exception
    assert "Nothing to review now." in page.markdown[0].value


def test_review_page_opens_the_practice_page(database_path, opened_pages):
    exercise_id = save_due_gap(database_path)
    page = run_page("review.py")
    assert "1 sentence to review." in page.markdown[0].value

    page.button(key="review_start").click().run()

    assert opened_pages == ["pages/practice.py"]
    assert page.session_state["practice_review_id"] == exercise_id


def test_a_review_on_the_practice_page_is_saved_and_moves_the_box(database_path, opened_pages):
    exercise_id = save_due_gap(database_path)
    page = run_page("practice.py", {"practice_review_id": exercise_id})
    assert not page.exception

    page.text_input[0].set_value("went")
    page.button(key="practice_check").click().run()
    assert not page.exception

    attempts = db.get_attempts(None, database_path)
    assert list(attempts["section"]) == ["practice", "review"]
    assert db.get_review(exercise_id, database_path)[0] == 2
    assert "It comes back in 3 days." in [caption.value for caption in page.caption]

    page.button(key="practice_next").click().run()
    assert opened_pages == ["pages/review.py"]
    assert page.session_state["practice_review_id"] is None
    assert page.session_state["review_continue"]


def test_a_dictation_comes_back_on_the_listening_page(database_path, opened_pages):
    exercise = Exercise(section="listening", skill_id="listening", level="A2", topic="travel", sub_topic="a trip",
                        prompt_text="The train leaves at nine.", expected_answer="The train leaves at nine.",
                        model="fake", prompt_version=listening.PROMPT_NAMES[listening.DICTATION] + "@1")
    exercise_id = db.save_exercise(exercise, database_path)
    save_answer(database_path, exercise_id, "wrong", datetime.now(timezone.utc) - timedelta(days=2),
                section="listening", skill_id="listening", error_type="vocabulary")

    page = run_page("review.py", {"review_continue": True})
    assert opened_pages == ["pages/listening.py"]
    assert page.session_state["listening_review_id"] == exercise_id

    page = run_page("listening.py", {"listening_review_id": exercise_id})
    assert not page.exception
    page.text_input[0].set_value("The train leaves at nine")
    page.button[[button.label for button in page.button].index("Check")].click().run()

    assert not page.exception
    assert db.get_attempts(None, database_path)["section"].iloc[-1] == "review"
    assert db.get_review(exercise_id, database_path)[0] == 2


def test_home_shows_the_reviews_due(database_path):
    save_due_gap(database_path)
    page = run_page("home.py")

    assert not page.exception
    assert "1 sentence to review." in [markdown.value for markdown in page.markdown]
