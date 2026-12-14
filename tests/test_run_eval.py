"""Tests for eval/run_eval.py. No real AI request: every AI call is a fake."""

import pandas as pd
import pytest

from eval import run_eval
from tutor import grading, llm, prompts
from tutor.schemas import GapGrade


def make_gold_rows(row_count=3):
    rows = []

    for number in range(1, row_count + 1):
        rows.append({"row_id": f"g{number:02d}", "skill_id": "present_simple", "level": "A2",
                     "sentence": "She always ___ (ask) for a passport.", "expected_answer": "asks",
                     "accepted_answers": "[]", "learner_answer": "ask", "gold_verdict": "wrong",
                     "gold_detected_skill": "", "sure": "yes", "must_quote": "ask", "split": "", "notes": ""})

    return pd.DataFrame(rows)


def test_a_capitalization_slip_graded_by_code_records_its_detected_skill(no_settings, monkeypatch):
    # 2026-12-07, gold row g11: "on monday" for "on Monday". Practice saves correct + a detected capitalization row
    # with no AI request; before the fix the eval recorded no detected skill (a wrong detected-skill agreement).
    def fail_if_the_ai_is_called(*arguments, **keyword_arguments):
        raise AssertionError("the code grades this row")

    monkeypatch.setattr(llm, "ask", fail_if_the_ai_is_called)
    gold_row = make_gold_rows(1).iloc[0].copy()
    gold_row["skill_id"] = "prepositions_time"
    gold_row["sentence"] = "My English class is ___, after work."
    gold_row["expected_answer"] = "on Monday"
    gold_row["learner_answer"] = "on monday"

    result_row = run_eval.grade_gold_row(gold_row, "model-x", "low")

    assert result_row["graded_by"] == "code"
    assert result_row["gemini_verdict"] == "correct"
    assert result_row["gemini_detected_skill"] == "capitalization"


def make_wrong_grade():
    return GapGrade(verdict="wrong", error_type="grammar", mistake_text="ask", why_wrong="She needs -s.",
                    rule="he / she / it + verb-s", correction="asks",
                    corrected_sentence="She always asks for a passport.")


@pytest.fixture
def no_settings(monkeypatch):
    # run_gemini reads the model and the effort from .env: a fixed fake instead.
    monkeypatch.setattr(run_eval, "read_grade_effort", lambda: ("fake-model", "low"))


def test_an_exact_match_is_graded_by_code_with_no_request(monkeypatch):
    def fail_if_called(*arguments):
        raise AssertionError("the AI must not be called for an exact match")

    monkeypatch.setattr(grading, "ask_ai_for_grade", fail_if_called)
    gold_row = make_gold_rows(1).iloc[0].copy()
    gold_row["learner_answer"] = "asks"

    result_row = run_eval.grade_gold_row(gold_row, "fake-model", "low")

    assert result_row["gemini_verdict"] == "correct"
    assert result_row["graded_by"] == "code"


def test_a_wrong_answer_goes_to_the_ai(monkeypatch):
    monkeypatch.setattr(grading, "ask_ai_for_grade", lambda *arguments: (make_wrong_grade(), "model-x", "gap@1"))
    gold_row = make_gold_rows(1).iloc[0]

    result_row = run_eval.grade_gold_row(gold_row, "fake-model", "low")

    assert result_row["gemini_verdict"] == "wrong"
    assert result_row["gemini_mistake_text"] == "ask"
    assert result_row["graded_by"] == "ai"
    assert result_row["model"] == "model-x"
    assert result_row["prompt_version"] == "gap@1"
    assert result_row["effort"] == "low"


# Bug found on 2026-12-05: the eval sent "en", so Gemini was asked to "Write why_wrong ... in en.", a prompt
# Practice never sends. The gold file must test the exact Practice prompt.
def test_the_ai_gets_the_same_explanation_language_as_practice(monkeypatch):
    languages_sent = []

    def remember_the_language(exercise_id, exercise, your_answer, explanation_language):
        languages_sent.append(explanation_language)

        return make_wrong_grade(), "model-x", "gap@1"

    monkeypatch.setattr(grading, "ask_ai_for_grade", remember_the_language)

    run_eval.grade_gold_row(make_gold_rows(1).iloc[0], "fake-model", "low")

    assert languages_sent == [prompts.DEFAULT_EXPLANATION_LANGUAGE]


