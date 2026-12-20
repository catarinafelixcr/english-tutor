"""Copies of the database in a folder I choose (BACKUP_FOLDER in .env), keeping the last 10.

Why: data/ is in .gitignore, so the database never goes to GitHub. On 2026-12-03 I lost my computer and the
whole database with it. The copies in data/backups/ (made before a migration) were on the same disk, so they
were lost too. A folder in OneDrive is copied to the cloud.

How:
- The copy uses SQLite's own backup() function, not a file copy: it is safe even while the app writes.
- A new copy is first written as "...db.partial", checked (PRAGMA integrity_check and the same user_version),
  and only then renamed to "...db". A broken copy is never counted as a backup.
- The file name holds the UTC time, so sorting the names sorts the copies from oldest to newest:
  tutor_backup_2026-12-03T21-04-05Z.db
- Only files with this name pattern are ever deleted (the oldest ones beyond 10). Other files are never touched.
- The automatic backup (when the app opens) needs no state file: the newest copy in the folder says if
  today already has one. "Today" is a day in Europe/Lisbon, like the other day counts of the app.
"""

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

PROJECT_FOLDER = Path(__file__).resolve().parent.parent

BACKUP_FILE_PREFIX = "tutor_backup_"
BACKUP_FILE_SUFFIX = ".db"
BACKUP_TIME_FORMAT = "%Y-%m-%dT%H-%M-%SZ"
COPIES_TO_KEEP = 10

LOCAL_TIME_ZONE = ZoneInfo("Europe/Lisbon")

# Folders that a program copies to the cloud: a backup there survives a lost computer, even on the same disk.
CLOUD_FOLDER_NAMES = ["onedrive", "dropbox", "google drive", "googledrive", "icloud"]


class BackupError(Exception):
    """A backup could not be made. The message says why, in plain words."""


def read_backup_folder():
    # BACKUP_FOLDER from .env. Empty or missing = None. %OneDrive% and ~ are expanded.
    load_dotenv()
    folder_text = os.getenv("BACKUP_FOLDER", "").strip()

    if folder_text == "":
        return None

    expanded_text = os.path.expanduser(os.path.expandvars(folder_text))

    return Path(expanded_text)


def make_backup_name(moment):
    utc_moment = moment.astimezone(timezone.utc)

    return BACKUP_FILE_PREFIX + utc_moment.strftime(BACKUP_TIME_FORMAT) + BACKUP_FILE_SUFFIX


def read_backup_time(backup_path):
    # The UTC time written in the name, or None for a file whose name does not follow the pattern.
    file_name = Path(backup_path).name

    if not file_name.startswith(BACKUP_FILE_PREFIX):
        return None

    if not file_name.endswith(BACKUP_FILE_SUFFIX):
        return None

    time_text = file_name[len(BACKUP_FILE_PREFIX):-len(BACKUP_FILE_SUFFIX)]

    try:
        naive_time = datetime.strptime(time_text, BACKUP_TIME_FORMAT)
    except ValueError:
        return None

    return naive_time.replace(tzinfo=timezone.utc)


def list_backups(backup_folder):
    # Our copies only, oldest first. Files with another name are not ours.
    backup_folder = Path(backup_folder)

    if not backup_folder.is_dir():
        return []

    backup_paths = []

    for candidate_path in backup_folder.glob(BACKUP_FILE_PREFIX + "*" + BACKUP_FILE_SUFFIX):
        if read_backup_time(candidate_path) is not None:
            backup_paths.append(candidate_path)

    return sorted(backup_paths, key=read_backup_time)


def remove_old_backups(backup_folder, copies_to_keep=COPIES_TO_KEEP):
    backup_paths = list_backups(backup_folder)
    number_to_remove = len(backup_paths) - copies_to_keep

    if number_to_remove <= 0:
        return []

    removed_paths = []

    for old_path in backup_paths[:number_to_remove]:
        # OneDrive can lock a file while it uploads it. A copy that cannot be removed now is removed next time:
        # the new copy is already saved, so this must never make the backup fail.
        try:
            old_path.unlink()
        except OSError:
            continue

        removed_paths.append(old_path)

    return removed_paths


def read_user_version(connection):
    return connection.execute("PRAGMA user_version").fetchone()[0]


def check_backup_copy(copy_path, expected_user_version):
    connection = sqlite3.connect(copy_path)

    try:
        integrity_text = connection.execute("PRAGMA integrity_check").fetchone()[0]
        copy_user_version = read_user_version(connection)
    finally:
        connection.close()

    if integrity_text != "ok":
        raise BackupError("the copy is damaged (integrity check: " + integrity_text + ")")

    if copy_user_version != expected_user_version:
        version_text = str(copy_user_version) + ", not " + str(expected_user_version)
        raise BackupError("the copy has database version " + version_text)


def copy_database(database_path, copy_path):
    # SQLite's backup(): a consistent copy, even if the app writes at the same moment.
    source_connection = sqlite3.connect(database_path)
    target_connection = sqlite3.connect(copy_path)

    try:
        source_connection.backup(target_connection)
        source_user_version = read_user_version(source_connection)
    finally:
        target_connection.close()
        source_connection.close()

    return source_user_version


