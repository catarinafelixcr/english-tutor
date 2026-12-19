"""Tests for the level test (Step 10): tutor/level_test.py and its part of the Settings page. No AI."""

import pytest
from streamlit.testing.v1 import AppTest

from tutor import app_settings, backup, db, level_test, mastery, skills, srs

PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "settings.py")


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)
    monkeypatch.setattr(backup, "read_backup_folder", lambda: None)

    return test_database_path


@pytest.mark.parametrize("level", skills.VALID_LEVELS)
def test_every_level_has_five_different_sentences(database_path, level):
    sentences = level_test.choose_sentences(level, database_path)
    skill_ids = []

    for exercise_id, exercise in sentences:
        skill_ids.append(exercise.skill_id)
        assert skills.get_skill(exercise.skill_id)["level"] == level

    assert len({exercise_id for exercise_id, exercise in sentences}) == 5
    assert len(set(skill_ids)) == min(5, len(level_test.get_bank_skill_ids(level)))


def test_the_answers_are_saved_once_and_change_no_score_and_no_review(database_path):
    sentences = level_test.choose_sentences("A2", database_path)
    my_answers = [sentences[0][1].expected_answer, "", "zzz", "zzz", "zzz"]
    submission_ids = ["s1", "s2", "s3", "s4", "s5"]

    for click in range(2):
        assert level_test.check_level(sentences, my_answers, submission_ids, database_path) == 1

    attempts = db.get_attempts(None, database_path)
    srs.refresh_reviews(database_path)

    assert len(attempts) == 5
    assert set(attempts["source"]) == {"study"}
    assert len(mastery.load_skill_stats(database_path)) == 0
    assert db.get_next_due_date(database_path) is None


def test_four_of_five_pass():
    assert level_test.passes(4, 5)
    assert not level_test.passes(3, 5)
    assert level_test.get_next_level("C1") is None


def answer_the_level(page, right_count):
    sentences = page.session_state["level_test"]["sentences"]

    for position, (exercise_id, exercise) in enumerate(sentences):
        if position < right_count:
            page.text_input[position].set_value(exercise.expected_answer)

    page.button(key="level_test_next").click().run()
    assert not page.exception


def test_the_test_on_the_page_sets_the_level(database_path):
    page = AppTest.from_file(PAGE_PATH, default_timeout=30).run()
    page.button(key="settings_start_test").click().run()
    answer_the_level(page, 5)
    answer_the_level(page, 4)
    answer_the_level(page, 3)

    assert app_settings.get_starting_level(database_path) == "B2"
    assert page.selectbox(key="settings_level").value == "B2"
    assert "Start at B2. Right answers: A2: 5 of 5, B1: 4 of 5, B2: 3 of 5." in [
        markdown.value for markdown in page.markdown]
