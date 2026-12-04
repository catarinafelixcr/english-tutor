"""Shared test settings.

Since 2026-12-04 every new batch goes through the blind solver (one more AI request). The tests of batches use a
fake AI with ONE planned answer, which cannot also be the solver's answer. So by default the solver keeps every item
(no request). A test marked @pytest.mark.real_blind_solver gets the real exercises.drop_ambiguous_items().

Since 2026-12-04 "any skill" sometimes takes a fixed-bank skill (at random). By default the tests never do, so a test
of the normal stock does not fail at random; a test marked @pytest.mark.real_bank_choice gets the real choice.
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


def never_a_bank_skill(level):
    return None


@pytest.fixture(autouse=True)
def any_skill_never_chooses_the_bank(request, monkeypatch):
    if "real_bank_choice" in request.keywords:
        return

    monkeypatch.setattr(exercises, "choose_bank_skill_for_any_skill", never_a_bank_skill)