def back_up_database(database_path, backup_folder, moment=None):
    # One checked copy in backup_folder, then only the newest COPIES_TO_KEEP stay. Returns (new copy, removed copies).
    database_path = Path(database_path)
    backup_folder = Path(backup_folder)

    if not database_path.is_file():
        raise BackupError("there is no database to copy at " + str(database_path))

    if moment is None:
        moment = datetime.now(timezone.utc)

    try:
        backup_folder.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise BackupError("the folder " + str(backup_folder) + " cannot be created: " + str(error)) from error

    backup_path = backup_folder / make_backup_name(moment)

    if backup_path.exists():
        raise BackupError("a copy with this name already exists: " + backup_path.name + " (wait one second)")

    partial_path = backup_path.with_name(backup_path.name + ".partial")

    try:
        source_user_version = copy_database(database_path, partial_path)
        check_backup_copy(partial_path, source_user_version)
    except (sqlite3.Error, OSError, BackupError) as error:
        if partial_path.exists():
            partial_path.unlink()

        if isinstance(error, BackupError):
            raise

        raise BackupError("the copy failed: " + str(error)) from error

    partial_path.rename(backup_path)
    removed_paths = remove_old_backups(backup_folder)

    return backup_path, removed_paths


def to_local_day(moment):
    return moment.astimezone(LOCAL_TIME_ZONE).date()


def has_backup_today(backup_folder, now):
    backup_paths = list_backups(backup_folder)

    if len(backup_paths) == 0:
        return False

    newest_time = read_backup_time(backup_paths[-1])

    return to_local_day(newest_time) == to_local_day(now)


def is_cloud_folder(folder):
    folder_text = str(folder).lower()

    for cloud_name in CLOUD_FOLDER_NAMES:
        if cloud_name in folder_text:
            return True

    return False


def same_disk_warning(backup_folder, project_folder=PROJECT_FOLDER):
    # A copy on the same disk as the project, and not in a cloud folder, would be lost with the computer.
    if is_cloud_folder(backup_folder):
        return None

    backup_drive = Path(backup_folder).resolve().drive.lower()
    project_drive = Path(project_folder).resolve().drive.lower()

    if backup_drive != project_drive:
        return None

    return "the backup folder is on the same disk as the project and is not a cloud folder: lost with the computer"


def run_automatic_backup(database_path, backup_folder, now=None):
    # For the app: at most one copy per day, and NEVER an exception. Returns (status, message).
    # status: "not_set", "already_today", "done" or "failed".
    if backup_folder is None:
        return "not_set", "Backup folder not set: add BACKUP_FOLDER to .env"

    if now is None:
        now = datetime.now(timezone.utc)

    try:
        if has_backup_today(backup_folder, now):
            return "already_today", ""

        backup_path, removed_paths = back_up_database(database_path, backup_folder, now)
    except (BackupError, OSError, sqlite3.Error) as error:
        return "failed", "Backup failed: " + str(error)

    return "done", "Backup saved: " + backup_path.name


# ---------- restore a copy (Step 10) ----------

SAFETY_FILE_PREFIX = "tutor_before_restore_"


def read_copy_version(copy_path):
    # The copy must be a healthy SQLite file. Returns its database version.
    try:
        connection = sqlite3.connect(copy_path)

        try:
            integrity_text = connection.execute("PRAGMA integrity_check").fetchone()[0]
            copy_user_version = read_user_version(connection)
        finally:
            connection.close()
    except sqlite3.Error as error:
        raise BackupError("this file is not a database copy: " + str(error)) from error

    if integrity_text != "ok":
        raise BackupError("the copy is damaged (integrity check: " + integrity_text + ")")

    return copy_user_version


def restore_database(backup_path, database_path, newest_version, moment=None):
    # Puts a copy back in place of the database. First a checked safety copy of the database as it is now, in
    # data/backups/ (never in the backup folder: the folder keeps only the last 10, so it could push out a real
    # copy). Returns the safety copy. An older copy is fine: init_db() upgrades it when the app opens it.
    backup_path = Path(backup_path)
    database_path = Path(database_path)

    if moment is None:
        moment = datetime.now(timezone.utc)

    copy_version = read_copy_version(backup_path)

    if copy_version > newest_version:
        raise BackupError("the copy comes from a newer version of the app (database version " + str(copy_version)
                          + ", this app knows up to " + str(newest_version) + ")")

    safety_folder = database_path.parent / "backups"
    safety_folder.mkdir(parents=True, exist_ok=True)
    safety_name = SAFETY_FILE_PREFIX + moment.astimezone(timezone.utc).strftime(BACKUP_TIME_FORMAT) + ".db"
    safety_path = safety_folder / safety_name

    try:
        database_version = copy_database(database_path, safety_path)
        check_backup_copy(safety_path, database_version)
    except (sqlite3.Error, OSError) as error:
        raise BackupError("the safety copy failed, so nothing was restored: " + str(error)) from error

    # SQLite's backup() writes the copy over the database page by page, in one step.
    try:
        copy_database(backup_path, database_path)
    except (sqlite3.Error, OSError) as error:
        raise BackupError("the restore failed; your data before it is in " + str(safety_path) + ": "
                          + str(error)) from error

    return safety_path
