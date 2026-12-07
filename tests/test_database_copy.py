"""Tests for the test copy of the database (tutor/database_copy.py, the setting in db.py, the banner in app.py)."""

import gc
import sqlite3
import warnings
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from tutor import backup, database_copy, db, skills
from tutor.schemas import Attempt, Exercise

APP_PATH = str(db.PROJECT_FOLDER / "app.py")


def save_one_answer(database_path, skill_id):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2",
                        prompt_text="I ___ here (" + skill_id + ").", expected_answer="am")
    exercise_id = db.save_exercise(exercise, database_path)
    submission_id = db.new_submission_id()
    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id=skill_id,
                      source="targeted", your_answer="am", verdict="correct", try_number=1,
                      first_submission_id=submission_id, graded_by="code")
    db.save_attempt(attempt, database_path)


@pytest.fixture
def real_database_path(tmp_path):
    path = tmp_path / "tutor.db"
    db.init_db(path)
    save_one_answer(path, "to_be")

    return path


# ---------- the setting ----------

@pytest.mark.parametrize("environment", [{}, {db.DATABASE_PATH_VARIABLE: ""}, {db.DATABASE_PATH_VARIABLE: "  "}])
def test_no_setting_means_the_real_database(environment):
    assert db.read_database_path(environment) == db.REAL_DATABASE_PATH


def test_the_setting_gives_another_database():
    environment = {db.DATABASE_PATH_VARIABLE: str(db.TEST_DATABASE_PATH)}

    assert db.read_database_path(environment) == db.TEST_DATABASE_PATH
    assert db.is_test_database(db.TEST_DATABASE_PATH)
    assert not db.is_test_database(db.REAL_DATABASE_PATH)


# ---------- the copy ----------

def test_the_copy_has_my_answers_and_replaces_the_old_copy(real_database_path, tmp_path):
    test_database_path = tmp_path / "test_tutor.db"
    test_database_path.write_text("an old test copy")

    database_copy.make_test_copy(real_database_path, test_database_path)

    assert len(db.get_attempts(None, test_database_path)) == 1
    assert not (tmp_path / "test_tutor.db.partial").exists()

    with sqlite3.connect(test_database_path) as connection:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION

    # Answers in the copy never reach the real database.
    save_one_answer(test_database_path, "past_simple")

    assert len(db.get_attempts(None, real_database_path)) == 1


def test_no_real_database_stops(tmp_path):
    with pytest.raises(database_copy.DatabaseCopyError):
        database_copy.make_test_copy(tmp_path / "missing.db", tmp_path / "test_tutor.db")


def test_a_damaged_copy_keeps_the_old_test_copy(real_database_path, tmp_path, monkeypatch):
    test_database_path = tmp_path / "test_tutor.db"
    test_database_path.write_text("the old test copy")

    def damaged(copy_path, expected_user_version):
        raise backup.BackupError("the copy is damaged")

    monkeypatch.setattr(backup, "check_backup_copy", damaged)

    with pytest.raises(database_copy.DatabaseCopyError):
        database_copy.make_test_copy(real_database_path, test_database_path)

    assert test_database_path.read_text() == "the old test copy"
    assert not (tmp_path / "test_tutor.db.partial").exists()


# ---------- --check ----------

def test_the_summary_counts_answers_and_rows_with_no_real_skill(real_database_path, monkeypatch):
    save_one_answer(real_database_path, "past_simple")
    save_one_answer(real_database_path, "past_simple")

    summary = database_copy.summarize_test_database(real_database_path)

    assert summary == {"rows": 3, "answers": 3, "rows_by_skill": {"to_be": 1, "past_simple": 2},
                       "rows_without_skill": 0}

    skills_without_to_be = []

    for skill in skills.SKILLS:
        if skill["id"] != "to_be":
            skills_without_to_be.append(skill)

    monkeypatch.setattr(skills, "SKILLS", skills_without_to_be)

    assert database_copy.summarize_test_database(real_database_path)["rows_without_skill"] == 1


# ---------- the banner ----------

def fail_if_a_backup_runs(*arguments):
    raise AssertionError("no backup of the test copy")


def test_the_test_database_shows_the_banner_and_makes_no_backup(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", tmp_path / "test_tutor.db")
    monkeypatch.setattr(backup, "run_automatic_backup", fail_if_a_backup_runs)

    page = AppTest.from_file(APP_PATH, default_timeout=30)
    page.run()

    assert len(page.exception) == 0
    markdown_texts = []

    for markdown_element in page.markdown:
        markdown_texts.append(markdown_element.value)

    # Orange, not red: red means only "the wrong form" (docs/DESIGN.md, Q2).
    banner_text = markdown_texts[0]

    assert banner_text.startswith(":orange[:material/science: **TEST DATABASE**] :orange[")
    assert r"test\_tutor.db" in banner_text
    assert len(page.error) == 0


def test_the_real_database_has_no_banner(tmp_path, monkeypatch):
    real_path = tmp_path / "tutor.db"
    monkeypatch.setattr(db, "REAL_DATABASE_PATH", real_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", real_path)
    monkeypatch.setattr(backup, "run_automatic_backup", lambda database_path, backup_folder: ("ok", ""))

    page = AppTest.from_file(APP_PATH, default_timeout=30)
    page.run()

    assert len(page.exception) == 0
    assert len(page.error) == 0
    assert Path(real_path).exists()


def test_the_summary_closes_its_connection(real_database_path):
    # Code health P3 (2026-12-05): "with sqlite3.connect(...)" only commits, it does not close. Python 3.13 warns
    # (ResourceWarning) when a connection that was never closed is thrown away; gc.collect() throws it away now.
    with warnings.catch_warnings(record=True) as caught_warnings:
        warnings.simplefilter("always")
        database_copy.summarize_test_database(real_database_path)
        gc.collect()

    resource_warnings = []

    for caught_warning in caught_warnings:
        if issubclass(caught_warning.category, ResourceWarning):
            resource_warnings.append(str(caught_warning.message))

    assert resource_warnings == []
