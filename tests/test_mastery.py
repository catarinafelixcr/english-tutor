"""Tests for tutor/mastery.py (Step 3, Part 1), with fake attempts."""

from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest

from tutor import db, fix_error, fixed_bank, mastery
from tutor.schemas import Attempt, Exercise, ProblemReport

NOW = datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)

ATTEMPT_COLUMNS = ["id", "submission_id", "exercise_id", "skill_id", "source", "verdict", "error_type", "help_level",
                   "try_number", "first_submission_id", "created_at", "graded_by"]


class FakeAttempts:
    """Builds an attempts DataFrame like db.get_attempts(), one row at a time."""

    def __init__(self):
        self.rows = []

    def add(self, skill_id, verdict, days_ago=1.0, help_level=1, exercise_id=None, source="targeted", try_number=1,
            error_type=None, submission_id=None, graded_by="code"):
        row_number = len(self.rows) + 1

        if exercise_id is None:
            exercise_id = row_number

        if submission_id is None:
            submission_id = "submission-" + str(row_number)

        if error_type is None and verdict != "correct":
            error_type = "grammar"

        self.rows.append({"id": row_number, "submission_id": submission_id, "exercise_id": exercise_id,
                          "skill_id": skill_id, "source": source, "verdict": verdict, "error_type": error_type,
                          "help_level": help_level, "try_number": try_number, "graded_by": graded_by,
                          "first_submission_id": submission_id,
                          "created_at": NOW - timedelta(days=days_ago)})

        return submission_id

    def table(self):
        return pd.DataFrame(self.rows, columns=ATTEMPT_COLUMNS)


def make_reports(report_rows=()):
    return pd.DataFrame(list(report_rows), columns=["exercise_id", "submission_id", "kind"])


def make_bank_sentence_keys(bank_exercise_ids):
    # Each exercise id is its own sentence. A dict is used as it is (the same sentence in several exercise types).
    if isinstance(bank_exercise_ids, dict):
        return bank_exercise_ids

    bank_sentence_keys = {}

    for exercise_id in bank_exercise_ids:
        bank_sentence_keys[exercise_id] = "sentence " + str(exercise_id)

    return bank_sentence_keys


def compute_stats(fake_attempts, reports=None, bank_exercise_ids=(), untrusted_ai_exercise_ids=()):
    if reports is None:
        reports = make_reports()

    attempts = fake_attempts.table()
    counted_answers = mastery.keep_counted_answers(attempts, reports, make_bank_sentence_keys(bank_exercise_ids),
                                                   list(untrusted_ai_exercise_ids))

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


# The same sentence in two exercise types (my rule, 2026-12-19): 7 = fill the gap, 70 = its fix-the-error copy.
SAME_SENTENCE = {7: "she goes to work.", 70: "she goes to work.", 8: "another sentence."}


@pytest.mark.parametrize("first_exercise_id, second_exercise_id", [(7, 70), (70, 7)])
def test_a_bank_sentence_seen_in_another_type_3_days_ago_does_not_count(first_exercise_id, second_exercise_id):
    fake_attempts = FakeAttempts()
    fake_attempts.add("present_simple", "wrong", days_ago=5, exercise_id=first_exercise_id)
    second_submission = fake_attempts.add("present_simple", "correct", days_ago=2, exercise_id=second_exercise_id)

    row = get_skill_row(compute_stats(fake_attempts, bank_exercise_ids=SAME_SENTENCE), "present_simple")

    assert row["answers"] == 1
    assert row["score"] == 0.0
    assert mastery.find_early_bank_repeat(fake_attempts.table(), SAME_SENTENCE, second_submission) == 3


def test_a_bank_sentence_seen_in_another_type_8_days_ago_counts():
    fake_attempts = FakeAttempts()
    fake_attempts.add("present_simple", "wrong", days_ago=10, exercise_id=7)
    second_submission = fake_attempts.add("present_simple", "correct", days_ago=2, exercise_id=70)

    row = get_skill_row(compute_stats(fake_attempts, bank_exercise_ids=SAME_SENTENCE), "present_simple")

    assert row["answers"] == 2
    assert mastery.find_early_bank_repeat(fake_attempts.table(), SAME_SENTENCE, second_submission) is None


