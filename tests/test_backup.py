"""Tests for tutor/backup.py: copies of the database in a temporary folder."""

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from tutor import backup, db


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "data" / "tutor.db"
    path.parent.mkdir()
    db.init_db(path)

    return path


def make_moment(day, hour=12, minute=0, second=0):
    return datetime(2026, 12, day, hour, minute, second, tzinfo=timezone.utc)


def count_skills(path):
    connection = sqlite3.connect(path)
    skill_count = connection.execute("SELECT COUNT(*) FROM skills").fetchone()[0]
    connection.close()

    return skill_count


def test_backup_name_holds_the_utc_time():
    lisbon_moment = datetime(2026, 12, 3, 21, 4, 5, tzinfo=backup.LOCAL_TIME_ZONE)
    backup_name = backup.make_backup_name(lisbon_moment)

    assert backup_name == "tutor_backup_2026-12-03T21-04-05Z.db"
    assert backup.read_backup_time(backup_name) == make_moment(3, 21, 4, 5)


def test_a_name_that_does_not_follow_the_pattern_has_no_time():
    assert backup.read_backup_time("tutor_backup_hello.db") is None
    assert backup.read_backup_time("notes.txt") is None
    assert backup.read_backup_time("tutor_backup_2026-12-03T21-04-05Z.db.partial") is None


