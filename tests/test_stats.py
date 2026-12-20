"""Tests for Progress (Step 8): tutor/stats.py, the charts, the weekly report and the page. No real AI request."""

import json
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from tutor import db, llm, progress_charts, skills, stats, weekly_report
from tutor.schemas import Attempt, Exercise, ProblemReport

# A Wednesday.
NOW = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
TODAY = date(2026, 12, 16)


# ---------- helpers ----------

@pytest.fixture
def database_path(tmp_path, monkeypatch):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)

    return test_database_path


def save_answer(database_path, verdict, answered_at=NOW, skill_id="past_simple", exercise_id=None, **changes):
    if exercise_id is None:
        exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2", topic="travel",
                            prompt_text="They ___ (go) home.", expected_answer="went", model="fake",
                            prompt_version="gap_batch@1")
        exercise_id = db.save_exercise(exercise, database_path)

    fields = {"submission_id": db.new_submission_id(), "exercise_id": exercise_id, "section": "practice",
              "skill_id": skill_id, "source": "targeted", "your_answer": "goed", "verdict": verdict,
              "graded_by": "code", "help_level": 1, "created_at": answered_at}

    if verdict != "correct":
        fields.update({"error_type": "grammar", "mistake_text": "goed", "correction": "went"})

    fields.update(changes)
    db.save_attempts([Attempt(**fields)], database_path)

    return exercise_id, fields["submission_id"]


# ---------- which answers count ----------

def test_accuracy_counts_like_mastery(database_path):
    save_answer(database_path, "correct")
    save_answer(database_path, "partial")
    save_answer(database_path, "correct", help_level=2)
    save_answer(database_path, "correct", help_level=4)
    save_answer(database_path, "wrong", source="detected")
    save_answer(database_path, "correct", source="detected", error_type="naturalness")
    save_answer(database_path, "wrong", source="study", section="translate")
    exercise_id, submission_id = save_answer(database_path, "wrong")
    db.save_problem_report(ProblemReport(exercise_id=exercise_id, submission_id=submission_id, kind="wrong_grade"),
                           database_path)

    assert list(stats.load_answers(database_path)["points"]) == [1.0, 0.5, 0.5]


def test_a_review_the_next_day_counts_here(database_path):
    exercise_id, submission_id = save_answer(database_path, "wrong", NOW - timedelta(days=1))
    save_answer(database_path, "correct", NOW, exercise_id=exercise_id, section="review")
    answers = stats.load_answers(database_path)

    assert list(answers["section"]) == ["practice", "review"]


def test_the_week_starts_on_monday_in_lisbon(database_path):
    # Sunday 5 July 23:30 UTC is already Monday in Lisbon (summer time).
    save_answer(database_path, "correct", datetime(2026, 7, 5, 23, 30, tzinfo=timezone.utc))

    assert stats.load_answers(database_path)["week"].iloc[0] == date(2026, 7, 6)


def test_filters(database_path):
    save_answer(database_path, "correct", NOW - timedelta(weeks=6))
    save_answer(database_path, "correct", NOW, "present_perfect")
    answers = stats.load_answers(database_path)

    assert len(stats.filter_rows(answers, "Last 4 weeks", None, None, TODAY)) == 1
    assert len(stats.filter_rows(answers, "All time", None, None, TODAY)) == 2
    assert len(stats.filter_rows(answers, "All time", "review", None, TODAY)) == 0
    assert len(stats.filter_rows(answers, "All time", None, "A2", TODAY)) == 1


# ---------- the week ----------

def make_numbers(answers, accuracy, last_answers, last_accuracy):
    return {"answers": answers, "accuracy": accuracy, "last_week_answers": last_answers,
            "last_week_accuracy": last_accuracy}


def test_the_week_sentence():
    assert "better" in stats.make_week_sentence(make_numbers(12, 0.8, 10, 0.7))
    assert "10 points" in stats.make_week_sentence(make_numbers(12, 0.8, 10, 0.7))
    assert "lower" in stats.make_week_sentence(make_numbers(12, 0.6, 10, 0.7))
    assert "the same" in stats.make_week_sentence(make_numbers(12, 0.7, 10, 0.7))
    assert "Not enough" in stats.make_week_sentence(make_numbers(9, 1.0, 50, 0.7))
    assert "Not enough" in stats.make_week_sentence(make_numbers(12, 1.0, 0, None))


