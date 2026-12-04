"""Tests for tutor/mastery.py (Step 3, Part 1), with fake attempts."""

from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest

from tutor import db, fixed_bank, mastery
from tutor.schemas import Attempt, ProblemReport

NOW = datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)

ATTEMPT_COLUMNS = ["id", "submission_id", "exercise_id", "skill_id", "source", "verdict", "error_type", "help_level",
                   "try_number", "created_at"]


class FakeAttempts:
    """Builds an attempts DataFrame like db.get_attempts(), one row at a time."""

    def __init__(self):
        self.rows = []

    def add(self, skill_id, verdict, days_ago=1.0, help_level=1, exercise_id=None, source="targeted", try_number=1,
            error_type=None, submission_id=None):
        row_number = len(self.rows) + 1

        if exercise_id is None:
            exercise_id = row_number

        if submission_id is None:
            submission_id = "submission-" + str(row_number)

        if error_type is None and verdict != "correct":
            error_type = "grammar"

        self.rows.append({"id": row_number, "submission_id": submission_id, "exercise_id": exercise_id,
                          "skill_id": skill_id, "source": source, "verdict": verdict, "error_type": error_type,
                          "help_level": help_level, "try_number": try_number,
                          "created_at": NOW - timedelta(days=days_ago)})

        return submission_id

    def table(self):
        return pd.DataFrame(self.rows, columns=ATTEMPT_COLUMNS)


def make_reports(report_rows=()):
    return pd.DataFrame(list(report_rows), columns=["exercise_id", "submission_id", "kind"])


def compute_stats(fake_attempts, reports=None, bank_exercise_ids=()):
    if reports is None:
        reports = make_reports()

    attempts = fake_attempts.table()
    counted_answers = mastery.keep_counted_answers(attempts, reports, list(bank_exercise_ids))

    return mastery.skill_stats(counted_answers, attempts, NOW)


def get_skill_row(stats, skill_id):
    skill_rows = stats[stats["skill_id"] == skill_id]
    assert len(skill_rows) == 1, skill_id

    return skill_rows.iloc[0]


def add_answers(fake_attempts, skill_id, verdicts):
    # Oldest first: the first verdict is the oldest answer.
    answer_count = len(verdicts)

    for position in range(answer_count):
        fake_attempts.add(skill_id, verdicts[position], answer_count - position)


# ---------- points ----------

@pytest.mark.parametrize("verdict, help_level, points", [
    ("correct", 1, 1.0), ("correct", 2, 0.5), ("correct", 3, 0.5), ("partial", 1, 0.5), ("partial", 2, 0.5),
    ("wrong", 1, 0.0), ("wrong", 3, 0.0),
])
def test_points_of_one_answer(verdict, help_level, points):
    assert mastery.count_points(verdict, help_level) == points


# ---------- which answers count ----------

def test_a_partial_and_a_right_answer_after_the_hint_both_count_half():
    fake_attempts = FakeAttempts()
    fake_attempts.add("to_be", "partial")
    fake_attempts.add("to_be", "correct", help_level=2)

    assert get_skill_row(compute_stats(fake_attempts), "to_be")["score"] == 0.5


def test_an_answer_i_saw_does_not_count():
    fake_attempts = FakeAttempts()
    fake_attempts.add("to_be", "correct")
    fake_attempts.add("to_be", "correct", help_level=4)

    assert get_skill_row(compute_stats(fake_attempts), "to_be")["answers"] == 1


def test_old_rows_with_no_help_level_count_as_no_help():
    fake_attempts = FakeAttempts()
    fake_attempts.add("to_be", "correct", help_level=None)
    stats = compute_stats(fake_attempts)

    assert get_skill_row(stats, "to_be")["answers"] == 1
    assert get_skill_row(stats, "to_be")["score"] == 1.0


def test_only_the_first_try_counts():
    fake_attempts = FakeAttempts()
    first_submission = fake_attempts.add("to_be", "wrong", exercise_id=1)
    fake_attempts.add("to_be", "correct", exercise_id=1, try_number=2, submission_id=first_submission + "-try-2")

    row = get_skill_row(compute_stats(fake_attempts), "to_be")

    assert row["answers"] == 1
    assert row["score"] == 0.0


def test_detected_rows_never_change_the_score():
    fake_attempts = FakeAttempts()
    submission_id = fake_attempts.add("past_simple", "correct")
    fake_attempts.add("irregular_verbs", "wrong", source="detected", submission_id=submission_id)
    stats = compute_stats(fake_attempts)

    assert get_skill_row(stats, "past_simple")["score"] == 1.0
    assert "irregular_verbs" not in list(stats["skill_id"])


