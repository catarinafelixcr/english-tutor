"""Tests for tutor/db.py and the Exercise / Attempt models.

Every test uses a temporary database, never data/tutor.db.
"""

import json
import sqlite3
from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest
from pydantic import ValidationError

from tutor import db, skills
from tutor.schemas import Attempt, Exercise, ProblemReport

ALL_TABLES = ["skills", "exercises", "attempts", "reviews", "lessons", "lesson_events", "problem_reports"]


# ---------- helpers ----------

@pytest.fixture
def database_path(tmp_path):
    # tmp_path is a new empty folder for each test, created by pytest and deleted later.
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def make_exercise(skill_id):
    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2", topic="daily life",
                    prompt_text="I ___ 25 years old.", expected_answer="am")


def make_wrong_attempt(exercise_id, skill_id):
    return Attempt(submission_id=db.new_submission_id(), exercise_id=exercise_id, section="practice",
                   skill_id=skill_id, source="targeted", your_answer="have", verdict="wrong", error_type="grammar",
                   explanation="We use 'be' for age.", mistake_text="I have 25 years old",
                   correction="I am 25 years old", hint_used=True, seconds_taken=12.5, graded_by="ai",
                   model="fake-test-model", prompt_version="fake_prompt@000000")


def test_many_exercises_are_saved_together_or_not_at_all(database_path):
    exercise_ids = db.save_exercises([make_exercise("to_be"), make_exercise("articles_a_an")], database_path)

    assert db.get_exercise(exercise_ids[0], database_path).skill_id == "to_be"
    assert db.get_exercise(exercise_ids[1], database_path).skill_id == "articles_a_an"
    assert db.save_exercises([], database_path) == []

    with pytest.raises(TypeError):
        db.save_exercises([make_exercise("to_be"), "not an exercise"], database_path)

    assert count_rows(database_path, "exercises") == 2


def count_rows(database_path, table_name):
    with db.connect(database_path) as connection:
        row_count = connection.execute("SELECT COUNT(*) FROM " + table_name).fetchone()[0]

    return row_count


# ---------- init_db ----------

def test_init_db_creates_all_tables(database_path):
    with db.connect(database_path) as connection:
        table_rows = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()

    table_names = []

    for table_row in table_rows:
        table_names.append(table_row[0])

    for table_name in ALL_TABLES:
        assert table_name in table_names, table_name + " was not created"


def test_init_db_fills_the_skills_table(database_path):
    assert count_rows(database_path, "skills") == len(skills.SKILLS)


