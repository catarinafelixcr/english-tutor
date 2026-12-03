"""Copy the real database (data/tutor.db) to BACKUP_FOLDER (from .env), keeping the last 10 copies.

Run it from the project folder:
    python -m scripts.backup_db
    python -m scripts.backup_db --folder "D:/some/other/folder"     (a folder for this run only)

Unlike the automatic backup of the app (at most once a day), this command always makes a new copy.
No AI request. The database is not changed.
"""

import argparse
import sys
from pathlib import Path

from tutor import backup, db


def main():
    parser = argparse.ArgumentParser(description="Copy data/tutor.db to the backup folder.")
    parser.add_argument("--folder", help="use this folder instead of BACKUP_FOLDER from .env")
    arguments = parser.parse_args()

    if arguments.folder:
        backup_folder = Path(arguments.folder)
    else:
        backup_folder = backup.read_backup_folder()

    if backup_folder is None:
        print("BACKUP_FOLDER is not set in .env (see .env.example), and no --folder was given. Nothing copied.")
        sys.exit(1)

    try:
        backup_path, removed_paths = backup.back_up_database(db.DEFAULT_DATABASE_PATH, backup_folder)
    except backup.BackupError as error:
        print("Backup failed:", error)
        sys.exit(1)

    print("Saved:", backup_path)

    for removed_path in removed_paths:
        print("Removed (older than the last " + str(backup.COPIES_TO_KEEP) + "):", removed_path.name)

    copies_now = len(backup.list_backups(backup_folder))
    print("Copies in the folder:", copies_now)

    warning_text = backup.same_disk_warning(backup_folder)

    if warning_text:
        print("Warning:", warning_text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