def test_another_bank_sentence_of_the_same_skill_still_counts():
    fake_attempts = FakeAttempts()
    fake_attempts.add("present_simple", "wrong", days_ago=2, exercise_id=7)
    fake_attempts.add("present_simple", "correct", days_ago=1, exercise_id=8)

    row = get_skill_row(compute_stats(fake_attempts, bank_exercise_ids=SAME_SENTENCE), "present_simple")

    assert row["answers"] == 2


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


def test_one_bank_sentence_has_one_key_in_every_exercise_type(tmp_path):
    # Fill the gap, its fix-the-error copy and an old word-order copy: the same key. A Gemini sentence has no key.
    database_path = tmp_path / "tutor.db"
    db.init_db(database_path)
    gap_id, gap_exercise = fixed_bank.get_current_bank_exercises("adjective_position", database_path)[0]
    fix_error_id = db.save_exercise(fix_error.make_fix_error_copy(gap_exercise), database_path)

    word_order_copy = gap_exercise.model_copy()
    word_order_copy.exercise_type = "word_order"
    word_order_copy.prompt_text = "red / I / for / peppers"
    word_order_copy.expected_answer = fix_error.make_right_sentence(gap_exercise)
    word_order_copy.model = "word_order_from_bank"
    word_order_id = db.save_exercise(word_order_copy, database_path)

    gemini_exercise = gap_exercise.model_copy()
    gemini_exercise.model = "gemini"
    gemini_exercise.prompt_version = "gap_exercise_batch@123456"
    gemini_id = db.save_exercise(gemini_exercise, database_path)

    bank_sentence_keys = fixed_bank.get_bank_sentence_keys(database_path)

    assert bank_sentence_keys[gap_id] == bank_sentence_keys[fix_error_id] == bank_sentence_keys[word_order_id]
    assert gemini_id not in bank_sentence_keys
    assert len(set(bank_sentence_keys.values())) == len(fixed_bank.get_bank_exercises("adjective_position"))


def test_the_fix_error_copy_of_a_sentence_seen_yesterday_does_not_count_and_says_so(tmp_path):
    database_path = tmp_path / "tutor.db"
    db.init_db(database_path)
    gap_id, gap_exercise = fixed_bank.get_current_bank_exercises("adjective_position", database_path)[0]
    fix_error_id = db.save_exercise(fix_error.make_fix_error_copy(gap_exercise), database_path)

    save_answer(database_path, gap_id, "wrong", NOW - timedelta(days=1, hours=1))
    second_submission = save_answer(database_path, fix_error_id, "correct", NOW)

    after_answer = mastery.check_after_answer(second_submission, "adjective_position", database_path, NOW)
    row = get_skill_row(mastery.load_skill_stats(database_path, NOW), "adjective_position")

    assert after_answer["seen_line"] == "Seen 1 day ago: this answer does not count for your score."
    assert row["answers"] == 1


# ---------- recommend() (Part 2) ----------

def make_stats(stats_rows):
    return pd.DataFrame(stats_rows, columns=mastery.STATS_COLUMNS)


def stats_row(skill_id, status, score, answers=10):
    return {"skill_id": skill_id, "answers": answers, "score": score, "status": status, "last_answer": NOW,
            "warning": False}


def test_recommend_weak_before_learning_and_the_lowest_score_first():
    stats = make_stats([stats_row("to_be", "learning", 0.62), stats_row("articles_a_an", "weak", 0.5),
                        stats_row("past_simple", "weak", 0.3), stats_row("much_many", "learning", 0.7)])

    assert mastery.recommend(stats, "A2") == ["past_simple", "articles_a_an", "to_be"]


def test_recommend_never_new_strong_or_general_skills():
    stats = make_stats([stats_row("to_be", "new", 0.0, 3), stats_row("articles_a_an", "strong", 0.95),
                        stats_row("writing_general", "weak", 0.2), stats_row("past_simple", "learning", 0.7)])

    assert mastery.recommend(stats, "A2") == ["past_simple"]