def test_the_copy_can_be_read_and_has_the_same_version(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    backup_path, removed_paths = backup.back_up_database(database_path, backup_folder, make_moment(3))

    assert backup_path.is_file()
    assert removed_paths == []
    assert count_skills(backup_path) == count_skills(database_path)

    connection = sqlite3.connect(backup_path)
    assert connection.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION
    connection.close()


def test_no_partial_file_stays_after_a_good_copy(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    backup.back_up_database(database_path, backup_folder, make_moment(3))

    partial_files = list(backup_folder.glob("*.partial"))

    assert partial_files == []


def test_twelve_backups_leave_the_newest_ten(database_path, tmp_path):
    backup_folder = tmp_path / "copies"

    for day in range(1, 13):
        backup.back_up_database(database_path, backup_folder, make_moment(day))

    kept_paths = backup.list_backups(backup_folder)
    kept_days = []

    for kept_path in kept_paths:
        kept_days.append(backup.read_backup_time(kept_path).day)

    assert len(kept_paths) == 10
    assert kept_days == [3, 4, 5, 6, 7, 8, 9, 10, 11, 12]


def test_other_files_in_the_folder_are_never_touched(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    backup_folder.mkdir()

    other_paths = [backup_folder / "notes.txt", backup_folder / "tutor.db", backup_folder / "tutor_backup_mine.db"]

    for other_path in other_paths:
        other_path.write_text("mine")

    for day in range(1, 13):
        backup.back_up_database(database_path, backup_folder, make_moment(day))

    for other_path in other_paths:
        assert other_path.read_text() == "mine"


def test_a_missing_database_gives_a_clear_error(tmp_path):
    with pytest.raises(backup.BackupError, match="no database"):
        backup.back_up_database(tmp_path / "missing.db", tmp_path / "copies")


def test_the_same_second_twice_is_refused_and_the_first_copy_stays(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    first_path, removed_paths = backup.back_up_database(database_path, backup_folder, make_moment(3))

    with pytest.raises(backup.BackupError, match="already exists"):
        backup.back_up_database(database_path, backup_folder, make_moment(3))

    assert first_path.is_file()


def test_a_damaged_copy_is_removed_and_reported(database_path, tmp_path, monkeypatch):
    def fake_integrity_failure(copy_path, expected_user_version):
        raise backup.BackupError("the copy is damaged (integrity check: fake)")

    monkeypatch.setattr(backup, "check_backup_copy", fake_integrity_failure)
    backup_folder = tmp_path / "copies"

    with pytest.raises(backup.BackupError, match="damaged"):
        backup.back_up_database(database_path, backup_folder, make_moment(3))

    assert list(backup_folder.iterdir()) == []


def test_a_damaged_file_fails_the_check(tmp_path):
    damaged_path = tmp_path / "damaged.db"
    damaged_path.write_bytes(b"this is not a database at all" * 100)

    with pytest.raises((backup.BackupError, sqlite3.DatabaseError)):
        backup.check_backup_copy(damaged_path, db.SCHEMA_VERSION)


def test_backup_today_uses_the_lisbon_day(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    backup.back_up_database(database_path, backup_folder, make_moment(3, 23, 30))

    # 23:30 UTC on 3 December is 23:30 in Lisbon (winter time): still the 3rd.
    assert backup.has_backup_today(backup_folder, make_moment(3, 23, 50)) is True
    assert backup.has_backup_today(backup_folder, make_moment(4, 0, 10)) is False


def test_an_empty_or_missing_folder_has_no_backup_today(tmp_path):
    assert backup.has_backup_today(tmp_path / "missing", make_moment(3)) is False
    assert backup.list_backups(tmp_path / "missing") == []


def test_automatic_backup_runs_once_a_day(database_path, tmp_path):
    backup_folder = tmp_path / "copies"

    first_status, first_message = backup.run_automatic_backup(database_path, backup_folder, make_moment(3, 9))
    second_status, second_message = backup.run_automatic_backup(database_path, backup_folder, make_moment(3, 18))
    next_day_status, next_day_message = backup.run_automatic_backup(database_path, backup_folder, make_moment(4, 9))

    assert first_status == "done"
    assert second_status == "already_today"
    assert next_day_status == "done"
    assert len(backup.list_backups(backup_folder)) == 2


def test_automatic_backup_without_a_folder_is_only_a_warning(database_path):
    status, message = backup.run_automatic_backup(database_path, None)

    assert status == "not_set"
    assert "BACKUP_FOLDER" in message


def test_automatic_backup_never_raises(tmp_path):
    status, message = backup.run_automatic_backup(tmp_path / "missing.db", tmp_path / "copies", make_moment(3))

    assert status == "failed"
    assert "no database" in message


def test_backup_folder_from_the_environment(monkeypatch, tmp_path):
    monkeypatch.setattr(backup, "load_dotenv", lambda: None)

    monkeypatch.setenv("BACKUP_FOLDER", "  ")
    assert backup.read_backup_folder() is None

    monkeypatch.delenv("BACKUP_FOLDER")
    assert backup.read_backup_folder() is None

    monkeypatch.setenv("MY_CLOUD", str(tmp_path))
    monkeypatch.setenv("BACKUP_FOLDER", "%MY_CLOUD%/copies")
    expanded_folder = backup.read_backup_folder()

    # %VAR% is expanded on Windows; on Linux (GitHub Actions later) os.path.expandvars only knows $VAR.
    if "%" not in str(expanded_folder):
        assert expanded_folder == Path(str(tmp_path) + "/copies")


def test_same_disk_warning(tmp_path):
    project_folder = tmp_path / "project"
    same_disk_folder = tmp_path / "copies"
    cloud_folder = tmp_path / "OneDrive" / "copies"

    assert backup.same_disk_warning(same_disk_folder, project_folder) is not None
    assert backup.same_disk_warning(cloud_folder, project_folder) is None


def test_old_copies_removed_only_after_a_good_new_copy(database_path, tmp_path, monkeypatch):
    backup_folder = tmp_path / "copies"

    for day in range(1, 11):
        backup.back_up_database(database_path, backup_folder, make_moment(day))

    def fake_integrity_failure(copy_path, expected_user_version):
        raise backup.BackupError("the copy is damaged (integrity check: fake)")

    monkeypatch.setattr(backup, "check_backup_copy", fake_integrity_failure)

    with pytest.raises(backup.BackupError):
        backup.back_up_database(database_path, backup_folder, make_moment(11))

    assert len(backup.list_backups(backup_folder)) == 10
    assert backup.read_backup_time(backup.list_backups(backup_folder)[0]) == make_moment(1)


def test_a_locked_old_copy_does_not_make_the_backup_fail(database_path, tmp_path, monkeypatch):
    backup_folder = tmp_path / "copies"

    for day in range(1, 11):
        backup.back_up_database(database_path, backup_folder, make_moment(day))

    real_unlink = Path.unlink

    def unlink_with_a_lock(path, missing_ok=False):
        if "2026-12-01" in path.name:
            raise PermissionError("locked by OneDrive")

        real_unlink(path, missing_ok)

    monkeypatch.setattr(Path, "unlink", unlink_with_a_lock)

    backup_path, removed_paths = backup.back_up_database(database_path, backup_folder, make_moment(11))

    # The new copy is saved; the locked oldest copy stays until next time.
    assert backup_path.is_file()
    assert removed_paths == []
    assert len(backup.list_backups(backup_folder)) == 11


def test_one_second_apart_is_two_copies(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    first_moment = make_moment(3)
    backup.back_up_database(database_path, backup_folder, first_moment)
    backup.back_up_database(database_path, backup_folder, first_moment + timedelta(seconds=1))

    assert len(backup.list_backups(backup_folder)) == 2


# ---------- restore a copy (Step 10) ----------

def add_one_setting(path, key, value):
    connection = sqlite3.connect(path)
    connection.execute("CREATE TABLE IF NOT EXISTS restore_check (key TEXT, value TEXT)")
    connection.execute("INSERT INTO restore_check VALUES (?, ?)", (key, value))
    connection.commit()
    connection.close()


def read_restore_check(path):
    connection = sqlite3.connect(path)
    rows = connection.execute("SELECT key, value FROM restore_check ORDER BY key").fetchall()
    connection.close()

    return rows


def test_restore_puts_the_old_copy_back_and_keeps_a_safety_copy(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    add_one_setting(database_path, "before", "old")
    backup_path, removed_paths = backup.back_up_database(database_path, backup_folder, make_moment(10))
    add_one_setting(database_path, "after", "new")

    safety_path = backup.restore_database(backup_path, database_path, db.SCHEMA_VERSION, make_moment(11))

    assert read_restore_check(database_path) == [("before", "old")]
    assert read_restore_check(safety_path) == [("after", "new"), ("before", "old")]
    assert safety_path.parent == database_path.parent / "backups"
    assert safety_path.name == "tutor_before_restore_2026-12-11T12-00-00Z.db"


def test_the_safety_copy_never_enters_the_backup_folder(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    backup_path, removed_paths = backup.back_up_database(database_path, backup_folder, make_moment(10))

    backup.restore_database(backup_path, database_path, db.SCHEMA_VERSION, make_moment(11))

    assert backup.list_backups(backup_folder) == [backup_path]


def test_restore_refuses_a_copy_from_a_newer_app(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    backup_path, removed_paths = backup.back_up_database(database_path, backup_folder, make_moment(10))
    connection = sqlite3.connect(backup_path)
    connection.execute("PRAGMA user_version = " + str(db.SCHEMA_VERSION + 1))
    connection.close()
    add_one_setting(database_path, "after", "new")

    with pytest.raises(backup.BackupError, match="newer"):
        backup.restore_database(backup_path, database_path, db.SCHEMA_VERSION, make_moment(11))

    assert read_restore_check(database_path) == [("after", "new")]
    assert not (database_path.parent / "backups").exists()


def test_restore_refuses_a_file_that_is_not_a_database(database_path, tmp_path):
    broken_path = tmp_path / "tutor_backup_2026-12-10T12-00-00Z.db"
    broken_path.write_text("this is not a database")
    add_one_setting(database_path, "after", "new")

    with pytest.raises(backup.BackupError):
        backup.restore_database(broken_path, database_path, db.SCHEMA_VERSION, make_moment(11))

    assert read_restore_check(database_path) == [("after", "new")]


def test_a_restored_copy_opens_with_init_db(database_path, tmp_path):
    backup_folder = tmp_path / "copies"
    backup_path, removed_paths = backup.back_up_database(database_path, backup_folder, make_moment(10))

    backup.restore_database(backup_path, database_path, db.SCHEMA_VERSION, make_moment(11))
    db.init_db(database_path)

    assert count_skills(database_path) > 0