def test_a_busy_ai_is_an_error_on_the_row_not_a_crash(monkeypatch):
    def busy_grader(*arguments):
        raise llm.AIUnavailableError("busy")

    monkeypatch.setattr(grading, "ask_ai_for_grade", busy_grader)

    result_row = run_eval.grade_gold_row(make_gold_rows(1).iloc[0], "fake-model", "low")

    assert result_row["gemini_verdict"] == ""
    assert result_row["error"].startswith("AIUnavailableError")


def test_accepted_answers_are_read_from_json():
    gold_row = make_gold_rows(1).iloc[0].copy()
    gold_row["accepted_answers"] = '["is asking"]'

    exercise = run_eval.make_exercise_from_gold_row(gold_row)

    assert exercise.accepted_answers == ["is asking"]
    assert exercise.skill_id == "present_simple"


def make_fake_grade_function(verdicts_by_row_id, calls):
    def fake_grade(gold_row, model_asked, effort):
        calls.append(gold_row["row_id"])
        verdict = verdicts_by_row_id.get(gold_row["row_id"], "wrong")
        error_text = ""

        if verdict == "busy":
            verdict = ""
            error_text = "AIUnavailableError: busy"

        return {"row_id": gold_row["row_id"], "gemini_verdict": verdict, "gemini_detected_skill": "",
                "gemini_mistake_text": "ask", "graded_by": "ai", "model": "model-x", "prompt_version": "gap@1",
                "effort": effort, "time_utc": "2026-12-03T20:00:00+00:00", "error": error_text}

    return fake_grade


def test_every_row_is_saved_at_once(tmp_path, no_settings):
    gemini_path = tmp_path / "gemini.csv"
    calls = []

    gemini_table, stop_reason = run_eval.run_gemini(make_gold_rows(3), run_eval.read_gemini_results(gemini_path),
                                                    gemini_path, False, make_fake_grade_function({}, calls))

    saved_table = run_eval.read_csv_as_text(gemini_path)

    assert stop_reason == ""
    assert calls == ["g01", "g02", "g03"]
    assert list(saved_table["row_id"]) == ["g01", "g02", "g03"]
    assert list(saved_table.columns) == run_eval.GEMINI_COLUMNS


def test_the_request_cap_stops_before_a_row_that_could_pass_it(tmp_path, no_settings, monkeypatch):
    # Each fake row writes 2 log lines. Cap 6, one row can use up to 4: before row 3, 4 are used and 4 + 4 > 6.
    log_path = tmp_path / "ai_log.jsonl"
    monkeypatch.setattr(llm, "LOG_PATH", log_path)
    gemini_path = tmp_path / "gemini.csv"
    calls = []
    fake_grade = make_fake_grade_function({}, calls)

    def grade_and_log(gold_row, model_asked, effort):
        with open(log_path, "a", encoding="utf-8") as log_file:
            log_file.write("{}\n{}\n")

        return fake_grade(gold_row, model_asked, effort)

    gemini_table, stop_reason = run_eval.run_gemini(make_gold_rows(5), run_eval.read_gemini_results(gemini_path),
                                                    gemini_path, False, grade_and_log, 6)

    assert "request cap" in stop_reason
    assert calls == ["g01", "g02"]


def test_resume_grades_only_the_rows_without_a_verdict(tmp_path, no_settings):
    gemini_path = tmp_path / "gemini.csv"
    first_calls = []
    run_eval.run_gemini(make_gold_rows(3), run_eval.read_gemini_results(gemini_path), gemini_path, False,
                        make_fake_grade_function({"g02": "busy"}, first_calls))

    second_calls = []
    gemini_table, stop_reason = run_eval.run_gemini(make_gold_rows(3), run_eval.read_gemini_results(gemini_path),
                                                    gemini_path, True, make_fake_grade_function({}, second_calls))

    assert second_calls == ["g02"]
    assert len(gemini_table) == 3
    assert set(gemini_table["gemini_verdict"]) == {"wrong"}


