"""Shared test settings.

Since 2026-12-04 every new batch goes through the blind solver (one more AI request). The tests of batches use a
fake AI with ONE planned answer, which cannot also be the solver's answer. So by default the solver keeps every item
(no request). A test marked @pytest.mark.real_blind_solver gets the real exercises.drop_ambiguous_items().

Since 2026-12-04 "any skill" chooses its skill with the mix (Step 3 Part 4: weak, learning, other). By default the
tests skip the mix (the old random choice from the whole stock), so a test of the normal stock does not fail at
random; a test marked @pytest.mark.real_any_skill_mix gets the real mix.

Since 2026-12-19 a test can never reach the real AI: two new page tests had used 6 requests of my daily limit, and
nothing showed it. Now such a test fails. A test that needs the AI replaces llm.ask or the client with a fake one.
"""

import pytest

from tutor import exercises, llm


@pytest.fixture(autouse=True)
def no_real_ai_request(tmp_path, monkeypatch):
    # The app turns every AI error into a message on the page, so the error alone would not fail the test: each try is
    # also written down, and checked at the end.
    refused_requests = []

    def refuse_the_real_client(*arguments, **options):
        refused_requests.append("refused")
        raise RuntimeError("a test tried to send a real AI request")

    monkeypatch.setattr(llm.openai, "OpenAI", refuse_the_real_client)
    # The log too: a test must not depend on how many requests I used today.
    monkeypatch.setattr(llm, "LOG_PATH", tmp_path / "ai_log_of_the_test.jsonl")

    yield

    assert refused_requests == [], "this test tried to send a real AI request: use a fake llm.ask, or busy_ai"


@pytest.fixture
def busy_ai(monkeypatch):
    # The AI is busy for the whole test: a page shows only what is already saved.
    def say_busy(*arguments, **options):
        raise llm.AIUnavailableError("busy")

    monkeypatch.setattr(llm, "ask", say_busy)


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
