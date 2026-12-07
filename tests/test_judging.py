"""Tests for tutor/judging.py and the judge schema and prompt (Step 2, Part 4). No AI request."""

import pandas as pd
import pytest
from pydantic import ValidationError

from tutor import judging, llm, prompts, schemas


def make_gold_table():
    return pd.DataFrame({"row_id": ["g01", "g02", "g03"],
                         "skill_id": ["present_perfect", "present_perfect", "past_simple"],
                         "level": ["B1", "B1", "A2"],
                         "sentence": ["She ___ (write) the report.", "I ___ (finish) it.", "We ___ (go) home."],
                         "expected_answer": ["has written", "have finished", "went"],
                         "accepted_answers": ['["has finished"]', "[]", ""],
                         "learner_answer": ["has writed", "have finised", "goed"],
                         "design_verdict": ["correct", "correct", "wrong"],
                         "design_detected_skill": ["irregular_verbs", "spelling", ""],
                         "design_reason": ["SECRET DESIGN REASON", "", ""],
                         "gold_verdict": ["", "", ""], "gold_detected_skill": ["", "", ""], "sure": ["", "", ""],
                         "must_quote": ["", "", ""], "split": ["", "", ""], "notes": ["SECRET NOTE", "", ""]})


def make_judge_table(verdicts, detected_skills):
    return pd.DataFrame({"row_id": ["g01", "g02", "g03"], "judge_verdict": verdicts,
                         "judge_detected_skill": detected_skills, "reason": ["r", "r", "r"]})


# ---------- the schema ----------

def test_the_judge_schema_accepts_another_skill_or_none():
    verdict_schema = schemas.make_judge_gap_verdict_schema("present_perfect")

    with_slip = verdict_schema(verdict="correct", detected_skill_id="irregular_verbs", reason="has + a past form")
    no_slip = verdict_schema(verdict="wrong", detected_skill_id="none", reason="no past participle")

    assert with_slip.detected_skill_id == "irregular_verbs"
    assert no_slip.detected_skill_id == "none"


def test_the_judge_schema_refuses_the_tested_skill_and_unknown_skills():
    verdict_schema = schemas.make_judge_gap_verdict_schema("present_perfect")

    with pytest.raises(ValidationError):
        verdict_schema(verdict="wrong", detected_skill_id="present_perfect", reason="r")

    with pytest.raises(ValidationError):
        verdict_schema(verdict="wrong", detected_skill_id="invented_skill", reason="r")

    with pytest.raises(ValidationError):
        verdict_schema(verdict="almost", detected_skill_id="none", reason="r")


def test_the_general_schema_checks_the_skill_in_code_too():
    # Without the enum (the base class), the validator still refuses an invented skill.
    with pytest.raises(ValidationError):
        schemas.JudgeGapVerdict(verdict="wrong", detected_skill_id="invented_skill", reason="r")


# ---------- the prompt ----------

def test_the_judge_never_sees_the_design_label_or_the_notes():
    gold_table = make_gold_table()
    judge_a_input = judging.make_judge_a_input(gold_table)
    prompt_text, prompt_version = prompts.build_judge_gap_prompt(judging.make_row_values(gold_table.iloc[0]))

    for secret in ["SECRET DESIGN REASON", "SECRET NOTE", "design_verdict"]:
        assert secret not in judge_a_input
        assert secret not in prompt_text


def test_both_judges_get_the_same_rules_and_row_text():
    gold_table = make_gold_table()
    row_text = prompts.build_judge_gap_row(judging.make_row_values(gold_table.iloc[0]))
    judge_a_input = judging.make_judge_a_input(gold_table)
    prompt_text, prompt_version = prompts.build_judge_gap_prompt(judging.make_row_values(gold_table.iloc[0]))

    assert prompts.build_judge_gap_rules() in judge_a_input
    assert row_text in judge_a_input
    assert prompt_text == prompts.build_judge_gap_rules() + "\n" + row_text
    assert "She has writed the report." in row_text
    assert prompt_version.startswith("judge_gap@")


def test_an_empty_accepted_answers_cell_is_an_empty_list():
    assert judging.read_accepted_answers("") == []
    assert judging.read_accepted_answers('["a", "b"]') == ["a", "b"]


# ---------- checking judge A ----------

def test_a_complete_valid_judge_table_has_no_problems():
    judge_table = make_judge_table(["correct", "Correct", "wrong"], ["irregular_verbs", "spelling", ""])

    assert judging.check_judge_table(make_gold_table(), judge_table) == []