def test_three_busy_rows_in_a_row_stop_the_run(tmp_path, no_settings):
    gemini_path = tmp_path / "gemini.csv"
    calls = []
    all_busy = {"g01": "busy", "g02": "busy", "g03": "busy", "g04": "busy"}

    gemini_table, stop_reason = run_eval.run_gemini(make_gold_rows(5), run_eval.read_gemini_results(gemini_path),
                                                    gemini_path, False, make_fake_grade_function(all_busy, calls))

    assert calls == ["g01", "g02", "g03"]
    assert "busy" in stop_reason


def test_the_daily_limit_stops_the_run_and_keeps_the_rows_already_graded(tmp_path, no_settings):
    gemini_path = tmp_path / "gemini.csv"
    calls = []
    normal_grade = make_fake_grade_function({}, calls)

    def grade_until_the_limit(gold_row, model_asked, effort):
        if gold_row["row_id"] == "g02":
            raise llm.AIDailyLimitError("no more requests today")

        return normal_grade(gold_row, model_asked, effort)

    gemini_table, stop_reason = run_eval.run_gemini(make_gold_rows(3), run_eval.read_gemini_results(gemini_path),
                                                    gemini_path, False, grade_until_the_limit)

    assert "AIDailyLimitError" in stop_reason
    assert list(run_eval.read_csv_as_text(gemini_path)["row_id"]) == ["g01"]


def make_empty_judge_table():
    return pd.DataFrame(columns=["row_id", "judge_verdict", "judge_detected_skill"])


def test_eval_table_joins_the_judges_and_gemini():
    gold_rows = make_gold_rows(2)
    judge_a_table = pd.DataFrame({"row_id": ["g01", "g02"], "judge_verdict": ["wrong", "correct"],
                                  "judge_detected_skill": ["none", "none"], "reason": ["", ""]})
    gemini_row = {"row_id": "g02", "gemini_verdict": "partial", "gemini_detected_skill": "",
                  "gemini_mistake_text": "ask"}
    gemini_table = pd.DataFrame([gemini_row], columns=run_eval.GEMINI_COLUMNS).astype(object).fillna("")

    eval_table = run_eval.build_eval_table(gold_rows, judge_a_table, make_empty_judge_table(), gemini_table)

    assert list(eval_table["judge_a_verdict"]) == ["wrong", "correct"]
    assert list(eval_table["judge_b_verdict"]) == ["", ""]
    assert list(eval_table["gemini_verdict"]) == ["", "partial"]


def test_default_split_is_all_before_the_split_and_dev_after():
    gold_rows = make_gold_rows(2)

    assert run_eval.choose_default_split(gold_rows) == "all"

    gold_rows["split"] = ["dev", "holdout"]

    assert run_eval.choose_default_split(gold_rows) == "dev"


def test_results_line_compares_gemini_with_the_gold_verdicts():
    gold_rows = make_gold_rows(2)
    gemini_table = pd.DataFrame([{"row_id": "g01", "gemini_verdict": "wrong", "graded_by": "ai", "model": "m",
                                  "prompt_version": "gap@1", "effort": "low"},
                                 {"row_id": "g02", "gemini_verdict": "correct", "graded_by": "ai", "model": "m",
                                  "prompt_version": "gap@1", "effort": "low"}],
                                columns=run_eval.GEMINI_COLUMNS).astype(object).fillna("")
    eval_table = run_eval.build_eval_table(gold_rows, make_empty_judge_table(), make_empty_judge_table(),
                                           gemini_table)

    results_line = run_eval.make_results_line(eval_table, gemini_table, "all")

    assert results_line["rows"] == 2
    assert results_line["agreement"] == 0.5
    assert results_line["prompt_version"] == "gap@1"
    assert results_line["effort"] == "low"