def test_weeks_with_no_answers_stay_in_the_chart(database_path):
    for number in range(10):
        save_answer(database_path, "correct", NOW - timedelta(weeks=2))

    save_answer(database_path, "wrong", NOW)
    week_table = stats.accuracy_by_week(stats.load_answers(database_path))
    new_rows = week_table[week_table["kind"] == stats.NEW_EXERCISES]

    assert list(new_rows["answers"]) == [10, 0, 1]
    assert list(new_rows["enough"]) == [True, False, False]


# ---------- levels and the skill map ----------

def test_a_level_is_the_average_of_its_skills(database_path):
    for number in range(9):
        save_answer(database_path, "correct", skill_id="past_simple")

    save_answer(database_path, "wrong", skill_id="articles_a_an")
    a2_row = stats.accuracy_by_level(stats.load_answers(database_path)).iloc[0]

    assert (a2_row["level"], a2_row["accuracy"], a2_row["answers"], a2_row["skills"]) == ("A2", 0.5, 10, 2)


def make_skill_stats(statuses):
    stats_rows = []

    for skill_id, status in statuses.items():
        stats_rows.append({"skill_id": skill_id, "answers": 10, "score": 0.9, "status": status, "last_answer": None,
                           "warning": False})

    return pd.DataFrame(stats_rows, columns=["skill_id", "answers", "score", "status", "last_answer", "warning"])