def test_missing_duplicate_and_invalid_rows_are_problems():
    judge_table = pd.DataFrame({"row_id": ["g01", "g01", "g09"], "judge_verdict": ["correct", "maybe", "wrong"],
                                "judge_detected_skill": ["present_perfect", "none", "none"],
                                "reason": ["r", "r", "r"]})

    problems = judging.check_judge_table(make_gold_table(), judge_table)
    problem_text = "\n".join(problems)

    assert "g01: 2 answers" in problem_text
    assert "g02: 0 answers" in problem_text
    assert "g09: not a row of the gold file" in problem_text
    assert "tested skill" in problem_text or "present_perfect" in problem_text


# ---------- judge B ----------

def test_judge_b_sends_the_judge_task_and_its_settings(monkeypatch):
    calls = []

    def fake_ask(prompt_text, prompt_version, schema, task, budget, settings):
        calls.append({"task": task, "settings": settings, "prompt": prompt_text})
        return schema(verdict="correct", detected_skill_id="irregular_verbs", reason="r"), "groq-model"

    monkeypatch.setattr(llm, "ask", fake_ask)
    judge_settings = {"model": "groq-model"}

    judge_verdict, model_returned, prompt_version = judging.ask_judge_b(make_gold_table().iloc[0], judge_settings)

    assert judge_verdict.verdict == "correct"
    assert model_returned == "groq-model"
    assert calls[0]["task"] == "judge"
    assert calls[0]["settings"] is judge_settings
    assert "SECRET" not in calls[0]["prompt"]


# ---------- comparing the three ----------

def test_a_row_is_kept_only_when_all_three_agree_on_verdict_and_skill():
    judge_a = make_judge_table(["correct", "correct", "wrong"], ["irregular_verbs", "none", "none"])
    judge_b = make_judge_table(["correct", "correct", "partial"], ["irregular_verbs", "spelling", "none"])
    comparison = judging.build_comparison_table(make_gold_table(), judge_a, judge_b)

    # g01: all agree. g02: judge A has no detected skill. g03: judge B says partial.
    assert judging.find_rows_to_replace(comparison) == ["g02", "g03"]


def test_a_missing_judge_answer_is_never_an_agreement():
    judge_a = make_judge_table(["correct", "correct", "wrong"], ["irregular_verbs", "spelling", ""])
    comparison = judging.build_comparison_table(make_gold_table(), judge_a, judging.make_empty_judge_table())

    assert judging.find_rows_to_replace(comparison) == ["g01", "g02", "g03"]


def test_gold_verdicts_are_written_only_for_kept_rows():
    gold_table = make_gold_table()
    judge_a = make_judge_table(["correct", "correct", "wrong"], ["irregular_verbs", "none", "none"])
    judge_b = make_judge_table(["correct", "correct", "wrong"], ["irregular_verbs", "spelling", ""])
    comparison = judging.build_comparison_table(gold_table, judge_a, judge_b)

    new_table = judging.apply_gold_verdicts(gold_table, comparison)

    assert list(new_table["gold_verdict"]) == ["correct", "", "wrong"]
    assert list(new_table["gold_detected_skill"]) == ["irregular_verbs", "", ""]
    assert list(new_table["sure"]) == ["yes", "", "yes"]
    assert list(gold_table["gold_verdict"]) == ["", "", ""]


def test_the_three_pairs_are_compared():
    judge_a = make_judge_table(["correct", "correct", "wrong"], ["irregular_verbs", "spelling", ""])
    judge_b = make_judge_table(["correct", "wrong", "wrong"], ["irregular_verbs", "", ""])
    comparison = judging.build_comparison_table(make_gold_table(), judge_a, judge_b)

    pair_numbers = judging.compare_label_sources(comparison)
    pair_names = []

    for numbers in pair_numbers:
        pair_names.append((numbers["first"], numbers["second"]))

    assert pair_names == [("design", "judge A"), ("design", "judge B"), ("judge A", "judge B")]
    assert pair_numbers[0]["agreement_3"] == 1.0
    assert pair_numbers[1]["rows"] == 3


# ---------- without judge B (2026-12-07: no Groq key) ----------

def test_without_judge_b_the_design_label_and_judge_a_decide():
    empty_judge_b = judging.make_empty_judge_table(judging.JUDGE_B_COLUMNS)
    label_sources = judging.choose_label_sources(empty_judge_b)
    judge_a = make_judge_table(["correct", "correct", "partial"], ["irregular_verbs", "spelling", "none"])
    comparison = judging.build_comparison_table(make_gold_table(), judge_a, empty_judge_b)

    assert label_sources == judging.DESIGN_AND_JUDGE_A
    assert judging.find_rows_to_replace(comparison, label_sources) == ["g03"]

    new_table = judging.apply_gold_verdicts(make_gold_table(), comparison, label_sources)

    assert list(new_table["gold_verdict"]) == ["correct", "correct", ""]


def test_judge_b_is_used_again_when_it_ran():
    judge_b = make_judge_table(["correct", "correct", "wrong"], ["", "", ""])

    assert judging.choose_label_sources(judge_b) == judging.LABEL_SOURCES