def test_recommend_my_level_before_higher_levels():
    above_level_skill_id = None

    for skill in mastery.skills.SKILLS:
        if skill["level"] == "B2" and skill["category"] != "general":
            above_level_skill_id = skill["id"]
            break

    stats = make_stats([stats_row(above_level_skill_id, "weak", 0.1), stats_row("to_be", "weak", 0.5)])

    assert mastery.recommend(stats, "A2") == ["to_be", above_level_skill_id]
    assert mastery.recommend(stats, "B2") == [above_level_skill_id, "to_be"]


def test_recommend_with_nothing_weak_is_empty():
    assert mastery.recommend(make_stats([stats_row("to_be", "strong", 1.0)]), "A2") == []
    assert mastery.recommend(make_stats([]), "A2") == []


# ---------- the "seen" line (Part 2) ----------

@pytest.mark.parametrize("days_ago_before, days_ago_now, days_since_seen", [
    (5, 2, 3), (3, 2, 1), (2.2, 2, 0), (10, 2, None),
])
def test_days_since_a_bank_item_was_seen(days_ago_before, days_ago_now, days_since_seen):
    fake_attempts = FakeAttempts()
    fake_attempts.add("adjective_position", "correct", days_ago=days_ago_before, exercise_id=7)
    this_submission = fake_attempts.add("adjective_position", "correct", days_ago=days_ago_now, exercise_id=7)

    assert mastery.find_early_bank_repeat(fake_attempts.table(), {7: "sentence"}, this_submission) == days_since_seen


def test_no_seen_line_for_a_normal_exercise_or_a_first_time():
    fake_attempts = FakeAttempts()
    fake_attempts.add("to_be", "correct", days_ago=3, exercise_id=7)
    normal_submission = fake_attempts.add("to_be", "correct", days_ago=2, exercise_id=7)
    first_time_submission = fake_attempts.add("adjective_position", "correct", days_ago=1, exercise_id=8)

    assert mastery.find_early_bank_repeat(fake_attempts.table(), {8: "sentence"}, normal_submission) is None
    assert mastery.find_early_bank_repeat(fake_attempts.table(), {8: "sentence"}, first_time_submission) is None


@pytest.mark.parametrize("days_since_seen, seen_line", [
    (None, ""),
    (0, "Seen earlier today: this answer does not count for your score."),
    (1, "Seen 1 day ago: this answer does not count for your score."),
    (3, "Seen 3 days ago: this answer does not count for your score."),
])
def test_the_seen_line(days_since_seen, seen_line):
    assert mastery.make_seen_line(days_since_seen) == seen_line


# ---------- the "you must study X" box (Part 2, my rule of 2026-12-04) ----------

class StudyBoxDatabase:
    """A temporary database with to_be exercises, to save first answers on them."""

    def __init__(self, database_path):
        self.database_path = database_path
        db.init_db(database_path)

    def answer(self, verdict, answered_at):
        exercise = Exercise(section="practice", exercise_type="gap", skill_id="to_be", level="A2",
                            prompt_text="I ___ (be) tired.", expected_answer="am")
        exercise_id = db.save_exercise(exercise, self.database_path)
        submission_id = db.new_submission_id()
        error_type = None

        if verdict != "correct":
            error_type = "grammar"

        attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id="to_be",
                          source="targeted", your_answer="is", verdict=verdict, error_type=error_type, try_number=1,
                          first_submission_id=submission_id, graded_by="code", created_at=answered_at)
        db.save_attempt(attempt, self.database_path)

        return submission_id

    def check(self, submission_id, now):
        return mastery.check_after_answer(submission_id, "to_be", self.database_path, now)


def test_new_to_weak_shows_the_box(tmp_path):
    study_database = StudyBoxDatabase(tmp_path / "tutor.db")

    for answer_number in range(4):
        submission_id = study_database.answer("wrong", NOW - timedelta(hours=5 - answer_number))
        # 1 to 4 answers: still new, no box.
        assert study_database.check(submission_id, NOW)["study_message"] == ""

    fifth_submission = study_database.answer("wrong", NOW - timedelta(hours=1))
    study_message = study_database.check(fifth_submission, NOW)["study_message"]

    assert study_message == "**Verb to be** needs work: 0 of your last 5 answers were right."