def test_the_level_estimate_needs_seventy_percent_strong():
    a2_skill_ids = stats.get_level_skill_ids("A2")
    enough = -(-len(a2_skill_ids) * 7 // 10)

    assert stats.estimate_level(make_skill_stats(dict.fromkeys(a2_skill_ids[:enough], "strong"))) == "A2"
    assert stats.estimate_level(make_skill_stats(dict.fromkeys(a2_skill_ids[:enough - 1], "strong"))) is None


def test_the_skill_map_has_every_learning_skill_once():
    skill_map = stats.make_skill_map(make_skill_stats({"past_simple": "weak"}))

    assert len(skill_map) == len(skills.get_learning_skills())
    assert not skill_map.duplicated(["category", "place"]).any()
    assert (skill_map["status"] == "weak").sum() == 1


# ---------- the lists ----------

def test_mistake_patterns(database_path):
    save_answer(database_path, "wrong")
    save_answer(database_path, "wrong", source="detected", mistake_text="buyed", correction="bought")
    save_answer(database_path, "wrong", skill_id="to_be")
    save_answer(database_path, "wrong", NOW - timedelta(days=40), skill_id="to_be")
    patterns = stats.get_mistake_patterns(stats.load_mistakes(database_path), TODAY)

    assert [(pattern["skill_id"], pattern["count"]) for pattern in patterns] == [("past_simple", 2), ("to_be", 1)]
    assert patterns[0]["examples"] == [("buyed", "bought"), ("goed", "went")]


def test_expressions_to_learn(database_path):
    save_answer(database_path, "correct", source="detected", error_type="naturalness",
                mistake_text="I have 2 works.", correction="I have 2 jobs.")

    assert stats.get_expressions_to_learn(database_path) == [("I have 2 works.", "I have 2 jobs.")]
    assert len(stats.load_mistakes(database_path)) == 0


# ---------- the charts ----------

def test_the_charts_draw_empty_and_full_tables(database_path):
    empty_answers = stats.load_answers(database_path)
    level_chart = progress_charts.make_level_chart(stats.accuracy_by_level(empty_answers))

    assert list(level_chart.data[0].text) == ["not enough data yet"] * 4

    for number in range(10):
        save_answer(database_path, "correct")

    answers = stats.load_answers(database_path)
    level_chart = progress_charts.make_level_chart(stats.accuracy_by_level(answers))
    week_chart = progress_charts.make_week_chart(stats.accuracy_by_week(answers))

    assert level_chart.data[0].text[0] == "100%"
    assert [trace.name for trace in week_chart.data] == ["New exercises", "New exercises"]


# ---------- the weekly report ----------

REPORT = {"improved": "You had 80% right.", "still_weak": "Study Past simple.", "plan": ["One.", "Do 5.", "Three."]}


def install_fake_reports(monkeypatch, reports):
    planned_reports = list(reports)

    def fake_ask(prompt_text, prompt_version, schema, task, budget=None, settings=None):
        return schema(**planned_reports.pop(0)), "fake-test-model"

    monkeypatch.setattr(llm, "ask", fake_ask)


def test_a_report_with_an_invented_number_is_asked_again(database_path, monkeypatch):
    install_fake_reports(monkeypatch, [{**REPORT, "improved": "You had 95% right."}, REPORT])
    weekly_report.create_report(["This week: 12 answers, 80% right"], TODAY, database_path)

    assert weekly_report.get_saved_report(database_path) == {"date": "2026-12-16", **REPORT}


def test_two_invented_numbers_give_no_report(database_path, monkeypatch):
    install_fake_reports(monkeypatch, [REPORT, REPORT])

    with pytest.raises(llm.AIInvalidAnswerError):
        weekly_report.create_report(["This week: 12 answers, 70% right"], TODAY, database_path)

    assert weekly_report.get_saved_report(database_path) is None


# ---------- the page ----------

def run_the_page():
    return AppTest.from_file(str(db.PROJECT_FOLDER / "pages" / "progress.py"), default_timeout=30).run()


def test_the_page_with_no_answers(database_path):
    page = run_the_page()

    assert not page.exception
    assert page.metric[0].value == "0"


def test_the_page_with_answers_and_a_report(database_path, monkeypatch):
    install_fake_reports(monkeypatch, [{**REPORT, "improved": "Nothing is better yet."}])
    now = datetime.now(timezone.utc)

    for number in range(6):
        save_answer(database_path, "wrong", now)

    page = run_the_page()
    assert not page.exception
    assert page.metric[1].value == "0%"
    assert any("Past simple" in markdown.value for markdown in page.markdown)

    page.button(key="progress_write_report").click().run()
    assert not page.exception
    assert "Nothing is better yet." in [markdown.value for markdown in page.markdown]

    page.selectbox(key="progress_level").set_value("C1").run()
    assert not page.exception


# ---------- before and after a lesson ----------

def save_lesson_opening(database_path, skill_id, opened_at):
    with db.connect(database_path) as connection:
        connection.execute("INSERT INTO lesson_events (skill_id, opened_at) VALUES (?, ?)",
                           (skill_id, db.to_iso_text(opened_at)))


def test_before_and_after_the_first_lesson(database_path):
    lesson_moment = NOW - timedelta(days=5)

    for number in range(12):
        save_answer(database_path, "wrong", lesson_moment - timedelta(hours=number + 1))

    for number in range(6):
        save_answer(database_path, "correct", lesson_moment + timedelta(hours=number + 1))

    save_lesson_opening(database_path, "past_simple", lesson_moment)
    # A second visit later is already "after": it does not move the line.
    save_lesson_opening(database_path, "past_simple", NOW)
    lesson_events = db.get_lesson_events(database_path)
    lesson_table = stats.before_and_after_lessons(stats.load_answers(database_path), lesson_events)

    assert len(lesson_table) == 1
    lesson_row = lesson_table.iloc[0]
    assert lesson_row["before_answers"] == stats.LESSON_WINDOW
    assert lesson_row["before_accuracy"] == 0
    assert lesson_row["after_answers"] == 6
    assert lesson_row["after_accuracy"] == 1
    assert lesson_row["enough"]


def test_a_lesson_with_few_answers_is_not_enough(database_path):
    save_answer(database_path, "correct", NOW - timedelta(days=2))
    save_lesson_opening(database_path, "past_simple", NOW - timedelta(days=1))
    save_lesson_opening(database_path, "to_be", NOW - timedelta(hours=1))
    lesson_events = db.get_lesson_events(database_path)
    lesson_table = stats.before_and_after_lessons(stats.load_answers(database_path), lesson_events)

    # The newest lesson first; a lesson with no answers yet has no dots.
    assert list(lesson_table["skill_id"]) == ["to_be", "past_simple"]
    assert not lesson_table["enough"].any()
    assert pd.isna(lesson_table.iloc[0]["before_accuracy"])
    figure = progress_charts.make_lesson_chart(lesson_table)
    assert progress_charts.NOT_ENOUGH_TEXT not in str(figure.data[-1].text)
    assert "100%" in str(figure.data[-2].text)


def test_the_page_shows_the_lesson_chart(database_path):
    save_answer(database_path, "wrong", NOW - timedelta(days=2))
    save_lesson_opening(database_path, "past_simple", NOW - timedelta(days=1))
    page = run_the_page()

    assert not page.exception
    subheaders = []

    for subheader in page.subheader:
        subheaders.append(subheader.value)

    assert "Before and after a lesson" in subheaders


# ---------- seconds per answer ----------

def test_seconds_per_answer_leaves_out_long_answers_and_sorts_the_slowest_first(database_path):
    for seconds in [10, 20, 30, 40, 50, 900]:
        save_answer(database_path, "correct", NOW - timedelta(hours=seconds), seconds_taken=seconds)

    for seconds in [60, 70]:
        save_answer(database_path, "correct", NOW - timedelta(hours=seconds), skill_id="to_be", seconds_taken=seconds)

    speed_table = stats.seconds_by_skill(stats.load_answers(database_path))

    # 900 seconds is left out: past_simple has 5 answers, median 30. to_be is slower but has only 2: it comes after.
    assert list(speed_table["skill_id"]) == ["past_simple", "to_be"]
    assert speed_table.iloc[0]["median_seconds"] == 30
    assert speed_table.iloc[0]["answers"] == 5
    assert list(speed_table["enough"]) == [True, False]
    figure = progress_charts.make_speed_chart(speed_table)
    assert progress_charts.NOT_ENOUGH_TEXT in figure.data[0].text[1]


def test_seconds_per_answer_with_no_timed_answers(database_path):
    save_answer(database_path, "correct", NOW)

    assert len(stats.seconds_by_skill(stats.load_answers(database_path))) == 0


# ---------- AI requests per day ----------

def test_requests_per_day_count_gemini_days_and_fill_empty_days(tmp_path):
    log_path = tmp_path / "ai_log.jsonl"
    log_lines = [{"time_utc": "2026-12-15T07:59:00+00:00", "model_asked": "model-a"},
                 {"time_utc": "2026-12-15T08:01:00+00:00", "model_asked": "model-a"},
                 {"time_utc": "2026-12-15T09:00:00+00:00", "model_asked": "model-b"}]
    log_text = ""

    for log_line in log_lines:
        log_text = log_text + json.dumps(log_line) + "\n"

    log_path.write_text(log_text + "not json\n", encoding="utf-8")
    request_counts = llm.count_requests_per_day("model-a", log_path)

    # 07:59 UTC is still 14 December in Los Angeles; 08:01 UTC is 15 December.
    assert request_counts == {date(2026, 12, 14): 1, date(2026, 12, 15): 1}
    request_table = stats.requests_per_day(request_counts, date(2026, 12, 16), 5)
    assert list(request_table["requests"]) == [0, 0, 1, 1, 0]
    figure = progress_charts.make_request_chart(request_table, 480)
    assert figure.layout.yaxis.range[1] > 480


def test_no_log_means_no_requests(tmp_path):
    assert llm.count_requests_per_day("model-a", tmp_path / "missing.jsonl") == {}


# ---------- grader agreement per prompt version ----------

def test_grader_agreement_keeps_only_complete_runs(tmp_path):
    results_path = tmp_path / "results.csv"
    results_path.write_text(
        "date_utc,eval_set,model,prompt_version,effort,split,rows,agreement,kappa,agreement_2,kappa_2\n"
        "2026-12-07T12:00:00+00:00,gap,m,gap_grade@1,low,dev,18,0.94,0.8,0.94,0.8\n"
        "2026-12-07T13:00:00+00:00,gap,m,gap_grade@1,low,dev,35,0.94,0.8,0.94,0.8\n"
        "2026-12-08T13:00:00+00:00,gap,m,gap_grade@2,low,holdout,15,0.87,0.7,0.87,0.7\n"
        "2026-12-09T13:00:00+00:00,writing,m,writing_check@1,low,all,20,1.0,,,\n", encoding="utf-8")
    agreement_table = stats.grader_agreement(stats.load_grader_results(results_path))

    assert list(agreement_table["rows"]) == [35, 15, 20]
    assert list(agreement_table["grader"]) == ["Fill the gap", "Fill the gap", "Writing"]
    figure = progress_charts.make_grader_chart(agreement_table)
    trace_names = []

    for trace in figure.data:
        trace_names.append(trace.name)

    assert "Fill the gap (unseen)" in trace_names


def test_no_results_file_means_no_chart(tmp_path):
    assert len(stats.grader_agreement(stats.load_grader_results(tmp_path / "missing.csv"))) == 0


def test_the_real_results_file_draws(tmp_path):
    agreement_table = stats.grader_agreement(stats.load_grader_results())

    assert len(agreement_table) > 0
    progress_charts.make_grader_chart(agreement_table)