def test_no_results_line_without_gold_verdicts():
    gold_rows = make_gold_rows(2)
    gold_rows["gold_verdict"] = ""
    gemini_table = pd.DataFrame([{"row_id": "g01", "gemini_verdict": "wrong"}], columns=run_eval.GEMINI_COLUMNS)
    eval_table = run_eval.build_eval_table(gold_rows, make_empty_judge_table(), make_empty_judge_table(),
                                           gemini_table.astype(object).fillna(""))

    assert run_eval.make_results_line(eval_table, gemini_table.astype(object).fillna(""), "all") is None


def test_results_file_gets_a_header_once(tmp_path):
    results_path = tmp_path / "results.csv"
    results_line = {"date_utc": "2026-12-03", "eval_set": "gap", "model": "m", "prompt_version": "p", "effort": "low",
                    "split": "dev", "rows": 35, "agreement": 0.9, "kappa": 0.8, "agreement_2": 0.95, "kappa_2": 0.9}

    run_eval.append_results_line(results_line, results_path)
    run_eval.append_results_line(results_line, results_path)

    results_table = pd.read_csv(results_path)

    assert len(results_table) == 2
    assert list(results_table.columns) == run_eval.RESULTS_COLUMNS


def test_quote_check_counts_rows_where_gemini_quotes_my_words():
    eval_table = pd.DataFrame({"must_quote": ["has finish", "writed", "", "goed"],
                               "gemini_verdict": ["partial", "wrong", "wrong", "correct"],
                               "gemini_mistake_text": ["She has finish it", "wrote", "x", ""]})

    passed_count, quote_row_count = run_eval.check_quotes(eval_table)

    # The correct row has nothing to quote; the empty must_quote row is not checked.
    assert quote_row_count == 2
    assert passed_count == 1


def write_gold_file(gold_path, verdicts, splits):
    gold_rows = make_gold_rows(len(verdicts))
    gold_rows["gold_verdict"] = verdicts
    gold_rows["split"] = splits
    gold_rows.to_csv(gold_path, index=False)


def test_make_split_writes_the_split_once(tmp_path):
    gold_path = tmp_path / "gold.csv"
    verdicts = ["correct"] * 25 + ["wrong"] * 15 + ["partial"] * 10
    write_gold_file(gold_path, verdicts, [""] * 50)

    assert run_eval.make_split_in_gold_file(gold_path) is True

    first_split = list(run_eval.read_csv_as_text(gold_path)["split"])

    assert first_split.count("holdout") == 15
    assert run_eval.make_split_in_gold_file(gold_path) is False
    assert list(run_eval.read_csv_as_text(gold_path)["split"]) == first_split


def test_make_split_refuses_empty_verdicts_and_keeps_the_file(tmp_path):
    gold_path = tmp_path / "gold.csv"
    write_gold_file(gold_path, ["correct", ""], ["", ""])
    file_before = gold_path.read_text()

    with pytest.raises(ValueError, match="no verdict yet"):
        run_eval.make_split_in_gold_file(gold_path)

    assert gold_path.read_text() == file_before


def test_the_eval_set_name_and_judge_files_come_from_the_gold_file_name():
    assert run_eval.get_eval_set_name(run_eval.GOLD_PATH) == "gap"
    assert run_eval.get_eval_set_name(run_eval.GOLD_FIX_ERROR_PATH) == "fix_error"
    assert run_eval.get_judge_paths("gap") == (run_eval.JUDGE_A_PATH, run_eval.JUDGE_B_PATH)
    assert run_eval.get_judge_paths("fix_error")[0].name == "fix_error_judge_a.csv"


def test_the_fix_error_gold_rows_are_never_graded_by_code_alone():
    # Every row must reach the AI (that is what the file measures): no learner answer is a right answer.
    gold_table = run_eval.read_csv_as_text(run_eval.GOLD_FIX_ERROR_PATH)

    for gold_row in gold_table.to_dict("records"):
        exercise = run_eval.make_exercise_from_gold_row(gold_row)
        code_result, matched_answer = grading.check_answer_in_code(gold_row["learner_answer"], exercise)

        assert code_result == grading.NO_MATCH, gold_row["row_id"]