def test_the_box_is_never_shown_twice_on_the_same_day(tmp_path):
    study_database = StudyBoxDatabase(tmp_path / "tutor.db")

    for answer_number in range(5):
        submission_id = study_database.answer("wrong", NOW - timedelta(hours=6 - answer_number))

    assert study_database.check(submission_id, NOW)["study_message"] != ""

    sixth_submission = study_database.answer("wrong", NOW - timedelta(minutes=30))

    assert study_database.check(sixth_submission, NOW)["study_message"] == ""


def test_a_skill_that_stays_weak_gets_the_box_again_the_next_day(tmp_path):
    study_database = StudyBoxDatabase(tmp_path / "tutor.db")

    for answer_number in range(5):
        submission_id = study_database.answer("wrong", NOW - timedelta(hours=6 - answer_number))

    assert study_database.check(submission_id, NOW)["study_message"] != ""

    next_day = NOW + timedelta(days=1)
    next_day_submission = study_database.answer("wrong", next_day - timedelta(minutes=5))

    assert study_database.check(next_day_submission, next_day)["study_message"] != ""


def test_no_box_for_a_learning_skill(tmp_path):
    study_database = StudyBoxDatabase(tmp_path / "tutor.db")

    for verdict in ["correct", "correct", "correct", "wrong", "wrong"]:
        submission_id = study_database.answer(verdict, NOW - timedelta(hours=1))

    assert study_database.check(submission_id, NOW)["study_message"] == ""


def test_the_day_is_the_lisbon_day():
    # 23:30 UTC on 4 December is 23:30 in Lisbon in winter; 00:30 UTC on the 5th is the 5th.
    assert mastery.get_local_day(datetime(2026, 12, 4, 23, 30, tzinfo=timezone.utc)) == "2026-12-04"
    assert mastery.get_local_day(datetime(2026, 12, 5, 0, 30, tzinfo=timezone.utc)) == "2026-12-05"
    # In summer Lisbon is UTC+1: 23:30 UTC on 4 July is already the 5th.
    assert mastery.get_local_day(datetime(2026, 7, 4, 23, 30, tzinfo=timezone.utc)) == "2026-07-05"


def test_a_new_type_answer_graded_by_the_ai_does_not_count_yet():
    fake_attempts = FakeAttempts()
    fake_attempts.add("present_simple", "wrong", exercise_id=500, graded_by="ai")
    fake_attempts.add("present_simple", "correct", exercise_id=501, graded_by="code")
    fake_attempts.add("present_simple", "wrong", exercise_id=7, graded_by="ai")

    stats = compute_stats(fake_attempts, untrusted_ai_exercise_ids=[500, 501])

    # Counted: the code-graded fix-the-error answer (501) and the AI-graded gap answer (7). Not 500.
    assert get_skill_row(stats, "present_simple")["answers"] == 2


def test_the_untrusted_exercise_ids_are_the_fix_error_and_word_order_ones(tmp_path):
    database_path = tmp_path / "test_tutor.db"
    db.init_db(database_path)
    exercise_ids = {}

    for exercise_type in ["gap", "fix_error", "word_order"]:
        exercise = Exercise(section="practice", exercise_type=exercise_type, skill_id="present_simple", level="A2",
                            prompt_text="She ___ (go) to work.", expected_answer="goes", hint="A habit.",
                            model="test", prompt_version="test@1")
        exercise_ids[exercise_type] = db.save_exercise(exercise, database_path)

    untrusted_ids = mastery.get_untrusted_ai_exercise_ids(database_path)

    assert sorted(untrusted_ids) == sorted([exercise_ids["fix_error"], exercise_ids["word_order"]])



def test_the_not_counted_line_is_only_for_an_ai_grade_of_a_new_type():
    fake_attempts = FakeAttempts()
    ai_fix_error = fake_attempts.add("present_simple", "wrong", exercise_id=500, graded_by="ai")
    code_fix_error = fake_attempts.add("present_simple", "wrong", exercise_id=501, graded_by="code")
    ai_gap = fake_attempts.add("present_simple", "wrong", exercise_id=7, graded_by="ai")
    attempts = fake_attempts.table()

    assert mastery.was_graded_by_untrusted_ai(attempts, [500, 501], ai_fix_error)
    assert not mastery.was_graded_by_untrusted_ai(attempts, [500, 501], code_fix_error)
    assert not mastery.was_graded_by_untrusted_ai(attempts, [500, 501], ai_gap)
