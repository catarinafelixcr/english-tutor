"""Shared test settings.

Since 2026-12-04 every new batch goes through the blind solver (one more AI request). The tests of batches use a
fake AI with ONE planned answer, which cannot also be the solver's answer. So by default the solver keeps every item
(no request). A test marked @pytest.mark.real_blind_solver gets the real exercises.drop_ambiguous_items().

Since 2026-12-04 "any skill" chooses its skill with the mix (Step 3 Part 4: weak, learning, other). By default the
tests skip the mix (the old random choice from the whole stock), so a test of the normal stock does not fail at
random; a test marked @pytest.mark.real_any_skill_mix gets the real mix.
"""

import pytest

from tutor import exercises


def keep_every_item(valid_items, skill_id, level, rejected_items, budget):
    return valid_items


@pytest.fixture(autouse=True)
def blind_solver_keeps_every_item(request, monkeypatch):
    if "real_blind_solver" in request.keywords:
        return

    monkeypatch.setattr(exercises, "drop_ambiguous_items", keep_every_item)


def no_mix(level, topic, database_path):
    return None


@pytest.fixture(autouse=True)
def any_skill_without_the_mix(request, monkeypatch):
    if "real_any_skill_mix" in request.keywords:
        return

    monkeypatch.setattr(exercises, "choose_skill_for_any_skill", no_mix)


@pytest.fixture(autouse=True)
def dropped_exercises_go_to_a_temporary_log(tmp_path, monkeypatch):
    # Without this, the fake items of the tests were written into my real logs/dropped_exercises.jsonl (2026-12-15).
    monkeypatch.setattr(exercises, "DROPPED_EXERCISES_LOG_PATH", tmp_path / "dropped_exercises_of_the_test.jsonl")