# ---------- reported answers (decided 2026-11-16) ----------

def test_a_wrong_answer_on_a_bad_sentence_does_not_lower_the_score():
    fake_attempts = FakeAttempts()
    fake_attempts.add("to_be", "correct", exercise_id=1)
    fake_attempts.add("to_be", "wrong", exercise_id=2)
    reports = make_reports([{"exercise_id": 2, "submission_id": "the-skip", "kind": "bad_sentence"}])

    assert get_skill_row(compute_stats(fake_attempts, reports), "to_be")["score"] == 1.0


def test_a_correct_answer_on_a_bad_sentence_does_not_raise_the_score():
    fake_attempts = FakeAttempts()
    fake_attempts.add("to_be", "wrong", exercise_id=1)
    fake_attempts.add("to_be", "correct", exercise_id=2)
    reports = make_reports([{"exercise_id": 2, "submission_id": "the-skip", "kind": "bad_sentence"}])

    assert get_skill_row(compute_stats(fake_attempts, reports), "to_be")["score"] == 0.0


def test_a_wrong_grade_report_leaves_out_that_answer_only():
    fake_attempts = FakeAttempts()
    reported_submission = fake_attempts.add("to_be", "wrong", exercise_id=1)
    fake_attempts.add("to_be", "correct", exercise_id=1)
    reports = make_reports([{"exercise_id": 1, "submission_id": reported_submission, "kind": "wrong_grade"}])

    row = get_skill_row(compute_stats(fake_attempts, reports), "to_be")

    # The other answer on the same exercise still counts.
    assert row["answers"] == 1
    assert row["score"] == 1.0


# ---------- a repeated bank item (decided 2026-12-04) ----------

def test_a_bank_item_seen_again_after_3_days_does_not_count():
    fake_attempts = FakeAttempts()
    fake_attempts.add("adjective_position", "wrong", days_ago=10, exercise_id=7)
    fake_attempts.add("adjective_position", "correct", days_ago=7, exercise_id=7)

    row = get_skill_row(compute_stats(fake_attempts, bank_exercise_ids=[7]), "adjective_position")

    assert row["answers"] == 1
    assert row["score"] == 0.0


def test_a_bank_item_seen_again_after_8_days_counts():
    fake_attempts = FakeAttempts()
    fake_attempts.add("adjective_position", "wrong", days_ago=10, exercise_id=7)
    fake_attempts.add("adjective_position", "correct", days_ago=2, exercise_id=7)

    assert get_skill_row(compute_stats(fake_attempts, bank_exercise_ids=[7]), "adjective_position")["answers"] == 2


def test_the_7_days_start_from_the_last_time_i_saw_it_even_when_that_time_did_not_count():
    # Day 0, day 3 (too soon, left out), day 9: 6 days after day 3, so also left out.
    fake_attempts = FakeAttempts()
    fake_attempts.add("adjective_position", "wrong", days_ago=12, exercise_id=7)
    fake_attempts.add("adjective_position", "wrong", days_ago=9, exercise_id=7)
    fake_attempts.add("adjective_position", "correct", days_ago=3, exercise_id=7)

    assert get_skill_row(compute_stats(fake_attempts, bank_exercise_ids=[7]), "adjective_position")["answers"] == 1


def test_a_normal_exercise_answered_twice_soon_counts_twice():
    fake_attempts = FakeAttempts()
    fake_attempts.add("to_be", "wrong", days_ago=2, exercise_id=7)
    fake_attempts.add("to_be", "correct", days_ago=1, exercise_id=7)

    assert get_skill_row(compute_stats(fake_attempts, bank_exercise_ids=[99]), "to_be")["answers"] == 2


# ---------- the score and the status ----------

def test_only_the_last_10_answers_make_the_score():
    fake_attempts = FakeAttempts()
    add_answers(fake_attempts, "to_be", ["wrong"] * 5 + ["correct"] * 10)

    row = get_skill_row(compute_stats(fake_attempts), "to_be")

    assert row["answers"] == 15
    assert row["score"] == 1.0
    assert row["status"] == "strong"


def test_under_5_answers_is_new():
    fake_attempts = FakeAttempts()
    add_answers(fake_attempts, "to_be", ["wrong"] * 4)

    assert get_skill_row(compute_stats(fake_attempts), "to_be")["status"] == "new"


