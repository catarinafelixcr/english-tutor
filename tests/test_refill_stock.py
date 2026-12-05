"""Tests for scripts/refill_stock.py (2026-12-05). No real AI request: the refill is a fake."""

import pytest

from scripts import refill_stock
from tutor import db, exercises, fixed_bank, llm, skills
from tutor.schemas import Exercise


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "tutor.db"
    db.init_db(path)

    return path


def save_stock_sentence(database_path, skill_id, number):
    skill = skills.get_skill(skill_id)
    exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level=skill["level"],
                        topic="travel", prompt_text="Sentence " + str(number) + " ___ here.", expected_answer="x",
                        model="fake-model", prompt_version="fake@1")
    db.save_exercise(exercise, database_path)


def test_the_bank_skills_and_the_paused_skills_are_never_refilled():
    refill_skill_ids = refill_stock.choose_refill_skill_ids(["to_be"])

    assert "to_be" not in refill_skill_ids
    assert "capitalization" not in refill_skill_ids

    for bank_skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        assert bank_skill_id not in refill_skill_ids

    assert "present_simple" in refill_skill_ids


def test_the_skill_with_the_fewest_sentences_comes_first():
    stock_counts = {"to_be": 3, "present_simple": 0, "past_simple": 0, "much_many": 1}

    assert refill_stock.choose_next_skill_id(stock_counts, []) == "present_simple"
    assert refill_stock.choose_next_skill_id(stock_counts, ["present_simple"]) == "past_simple"
    assert refill_stock.choose_next_skill_id(stock_counts, ["present_simple", "past_simple", "much_many",
                                                            "to_be"]) is None


def test_a_batch_starts_only_when_it_cannot_go_over_the_cap():
    assert refill_stock.can_start_a_batch(76, 80)
    assert not refill_stock.can_start_a_batch(77, 80)


def test_the_run_stops_at_the_cap_and_lists_the_new_exercises(database_path, monkeypatch):
    # A fake log and a fake refill: each batch "sends" 2 requests and saves 2 sentences for its skill.
    fake_log = {"lines": 10}
    batches = []

    def fake_refill(skill_id, level, topic, stock_is_empty, path):
        batches.append(skill_id)
        fake_log["lines"] = fake_log["lines"] + 2
        save_stock_sentence(path, skill_id, len(batches) * 10)
        save_stock_sentence(path, skill_id, len(batches) * 10 + 1)

    monkeypatch.setattr(refill_stock, "count_log_lines", lambda: fake_log["lines"])
    monkeypatch.setattr(exercises, "refill_stock", fake_refill)
    monkeypatch.setattr(refill_stock, "PAUSE_SECONDS", 0)

    new_exercise_ids, requests_used, stop_reason = refill_stock.run_refill(10, database_path)

    # Cap 10, up to 4 per batch: batches start at 0, 2, 4 and 6 used requests; at 8, 8 + 4 > 10 stops it.
    assert len(batches) == 4
    assert requests_used == 8
    assert "cap" in stop_reason
    assert len(new_exercise_ids) == 8
    # Every skill started at 0: each batch went to a different skill, never a bank skill.
    assert len(set(batches)) == 4

    for skill_id in batches:
        assert skill_id not in fixed_bank.FIXED_BANK_SKILL_IDS


def test_a_batch_that_keeps_nothing_does_not_ask_for_the_same_skill_again(database_path, monkeypatch):
    fake_log = {"lines": 0}
    batches = []

    def fake_refill_that_keeps_nothing(skill_id, level, topic, stock_is_empty, path):
        batches.append(skill_id)
        fake_log["lines"] = fake_log["lines"] + 2

    monkeypatch.setattr(refill_stock, "count_log_lines", lambda: fake_log["lines"])
    monkeypatch.setattr(exercises, "refill_stock", fake_refill_that_keeps_nothing)
    monkeypatch.setattr(refill_stock, "PAUSE_SECONDS", 0)

    refill_stock.run_refill(12, database_path)

    assert len(batches) == len(set(batches))


def test_three_failed_batches_in_a_row_stop_the_run(database_path, monkeypatch):
    batches = []

    def busy_refill(skill_id, level, topic, stock_is_empty, path):
        batches.append(skill_id)
        raise llm.AIUnavailableError("busy")

    monkeypatch.setattr(refill_stock, "count_log_lines", lambda: 0)
    monkeypatch.setattr(exercises, "refill_stock", busy_refill)
    monkeypatch.setattr(refill_stock, "PAUSE_SECONDS", 0)

    new_exercise_ids, requests_used, stop_reason = refill_stock.run_refill(80, database_path)

    assert len(batches) == 3
    assert "3 failed batches" in stop_reason


def test_the_daily_limit_stops_the_run_at_once(database_path, monkeypatch):
    batches = []

    def limit_refill(skill_id, level, topic, stock_is_empty, path):
        batches.append(skill_id)
        raise llm.AIDailyLimitError("no more today")

    monkeypatch.setattr(refill_stock, "count_log_lines", lambda: 0)
    monkeypatch.setattr(exercises, "refill_stock", limit_refill)

    new_exercise_ids, requests_used, stop_reason = refill_stock.run_refill(80, database_path)

    assert len(batches) == 1
    assert "daily limit" in stop_reason
