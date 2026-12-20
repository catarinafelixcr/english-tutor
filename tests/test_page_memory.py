"""What I chose or typed must survive a visit to another page (2026-12-19). No AI."""

import pytest
from streamlit.testing.v1 import AppTest

from tutor import app_settings, conversation, db, lessons

# One script that shows Practice or another page: Streamlit forgets a widget's value when its page is not drawn.
TWO_PAGES = """
import runpy
import streamlit as st

if st.session_state.get("show") == "other":
    st.write("another page")
else:
    runpy.run_path(PAGE_PATH)
"""


@pytest.fixture
def database_path(tmp_path, monkeypatch, busy_ai):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)

    return test_database_path


def make_page():
    practice_path = str(db.PROJECT_FOLDER / "pages" / "practice.py")

    return AppTest.from_string(TWO_PAGES.replace("PAGE_PATH", repr(practice_path)), default_timeout=30)


def visit_another_page(page):
    page.session_state["show"] = "other"
    page.run()
    page.session_state["show"] = "practice"
    page.run()
    assert not page.exception


def test_a_lesson_and_its_sentence_survive_a_visit_to_another_page(database_path):
    page = make_page()
    page.session_state["practice_lesson"] = lessons.start_lesson("present_perfect", "new")
    page.run()
    exercise_id = page.session_state["practice_exercise_id"]
    visit_another_page(page)

    assert page.session_state["practice_lesson"]["skill_id"] == "present_perfect"
    assert page.selectbox(key="practice_skill_id").value == "present_perfect"
    assert page.session_state["practice_exercise_id"] == exercise_id


def test_every_choice_survives_a_visit_to_another_page(database_path):
    page = make_page().run()
    page.segmented_control(key="practice_exercise_type").set_value("fix_error").run()
    page.segmented_control(key="practice_level").set_value("B1").run()
    page.toggle(key="practice_try_again_mode").set_value(False).run()
    visit_another_page(page)

    assert page.segmented_control(key="practice_exercise_type").value == "fix_error"
    assert page.segmented_control(key="practice_level").value == "B1"
    assert page.toggle(key="practice_try_again_mode").value is False


def test_the_app_keeps_the_level_i_chose_on_practice(database_path, monkeypatch):
    # app.py gives the saved starting level only when this visit has no level yet.
    monkeypatch.setattr("tutor.backup.read_backup_folder", lambda: None)
    app_settings.save_starting_choices("B2", "English", database_path)
    page = AppTest.from_file(str(db.PROJECT_FOLDER / "app.py"), default_timeout=30)
    page.run()
    assert page.session_state["practice_level"] == "B2"

    page = AppTest.from_file(str(db.PROJECT_FOLDER / "app.py"), default_timeout=30)
    page.session_state["practice_last_choices"] = {"practice_level": "B1"}
    page.run()
    assert not page.exception
    assert page.session_state["practice_level"] == "B1"


def test_a_turn_that_is_too_long_is_not_lost(database_path):
    page = AppTest.from_file(str(db.PROJECT_FOLDER / "pages" / "speaking.py"), default_timeout=30)
    page.session_state["speaking_mode"] = "Conversation"
    page.run()
    page.button(key="speaking_start").click().run()
    long_turn = "I work with data " * conversation.MAXIMUM_TURN_WORDS
    page.chat_input(key="speaking_turn").set_value(long_turn.strip()).run()

    assert not page.exception
    assert long_turn.strip() in [code.value for code in page.code]
