"""Tests for eval/run_judges.py: the judge B run, its cap and its files. No AI request: judging.ask_judge_b is faked."""

import pandas as pd

from eval import run_judges
from tests.test_judging import make_gold_table
from tutor import judging, llm, schemas


def write_gold_file(tmp_path):
    gold_path = tmp_path / "gold.csv"
    make_gold_table().to_csv(gold_path, index=False)

    return gold_path


def make_fake_judge(answers, requests_per_row, log_path):
    # Each call writes requests_per_row log lines, like llm.ask would, and returns the next answer.
    remaining_answers = list(answers)

    def fake_ask_judge_b(gold_row, settings, budget=None):
        with open(log_path, "a", encoding="utf-8") as log_file:
            log_file.write("{}\n" * requests_per_row)

        answer = remaining_answers.pop(0)

        if isinstance(answer, Exception):
            raise answer

        verdict_schema = schemas.make_judge_gap_verdict_schema(gold_row["skill_id"])

        return verdict_schema(verdict=answer, detected_skill_id="none", reason="r"), "groq-model", "judge_gap@1"

    return fake_ask_judge_b


def prepare_fakes(monkeypatch, tmp_path, answers, requests_per_row=1):
    log_path = tmp_path / "ai_log.jsonl"
    monkeypatch.setattr(llm, "LOG_PATH", log_path)
    monkeypatch.setattr(judging, "ask_judge_b", make_fake_judge(answers, requests_per_row, log_path))
    monkeypatch.setattr(run_judges, "PAUSE_SECONDS", 0)


def test_judge_b_judges_every_row_and_saves_the_file(monkeypatch, tmp_path):
    prepare_fakes(monkeypatch, tmp_path, ["correct", "partial", "wrong"])
    judge_b_path = tmp_path / "judge_b.csv"

    stop_reason = run_judges.run_judge_b(60, False, write_gold_file(tmp_path), judge_b_path, {"model": "m"})

    judge_b_table = run_judges.read_csv_as_text(judge_b_path)

    assert stop_reason == ""
    assert list(judge_b_table["judge_verdict"]) == ["correct", "partial", "wrong"]
    assert list(judge_b_table["model"]) == ["groq-model"] * 3


def test_judge_b_stops_before_a_row_that_could_pass_the_cap(monkeypatch, tmp_path):
    # Cap 6, one row can use up to 4 requests. Before row 2: 2 used, 2 + 4 = 6 is not over, it runs.
    # Before row 3: 4 used, 4 + 4 = 8 could pass the cap, so the run stops.
    prepare_fakes(monkeypatch, tmp_path, ["correct", "partial", "wrong"], requests_per_row=2)
    judge_b_path = tmp_path / "judge_b.csv"

    stop_reason = run_judges.run_judge_b(6, False, write_gold_file(tmp_path), judge_b_path, {"model": "m"})

    assert "request cap" in stop_reason
    assert list(run_judges.read_csv_as_text(judge_b_path)["row_id"]) == ["g01", "g02"]


def test_judge_b_never_overwrites_an_old_run_without_resume(monkeypatch, tmp_path):
    prepare_fakes(monkeypatch, tmp_path, ["correct"])
    judge_b_path = tmp_path / "judge_b.csv"
    judge_b_path.write_text("old run")

    stop_reason = run_judges.run_judge_b(60, False, write_gold_file(tmp_path), judge_b_path, {"model": "m"})

    assert "already exists" in stop_reason
    assert judge_b_path.read_text() == "old run"


def test_resume_judges_only_the_rows_without_a_verdict(monkeypatch, tmp_path):
    prepare_fakes(monkeypatch, tmp_path, ["wrong"])
    judge_b_path = tmp_path / "judge_b.csv"
    old_rows = pd.DataFrame([{"row_id": "g01", "judge_verdict": "correct"},
                             {"row_id": "g02", "judge_verdict": "partial"},
                             {"row_id": "g03", "judge_verdict": "", "error": "AIUnavailableError: busy"}],
                            columns=judging.JUDGE_B_COLUMNS)
    old_rows.to_csv(judge_b_path, index=False)

    stop_reason = run_judges.run_judge_b(60, True, write_gold_file(tmp_path), judge_b_path, {"model": "m"})

    judge_b_table = run_judges.read_csv_as_text(judge_b_path).set_index("row_id")

    assert stop_reason == ""
    assert judge_b_table.loc["g03", "judge_verdict"] == "wrong"
    assert judge_b_table.loc["g03", "error"] == ""
    assert judge_b_table.loc["g01", "judge_verdict"] == "correct"


def test_a_busy_row_is_saved_with_its_error_and_the_run_goes_on(monkeypatch, tmp_path):
    prepare_fakes(monkeypatch, tmp_path, [llm.AIUnavailableError("busy"), "partial", "wrong"])
    judge_b_path = tmp_path / "judge_b.csv"

    stop_reason = run_judges.run_judge_b(60, False, write_gold_file(tmp_path), judge_b_path, {"model": "m"})

    judge_b_table = run_judges.read_csv_as_text(judge_b_path).set_index("row_id")

    assert stop_reason == ""
    assert "AIUnavailableError" in judge_b_table.loc["g01", "error"]
    assert judge_b_table.loc["g02", "judge_verdict"] == "partial"


def test_a_configuration_error_stops_at_once(monkeypatch, tmp_path):
    prepare_fakes(monkeypatch, tmp_path, [llm.AIConfigurationError("check your key"), "partial"])
    judge_b_path = tmp_path / "judge_b.csv"

    stop_reason = run_judges.run_judge_b(60, False, write_gold_file(tmp_path), judge_b_path, {"model": "m"})

    assert "AIConfigurationError" in stop_reason


def test_finalize_refuses_while_a_judge_is_missing(monkeypatch, tmp_path):
    gold_path = write_gold_file(tmp_path)
    monkeypatch.setattr(run_judges, "JUDGE_A_PATH", tmp_path / "no_a.csv")
    monkeypatch.setattr(run_judges, "JUDGE_B_PATH", tmp_path / "no_b.csv")
    file_before = gold_path.read_text()

    assert run_judges.finalize(gold_path) is False
    assert gold_path.read_text() == file_before


def test_prepare_writes_a_blind_input(tmp_path):
    input_path = tmp_path / "judges" / "input.md"

    run_judges.prepare(write_gold_file(tmp_path), input_path)

    input_text = input_path.read_text(encoding="utf-8")

    assert "row_id: g03" in input_text
    assert "SECRET" not in input_text


def test_finalize_works_with_judge_a_only(monkeypatch, tmp_path):
    gold_path = write_gold_file(tmp_path)
    judge_a_path = tmp_path / "a.csv"
    pd.DataFrame({"row_id": ["g01", "g02", "g03"], "judge_verdict": ["correct", "wrong", "wrong"],
                  "judge_detected_skill": ["irregular_verbs", "none", "none"],
                  "reason": ["r", "r", "r"]}).to_csv(judge_a_path, index=False)
    monkeypatch.setattr(run_judges, "JUDGE_A_PATH", judge_a_path)
    monkeypatch.setattr(run_judges, "JUDGE_B_PATH", tmp_path / "no_b.csv")

    assert run_judges.finalize(gold_path) is True

    gold_table = run_judges.read_csv_as_text(gold_path)

    assert list(gold_table["gold_verdict"]) == ["correct", "", "wrong"]