@pytest.mark.parametrize("verdicts, status", [
    (["correct"] * 3 + ["wrong"] * 2, "learning"),   # exactly 60%
    (["correct"] * 2 + ["wrong"] * 3, "weak"),       # 40%
    (["correct"] * 5 + ["wrong"] * 5, "weak"),       # 50%
])
def test_the_weak_boundary(verdicts, status):
    fake_attempts = FakeAttempts()
    add_answers(fake_attempts, "to_be", verdicts)

    assert get_skill_row(compute_stats(fake_attempts), "to_be")["status"] == status


def test_exactly_85_percent_is_learning():
    # 10 answers: 8 right + 1 partial + 1 wrong = 8.5 of 10.
    fake_attempts = FakeAttempts()
    add_answers(fake_attempts, "to_be", ["correct"] * 8 + ["partial", "wrong"])

    row = get_skill_row(compute_stats(fake_attempts), "to_be")

    assert row["score"] == pytest.approx(0.85)
    assert row["status"] == "learning"


@pytest.mark.parametrize("answer_count, status", [(5, "learning"), (9, "learning"), (10, "strong")])
def test_strong_needs_at_least_10_counted_answers(answer_count, status):
    # 5 right answers can be luck or easy sentences (my decision, 2026-12-04).
    fake_attempts = FakeAttempts()
    add_answers(fake_attempts, "to_be", ["correct"] * answer_count)

    assert get_skill_row(compute_stats(fake_attempts), "to_be")["status"] == status


def test_the_last_answer_date():
    fake_attempts = FakeAttempts()
    fake_attempts.add("to_be", "correct", days_ago=5)
    fake_attempts.add("to_be", "correct", days_ago=2)

    assert get_skill_row(compute_stats(fake_attempts), "to_be")["last_answer"] == NOW - timedelta(days=2)


# ---------- warnings from detected mistakes ----------

def add_detected(fake_attempts, skill_id, verdict, days_ago, error_type=None):
    fake_attempts.add(skill_id, verdict, days_ago=days_ago, source="detected", error_type=error_type)


def test_3_detected_mistakes_in_14_days_give_a_warning():
    fake_attempts = FakeAttempts()

    for days_ago in [1, 5, 13]:
        add_detected(fake_attempts, "spelling", "wrong", days_ago)

    row = get_skill_row(compute_stats(fake_attempts), "spelling")

    assert bool(row["warning"])
    assert row["answers"] == 0
    assert row["status"] == "new"


def test_detected_mistakes_older_than_14_days_give_no_warning():
    fake_attempts = FakeAttempts()

    for days_ago in [1, 5, 15]:
        add_detected(fake_attempts, "spelling", "wrong", days_ago)

    assert compute_stats(fake_attempts).empty


def test_naturalness_rows_never_give_a_warning_or_change_a_score():
    fake_attempts = FakeAttempts()
    fake_attempts.add("word_choice", "correct", days_ago=1)

    for days_ago in [1, 2, 3, 4]:
        add_detected(fake_attempts, "word_choice", "correct", days_ago, "naturalness")

    row = get_skill_row(compute_stats(fake_attempts), "word_choice")

    assert not row["warning"]
    assert row["answers"] == 1
    assert row["score"] == 1.0


# ---------- with the real database ----------

def save_answer(database_path, exercise_id, verdict, created_at, help_level=1):
    submission_id = db.new_submission_id()
    error_type = None

    if verdict != "correct":
        error_type = "word_order"

    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice",
                      skill_id="adjective_position", source="targeted", your_answer="an answer", verdict=verdict,
                      error_type=error_type, help_level=help_level, try_number=1, first_submission_id=submission_id,
                      graded_by="code", created_at=created_at)
    db.save_attempt(attempt, database_path)

    return submission_id


def test_load_skill_stats_reads_the_database_and_keeps_every_row(tmp_path):
    database_path = tmp_path / "tutor.db"
    db.init_db(database_path)
    bank_exercises = fixed_bank.get_current_bank_exercises("adjective_position", database_path)
    first_id = bank_exercises[0][0]
    second_id = bank_exercises[1][0]

    save_answer(database_path, first_id, "wrong", NOW - timedelta(days=10))
    save_answer(database_path, first_id, "correct", NOW - timedelta(days=8))        # a bank repeat after 2 days
    reported_submission = save_answer(database_path, second_id, "wrong", NOW - timedelta(days=1))
    report = ProblemReport(exercise_id=second_id, submission_id=reported_submission, kind="wrong_grade")
    db.save_problem_report(report, database_path)

    stats = mastery.load_skill_stats(database_path, NOW)
    row = get_skill_row(stats, "adjective_position")

    assert row["answers"] == 1
    assert row["score"] == 0.0
    # Mastery leaves rows out; the database keeps them all.
    assert len(db.get_attempts(None, database_path)) == 3
