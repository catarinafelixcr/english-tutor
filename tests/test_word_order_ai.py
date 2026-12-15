"""Tests for tutor/word_order_ai.py: word order made by the AI, with a FAKE llm.ask() (no internet, no quota)."""

import random

import pytest

from tutor import db, llm, word_order, word_order_ai
from tutor.schemas import WordOrderRawItem

GOOD_ITEMS = [{"sentence": "She is always late for work.", "other_orders": []},
              {"sentence": "We never eat meat at home.", "other_orders": ["At home we never eat meat."]},
              {"sentence": "Do you often walk to the office?", "other_orders": []},
              {"sentence": "My brother often forgets his keys.", "other_orders": []},
              {"sentence": "They rarely watch television with their friends.",
               "other_orders": ["With their friends they rarely watch television."]}]


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


class FakeAsk:
    """Answers the create request with the planned items, and the solver request with one made-up sentence per
    numbered line (plus the planned extra sentences). Counts the requests."""

    def __init__(self, items, extra_solver_sentences=None, solver_error=None, create_error=None):
        self.items = items
        self.extra_solver_sentences = extra_solver_sentences or {}
        self.solver_error = solver_error
        self.create_error = create_error
        self.request_count = 0
        self.prompts = []

    def __call__(self, prompt_text, prompt_version, schema, task, budget=None):
        self.request_count = self.request_count + 1
        self.prompts.append(prompt_text)

        if task == "create":
            if self.create_error is not None:
                raise self.create_error

            return schema.model_validate({"sentences": self.items}), "gemini-test"

        if self.solver_error is not None:
            raise self.solver_error

        answers = []
        number = 0

        for prompt_line in prompt_text.splitlines():
            if not prompt_line[:1].isdigit():
                continue

            number = number + 1
            natural_answers = ["solver sentence " + str(number)] + list(self.extra_solver_sentences.get(number, []))
            answers.append({"number": number, "natural_answers": natural_answers})

        return schema.model_validate({"answers": answers}), "gemini-test"

def install_fake_ask(monkeypatch, fake_ask):
    monkeypatch.setattr(llm, "ask", fake_ask)

    return fake_ask


def count_word_order_rows(database_path):
    with db.connect(database_path) as connection:
        return connection.execute("SELECT COUNT(*) FROM exercises WHERE exercise_type = 'word_order'").fetchone()[0]


# ---------- the code checks ----------

def make_item(sentence, other_orders=()):
    return WordOrderRawItem(sentence=sentence, other_orders=list(other_orders))


@pytest.mark.parametrize("sentence", ["She is always late for work", "Note: she is always late.",
                                      "We are too tired to work now.", "Please tell me where the station is.",
                                      "I switch it on before I start.",
                                      "She is always late for work at 9 o'clock.", "She is late.",
                                      "She said \"I am always late for work\"."])
def test_a_bad_sentence_is_refused(sentence):
    assert word_order_ai.find_item_problem(make_item(sentence), set()) is not None


def test_a_good_sentence_with_a_good_other_order_passes():
    item = make_item("We never eat meat at home.", ["At home, we never eat meat."])

    assert word_order_ai.find_item_problem(item, set()) is None


@pytest.mark.parametrize("other_order", ["We never eat fish at home.", "We never eat meat at home.",
                                         "At home we never eat meat?"])
def test_a_bad_other_order_is_refused(other_order):
    # Other words; the same order again; a statement turned into a question.
    item = make_item("We never eat meat at home.", [other_order])

    assert word_order_ai.find_item_problem(item, set()) is not None


def test_a_sentence_already_used_is_refused():
    used_keys = {word_order_ai.make_words_key("We never eat meat at home.")}

    assert word_order_ai.find_item_problem(make_item("we never eat meat at home."), used_keys) is not None


def test_two_equal_sentences_in_one_batch_keep_only_the_first():
    raw_items = [make_item("We never eat meat at home."), make_item("We never eat meat at home.")]

    valid_items, rejected_items = word_order_ai.split_valid_items(raw_items, set())

    assert len(valid_items) == 1
    assert rejected_items[0]["position"] == 1


# ---------- the blind solver ----------

def test_the_solver_sees_only_the_mixed_words_never_the_sentence():
    item = make_item("Do you often walk to the office?")
    shown_words = word_order_ai.make_shown_words(item)

    assert shown_words.endswith("  ?")
    assert word_order.find_matching_order(shown_words.replace(" / ", " "),
                                          word_order_ai.make_exercise(item, "adverb_position", "A2", "travel", "x",
                                                                      "m", "v")) is None


def test_an_unlisted_natural_order_is_found():
    item = make_item("We never eat meat at home.", ["At home we never eat meat."])
    natural_sentences = ["We never eat meat at home.", "At home, we never eat meat.", "We eat never meat at home.",
                         "We never eat fish at home."]

    assert word_order_ai.find_unlisted_orders(item, natural_sentences) == ["We eat never meat at home."]


# ---------- one batch ----------