def test_init_db_twice_gives_no_duplicates_and_keeps_the_data(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    db.save_attempt(make_wrong_attempt(exercise_id, "to_be"), database_path)

    db.init_db(database_path)

    assert count_rows(database_path, "skills") == len(skills.SKILLS)
    assert count_rows(database_path, "exercises") == 1
    assert count_rows(database_path, "attempts") == 1


def test_init_db_sets_the_schema_version(database_path):
    with db.connect(database_path) as connection:
        schema_version = connection.execute("PRAGMA user_version").fetchone()[0]

    assert schema_version == db.SCHEMA_VERSION


def test_init_db_stops_when_a_skill_was_deleted_from_the_code(database_path, monkeypatch):
    skills_without_to_be = []

    for skill in skills.SKILLS:
        if skill["id"] != "to_be":
            skills_without_to_be.append(skill)

    monkeypatch.setattr(skills, "SKILLS", skills_without_to_be)

    with pytest.raises(RuntimeError, match="to_be"):
        db.init_db(database_path)


def test_init_db_retires_a_skill_without_deleting_it(database_path, monkeypatch):
    skills_with_to_be_retired = []

    for skill in skills.SKILLS:
        skill_copy = dict(skill)

        if skill_copy["id"] == "to_be":
            skill_copy["active"] = False

        skills_with_to_be_retired.append(skill_copy)

    monkeypatch.setattr(skills, "SKILLS", skills_with_to_be_retired)
    db.init_db(database_path)

    with db.connect(database_path) as connection:
        active_value = connection.execute("SELECT active FROM skills WHERE id = 'to_be'").fetchone()[0]

    assert active_value == 0
    assert count_rows(database_path, "skills") == len(skills.SKILLS)


def test_init_db_refuses_a_database_newer_than_the_code(database_path):
    with db.connect(database_path) as connection:
        connection.execute("PRAGMA user_version = " + str(db.SCHEMA_VERSION + 1))

    with pytest.raises(RuntimeError, match="newer"):
        db.init_db(database_path)


# ---------- migration from version 1 (Step 1) to version 2 (Step 2) ----------

# A FROZEN copy of the attempts table from version 1 to version 3 (no migration touched it before version 4).
OLD_ATTEMPTS_TABLE_SQL = """
CREATE TABLE attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT, submission_id TEXT NOT NULL,
    exercise_id INTEGER NOT NULL REFERENCES exercises (id), section TEXT NOT NULL,
    skill_id TEXT NOT NULL REFERENCES skills (id), source TEXT NOT NULL, your_answer TEXT NOT NULL,
    verdict TEXT NOT NULL, error_type TEXT, explanation TEXT NOT NULL DEFAULT '', mistake_text TEXT, correction TEXT,
    hint_used INTEGER NOT NULL DEFAULT 0, seconds_taken REAL, graded_by TEXT NOT NULL, model TEXT,
    prompt_version TEXT, created_at TEXT NOT NULL
);
"""

# A FROZEN copy of the Step 1 tables (commit cfa8e2c), so this test keeps building a real version-1 database
# even when CREATE_TABLES_SQL changes again later. Only the tables the migrations touch or need.
VERSION_1_TABLES_SQL = OLD_ATTEMPTS_TABLE_SQL + """
CREATE TABLE skills (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, level TEXT NOT NULL, category TEXT NOT NULL, active INTEGER NOT NULL
);
CREATE TABLE exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT, section TEXT NOT NULL, skill_id TEXT NOT NULL REFERENCES skills (id),
    level TEXT NOT NULL, topic TEXT, sub_topic TEXT, prompt_text TEXT NOT NULL, expected_answer TEXT,
    accepted_answers TEXT NOT NULL DEFAULT '[]', hint TEXT, model TEXT, prompt_version TEXT, created_at TEXT NOT NULL
);
INSERT INTO skills VALUES ('to_be', 'Verb to be', 'A2', 'verbs', 1);
INSERT INTO exercises (section, skill_id, level, topic, prompt_text, expected_answer, created_at)
VALUES ('practice', 'to_be', 'A2', 'travel', 'I ___ tired after the flight.', 'am', '2026-11-16T21:04:05+00:00');
PRAGMA user_version = 1;
"""


@pytest.fixture
def version_1_database_path(tmp_path):
    old_database_path = tmp_path / "old_tutor.db"

    with sqlite3.connect(old_database_path) as connection:
        connection.executescript(VERSION_1_TABLES_SQL)

    # "with sqlite3.connect()" saves but does not close: close it, so Windows lets the test copy the file.
    connection.close()

    return old_database_path


def read_version(database_path):
    connection = sqlite3.connect(database_path)
    database_version = connection.execute("PRAGMA user_version").fetchone()[0]
    connection.close()

    return database_version


def list_backups(database_path):
    backup_folder = database_path.parent / "backups"

    if not backup_folder.exists():
        return []

    return sorted(backup_folder.glob("*.db"))


def test_init_db_upgrades_a_version_1_database_and_keeps_its_rows(version_1_database_path):
    db.init_db(version_1_database_path)

    with db.connect(version_1_database_path) as connection:
        exercise_row = connection.execute("SELECT exercise_type, prompt_text FROM exercises").fetchone()

    # Migrated step by step: 1 → 2 → 3 → 4 (the latest).
    assert read_version(version_1_database_path) == db.SCHEMA_VERSION
    assert exercise_row == ("gap", "I ___ tired after the flight.")
    assert count_rows(version_1_database_path, "exercises") == 1
    assert count_rows(version_1_database_path, "skills") == len(skills.SKILLS)


def test_init_db_makes_a_backup_of_the_old_version_before_migrating(version_1_database_path):
    db.init_db(version_1_database_path)

    backups = list_backups(version_1_database_path)

    # One backup before ALL the steps, named after the version the code brings it to.
    assert len(backups) == 1
    assert backups[0].name.startswith("old_tutor_before_v" + str(db.SCHEMA_VERSION) + "_")
    # The backup is the database as it was BEFORE: still version 1, and its exercise is still there.
    assert read_version(backups[0]) == 1
    assert count_rows(backups[0], "exercises") == 1


def test_a_new_database_gets_no_backup(database_path):
    assert list_backups(database_path) == []


def test_init_db_twice_on_an_old_database_makes_only_one_backup(version_1_database_path):
    db.init_db(version_1_database_path)
    db.init_db(version_1_database_path)

    assert len(list_backups(version_1_database_path)) == 1
    assert read_version(version_1_database_path) == db.SCHEMA_VERSION


def test_a_failing_migration_changes_nothing(version_1_database_path, monkeypatch):
    # The second statement fails: the first one (ALTER TABLE) must be undone too, and the version stays 1.
    broken_migrations = {2: ["ALTER TABLE exercises ADD COLUMN exercise_type TEXT", "UPDATE no_such_table SET x = 1"]}
    monkeypatch.setattr(db, "MIGRATIONS", broken_migrations)

    with pytest.raises(sqlite3.OperationalError):
        db.init_db(version_1_database_path)

    with db.connect(version_1_database_path) as connection:
        column_rows = connection.execute("PRAGMA table_info(exercises)").fetchall()

    column_names = []

    for column_row in column_rows:
        column_names.append(column_row[1])

    assert "exercise_type" not in column_names
    assert read_version(version_1_database_path) == 1
    assert len(list_backups(version_1_database_path)) == 1


# ---------- migration from version 2 to version 3 (trap and trap_why, Step 2 Part 3b) ----------

# A FROZEN copy of the version-2 exercises table (commit e2d053c), with one exercise from before the traps.
VERSION_2_TABLES_SQL = OLD_ATTEMPTS_TABLE_SQL + """
CREATE TABLE skills (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, level TEXT NOT NULL, category TEXT NOT NULL, active INTEGER NOT NULL
);
CREATE TABLE exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT, section TEXT NOT NULL, exercise_type TEXT,
    skill_id TEXT NOT NULL REFERENCES skills (id), level TEXT NOT NULL, topic TEXT, sub_topic TEXT,
    prompt_text TEXT NOT NULL, expected_answer TEXT, accepted_answers TEXT NOT NULL DEFAULT '[]', hint TEXT,
    model TEXT, prompt_version TEXT, created_at TEXT NOT NULL
);
INSERT INTO skills VALUES ('to_be', 'Verb to be', 'A2', 'verbs', 1);
INSERT INTO exercises (section, exercise_type, skill_id, level, topic, prompt_text, expected_answer, created_at)
VALUES ('practice', 'gap', 'to_be', 'A2', 'travel', 'I ___ tired after the flight.', 'am',
        '2026-11-19T20:00:00+00:00');
PRAGMA user_version = 2;
"""


@pytest.fixture
def version_2_database_path(tmp_path):
    old_database_path = tmp_path / "v2_tutor.db"

    with sqlite3.connect(old_database_path) as connection:
        connection.executescript(VERSION_2_TABLES_SQL)

    connection.close()

    return old_database_path


def test_init_db_upgrades_a_version_2_database_and_keeps_its_exercise_without_a_trap(version_2_database_path):
    db.init_db(version_2_database_path)

    unanswered_exercises = db.get_unanswered_exercises("gap", "A2", None, None, version_2_database_path)
    old_exercise = unanswered_exercises[0][1]

    assert read_version(version_2_database_path) == db.SCHEMA_VERSION
    assert len(unanswered_exercises) == 1
    assert old_exercise.prompt_text == "I ___ tired after the flight."
    assert old_exercise.trap is None
    assert old_exercise.trap_why is None


def test_the_version_2_backup_is_made_before_the_migration(version_2_database_path):
    db.init_db(version_2_database_path)

    backups = list_backups(version_2_database_path)

    assert len(backups) == 1
    assert backups[0].name.startswith("v2_tutor_before_v" + str(db.SCHEMA_VERSION) + "_")
    assert read_version(backups[0]) == 2


def test_an_exercise_with_a_trap_is_saved_and_read_back(database_path):
    exercise = make_exercise("to_be")
    exercise.trap = "have"
    exercise.trap_why = "Feelings use be in English, not have."
    db.save_exercise(exercise, database_path)

    saved_exercise = db.get_unanswered_exercises("gap", "A2", "to_be", None, database_path)[0][1]

    assert saved_exercise.trap == "have"
    assert saved_exercise.trap_why == "Feelings use be in English, not have."


# ---------- migration from version 3 to version 4 (confirmed traps and help_level, Step 2 Part 3b) ----------

# A FROZEN copy of the version-3 exercises table (commit c4b15f2), with four kinds of exercises.
VERSION_3_TABLES_SQL = OLD_ATTEMPTS_TABLE_SQL + """
CREATE TABLE skills (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, level TEXT NOT NULL, category TEXT NOT NULL, active INTEGER NOT NULL
);
CREATE TABLE exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT, section TEXT NOT NULL, exercise_type TEXT,
    skill_id TEXT NOT NULL REFERENCES skills (id), level TEXT NOT NULL, topic TEXT, sub_topic TEXT,
    prompt_text TEXT NOT NULL, expected_answer TEXT, accepted_answers TEXT NOT NULL DEFAULT '[]', hint TEXT,
    trap TEXT, trap_why TEXT, model TEXT, prompt_version TEXT, created_at TEXT NOT NULL
);
INSERT INTO skills VALUES ('word_choice', 'Word choice', 'B1', 'vocabulary', 1);
INSERT INTO skills VALUES ('articles_no_article', 'No article', 'B1', 'articles', 1);
INSERT INTO skills VALUES ('to_be', 'Verb to be', 'A2', 'verbs', 1);
INSERT INTO exercises (section, exercise_type, skill_id, level, prompt_text, expected_answer, trap, trap_why,
                       created_at)
VALUES ('practice', 'gap', 'word_choice', 'B1', 'Hurry, or we will ___ (perder) the train.', 'miss', 'lose',
        'You miss a train.', '2026-11-19T20:00:01+00:00'),
       ('practice', 'gap', 'word_choice', 'B1', 'Yesterday we ___ (perder) the bus.', 'missed', 'forgot',
        'You miss a bus.', '2026-11-19T20:00:02+00:00'),
       ('practice', 'gap', 'articles_no_article', 'B1', 'She thanked ___ (manager).', 'her manager',
        'the manager', 'Use a possessive.', '2026-11-19T20:00:03+00:00'),
       ('practice', 'gap', 'to_be', 'A2', 'I ___ tired.', 'am', NULL, NULL, '2026-11-19T20:00:04+00:00');
INSERT INTO attempts (submission_id, exercise_id, section, skill_id, source, your_answer, verdict, graded_by,
                      created_at)
VALUES ('old-answer', 4, 'practice', 'to_be', 'targeted', 'am', 'correct', 'code', '2026-11-19T20:01:00+00:00');
PRAGMA user_version = 3;
"""


@pytest.fixture
def version_3_database_path(tmp_path):
    old_database_path = tmp_path / "v3_tutor.db"

    with sqlite3.connect(old_database_path) as connection:
        connection.executescript(VERSION_3_TABLES_SQL)

    connection.close()

    return old_database_path


def read_trap_columns(database_path):
    with db.connect(database_path) as connection:
        trap_rows = connection.execute("SELECT trap, trap_confirmed FROM exercises ORDER BY id").fetchall()

    return trap_rows


def test_the_version_4_migration_confirms_only_traps_from_the_lists(version_3_database_path):
    db.init_db(version_3_database_path)

    # lose = a word_choice pair (confirmed); forgot = not the trap of any pair; the manager = invented by Gemini;
    # and an exercise with no trap.
    assert read_trap_columns(version_3_database_path) == [("lose", 1), ("forgot", 0), ("the manager", 0), (None, 0)]
    assert read_version(version_3_database_path) == db.SCHEMA_VERSION


def test_the_version_4_migration_adds_an_empty_help_level_and_keeps_the_attempts(version_3_database_path):
    db.init_db(version_3_database_path)

    saved_attempts = db.get_attempts(database_path=version_3_database_path)

    assert len(saved_attempts) == 1
    assert saved_attempts.loc[0, "submission_id"] == "old-answer"
    # pandas reads an empty column as NaN or None: pd.isna() is True for both.
    assert pd.isna(saved_attempts.loc[0, "help_level"])


def test_the_version_3_backup_is_made_before_the_migration(version_3_database_path):
    db.init_db(version_3_database_path)

    backups = list_backups(version_3_database_path)

    assert len(backups) == 1
    assert backups[0].name.startswith("v3_tutor_before_v" + str(db.SCHEMA_VERSION) + "_")
    assert read_version(backups[0]) == 3


def test_init_db_twice_after_the_version_4_migration_changes_nothing(version_3_database_path):
    db.init_db(version_3_database_path)
    db.init_db(version_3_database_path)

    assert read_trap_columns(version_3_database_path) == [("lose", 1), ("forgot", 0), ("the manager", 0), (None, 0)]
    assert len(list_backups(version_3_database_path)) == 1


def test_a_version_1_database_reaches_the_latest_version(version_1_database_path):
    db.init_db(version_1_database_path)

    assert read_version(version_1_database_path) == db.SCHEMA_VERSION
    assert read_trap_columns(version_1_database_path) == [(None, 0)]


# ---------- migration from version 4 to version 5 ("try again" mode, 2026-11-22) ----------

# A FROZEN copy of the version-4 attempts table (commit f0522c7): help_level, but no try columns.
VERSION_4_TABLES_SQL = """
CREATE TABLE skills (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, level TEXT NOT NULL, category TEXT NOT NULL, active INTEGER NOT NULL
);
CREATE TABLE exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT, section TEXT NOT NULL, exercise_type TEXT,
    skill_id TEXT NOT NULL REFERENCES skills (id), level TEXT NOT NULL, topic TEXT, sub_topic TEXT,
    prompt_text TEXT NOT NULL, expected_answer TEXT, accepted_answers TEXT NOT NULL DEFAULT '[]', hint TEXT,
    trap TEXT, trap_why TEXT, trap_confirmed INTEGER NOT NULL DEFAULT 0, model TEXT, prompt_version TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT, submission_id TEXT NOT NULL,
    exercise_id INTEGER NOT NULL REFERENCES exercises (id), section TEXT NOT NULL,
    skill_id TEXT NOT NULL REFERENCES skills (id), source TEXT NOT NULL, your_answer TEXT NOT NULL,
    verdict TEXT NOT NULL, error_type TEXT, explanation TEXT NOT NULL DEFAULT '', mistake_text TEXT, correction TEXT,
    hint_used INTEGER NOT NULL DEFAULT 0, help_level INTEGER, seconds_taken REAL, graded_by TEXT NOT NULL,
    model TEXT, prompt_version TEXT, created_at TEXT NOT NULL
);
INSERT INTO skills VALUES ('to_be', 'Verb to be', 'A2', 'verbs', 1);
INSERT INTO skills VALUES ('spelling', 'Spelling', 'A2', 'spelling', 1);
INSERT INTO exercises (section, exercise_type, skill_id, level, prompt_text, expected_answer, created_at)
VALUES ('practice', 'gap', 'to_be', 'A2', 'I ___ tired.', 'am', '2026-11-22T10:00:00+00:00');
INSERT INTO attempts (submission_id, exercise_id, section, skill_id, source, your_answer, verdict, error_type,
                      help_level, graded_by, created_at)
VALUES ('answer-a', 1, 'practice', 'to_be', 'targeted', 'am', 'correct', NULL, 1, 'code',
        '2026-11-22T10:01:00+00:00'),
       ('answer-b', 1, 'practice', 'to_be', 'targeted', 'amm', 'correct', NULL, NULL, 'code',
        '2026-11-22T10:02:00+00:00'),
       ('answer-b', 1, 'practice', 'spelling', 'detected', 'amm', 'wrong', 'spelling', NULL, 'code',
        '2026-11-22T10:02:00+00:00');
PRAGMA user_version = 4;
"""


@pytest.fixture
def version_4_database_path(tmp_path):
    old_database_path = tmp_path / "v4_tutor.db"

    with sqlite3.connect(old_database_path) as connection:
        connection.executescript(VERSION_4_TABLES_SQL)

    connection.close()

    return old_database_path


def read_try_columns(database_path):
    with db.connect(database_path) as connection:
        try_rows = connection.execute("SELECT submission_id, try_number, first_submission_id FROM attempts "
                                      "ORDER BY id").fetchall()

    return try_rows


def test_the_version_5_migration_makes_every_old_answer_a_first_try(version_4_database_path):
    db.init_db(version_4_database_path)

    # Every old answer was a first try, linked to itself. Both rows of answer-b get the same values.
    assert read_try_columns(version_4_database_path) == [("answer-a", 1, "answer-a"), ("answer-b", 1, "answer-b"),
                                                          ("answer-b", 1, "answer-b")]
    assert read_version(version_4_database_path) == 5


def test_the_version_5_migration_keeps_every_attempt_and_its_help_level(version_4_database_path):
    db.init_db(version_4_database_path)

    saved_attempts = db.get_attempts(database_path=version_4_database_path)

    assert len(saved_attempts) == 3
    assert saved_attempts.loc[0, "help_level"] == 1
    assert pd.isna(saved_attempts.loc[1, "help_level"])


def test_the_version_4_backup_is_made_before_the_migration(version_4_database_path):
    db.init_db(version_4_database_path)

    backups = list_backups(version_4_database_path)

    assert len(backups) == 1
    assert backups[0].name.startswith("v4_tutor_before_v5_")
    assert read_version(backups[0]) == 4
    assert count_rows(backups[0], "attempts") == 3


def test_init_db_twice_after_the_version_5_migration_changes_nothing(version_4_database_path):
    db.init_db(version_4_database_path)
    db.init_db(version_4_database_path)

    assert len(read_try_columns(version_4_database_path)) == 3
    assert len(list_backups(version_4_database_path)) == 1


def read_tries(first_submission_id, database_path):
    # Every try of one exercise, in order (the targeted rows only). Moved here from db.py on 2026-12-07: the app
    # never used it (dead code, code health E1), but these tests check the tries with it.
    query = """
    SELECT try_number, submission_id, your_answer, verdict FROM attempts
    WHERE first_submission_id = ? AND source = 'targeted'
    ORDER BY try_number, id
    """

    with db.connect(database_path) as connection:
        try_rows = connection.execute(query, (first_submission_id,)).fetchall()

    tries = []

    for try_number, submission_id, your_answer, verdict in try_rows:
        tries.append({"try_number": try_number, "submission_id": submission_id, "your_answer": your_answer,
                      "verdict": verdict})

    return tries


def test_an_old_answer_can_be_read_back_as_its_own_tries(version_4_database_path):
    db.init_db(version_4_database_path)

    tries = read_tries("answer-b", version_4_database_path)

    # Only the targeted row: the detected spelling row is not a try.
    assert tries == [{"try_number": 1, "submission_id": "answer-b", "your_answer": "amm", "verdict": "correct"}]


# ---------- the tries of one exercise: save and read ----------

def make_try(exercise_id, try_number, first_submission_id, your_answer, verdict):
    error_type = None

    if verdict != "correct":
        error_type = "grammar"

    return Attempt(submission_id=db.new_submission_id(), exercise_id=exercise_id, section="practice",
                   skill_id="to_be", source="targeted", your_answer=your_answer, verdict=verdict,
                   error_type=error_type, try_number=try_number, first_submission_id=first_submission_id,
                   graded_by="code")


def test_a_first_try_is_saved_linked_to_itself(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    first_try = make_try(exercise_id, 1, None, "have", "wrong")
    db.save_attempt(first_try, database_path)

    assert read_try_columns(database_path) == [(first_try.submission_id, 1, first_try.submission_id)]


def test_three_tries_are_read_back_in_order(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    first_try = make_try(exercise_id, 1, None, "have", "wrong")
    db.save_attempt(first_try, database_path)
    db.save_attempt(make_try(exercise_id, 2, first_try.submission_id, "is", "wrong"), database_path)
    db.save_attempt(make_try(exercise_id, 3, first_try.submission_id, "am", "correct"), database_path)

    tries = read_tries(first_try.submission_id, database_path)
    answers = []

    for one_try in tries:
        answers.append((one_try["try_number"], one_try["your_answer"], one_try["verdict"]))

    assert answers == [(1, "have", "wrong"), (2, "is", "wrong"), (3, "am", "correct")]


def test_the_tries_of_another_exercise_are_not_mixed_in(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    first_try = make_try(exercise_id, 1, None, "have", "wrong")
    other_answer = make_try(exercise_id, 1, None, "am", "correct")
    db.save_attempt(first_try, database_path)
    db.save_attempt(other_answer, database_path)

    assert len(read_tries(first_try.submission_id, database_path)) == 1


def test_a_second_try_with_the_submission_id_of_try_1_is_refused(database_path):
    # Each try is its own submission, so the double-save protection works for each one.
    with pytest.raises(ValidationError):
        Attempt(submission_id="try-1", exercise_id=1, section="practice", skill_id="to_be", source="targeted",
                your_answer="am", verdict="correct", try_number=2, first_submission_id="try-1", graded_by="code")


def test_a_second_try_without_its_first_submission_id_is_refused():
    with pytest.raises(ValidationError):
        Attempt(submission_id="try-2", exercise_id=1, section="practice", skill_id="to_be", source="targeted",
                your_answer="am", verdict="correct", try_number=2, graded_by="code")


def test_a_fourth_try_is_refused():
    with pytest.raises(ValidationError):
        Attempt(submission_id="try-4", exercise_id=1, section="practice", skill_id="to_be", source="targeted",
                your_answer="am", verdict="correct", try_number=4, first_submission_id="try-1", graded_by="code")


def test_a_first_try_that_points_to_another_answer_is_refused():
    with pytest.raises(ValidationError):
        Attempt(submission_id="try-1", exercise_id=1, section="practice", skill_id="to_be", source="targeted",
                your_answer="am", verdict="correct", try_number=1, first_submission_id="other", graded_by="code")


# ---------- trap_confirmed and help_level: save, read, change ----------

def make_exercise_with_trap(trap_confirmed):
    exercise = make_exercise("to_be")
    exercise.trap = "have"
    exercise.trap_why = "Feelings use be in English, not have."
    exercise.trap_confirmed = trap_confirmed

    return exercise


@pytest.mark.parametrize("trap_confirmed", [True, False])
def test_trap_confirmed_is_saved_and_read_back(database_path, trap_confirmed):
    db.save_exercise(make_exercise_with_trap(trap_confirmed), database_path)

    saved_exercise = db.get_unanswered_exercises("gap", "A2", "to_be", None, database_path)[0][1]

    assert saved_exercise.trap_confirmed is trap_confirmed


def test_a_confirmed_trap_needs_a_trap():
    with pytest.raises(ValidationError, match="trap_confirmed needs a trap"):
        Exercise(section="practice", exercise_type="gap", skill_id="to_be", level="A2", prompt_text="I ___ tired.",
                 expected_answer="am", trap_confirmed=True)


GRADER_TRAP_WHY = "You wrote 'have': age uses be in English. I am 25 years old."


def test_confirm_trap_confirms_an_unconfirmed_trap_once_with_the_grader_reason(database_path):
    exercise_id = db.save_exercise(make_exercise_with_trap(False), database_path)

    first_change = db.confirm_trap(exercise_id, GRADER_TRAP_WHY, database_path)
    second_change = db.confirm_trap(exercise_id, "another reason", database_path)
    saved_exercise = db.get_exercise(exercise_id, database_path)

    assert first_change is True
    assert second_change is False
    assert read_trap_columns(database_path) == [("have", 1)]
    # The second call changed nothing: the first reason stays.
    assert saved_exercise.trap_why == GRADER_TRAP_WHY


def test_confirm_trap_refuses_an_empty_reason(database_path):
    exercise_id = db.save_exercise(make_exercise_with_trap(False), database_path)

    with pytest.raises(ValueError, match="needs a trap_why"):
        db.confirm_trap(exercise_id, "  ", database_path)

    assert read_trap_columns(database_path) == [("have", 0)]


def test_drop_trap_removes_the_trap_once_and_keeps_the_exercise(database_path):
    exercise_id = db.save_exercise(make_exercise_with_trap(True), database_path)

    first_change = db.drop_trap(exercise_id, database_path)
    second_change = db.drop_trap(exercise_id, database_path)
    saved_exercise = db.get_unanswered_exercises("gap", "A2", "to_be", None, database_path)[0][1]

    assert first_change is True
    assert second_change is False
    assert saved_exercise.trap is None
    assert saved_exercise.trap_why is None
    assert saved_exercise.trap_confirmed is False
    assert saved_exercise.prompt_text == "I ___ 25 years old."


def test_a_dropped_trap_cannot_be_confirmed(database_path):
    exercise_id = db.save_exercise(make_exercise_with_trap(False), database_path)
    db.drop_trap(exercise_id, database_path)

    assert db.confirm_trap(exercise_id, GRADER_TRAP_WHY, database_path) is False


def test_get_exercise_reads_one_exercise_with_its_trap(database_path):
    exercise_id = db.save_exercise(make_exercise_with_trap(True), database_path)

    saved_exercise = db.get_exercise(exercise_id, database_path)

    assert saved_exercise.prompt_text == "I ___ 25 years old."
    assert saved_exercise.trap == "have"
    assert saved_exercise.trap_confirmed is True


def test_get_exercise_gives_none_for_an_unknown_id(database_path):
    assert db.get_exercise(999, database_path) is None


def test_get_exercises_with_a_trap_gives_one_skill_and_skips_exercises_without_a_trap(database_path):
    with_trap_id = db.save_exercise(make_exercise_with_trap(False), database_path)
    db.save_exercise(make_exercise("to_be"), database_path)
    other_skill_exercise = make_exercise_with_trap(False)
    other_skill_exercise.skill_id = "present_simple"
    db.save_exercise(other_skill_exercise, database_path)

    exercises_with_a_trap = db.get_exercises_with_a_trap("to_be", database_path)

    assert len(exercises_with_a_trap) == 1
    assert exercises_with_a_trap[0][0] == with_trap_id


REVIEWED_TRAP_WHY = "Have is for things you own. Age uses be: I am 25."


def test_set_list_trap_why_writes_the_reviewed_text_and_confirms(database_path):
    exercise_id = db.save_exercise(make_exercise_with_trap(False), database_path)

    first_change = db.set_list_trap_why(exercise_id, REVIEWED_TRAP_WHY, True, database_path)
    second_change = db.set_list_trap_why(exercise_id, REVIEWED_TRAP_WHY, True, database_path)
    saved_exercise = db.get_exercise(exercise_id, database_path)

    assert first_change is True
    assert second_change is False
    assert saved_exercise.trap_why == REVIEWED_TRAP_WHY
    assert saved_exercise.trap_confirmed is True


def test_set_list_trap_why_of_an_unsafe_pair_changes_only_the_text(database_path):
    exercise_id = db.save_exercise(make_exercise_with_trap(False), database_path)

    first_change = db.set_list_trap_why(exercise_id, REVIEWED_TRAP_WHY, False, database_path)
    second_change = db.set_list_trap_why(exercise_id, REVIEWED_TRAP_WHY, False, database_path)
    saved_exercise = db.get_exercise(exercise_id, database_path)

    assert first_change is True
    assert second_change is False
    assert saved_exercise.trap_why == REVIEWED_TRAP_WHY
    assert saved_exercise.trap_confirmed is False


def test_set_list_trap_why_never_takes_a_confirmation_away(database_path):
    # A trap I checked by hand stays confirmed, even if its pair is not safe (2026-11-22).
    exercise_id = db.save_exercise(make_exercise_with_trap(True), database_path)

    db.set_list_trap_why(exercise_id, REVIEWED_TRAP_WHY, False, database_path)
    saved_exercise = db.get_exercise(exercise_id, database_path)

    assert saved_exercise.trap_why == REVIEWED_TRAP_WHY
    assert saved_exercise.trap_confirmed is True


def test_set_list_trap_why_does_nothing_on_a_dropped_trap(database_path):
    exercise_id = db.save_exercise(make_exercise_with_trap(True), database_path)
    db.drop_trap(exercise_id, database_path)

    assert db.set_list_trap_why(exercise_id, REVIEWED_TRAP_WHY, True, database_path) is False
    assert db.get_exercise(exercise_id, database_path).trap_why is None


def test_help_level_is_saved_and_read_back(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    attempt = make_wrong_attempt(exercise_id, "to_be")
    attempt.help_level = 4
    db.save_attempt(attempt, database_path)

    assert db.get_attempts(database_path=database_path).loc[0, "help_level"] == 4


@pytest.mark.parametrize("help_level", [0, 6])
def test_help_level_is_between_1_and_5(help_level):
    with pytest.raises(ValidationError):
        Attempt(submission_id="answer-1", exercise_id=1, section="practice", skill_id="to_be", source="targeted",
                your_answer="am", verdict="correct", graded_by="code", help_level=help_level)


def test_every_version_above_1_has_a_migration():
    for version_number in range(2, db.SCHEMA_VERSION + 1):
        assert version_number in db.MIGRATIONS, "no migration for version " + str(version_number)


# ---------- connect ----------

def test_connect_turns_on_foreign_keys(database_path):
    with db.connect(database_path) as connection:
        foreign_keys_setting = connection.execute("PRAGMA foreign_keys").fetchone()[0]

    assert foreign_keys_setting == 1


def test_connect_undoes_everything_after_an_error(database_path):
    with pytest.raises(ZeroDivisionError):
        with db.connect(database_path) as connection:
            connection.execute("DELETE FROM skills")
            1 / 0

    assert count_rows(database_path, "skills") == len(skills.SKILLS)


# ---------- save and read ----------

def test_save_one_attempt_and_read_it_back(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    attempt = make_wrong_attempt(exercise_id, "to_be")

    db.save_attempt(attempt, database_path)
    attempts_table = db.get_attempts(None, database_path)

    assert len(attempts_table) == 1

    saved_row = attempts_table.iloc[0]

    assert saved_row["submission_id"] == attempt.submission_id
    assert saved_row["exercise_id"] == exercise_id
    assert saved_row["skill_id"] == "to_be"
    assert saved_row["source"] == "targeted"
    assert saved_row["verdict"] == "wrong"
    assert saved_row["error_type"] == "grammar"
    assert saved_row["mistake_text"] == "I have 25 years old"
    assert saved_row["correction"] == "I am 25 years old"
    assert saved_row["hint_used"] == True  # noqa: E712 (numpy bool: "is True" would fail)
    assert saved_row["seconds_taken"] == 12.5
    assert saved_row["graded_by"] == "ai"
    assert saved_row["model"] == "fake-test-model"
    assert saved_row["prompt_version"] == "fake_prompt@000000"


def test_get_attempts_can_filter_by_skill(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    db.save_attempt(make_wrong_attempt(exercise_id, "to_be"), database_path)
    db.save_attempt(make_wrong_attempt(exercise_id, "spelling"), database_path)

    to_be_attempts = db.get_attempts("to_be", database_path)

    assert list(to_be_attempts["skill_id"]) == ["to_be"]


def test_dates_are_saved_in_utc_iso_format(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    lisbon_summer_time = timezone(timedelta(hours=1))
    attempt = make_wrong_attempt(exercise_id, "to_be")
    attempt.created_at = datetime(2026, 7, 1, 0, 30, tzinfo=lisbon_summer_time)

    db.save_attempt(attempt, database_path)

    with db.connect(database_path) as connection:
        saved_date_text = connection.execute("SELECT created_at FROM attempts").fetchone()[0]

    # 00:30 in Lisbon summer time is 23:30 of the day before in UTC.
    assert saved_date_text == "2026-06-30T23:30:00+00:00"


def test_an_exercise_keeps_sub_topic_accepted_answers_and_hint(database_path):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id="present_continuous", level="A2",
                        topic="meetings",
                        sub_topic="a daily stand-up", prompt_text="I ___ (work) on the report now.",
                        expected_answer="am working", accepted_answers=["'m working"], hint="right now",
                        model="fake-test-model", prompt_version="fake_prompt@000000")

    exercise_id = db.save_exercise(exercise, database_path)

    with db.connect(database_path) as connection:
        saved_row = connection.execute("SELECT sub_topic, accepted_answers, hint FROM exercises WHERE id = ?",
                                       (exercise_id,)).fetchone()

    assert saved_row[0] == "a daily stand-up"
    assert json.loads(saved_row[1]) == ["'m working"]
    assert saved_row[2] == "right now"


def test_an_exercise_without_accepted_answers_saves_an_empty_list(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)

    with db.connect(database_path) as connection:
        accepted_answers_text = connection.execute("SELECT accepted_answers FROM exercises WHERE id = ?",
                                                   (exercise_id,)).fetchone()[0]

    assert accepted_answers_text == "[]"


def test_get_exercise_sentences_gives_one_skill_newest_first(database_path):
    first_exercise = make_exercise("to_be")
    first_exercise.prompt_text = "I ___ tired."
    second_exercise = make_exercise("to_be")
    second_exercise.prompt_text = "They ___ at home."
    other_skill_exercise = make_exercise("present_simple")
    other_skill_exercise.prompt_text = "She ___ (work) in a bank."

    db.save_exercise(first_exercise, database_path)
    db.save_exercise(second_exercise, database_path)
    db.save_exercise(other_skill_exercise, database_path)

    assert db.get_exercise_sentences("to_be", database_path) == ["They ___ at home.", "I ___ tired."]


def test_get_exercise_sentences_is_empty_for_a_new_skill(database_path):
    assert db.get_exercise_sentences("to_be", database_path) == []


def test_a_practice_exercise_needs_an_exercise_type():
    with pytest.raises(ValidationError, match="exercise_type"):
        Exercise(section="practice", skill_id="to_be", level="A2", prompt_text="I ___ tired.", expected_answer="am")


def test_a_writing_exercise_has_no_exercise_type():
    writing_exercise = Exercise(section="writing", skill_id="writing_general", level="B1",
                                prompt_text="Write an email to your manager.")

    assert writing_exercise.exercise_type is None


# ---------- get_unanswered_exercises ----------

def save_practice_exercise(database_path, skill_id, level, topic, exercise_type, sentence):
    exercise = Exercise(section="practice", exercise_type=exercise_type, skill_id=skill_id, level=level,
                        topic=topic, prompt_text=sentence, expected_answer="am", accepted_answers=["'m"],
                        hint="how you feel")

    return db.save_exercise(exercise, database_path)


def test_get_unanswered_exercises_leaves_out_answered_ones(database_path):
    answered_id = save_practice_exercise(database_path, "to_be", "A2", "travel", "gap", "I ___ tired.")
    unanswered_id = save_practice_exercise(database_path, "to_be", "A2", "travel", "gap", "We ___ late.")
    db.save_attempt(make_wrong_attempt(answered_id, "to_be"), database_path)

    unanswered_exercises = db.get_unanswered_exercises("gap", "A2", "to_be", "travel", database_path)

    assert len(unanswered_exercises) == 1

    exercise_id, exercise = unanswered_exercises[0]

    assert exercise_id == unanswered_id
    assert exercise.prompt_text == "We ___ late."
    assert exercise.accepted_answers == ["'m"]
    assert exercise.exercise_type == "gap"
    assert exercise.created_at.tzinfo is not None


def test_get_unanswered_exercises_filters_type_level_skill_and_topic(database_path):
    wanted_id = save_practice_exercise(database_path, "to_be", "A2", "travel", "gap", "I ___ tired.")
    save_practice_exercise(database_path, "to_be", "A2", "travel", "fix_error", "I have tired.")
    save_practice_exercise(database_path, "to_be", "B1", "travel", "gap", "They ___ at the gate.")
    save_practice_exercise(database_path, "present_simple", "A2", "travel", "gap", "She ___ (work) here.")
    save_practice_exercise(database_path, "to_be", "A2", "meetings", "gap", "We ___ ready.")

    unanswered_exercises = db.get_unanswered_exercises("gap", "A2", "to_be", "travel", database_path)

    assert len(unanswered_exercises) == 1
    assert unanswered_exercises[0][0] == wanted_id


def test_get_unanswered_exercises_with_any_skill_and_any_topic_oldest_first(database_path):
    first_id = save_practice_exercise(database_path, "to_be", "A2", "travel", "gap", "I ___ tired.")
    second_id = save_practice_exercise(database_path, "present_simple", "A2", "meetings", "gap", "She ___ (work).")

    unanswered_exercises = db.get_unanswered_exercises("gap", "A2", None, None, database_path)

    exercise_ids = []

    for exercise_id, exercise in unanswered_exercises:
        exercise_ids.append(exercise_id)

    assert exercise_ids == [first_id, second_id]


def test_save_attempt_needs_an_attempt_model(database_path):
    with pytest.raises(TypeError):
        db.save_attempt({"skill_id": "to_be"}, database_path)


# ---------- save_attempts: all rows of one answer, or none ----------

def make_detected_spelling_attempt(submission_id, exercise_id):
    # "She has finised the report": the detected row of the answer.
    return Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id="spelling",
                   source="detected", your_answer="finised", verdict="wrong", error_type="spelling",
                   mistake_text="finised", correction="finished", graded_by="ai", model="fake-test-model",
                   prompt_version="fake_prompt@000000")


def test_save_attempts_saves_every_row_of_one_answer(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    targeted_attempt = make_wrong_attempt(exercise_id, "to_be")
    detected_attempt = make_detected_spelling_attempt(targeted_attempt.submission_id, exercise_id)

    new_attempt_ids = db.save_attempts([targeted_attempt, detected_attempt], database_path)
    saved_attempts = db.get_attempts(database_path=database_path)

    assert len(new_attempt_ids) == 2
    assert list(saved_attempts["source"]) == ["targeted", "detected"]
    assert saved_attempts["submission_id"].nunique() == 1
    assert saved_attempts["created_at"].nunique() == 1


def test_save_attempts_saves_nothing_when_one_row_is_refused(database_path):
    # The second row points to an exercise that does not exist: the first row must not stay alone.
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    targeted_attempt = make_wrong_attempt(exercise_id, "to_be")
    detected_attempt = make_detected_spelling_attempt(targeted_attempt.submission_id, 999)

    with pytest.raises(sqlite3.IntegrityError):
        db.save_attempts([targeted_attempt, detected_attempt], database_path)

    assert count_rows(database_path, "attempts") == 0


def test_save_attempts_refuses_rows_from_two_answers(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    first_attempt = make_wrong_attempt(exercise_id, "to_be")
    second_attempt = make_wrong_attempt(exercise_id, "to_be")

    with pytest.raises(ValueError, match="one submission_id"):
        db.save_attempts([first_attempt, second_attempt], database_path)

    assert count_rows(database_path, "attempts") == 0


def test_save_attempts_refuses_an_empty_list(database_path):
    with pytest.raises(ValueError, match="at least one attempt"):
        db.save_attempts([], database_path)


def test_save_attempts_needs_attempt_models(database_path):
    with pytest.raises(TypeError):
        db.save_attempts([{"skill_id": "to_be"}], database_path)


# ---------- foreign keys ----------

def test_an_attempt_with_an_unknown_exercise_id_is_refused(database_path):
    attempt = make_wrong_attempt(999, "to_be")

    with pytest.raises(sqlite3.IntegrityError):
        db.save_attempt(attempt, database_path)


def test_the_database_refuses_an_unknown_skill_id_even_without_pydantic(database_path):
    # Pydantic already refuses it (next test). This proves the database refuses it too.
    with pytest.raises(sqlite3.IntegrityError):
        with db.connect(database_path) as connection:
            connection.execute("INSERT INTO lesson_events (skill_id, opened_at) VALUES ('invented_skill', '2026')")


# ---------- Attempt rules ----------

def test_attempt_refuses_an_unknown_skill_id():
    with pytest.raises(ValidationError, match="unknown skill id"):
        make_wrong_attempt(1, "invented_skill")


def test_attempt_refuses_an_unknown_field():
    valid_attempt_values = make_wrong_attempt(1, "to_be").model_dump()
    valid_attempt_values["verdikt"] = "wrong"

    with pytest.raises(ValidationError):
        Attempt(**valid_attempt_values)


def test_attempt_refuses_a_value_outside_the_allowed_list():
    attempt_values = make_wrong_attempt(1, "to_be").model_dump()
    attempt_values["verdict"] = "almost"

    with pytest.raises(ValidationError):
        Attempt(**attempt_values)


def test_a_wrong_answer_needs_an_error_type():
    attempt_values = make_wrong_attempt(1, "to_be").model_dump()
    attempt_values["error_type"] = None

    with pytest.raises(ValidationError, match="needs an error type"):
        Attempt(**attempt_values)


def test_a_correct_answer_cannot_have_a_grammar_error():
    attempt_values = make_wrong_attempt(1, "to_be").model_dump()
    attempt_values["verdict"] = "correct"

    with pytest.raises(ValidationError, match="correct answer"):
        Attempt(**attempt_values)


def test_naturalness_is_a_correct_detected_row():
    attempt_values = make_wrong_attempt(1, "word_choice").model_dump()
    attempt_values["verdict"] = "correct"
    attempt_values["error_type"] = "naturalness"
    attempt_values["source"] = "detected"

    naturalness_attempt = Attempt(**attempt_values)

    assert naturalness_attempt.error_type == "naturalness"


def test_naturalness_cannot_be_targeted():
    attempt_values = make_wrong_attempt(1, "word_choice").model_dump()
    attempt_values["verdict"] = "correct"
    attempt_values["error_type"] = "naturalness"

    with pytest.raises(ValidationError, match="always detected"):
        Attempt(**attempt_values)


def test_graded_by_code_has_no_model_and_no_prompt_version():
    attempt_values = make_wrong_attempt(1, "to_be").model_dump()
    attempt_values["graded_by"] = "code"

    with pytest.raises(ValidationError, match="graded by code"):
        Attempt(**attempt_values)


def test_graded_by_ai_needs_model_and_prompt_version():
    attempt_values = make_wrong_attempt(1, "to_be").model_dump()
    attempt_values["prompt_version"] = None

    with pytest.raises(ValidationError, match="graded by ai"):
        Attempt(**attempt_values)


def test_a_date_without_time_zone_is_refused():
    attempt_values = make_wrong_attempt(1, "to_be").model_dump()
    attempt_values["created_at"] = datetime(2026, 11, 16, 21, 0)

    with pytest.raises(ValidationError, match="time zone"):
        Attempt(**attempt_values)


# ---------- one answer is never saved twice (Step 2, Part 3) ----------

def test_the_same_answer_saved_twice_is_refused_and_nothing_changes(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    attempt = make_wrong_attempt(exercise_id, "to_be")
    db.save_attempts([attempt], database_path)

    with pytest.raises(db.AnswerAlreadySavedError):
        db.save_attempts([attempt], database_path)

    assert count_rows(database_path, "attempts") == 1


def test_is_answer_saved(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    attempt = make_wrong_attempt(exercise_id, "to_be")

    assert db.is_answer_saved(attempt.submission_id, database_path) is False

    db.save_attempt(attempt, database_path)

    assert db.is_answer_saved(attempt.submission_id, database_path) is True


# ---------- problem reports (Step 2, Part 3) ----------

def make_report(exercise_id, submission_id, kind):
    return ProblemReport(exercise_id=exercise_id, submission_id=submission_id, kind=kind, your_answer="am",
                         comment="two answers fit")


def test_save_a_problem_report_and_read_it_back(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)

    new_row_saved = db.save_problem_report(make_report(exercise_id, "submission-1", "bad_sentence"), database_path)
    saved_reports = db.get_problem_reports(database_path)

    assert new_row_saved is True
    assert len(saved_reports) == 1
    assert saved_reports.loc[0, "exercise_id"] == exercise_id
    assert saved_reports.loc[0, "kind"] == "bad_sentence"
    assert saved_reports.loc[0, "your_answer"] == "am"
    assert saved_reports.loc[0, "comment"] == "two answers fit"


def test_the_same_report_twice_is_saved_once(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)
    report = make_report(exercise_id, "submission-1", "wrong_grade")

    db.save_problem_report(report, database_path)
    new_row_saved = db.save_problem_report(report, database_path)

    assert new_row_saved is False
    assert count_rows(database_path, "problem_reports") == 1


def test_one_answer_can_have_both_kinds_of_report(database_path):
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)

    db.save_problem_report(make_report(exercise_id, "submission-1", "bad_sentence"), database_path)
    db.save_problem_report(make_report(exercise_id, "submission-1", "wrong_grade"), database_path)

    assert count_rows(database_path, "problem_reports") == 2


def test_a_report_about_an_unknown_exercise_is_refused(database_path):
    with pytest.raises(sqlite3.IntegrityError):
        db.save_problem_report(make_report(9999, "submission-1", "bad_sentence"), database_path)


def test_a_report_needs_a_known_kind():
    with pytest.raises(ValidationError):
        ProblemReport(exercise_id=1, submission_id="submission-1", kind="boring_sentence")


def test_save_problem_report_needs_a_report_model(database_path):
    with pytest.raises(TypeError):
        db.save_problem_report({"kind": "bad_sentence"}, database_path)


def test_a_sentence_reported_as_bad_leaves_the_stock(database_path):
    bad_id = save_practice_exercise(database_path, "to_be", "A2", "travel", "gap", "I ___ tired.")
    good_id = save_practice_exercise(database_path, "to_be", "A2", "travel", "gap", "We ___ late.")
    db.save_problem_report(make_report(bad_id, "submission-1", "bad_sentence"), database_path)

    unanswered_exercises = db.get_unanswered_exercises("gap", "A2", "to_be", "travel", database_path)

    assert len(unanswered_exercises) == 1
    assert unanswered_exercises[0][0] == good_id


def test_a_wrong_grade_report_does_not_remove_the_sentence_from_the_stock(database_path):
    exercise_id = save_practice_exercise(database_path, "to_be", "A2", "travel", "gap", "I ___ tired.")
    db.save_problem_report(make_report(exercise_id, "submission-1", "wrong_grade"), database_path)

    unanswered_exercises = db.get_unanswered_exercises("gap", "A2", "to_be", "travel", database_path)

    assert len(unanswered_exercises) == 1


def test_init_db_adds_the_reports_table_to_an_existing_database_without_a_migration(database_path):
    # A database made before Part 3 has no problem_reports table. init_db() creates it, and keeps the data.
    exercise_id = db.save_exercise(make_exercise("to_be"), database_path)

    with db.connect(database_path) as connection:
        connection.execute("DROP TABLE problem_reports")

    db.init_db(database_path)

    db.save_problem_report(make_report(exercise_id, "submission-1", "bad_sentence"), database_path)

    assert count_rows(database_path, "problem_reports") == 1
    assert count_rows(database_path, "exercises") == 1
    assert list((database_path.parent / "backups").glob("*.db")) == []


# ---------- changing the sentence of a stock exercise (2026-12-04, much_many clue) ----------

def test_the_sentence_of_an_unanswered_exercise_can_change_but_not_of_an_answered_one(tmp_path):
    database_path = tmp_path / "tutor.db"
    db.init_db(database_path)
    stock_exercise = Exercise(section="practice", exercise_type="gap", skill_id="much_many", level="A2",
                              prompt_text="How ___ (muitos) friends came?", expected_answer="many")
    stock_id = db.save_exercise(stock_exercise, database_path)
    answered_id = db.save_exercise(stock_exercise, database_path)
    submission_id = db.new_submission_id()
    db.save_attempt(Attempt(submission_id=submission_id, exercise_id=answered_id, section="practice",
                            skill_id="much_many", source="targeted", your_answer="many", verdict="correct",
                            graded_by="code"), database_path)

    db.set_exercise_prompt_text(stock_id, "How ___ (muito) friends came?", database_path)

    assert db.get_exercise(stock_id, database_path).prompt_text == "How ___ (muito) friends came?"

    with pytest.raises(ValueError, match="was answered"):
        db.set_exercise_prompt_text(answered_id, "How ___ (muito) friends came?", database_path)

    assert db.get_exercise(answered_id, database_path).prompt_text == "How ___ (muitos) friends came?"


# ---------- notices shown (Step 3, Part 2) ----------

def test_a_notice_is_saved_once_per_skill_kind_and_day(tmp_path):
    database_path = tmp_path / "tutor.db"
    db.init_db(database_path)
    db.init_db(database_path)

    assert not db.notice_was_shown("to_be", "study_now", "2026-12-04", database_path)

    db.save_notice_shown("to_be", "study_now", "2026-12-04", database_path)
    db.save_notice_shown("to_be", "study_now", "2026-12-04", database_path)

    assert db.notice_was_shown("to_be", "study_now", "2026-12-04", database_path)
    assert not db.notice_was_shown("to_be", "study_now", "2026-12-05", database_path)
    assert not db.notice_was_shown("articles", "study_now", "2026-12-04", database_path)

    with db.connect(database_path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM notices_shown").fetchone()[0] == 1
