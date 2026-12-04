"""Shared test settings.

Since 2026-12-04 every new batch goes through the blind solver (one more AI request). The tests of batches use a
fake AI with ONE planned answer, which cannot also be the solver's answer. So by default the solver keeps every item
(no request). A test marked @pytest.mark.real_blind_solver gets the real exercises.drop_ambiguous_items().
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
