"""SQLite tables and queries. Every answer is saved here with save_attempt().

Rules:
- Every connection goes through connect(), which turns on foreign keys (SQLite turns them off by default).
- init_db() is safe to run many times: it never deletes anything (CLAUDE.md, rule 10).
- All dates are stored in UTC, in ISO format: 2026-11-16T21:04:05+00:00
- A database with an older version is migrated by init_db(), after a backup copy (data/backups/).
"""

import json
import os
import shutil
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from tutor import skills
from tutor.schemas import Attempt, Exercise, ProblemReport

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
REAL_DATABASE_PATH = PROJECT_FOLDER / "data" / "tutor.db"
TEST_DATABASE_PATH = PROJECT_FOLDER / "data" / "test_tutor.db"

# The browser test (2026-12-04): scripts/run_test_app.py sets this variable ONLY for the app it starts, so a test
# never writes in my real data. It is read from the environment of the running program, never from .env: a line
# forgotten in .env would make me study on the test copy for days. Empty or missing = the real database.
DATABASE_PATH_VARIABLE = "TUTOR_DATABASE_PATH"


def read_database_path(environment=None):
    if environment is None:
        environment = os.environ

    path_text = environment.get(DATABASE_PATH_VARIABLE, "").strip()

    if path_text == "":
        return REAL_DATABASE_PATH

    return Path(path_text)


DEFAULT_DATABASE_PATH = read_database_path()


def is_test_database(database_path=None):
    # True when the app does not use my real data/tutor.db (the "TEST DATABASE" banner).
    if database_path is None:
        database_path = DEFAULT_DATABASE_PATH

    return Path(database_path).resolve() != REAL_DATABASE_PATH.resolve()

# Change this number only together with a new entry in MIGRATIONS (below).
SCHEMA_VERSION = 5


CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS skills (
    id        TEXT PRIMARY KEY,
    name      TEXT NOT NULL,
    level     TEXT NOT NULL,
    category  TEXT NOT NULL,
    active    INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS exercises (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    section          TEXT NOT NULL,
    exercise_type    TEXT,
    skill_id         TEXT NOT NULL REFERENCES skills (id),
    level            TEXT NOT NULL,
    topic            TEXT,
    sub_topic        TEXT,
    prompt_text      TEXT NOT NULL,
    expected_answer  TEXT,
    accepted_answers TEXT NOT NULL DEFAULT '[]',
    hint             TEXT,
    trap             TEXT,
    trap_why         TEXT,
    trap_confirmed   INTEGER NOT NULL DEFAULT 0,
    model            TEXT,
    prompt_version   TEXT,
    created_at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS attempts (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id   TEXT NOT NULL,
    exercise_id     INTEGER NOT NULL REFERENCES exercises (id),
    section         TEXT NOT NULL,
    skill_id        TEXT NOT NULL REFERENCES skills (id),
    source          TEXT NOT NULL,
    your_answer     TEXT NOT NULL,
    verdict         TEXT NOT NULL,
    error_type      TEXT,
    explanation     TEXT NOT NULL DEFAULT '',
    mistake_text    TEXT,
    correction      TEXT,
    hint_used       INTEGER NOT NULL DEFAULT 0,
    help_level      INTEGER,
    try_number           INTEGER NOT NULL DEFAULT 1,
    first_submission_id  TEXT,
    seconds_taken   REAL,
    graded_by       TEXT NOT NULL,
    model           TEXT,
    prompt_version  TEXT,
    created_at      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS attempts_by_skill ON attempts (skill_id, created_at);
CREATE INDEX IF NOT EXISTS attempts_by_submission ON attempts (submission_id);
CREATE INDEX IF NOT EXISTS attempts_by_first_submission ON attempts (first_submission_id);

CREATE TABLE IF NOT EXISTS reviews (
    exercise_id  INTEGER PRIMARY KEY REFERENCES exercises (id),
    box          INTEGER NOT NULL,
    due_date     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS lessons (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_id     TEXT NOT NULL REFERENCES skills (id),
    lesson_text  TEXT NOT NULL,
    created_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS lesson_events (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_id   TEXT NOT NULL REFERENCES skills (id),
    opened_at  TEXT NOT NULL
);

-- Step 2, Part 3. A NEW table needs no migration: this line creates it in an old database too.
-- UNIQUE: a double click on "Send report" saves one row, not two.
CREATE TABLE IF NOT EXISTS problem_reports (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    exercise_id    INTEGER NOT NULL REFERENCES exercises (id),
    submission_id  TEXT NOT NULL,
    kind           TEXT NOT NULL,
    your_answer    TEXT NOT NULL DEFAULT '',
    comment        TEXT NOT NULL DEFAULT '',
    created_at     TEXT NOT NULL,
    UNIQUE (submission_id, kind)
);

-- Step 3, Part 2 (2026-12-04). A NEW table: no migration. One row each time a notice ("study_now") was shown for a
-- skill, at most one per skill, kind and day (the Lisbon day, "2026-12-04"), so it is shown once a day.
CREATE TABLE IF NOT EXISTS notices_shown (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_id   TEXT NOT NULL REFERENCES skills (id),
    kind       TEXT NOT NULL,
    day        TEXT NOT NULL,
    shown_at   TEXT NOT NULL,
    UNIQUE (skill_id, kind, day)
);

-- Step 3, Part 4 (2026-12-04). A NEW table: no migration. My choices as a learner (the daily goal now; Step 10's
-- Settings page adds more). One row per key; the value is text.
CREATE TABLE IF NOT EXISTS settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

-- Step 5 (2026-12-19). A NEW table: no migration. What a listening answer has and the other answers do not: how many
-- times I pressed Play, and the words I missed (a JSON list; vocabulary for Review, Step 7). One row per submission.
CREATE TABLE IF NOT EXISTS listening_results (
    submission_id  TEXT PRIMARY KEY,
    exercise_id    INTEGER NOT NULL REFERENCES exercises (id),
    normal_plays   INTEGER NOT NULL,
    slow_plays     INTEGER NOT NULL,
    missed_words   TEXT NOT NULL DEFAULT '[]',
    created_at     TEXT NOT NULL
);

-- Step 7 (2026-12-19). A NEW table: no migration. A mistake in Writing or Translate comes back as a new gap sentence:
-- which sentence (exercise_id) stands for which mistake (one answer + one skill).
CREATE TABLE IF NOT EXISTS review_replacements (
    submission_id  TEXT NOT NULL,
    skill_id       TEXT NOT NULL REFERENCES skills (id),
    exercise_id    INTEGER NOT NULL UNIQUE REFERENCES exercises (id),
    created_at     TEXT NOT NULL,
    PRIMARY KEY (submission_id, skill_id)
);
"""

def confirm_list_traps(connection):
    # Migration to version 4: every old trap starts unconfirmed (the column default is 0). Only a trap that equals
    # the trap of a reviewed pair (skills.WORD_TRAPS) is confirmed. Python, because the lists live in skills.py.
    query = "SELECT id, skill_id, trap FROM exercises WHERE trap IS NOT NULL AND trap_why IS NOT NULL"

    for exercise_id, skill_id, trap in connection.execute(query).fetchall():
        if skills.is_trap_from_the_list(skill_id, trap):
            connection.execute("UPDATE exercises SET trap_confirmed = 1 WHERE id = ?", (exercise_id,))


# Migrations: for each version number, the steps that bring the database from the version before to it.
# A step is an SQL text, or a Python function that receives the open connection (same transaction).
# CREATE_TABLES_SQL above is always the LATEST shape: a new database gets it directly and needs no migration.
MIGRATIONS = {
    2: [
        "ALTER TABLE exercises ADD COLUMN exercise_type TEXT",
        "UPDATE exercises SET exercise_type = 'gap' WHERE section = 'practice'",
    ],
    # Step 2, Part 3b: the likely wrong answer and why it is wrong. Old exercises keep NULL (no trap check).
    3: [
        "ALTER TABLE exercises ADD COLUMN trap TEXT",
        "ALTER TABLE exercises ADD COLUMN trap_why TEXT",
    ],
    # Step 2, Part 3b and 3c: a trap is graded by code only when confirmed; the help ladder step (empty for now).
    4: [
        "ALTER TABLE exercises ADD COLUMN trap_confirmed INTEGER NOT NULL DEFAULT 0",
        "ALTER TABLE attempts ADD COLUMN help_level INTEGER",
        confirm_list_traps,
    ],
    # Step 2, "try again" mode (2026-11-22): which try an answer is, and the submission of try 1 that links them.
    # Every old answer was a first try (the mode did not exist), so old rows get 1 and their own submission_id.
    5: [
        "ALTER TABLE attempts ADD COLUMN try_number INTEGER NOT NULL DEFAULT 1",
        "ALTER TABLE attempts ADD COLUMN first_submission_id TEXT",
        "UPDATE attempts SET first_submission_id = submission_id WHERE first_submission_id IS NULL",
    ],
}

UPSERT_SKILL_SQL = """
INSERT INTO skills (id, name, level, category, active) VALUES (?, ?, ?, ?, ?)
ON CONFLICT (id) DO UPDATE SET
    name = excluded.name, level = excluded.level, category = excluded.category, active = excluded.active
"""

INSERT_EXERCISE_SQL = """
INSERT INTO exercises (
    section, exercise_type, skill_id, level, topic, sub_topic, prompt_text, expected_answer, accepted_answers, hint,
    trap, trap_why, trap_confirmed, model, prompt_version, created_at
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

INSERT_ATTEMPT_SQL = """
INSERT INTO attempts (
    submission_id, exercise_id, section, skill_id, source, your_answer, verdict, error_type, explanation,
    mistake_text, correction, hint_used, help_level, try_number, first_submission_id, seconds_taken, graded_by, model,
    prompt_version, created_at
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

# OR IGNORE: the same report twice (same answer, same kind) is skipped without an error.
INSERT_PROBLEM_REPORT_SQL = """
INSERT OR IGNORE INTO problem_reports (exercise_id, submission_id, kind, your_answer, comment, created_at)
VALUES (?, ?, ?, ?, ?, ?)
"""


class AnswerAlreadySavedError(Exception):
    """This answer (its submission_id) is already in the database: a double click, or a rerun while grading."""


# ---------- small helpers ----------

def utc_now():
    return datetime.now(timezone.utc)


def to_iso_text(moment):
    # One format for every date in the database, always with "+00:00" at the end.
    return moment.astimezone(timezone.utc).isoformat(timespec="seconds")


def new_submission_id():
    # A random unique text. All attempts from one answer share it.
    return uuid.uuid4().hex


# ---------- connection and setup ----------

@contextmanager
def connect(database_path=DEFAULT_DATABASE_PATH):
    # Use it with "with": it saves (commit) at the end, undoes everything (rollback) on an error, and always closes.
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def find_skill_ids_missing_from_code(connection):
    skill_ids_in_code = set()

    for skill in skills.SKILLS:
        skill_ids_in_code.add(skill["id"])

    missing_skill_ids = []

    for row in connection.execute("SELECT id FROM skills ORDER BY id"):
        if row[0] not in skill_ids_in_code:
            missing_skill_ids.append(row[0])

    return missing_skill_ids


def read_schema_version(database_path):
    # 0 = a new, empty database (SQLite starts every file at 0).
    with connect(database_path) as connection:
        database_version = connection.execute("PRAGMA user_version").fetchone()[0]

    return database_version


def back_up_database(database_path):
    # A copy of the whole file before a migration: data/backups/tutor_before_v2_20261116T210405Z.db
    database_path = Path(database_path)
    backup_folder = database_path.parent / "backups"
    backup_folder.mkdir(parents=True, exist_ok=True)

    time_text = utc_now().strftime("%Y%m%dT%H%M%SZ")
    backup_name = database_path.stem + "_before_v" + str(SCHEMA_VERSION) + "_" + time_text + ".db"
    backup_path = backup_folder / backup_name

    # copy2 also keeps the file dates. No connection is open now, so the copy is complete.
    shutil.copy2(database_path, backup_path)

    return backup_path


def migrate_database(database_path, database_version):
    # One version at a time (1 → 2, later 2 → 3...). Each step is ONE transaction: its statements and the new
    # version number are saved together, or not at all (SQLite can undo an ALTER TABLE too).
    for target_version in range(database_version + 1, SCHEMA_VERSION + 1):
        with connect(database_path) as connection:
            connection.execute("BEGIN")

            for migration_step in MIGRATIONS[target_version]:
                if callable(migration_step):
                    migration_step(connection)
                    continue

                connection.execute(migration_step)

            connection.execute("PRAGMA user_version = " + str(target_version))


def init_db(database_path=DEFAULT_DATABASE_PATH):
    # Safe to run many times: migrates an old database (after a backup), creates what is missing,
    # updates the skills, never deletes.
    database_version = read_schema_version(database_path)

    if database_version > SCHEMA_VERSION:
        raise RuntimeError("The database is newer than this code (version " + str(database_version) + ").")

    # A new database (version 0) is created directly in the latest shape: no backup, no migration.
    if 0 < database_version < SCHEMA_VERSION:
        back_up_database(database_path)
        migrate_database(database_path, database_version)

    with connect(database_path) as connection:
        connection.executescript(CREATE_TABLES_SQL)

        missing_skill_ids = find_skill_ids_missing_from_code(connection)

        if missing_skill_ids:
            raise RuntimeError("These skill ids are in the database but not in skills.py: "
                               + ", ".join(missing_skill_ids) + ". Skill ids are never deleted: set active False.")

        for skill in skills.SKILLS:
            skill_values = (skill["id"], skill["name"], skill["level"], skill["category"], int(skill["active"]))
            connection.execute(UPSERT_SKILL_SQL, skill_values)

        # PRAGMA does not accept "?" placeholders, so the number is written into the text (it is our own constant).
        connection.execute("PRAGMA user_version = " + str(SCHEMA_VERSION))


# ---------- saving ----------

def make_exercise_values(exercise):
    if not isinstance(exercise, Exercise):
        raise TypeError("save_exercise() needs an Exercise model, not " + type(exercise).__name__)

    created_at = exercise.created_at or utc_now()

    # A list cannot go in one SQLite column, so it is saved as JSON text: ["is working", "'s working"]
    accepted_answers_text = json.dumps(exercise.accepted_answers, ensure_ascii=False)

    return (
        exercise.section, exercise.exercise_type, exercise.skill_id, exercise.level, exercise.topic, exercise.sub_topic,
        exercise.prompt_text, exercise.expected_answer, accepted_answers_text, exercise.hint, exercise.trap,
        exercise.trap_why, int(exercise.trap_confirmed), exercise.model, exercise.prompt_version,
        to_iso_text(created_at),
    )


def save_exercise(exercise, database_path=DEFAULT_DATABASE_PATH):
    # Returns the id of the new row.
    return save_exercises([exercise], database_path)[0]


def save_exercises(exercise_list, database_path=DEFAULT_DATABASE_PATH):
    # Saves many exercises in ONE transaction (all or none) and returns their ids, in order. One transaction each made
    # the first opening of Fix the error wait 7 seconds for 1,120 copies (2026-12-19).
    all_exercise_values = []

    for exercise in exercise_list:
        all_exercise_values.append(make_exercise_values(exercise))

    if len(all_exercise_values) == 0:
        return []

    new_exercise_ids = []

    with connect(database_path) as connection:
        for exercise_values in all_exercise_values:
            new_exercise_ids.append(connection.execute(INSERT_EXERCISE_SQL, exercise_values).lastrowid)

    return new_exercise_ids


def submission_is_saved(connection, submission_id):
    # Receives an open connection, so save_attempts() can use it inside its own transaction.
    query = "SELECT 1 FROM attempts WHERE submission_id = ? LIMIT 1"

    return connection.execute(query, (submission_id,)).fetchone() is not None


def is_answer_saved(submission_id, database_path=DEFAULT_DATABASE_PATH):
    # For grading: a quick check BEFORE the AI call, so a repeated answer spends no request.
    with connect(database_path) as connection:
        answer_is_saved = submission_is_saved(connection, submission_id)

    return answer_is_saved


def make_attempt_values(attempt, default_created_at):
    # The values of one attempt, in the order of INSERT_ATTEMPT_SQL.
    created_at = attempt.created_at or default_created_at

    # Try 1 links to itself, so "all the tries of one exercise" is always WHERE first_submission_id = ?.
    first_submission_id = attempt.first_submission_id or attempt.submission_id

    attempt_values = (
        attempt.submission_id, attempt.exercise_id, attempt.section, attempt.skill_id, attempt.source,
        attempt.your_answer, attempt.verdict, attempt.error_type, attempt.explanation, attempt.mistake_text,
        attempt.correction, int(attempt.hint_used), attempt.help_level, attempt.try_number, first_submission_id,
        attempt.seconds_taken, attempt.graded_by, attempt.model, attempt.prompt_version, to_iso_text(created_at),
    )

    return attempt_values


# Switches on Settings (Step 10, 2026-12-20): a detected slip of a switched-off check is not saved (for example when
# I type fast on a phone). Default: on. The screen still shows the slip.
SLIP_CHECK_KEYS = {"spelling": "check_spelling", "capitalization": "check_capitalization"}


def get_switched_off_skill_ids(database_path=DEFAULT_DATABASE_PATH):
    switched_off_skill_ids = []

    for skill_id, setting_key in SLIP_CHECK_KEYS.items():
        if get_setting(setting_key, "on", database_path) == "off":
            switched_off_skill_ids.append(skill_id)

    return switched_off_skill_ids


def drop_switched_off_slips(attempt_list, database_path=DEFAULT_DATABASE_PATH):
    # Only DETECTED rows: a capitalization exercise (targeted) is still saved.
    switched_off_skill_ids = get_switched_off_skill_ids(database_path)
    kept_attempts = []

    for attempt in attempt_list:
        if attempt.source == "detected" and attempt.skill_id in switched_off_skill_ids:
            continue

        kept_attempts.append(attempt)

    return kept_attempts


def save_attempts(attempt_list, database_path=DEFAULT_DATABASE_PATH):
    # Saves ALL rows of ONE answer (for example a targeted row + a detected row) in one transaction:
    # all rows are saved, or none (connect() undoes everything on an error). Returns the new ids, in order.
    # An unknown exercise_id or skill_id is refused by the foreign keys.
    if len(attempt_list) == 0:
        raise ValueError("save_attempts() needs at least one attempt")

    for attempt in attempt_list:
        if not isinstance(attempt, Attempt):
            raise TypeError("save_attempts() needs Attempt models, not " + type(attempt).__name__)

    first_submission_id = attempt_list[0].submission_id

    for attempt in attempt_list:
        if attempt.submission_id != first_submission_id:
            raise ValueError("all attempts saved together must come from one answer (one submission_id)")

    # Writing and Speaking drop their slips before they build the rows (a text with only a slip gets its correct general
    # row), so here the list can never become empty: every other answer has a row that is not a detected slip.
    attempt_list = drop_switched_off_slips(attempt_list, database_path)

    if len(attempt_list) == 0:
        raise ValueError("every row of this answer was a switched-off slip: nothing would be saved")

    # The rows of one answer get the same date, unless an attempt already has its own.
    default_created_at = utc_now()
    new_attempt_ids = []

    with connect(database_path) as connection:
        # BEGIN IMMEDIATE takes the write lock NOW, before the check: a second writer waits here until we finish.
        # So "already saved?" and the inserts happen as one step, and one answer can never be saved twice.
        connection.execute("BEGIN IMMEDIATE")

        if submission_is_saved(connection, first_submission_id):
            raise AnswerAlreadySavedError("this answer is already saved (submission " + first_submission_id + ")")

        for attempt in attempt_list:
            cursor = connection.execute(INSERT_ATTEMPT_SQL, make_attempt_values(attempt, default_created_at))
            new_attempt_ids.append(cursor.lastrowid)

    return new_attempt_ids


def save_attempt(attempt, database_path=DEFAULT_DATABASE_PATH):
    # Returns the id of the new row. One answer with ONE row (CLAUDE.md, rule 3: every answer is saved).
    if not isinstance(attempt, Attempt):
        raise TypeError("save_attempt() needs an Attempt model, not " + type(attempt).__name__)

    new_attempt_ids = save_attempts([attempt], database_path)

    return new_attempt_ids[0]


def save_problem_report(report, database_path=DEFAULT_DATABASE_PATH):
    # Returns True if a new row was saved, False if the same report (same answer, same kind) was already there.
    if not isinstance(report, ProblemReport):
        raise TypeError("save_problem_report() needs a ProblemReport model, not " + type(report).__name__)

    created_at = report.created_at or utc_now()
    report_values = (report.exercise_id, report.submission_id, report.kind, report.your_answer, report.comment,
                     to_iso_text(created_at))

    with connect(database_path) as connection:
        cursor = connection.execute(INSERT_PROBLEM_REPORT_SQL, report_values)
        new_row_saved = cursor.rowcount == 1

    return new_row_saved


# ---------- confirmed traps (Step 2, Part 3b) ----------

def confirm_trap(exercise_id, trap_why, database_path=DEFAULT_DATABASE_PATH):
    # The AI grader agreed that the trap is wrong: from now on the code grades it with no request.
    # trap_why: the GRADER's reason (why_wrong + rule), which replaces Gemini's unchecked text from the creation.
    # Returns True if the row changed (False: no trap any more, or already confirmed).
    if not trap_why or trap_why.strip() == "":
        raise ValueError("a confirmed trap needs a trap_why")

    query = """
    UPDATE exercises SET trap_confirmed = 1, trap_why = ?
    WHERE id = ? AND trap IS NOT NULL AND trap_confirmed = 0
    """

    with connect(database_path) as connection:
        cursor = connection.execute(query, (trap_why.strip(), exercise_id))
        row_changed = cursor.rowcount == 1

    return row_changed


def set_list_trap_why(exercise_id, trap_why, confirm, database_path=DEFAULT_DATABASE_PATH):
    # An old exercise made from a reviewed pair: its trap_why becomes the pair's reviewed text.
    # confirm True (a safe pair, or my hand check): the trap is confirmed too. confirm False: the confirmation stays
    # as it is. It is NEVER taken away here: a hand check is better evidence than the AI (2026-11-22).
    # Returns True if the row changed (False: no trap any more, or nothing new to write).
    if not trap_why or trap_why.strip() == "":
        raise ValueError("a list trap needs a trap_why")

    # MAX(old, new): 0 stays 0 or becomes 1; 1 stays 1.
    query = """
    UPDATE exercises SET trap_why = ?, trap_confirmed = MAX(trap_confirmed, ?)
    WHERE id = ? AND trap IS NOT NULL AND (trap_why IS NOT ? OR trap_confirmed < ?)
    """
    confirm_value = int(confirm)

    with connect(database_path) as connection:
        cursor = connection.execute(query, (trap_why.strip(), confirm_value, exercise_id, trap_why.strip(),
                                            confirm_value))
        row_changed = cursor.rowcount == 1

    return row_changed


def drop_trap(exercise_id, database_path=DEFAULT_DATABASE_PATH):
    # The trap may be a right answer: remove it, so the code never grades it again. The exercise stays.
    # Returns True if a trap was removed (False: it was already gone), so the caller logs it only once.
    query = "UPDATE exercises SET trap = NULL, trap_why = NULL, trap_confirmed = 0 WHERE id = ? AND trap IS NOT NULL"

    with connect(database_path) as connection:
        cursor = connection.execute(query, (exercise_id,))
        trap_removed = cursor.rowcount == 1

    return trap_removed


def get_problem_reports(database_path=DEFAULT_DATABASE_PATH):
    # All reports as a pandas DataFrame, oldest first. For Part 4 (gold file) and the hand review.
    query = "SELECT * FROM problem_reports ORDER BY created_at, id"

    with connect(database_path) as connection:
        reports_table = pd.read_sql_query(query, connection)

    reports_table["created_at"] = pd.to_datetime(reports_table["created_at"], utc=True)

    return reports_table


# ---------- reading ----------

def get_attempts(skill_id=None, database_path=DEFAULT_DATABASE_PATH):
    # All attempts (or only one skill) as a pandas DataFrame, oldest first, with real dates and booleans.
    query = "SELECT * FROM attempts ORDER BY created_at, id"
    query_values = ()

    if skill_id is not None:
        query = "SELECT * FROM attempts WHERE skill_id = ? ORDER BY created_at, id"
        query_values = (skill_id,)

    with connect(database_path) as connection:
        attempts_table = pd.read_sql_query(query, connection, params=query_values)

    attempts_table["created_at"] = pd.to_datetime(attempts_table["created_at"], utc=True)
    attempts_table["hint_used"] = attempts_table["hint_used"].astype(bool)

    return attempts_table


def get_exercise_sentences(skill_id, database_path=DEFAULT_DATABASE_PATH):
    # Every sentence already saved for one skill, newest first. Used to avoid the same sentence again.
    query = "SELECT prompt_text FROM exercises WHERE skill_id = ? ORDER BY created_at DESC, id DESC"

    with connect(database_path) as connection:
        sentence_rows = connection.execute(query, (skill_id,)).fetchall()

    sentences = []

    for sentence_row in sentence_rows:
        sentences.append(sentence_row[0])

    return sentences


def row_to_exercise(exercise_row):
    # One sqlite3.Row of the exercises table → an Exercise model (the JSON text becomes a list again).
    exercise = Exercise(section=exercise_row["section"], exercise_type=exercise_row["exercise_type"],
                        skill_id=exercise_row["skill_id"], level=exercise_row["level"], topic=exercise_row["topic"],
                        sub_topic=exercise_row["sub_topic"], prompt_text=exercise_row["prompt_text"],
                        expected_answer=exercise_row["expected_answer"],
                        accepted_answers=json.loads(exercise_row["accepted_answers"]), hint=exercise_row["hint"],
                        trap=exercise_row["trap"], trap_why=exercise_row["trap_why"],
                        trap_confirmed=bool(exercise_row["trap_confirmed"]), model=exercise_row["model"],
                        prompt_version=exercise_row["prompt_version"],
                        created_at=datetime.fromisoformat(exercise_row["created_at"]))

    return exercise


def get_exercise(exercise_id, database_path=DEFAULT_DATABASE_PATH):
    # One exercise as an Exercise model, or None if the id does not exist. Used by scripts and by Learn.
    with connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        exercise_row = connection.execute("SELECT * FROM exercises WHERE id = ?", (exercise_id,)).fetchone()

    if exercise_row is None:
        return None

    return row_to_exercise(exercise_row)


def get_exercises_with_a_trap(skill_id, database_path=DEFAULT_DATABASE_PATH):
    # Every exercise of one skill that still has a trap, oldest first, as a list of (exercise id, Exercise).
    query = "SELECT * FROM exercises WHERE skill_id = ? AND trap IS NOT NULL ORDER BY id"

    with connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        exercise_rows = connection.execute(query, (skill_id,)).fetchall()

    exercises_with_a_trap = []

    for exercise_row in exercise_rows:
        exercises_with_a_trap.append((exercise_row["id"], row_to_exercise(exercise_row)))

    return exercises_with_a_trap


def set_exercise_prompt_text(exercise_id, prompt_text, database_path=DEFAULT_DATABASE_PATH):
    # Only for a sentence still in the stock (never answered): a fix of its clue, like "(muitos)" → "(muito)".
    # Refused for an answered exercise, so the sentence of a saved attempt never changes.
    with connect(database_path) as connection:
        answer_row = connection.execute("SELECT 1 FROM attempts WHERE exercise_id = ? LIMIT 1",
                                        (exercise_id,)).fetchone()

        if answer_row is not None:
            raise ValueError("exercise " + str(exercise_id) + " was answered: its sentence cannot change")

        connection.execute("UPDATE exercises SET prompt_text = ? WHERE id = ?", (prompt_text, exercise_id))


def get_exercises_by_model(skill_id, model, database_path=DEFAULT_DATABASE_PATH):
    # The exercises of one skill made by one "model" (for the fixed bank: "fixed_bank"), answered or not, in the
    # order they were saved, as a list of (exercise id, Exercise). A sentence I reported as bad is left out.
    query = """
    SELECT * FROM exercises
    WHERE skill_id = ? AND model = ?
      AND NOT EXISTS (SELECT 1 FROM problem_reports
                      WHERE problem_reports.exercise_id = exercises.id AND problem_reports.kind = 'bad_sentence')
    ORDER BY id
    """

    with connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        exercise_rows = connection.execute(query, (skill_id, model)).fetchall()

    exercises_found = []

    for exercise_row in exercise_rows:
        exercises_found.append((exercise_row["id"], row_to_exercise(exercise_row)))

    return exercises_found


def get_prompt_versions_by_model(skill_id, model, database_path=DEFAULT_DATABASE_PATH):
    # The prompt versions of every exercise of one skill made by one "model", REPORTED ONES INCLUDED. For the fixed
    # bank: an item already saved (even reported as bad) must never be saved again, or a reported item comes back
    # as a new row with no report (bug found on 2026-12-05).
    query = "SELECT DISTINCT prompt_version FROM exercises WHERE skill_id = ? AND model = ?"

    with connect(database_path) as connection:
        version_rows = connection.execute(query, (skill_id, model)).fetchall()

    prompt_versions = []

    for version_row in version_rows:
        prompt_versions.append(version_row[0])

    return prompt_versions


def get_setting(key, default_value, database_path=DEFAULT_DATABASE_PATH):
    with connect(database_path) as connection:
        setting_row = connection.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()

    if setting_row is None:
        return default_value

    return setting_row[0]


def save_setting(key, value, database_path=DEFAULT_DATABASE_PATH):
    # A second save of the same key replaces the value.
    query = ("INSERT INTO settings (key, value, updated_at) VALUES (?, ?, ?) "
             "ON CONFLICT (key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at")

    with connect(database_path) as connection:
        connection.execute(query, (key, str(value), to_iso_text(utc_now())))


def save_lesson_event(skill_id, database_path=DEFAULT_DATABASE_PATH):
    # One row each time I open a lesson in Learn (Step 3, Part 3). The Step 8 chart "before and after a lesson".
    if not skills.is_valid_skill_id(skill_id):
        raise ValueError("unknown skill id: " + str(skill_id))

    with connect(database_path) as connection:
        connection.execute("INSERT INTO lesson_events (skill_id, opened_at) VALUES (?, ?)",
                           (skill_id, to_iso_text(utc_now())))


def count_lesson_events(skill_id, database_path=DEFAULT_DATABASE_PATH):
    with connect(database_path) as connection:
        return connection.execute("SELECT COUNT(*) FROM lesson_events WHERE skill_id = ?", (skill_id,)).fetchone()[0]


def save_lesson(skill_id, lesson_text, database_path=DEFAULT_DATABASE_PATH):
    # The table lessons (Step 1) keeps the AI texts of "Explain it another way" (Learn), so one text is paid once.
    if not skills.is_valid_skill_id(skill_id):
        raise ValueError("unknown skill id: " + str(skill_id))

    with connect(database_path) as connection:
        connection.execute("INSERT INTO lessons (skill_id, lesson_text, created_at) VALUES (?, ?, ?)",
                           (skill_id, lesson_text, to_iso_text(utc_now())))


def get_lesson_texts(skill_id, database_path=DEFAULT_DATABASE_PATH):
    # The saved texts of one skill, newest first.
    query = "SELECT lesson_text FROM lessons WHERE skill_id = ? ORDER BY id DESC"

    with connect(database_path) as connection:
        lesson_rows = connection.execute(query, (skill_id,)).fetchall()

    lesson_texts = []

    for lesson_row in lesson_rows:
        lesson_texts.append(lesson_row[0])

    return lesson_texts


def get_exercise_texts(section, topic, database_path=DEFAULT_DATABASE_PATH):
    # The prompt texts of the exercises of one section and topic (Read aloud: the sentences I already read).
    query = "SELECT prompt_text FROM exercises WHERE section = ? AND topic = ?"

    with connect(database_path) as connection:
        text_rows = connection.execute(query, (section, topic)).fetchall()

    exercise_texts = set()

    for text_row in text_rows:
        exercise_texts.add(text_row[0])

    return exercise_texts


def get_lesson_events(database_path=DEFAULT_DATABASE_PATH):
    # Every time I opened a lesson in Learn: skill_id, opened_at (UTC), oldest first. For "before and after a lesson".
    with connect(database_path) as connection:
        events = pd.read_sql_query("SELECT skill_id, opened_at FROM lesson_events ORDER BY opened_at, id", connection)

    events["opened_at"] = pd.to_datetime(events["opened_at"], utc=True)

    return events


def notice_was_shown(skill_id, kind, day, database_path=DEFAULT_DATABASE_PATH):
    query = "SELECT 1 FROM notices_shown WHERE skill_id = ? AND kind = ? AND day = ?"

    with connect(database_path) as connection:
        notice_row = connection.execute(query, (skill_id, kind, day)).fetchone()

    return notice_row is not None


def save_notice_shown(skill_id, kind, day, database_path=DEFAULT_DATABASE_PATH):
    # A second save of the same skill, kind and day changes nothing (OR IGNORE + the UNIQUE rule).
    query = "INSERT OR IGNORE INTO notices_shown (skill_id, kind, day, shown_at) VALUES (?, ?, ?, ?)"

    with connect(database_path) as connection:
        connection.execute(query, (skill_id, kind, day, to_iso_text(utc_now())))


# ---------- reviews (Step 7) ----------

def replace_reviews(review_rows, database_path=DEFAULT_DATABASE_PATH):
    # review_rows: [(exercise id, box, due date)], the whole schedule, computed from my answers (tutor/srs.py). In one
    # transaction, so the table is never half empty.
    with connect(database_path) as connection:
        connection.execute("DELETE FROM reviews")
        connection.executemany("INSERT INTO reviews (exercise_id, box, due_date) VALUES (?, ?, ?)", review_rows)


def get_due_reviews(today, database_path=DEFAULT_DATABASE_PATH):
    # The exercise ids due today or before, the oldest due date first. today: "2026-12-19".
    with connect(database_path) as connection:
        due_rows = connection.execute("SELECT exercise_id FROM reviews WHERE due_date <= ? "
                                      "ORDER BY due_date, exercise_id", (today,)).fetchall()

    due_exercise_ids = []

    for due_row in due_rows:
        due_exercise_ids.append(due_row[0])

    return due_exercise_ids


def get_next_due_date(database_path=DEFAULT_DATABASE_PATH):
    # The due date of the first review, today's included (they can wait for the daily limit), or None.
    with connect(database_path) as connection:
        return connection.execute("SELECT MIN(due_date) FROM reviews").fetchone()[0]


def get_review(exercise_id, database_path=DEFAULT_DATABASE_PATH):
    # (box, due date) of one exercise, or None when it is not in the reviews.
    with connect(database_path) as connection:
        return connection.execute("SELECT box, due_date FROM reviews WHERE exercise_id = ?",
                                  (exercise_id,)).fetchone()


def get_used_practice_exercises(database_path=DEFAULT_DATABASE_PATH):
    # [(exercise id, Exercise)]: the Practice exercises I answered, or that stand for a mistake in Review.
    query = """
    SELECT * FROM exercises
    WHERE section = 'practice' AND (id IN (SELECT exercise_id FROM attempts)
                                    OR id IN (SELECT exercise_id FROM review_replacements))
    """

    with connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        exercise_rows = connection.execute(query).fetchall()

    used_exercises = []

    for exercise_row in exercise_rows:
        used_exercises.append((exercise_row["id"], row_to_exercise(exercise_row)))

    return used_exercises


def save_review_replacement(submission_id, skill_id, exercise_id, database_path=DEFAULT_DATABASE_PATH):
    # One sentence per mistake: a second save for the same mistake replaces the first.
    with connect(database_path) as connection:
        connection.execute("INSERT OR REPLACE INTO review_replacements "
                           "(submission_id, skill_id, exercise_id, created_at) VALUES (?, ?, ?, ?)",
                           (submission_id, skill_id, exercise_id, to_iso_text(utc_now())))


def get_review_replacements(database_path=DEFAULT_DATABASE_PATH):
    # {(submission id, skill id): exercise id}
    with connect(database_path) as connection:
        replacement_rows = connection.execute("SELECT submission_id, skill_id, exercise_id "
                                              "FROM review_replacements").fetchall()

    replacements = {}

    for submission_id, skill_id, exercise_id in replacement_rows:
        replacements[(submission_id, skill_id)] = exercise_id

    return replacements


# ---------- listening (Step 5) ----------

def save_listening_result(submission_id, exercise_id, normal_plays, slow_plays, missed_words,
                          database_path=DEFAULT_DATABASE_PATH):
    # A second save of the same submission changes nothing.
    query = ("INSERT OR IGNORE INTO listening_results (submission_id, exercise_id, normal_plays, slow_plays, "
             "missed_words, created_at) VALUES (?, ?, ?, ?, ?, ?)")
    result_values = (submission_id, exercise_id, normal_plays, slow_plays,
                     json.dumps(missed_words, ensure_ascii=False), to_iso_text(utc_now()))

    with connect(database_path) as connection:
        connection.execute(query, result_values)


def get_listening_results(database_path=DEFAULT_DATABASE_PATH):
    # A DataFrame, one row per listening answer; missed_words is a list again.
    with connect(database_path) as connection:
        results = pd.read_sql_query("SELECT * FROM listening_results ORDER BY created_at, submission_id", connection)

    results["missed_words"] = results["missed_words"].map(json.loads)

    return results


def get_section_exercises(section, prompt_name, database_path=DEFAULT_DATABASE_PATH):
    # Every exercise of one section (listening, translate) and one kind (the name of the prompt that wrote it), oldest
    # first, as a list of (exercise id, Exercise, was it answered or reported as bad).
    query = """
    SELECT *, EXISTS (SELECT 1 FROM attempts WHERE attempts.exercise_id = exercises.id)
              OR EXISTS (SELECT 1 FROM problem_reports
                         WHERE problem_reports.exercise_id = exercises.id AND problem_reports.kind = 'bad_sentence')
              AS is_used
    FROM exercises
    WHERE section = ? AND substr(prompt_version, 1, ?) = ? ORDER BY id
    """
    version_start = prompt_name + "@"

    with connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        exercise_rows = connection.execute(query, (section, len(version_start), version_start)).fetchall()

    section_exercises = []

    for exercise_row in exercise_rows:
        section_exercises.append((exercise_row["id"], row_to_exercise(exercise_row), bool(exercise_row["is_used"])))

    return section_exercises


def get_skill_ids_by_type(exercise_type, database_path=DEFAULT_DATABASE_PATH):
    # The skills with at least one saved exercise of one Practice type, answered or not.
    query = "SELECT DISTINCT skill_id FROM exercises WHERE exercise_type = ? ORDER BY skill_id"

    with connect(database_path) as connection:
        skill_rows = connection.execute(query, (exercise_type,)).fetchall()

    skill_ids = []

    for skill_row in skill_rows:
        skill_ids.append(skill_row[0])

    return skill_ids


def get_exercise_ids_by_type(exercise_type, database_path=DEFAULT_DATABASE_PATH):
    # The ids of every exercise of one Practice type ("gap", "fix_error", "word_order").
    query = "SELECT id FROM exercises WHERE exercise_type = ? ORDER BY id"

    with connect(database_path) as connection:
        id_rows = connection.execute(query, (exercise_type,)).fetchall()

    exercise_ids = []

    for id_row in id_rows:
        exercise_ids.append(id_row[0])

    return exercise_ids


def get_sentences_by_prompt_name(prompt_name, database_path=DEFAULT_DATABASE_PATH):
    # (id, exercise type, prompt text, expected answer) of every exercise whose prompt version starts with this name
    # ("fixed_bank@..."), reported or not. A copy keeps the version of its source, so the copies are found too.
    query = """
    SELECT id, exercise_type, prompt_text, expected_answer FROM exercises
    WHERE substr(prompt_version, 1, ?) = ? ORDER BY id
    """
    version_start = prompt_name + "@"

    with connect(database_path) as connection:
        return connection.execute(query, (len(version_start), version_start)).fetchall()


def get_last_first_tries(exercise_ids, database_path=DEFAULT_DATABASE_PATH):
    # exercise id → the FIRST try of the LAST time I answered it: {"verdict", "help_level", "created_at"}.
    # Only the targeted row (the tested skill). Exercises never answered are not in the result.
    if len(exercise_ids) == 0:
        return {}

    placeholders = ", ".join(["?"] * len(exercise_ids))
    query = ("SELECT exercise_id, verdict, help_level, created_at FROM attempts "
             "WHERE source = 'targeted' AND try_number = 1 AND exercise_id IN (" + placeholders + ") "
             "ORDER BY created_at, id")

    with connect(database_path) as connection:
        try_rows = connection.execute(query, list(exercise_ids)).fetchall()

    last_first_tries = {}

    # Oldest first, so the last row of each exercise wins.
    for exercise_id, verdict, help_level, created_at in try_rows:
        last_first_tries[exercise_id] = {"verdict": verdict, "help_level": help_level, "created_at": created_at}

    return last_first_tries


def get_unanswered_exercises(exercise_type, level, skill_id=None, topic=None, database_path=DEFAULT_DATABASE_PATH):
    # Practice exercises that were created but never answered, oldest first, as a list of (exercise id, Exercise).
    # The page shows these before asking the AI for new ones (no request spent).
    # skill_id or topic = None means "any". A sentence I reported as bad never comes back.
    query = """
    SELECT * FROM exercises
    WHERE section = 'practice' AND exercise_type = ? AND level = ?
      AND NOT EXISTS (SELECT 1 FROM attempts WHERE attempts.exercise_id = exercises.id)
      AND NOT EXISTS (SELECT 1 FROM problem_reports
                      WHERE problem_reports.exercise_id = exercises.id AND problem_reports.kind = 'bad_sentence')
    """
    query_values = [exercise_type, level]

    if skill_id is not None:
        query = query + " AND skill_id = ?"
        query_values.append(skill_id)

    if topic is not None:
        query = query + " AND topic = ?"
        query_values.append(topic)

    query = query + " ORDER BY created_at, id"

    with connect(database_path) as connection:
        # Row lets us read a column by its name: exercise_row["skill_id"].
        connection.row_factory = sqlite3.Row
        exercise_rows = connection.execute(query, query_values).fetchall()

    unanswered_exercises = []

    for exercise_row in exercise_rows:
        unanswered_exercises.append((exercise_row["id"], row_to_exercise(exercise_row)))

    return unanswered_exercises
