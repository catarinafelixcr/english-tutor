"""Run the app on a TEST copy of my database, for browser tests (2026-12-04).

    python -m scripts.run_test_app            copy data/tutor.db to data/test_tutor.db, then start the app on it
    python -m scripts.run_test_app --keep     start the app on the old test copy (no new copy)
    python -m scripts.run_test_app --check    after the test: the answers in the test copy, and rows with no skill

The test app runs on http://localhost:8502 (the real one on 8501) and shows an orange "TEST DATABASE" banner.
AI requests still use my real Gemini quota, so they are still counted in logs/ai_log.jsonl.
"""

import argparse
import os
import subprocess
import sys

from tutor import database_copy, db

TEST_PORT = 8502


def print_summary():
    if not db.TEST_DATABASE_PATH.exists():
        print("No test database yet: run python -m scripts.run_test_app first.")
        return

    summary = database_copy.summarize_test_database(db.TEST_DATABASE_PATH)
    print("Test database:", db.TEST_DATABASE_PATH)
    print("Attempt rows:", summary["rows"], "- answers:", summary["answers"])

    for skill_id, row_count in sorted(summary["rows_by_skill"].items()):
        print("  ", skill_id, row_count)

    print("Rows with no real skill tag (must be 0):", summary["rows_without_skill"])


def start_test_app():
    environment = dict(os.environ)
    environment[db.DATABASE_PATH_VARIABLE] = str(db.TEST_DATABASE_PATH)
    command = [sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", str(TEST_PORT)]
    print("Starting the TEST app on http://localhost:" + str(TEST_PORT) + " (Ctrl+C stops it)")

    try:
        subprocess.run(command, env=environment, cwd=db.PROJECT_FOLDER)
    except KeyboardInterrupt:
        print("Test app stopped.")


def main():
    parser = argparse.ArgumentParser(description="Run the app on a test copy of the database.")
    parser.add_argument("--keep", action="store_true", help="use the old test copy, do not copy again")
    parser.add_argument("--check", action="store_true", help="only show what the test copy contains")
    arguments = parser.parse_args()

    if arguments.check:
        print_summary()
        return

    if not arguments.keep or not db.TEST_DATABASE_PATH.exists():
        try:
            database_copy.make_test_copy(db.REAL_DATABASE_PATH, db.TEST_DATABASE_PATH)
        except database_copy.DatabaseCopyError as error:
            print("Stopped:", error)
            sys.exit(1)

        print("Fresh test copy made and checked:", db.TEST_DATABASE_PATH)

    start_test_app()


if __name__ == "__main__":
    main()
