"""The test copy of my database, for browser tests (2026-12-04). Used by scripts/run_test_app.py.

A browser test answers on purpose (for example verb to be wrong 6 times), which would make my real data wrong. So the
test runs on data/test_tutor.db, a copy of data/tutor.db made with SQLite's backup() and checked like the backups
in tutor/backup.py: the real app may be open and writing at that moment, and a plain file copy could be half-written.
"""

import os
import sqlite3
from pathlib import Path

from tutor import backup, skills


class DatabaseCopyError(Exception):
    """The test copy could not be made (no real database, a damaged copy, or the test app still open)."""


def make_test_copy(real_database_path, test_database_path):
    # Written first as "...db.partial" and checked; only a good copy replaces the old test database.
    real_database_path = Path(real_database_path)
    test_database_path = Path(test_database_path)

    if not real_database_path.exists():
        raise DatabaseCopyError("no real database at " + str(real_database_path) + ": open the app once first")

    partial_path = test_database_path.with_name(test_database_path.name + ".partial")

    if partial_path.exists():
        partial_path.unlink()

    try:
        user_version = backup.copy_database(real_database_path, partial_path)
        backup.check_backup_copy(partial_path, user_version)
    except (sqlite3.Error, backup.BackupError) as error:
        if partial_path.exists():
            partial_path.unlink()

        raise DatabaseCopyError("the copy failed: " + str(error)) from error

    try:
        os.replace(partial_path, test_database_path)
    except PermissionError as error:
        partial_path.unlink()
        raise DatabaseCopyError("the old test database is in use: close the test app (Ctrl+C) and try again") from error

    return test_database_path


def summarize_test_database(test_database_path):
    # For "--check" after a browser test: rows, answers (submissions), answers per skill, and the rows whose skill is
    # not a real skill id (the Step 2 line "every attempt is in the database with a skill tag": it must be 0).
    known_skill_ids = []

    for skill in skills.SKILLS:
        known_skill_ids.append(skill["id"])

    # "with sqlite3.connect()" only commits: the connection must be closed by hand (code health P3).
    connection = sqlite3.connect(test_database_path)

    try:
        attempt_rows = connection.execute("SELECT skill_id, submission_id FROM attempts").fetchall()
    finally:
        connection.close()

    answers_by_skill = {}
    submission_ids = []
    rows_without_skill = 0

    for skill_id, submission_id in attempt_rows:
        if skill_id is None or skill_id not in known_skill_ids:
            rows_without_skill = rows_without_skill + 1
            continue

        if submission_id not in submission_ids:
            submission_ids.append(submission_id)

        answers_by_skill[skill_id] = answers_by_skill.get(skill_id, 0) + 1

    return {"rows": len(attempt_rows), "answers": len(submission_ids), "rows_by_skill": answers_by_skill,
            "rows_without_skill": rows_without_skill}
