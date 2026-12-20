"""Tests for Settings (Step 10): tutor/app_settings.py and the page."""

import pytest
from streamlit.testing.v1 import AppTest

from tutor import app_settings, audio, backup, daily, db

PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "settings.py")


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)
    # Never the real backup folder of .env.
    monkeypatch.setattr(backup, "read_backup_folder", lambda: None)

    return test_database_path


def test_the_first_visit_has_safe_values_and_a_damaged_one_too(database_path):
    assert app_settings.get_starting_level(database_path) == "A2"
    assert app_settings.get_explanation_language(database_path) == "English"

    db.save_setting(app_settings.LEVEL_KEY, "Z9", database_path)
    db.save_setting(app_settings.LANGUAGE_KEY, "Klingon", database_path)

    assert app_settings.get_starting_level(database_path) == "A2"
    assert app_settings.get_explanation_language(database_path) == "English"


def test_an_unknown_choice_is_never_saved(database_path):
    with pytest.raises(ValueError):
        app_settings.save_starting_choices("Z9", "English", database_path)


def test_the_page_saves_every_choice(database_path):
    page = AppTest.from_file(PAGE_PATH, default_timeout=30).run()
    assert page.radio(key="settings_voice").value == "British"

    page.selectbox(key="settings_level").set_value("B1")
    page.number_input(key="settings_goal").set_value(20)
    page.radio(key="settings_language").set_value("Portuguese")
    page.radio(key="settings_voice").set_value("American")
    page.button(key="settings_save").click().run()

    assert not page.exception
    assert app_settings.get_starting_level(database_path) == "B1"
    assert app_settings.get_explanation_language(database_path) == "Portuguese"
    assert daily.get_daily_goal(database_path) == 20
    assert audio.get_voice(database_path) == "American"
    assert page.session_state["practice_level"] == "B1"


def test_a_copy_of_the_data(database_path, tmp_path, monkeypatch):
    backup_folder = tmp_path / "copies"
    backup_folder.mkdir()
    monkeypatch.setattr(backup, "read_backup_folder", lambda: backup_folder)
    monkeypatch.setattr(db, "is_test_database", lambda: False)
    page = AppTest.from_file(PAGE_PATH, default_timeout=30).run()
    page.button(key="settings_backup").click().run()

    assert not page.exception
    assert len(backup.list_backups(backup_folder)) == 1


def test_put_an_old_copy_back(database_path, tmp_path, monkeypatch):
    backup_folder = tmp_path / "copies"
    backup.back_up_database(database_path, backup_folder)
    daily.save_daily_goal(30, database_path)
    monkeypatch.setattr(backup, "read_backup_folder", lambda: backup_folder)
    page = AppTest.from_file(PAGE_PATH, default_timeout=30).run()

    # The button waits for the check box.
    assert page.button(key="settings_restore").disabled
    page.checkbox(key="settings_restore_understood").check().run()
    page.button(key="settings_restore").click().run()

    assert not page.exception
    assert daily.get_daily_goal(database_path) == daily.DEFAULT_DAILY_GOAL
    safety_copies = list((database_path.parent / "backups").glob(backup.SAFETY_FILE_PREFIX + "*.db"))
    assert len(safety_copies) == 1
    assert daily.get_daily_goal(safety_copies[0]) == 30


def test_the_slip_switches(database_path):
    assert app_settings.is_check_on("spelling", database_path)
    page = AppTest.from_file(PAGE_PATH, default_timeout=30).run()
    page.toggle(key="settings_check_spelling").set_value(False)
    page.button(key="settings_save").click().run()

    assert not page.exception
    assert not app_settings.is_check_on("spelling", database_path)
    assert app_settings.is_check_on("capitalization", database_path)
    assert db.get_switched_off_skill_ids(database_path) == ["spelling"]

    with pytest.raises(ValueError):
        app_settings.save_check("past_simple", False, database_path)