def test_a_good_batch_is_saved_with_its_other_orders(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS))

    saved_exercises, solver_dropped, code_dropped = word_order_ai.create_word_order_exercises(
        "adverb_position", "A2", "daily life", database_path)

    assert fake_ask.request_count == 2
    assert len(saved_exercises) == 5
    assert solver_dropped == []
    assert code_dropped == []

    exercise, exercise_id = saved_exercises[1]

    assert exercise.exercise_type == "word_order"
    assert exercise.expected_answer == "We never eat meat at home."
    assert exercise.accepted_answers == ["At home we never eat meat."]
    assert exercise.topic == "daily life"
    assert exercise.model == "gemini-test"


def test_the_solver_prompt_has_no_sentence_of_the_batch(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS))

    word_order_ai.create_word_order_exercises("adverb_position", "A2", "daily life", database_path)

    for item in GOOD_ITEMS:
        assert item["sentence"] not in fake_ask.prompts[1]


def test_an_item_with_an_unlisted_order_is_dropped(database_path, monkeypatch):
    extra_sentences = {1: ["Always she is late for work."]}
    install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS, extra_sentences))

    saved_exercises, solver_dropped, code_dropped = word_order_ai.create_word_order_exercises(
        "adverb_position", "A2", "daily life", database_path)

    assert len(saved_exercises) == 4
    assert len(solver_dropped) == 1
    assert "Always she is late for work." in solver_dropped[0]["reason"]


def test_a_solver_error_saves_nothing(database_path, monkeypatch):
    install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS, solver_error=llm.AIUnavailableError("busy")))

    with pytest.raises(llm.AIUnavailableError):
        word_order_ai.create_word_order_exercises("adverb_position", "A2", "daily life", database_path)

    assert count_word_order_rows(database_path) == 0


def test_a_batch_with_no_valid_item_spends_no_solver_request(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, FakeAsk([{"sentence": "Too short.", "other_orders": []}]))

    saved_exercises, solver_dropped, code_dropped = word_order_ai.create_word_order_exercises(
        "adverb_position", "A2", "daily life", database_path)

    assert fake_ask.request_count == 1
    assert saved_exercises == []
    assert len(code_dropped) == 1


# ---------- Practice ----------

def test_with_no_ai_skill_practice_never_asks_the_ai(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS))
    monkeypatch.setattr(word_order_ai, "GEMINI_WORD_ORDER_SKILL_IDS", [])

    exercise_id, exercise = word_order_ai.get_next_word_order_exercise("C1", None, database_path, random.Random(1))

    assert exercise.model == word_order.WORD_ORDER_MODEL
    assert fake_ask.request_count == 0


def test_any_skill_with_a_busy_ai_gives_a_saved_sentence_of_another_skill(database_path, monkeypatch):
    # The mix chooses an AI skill with an empty stock, and the AI is busy: a bank sentence, never an error.
    def raise_busy(*arguments):
        raise llm.AIUnavailableError("busy")

    monkeypatch.setattr(llm, "ask", raise_busy)
    monkeypatch.setattr(word_order_ai, "choose_skill_for_any_skill", lambda *arguments: "indirect_questions")

    exercise_id, exercise = word_order_ai.get_next_word_order_exercise("C1", None, database_path, random.Random(1))

    assert exercise.model == word_order.WORD_ORDER_MODEL


def test_an_ai_skill_with_an_empty_stock_is_refilled(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS))
    monkeypatch.setattr(word_order_ai, "GEMINI_WORD_ORDER_SKILL_IDS", ["adverb_position"])

    exercise_id, exercise = word_order_ai.get_next_word_order_exercise("A2", "adverb_position", database_path)

    assert exercise.skill_id == "adverb_position"
    assert fake_ask.request_count == 2


def test_an_ai_skill_above_my_level_is_not_refilled(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS))
    monkeypatch.setattr(word_order_ai, "GEMINI_WORD_ORDER_SKILL_IDS", ["inversion"])

    with pytest.raises(word_order.NoWordOrderSentencesError):
        word_order_ai.get_next_word_order_exercise("A2", "inversion", database_path)

    assert fake_ask.request_count == 0


def test_a_busy_ai_with_sentences_left_still_gives_a_sentence(database_path, monkeypatch):
    install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS))
    monkeypatch.setattr(word_order_ai, "GEMINI_WORD_ORDER_SKILL_IDS", ["adverb_position"])
    word_order_ai.create_word_order_exercises("adverb_position", "A2", "daily life", database_path)

    with db.connect(database_path) as connection:
        connection.execute("DELETE FROM exercises WHERE id NOT IN (SELECT MIN(id) FROM exercises WHERE "
                           "skill_id = 'adverb_position') AND skill_id = 'adverb_position'")

    fake_ask = install_fake_ask(monkeypatch, FakeAsk(GOOD_ITEMS, create_error=llm.AIUnavailableError("busy")))
    stock_before = word_order_ai.count_stock("A2", "adverb_position", database_path)

    exercise_id, exercise = word_order_ai.get_next_word_order_exercise("A2", "adverb_position", database_path)

    assert stock_before == 1
    assert fake_ask.request_count == 1
    assert exercise.skill_id == "adverb_position"
