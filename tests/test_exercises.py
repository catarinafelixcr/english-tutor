"""Tests for tutor/exercises.py, with a fake ask() instead of the real AI (no internet, no quota)."""

import json
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from tutor import db, exercises, llm, skills
from tutor.schemas import Exercise

TO_BE_TRAP_WHY = "Feelings use be in English, not have: I am tired."


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


class FakeAsk:
    """Replaces llm.ask(). It validates the planned answer with the schema it receives, like the real parse()."""

    def __init__(self, planned_answer):
        self.planned_answer = planned_answer
        self.prompts_received = []
        self.tasks_received = []
        self.budgets_received = []

    def ask(self, prompt_text, prompt_version, schema, task, budget=None, settings=None):
        self.prompts_received.append(prompt_text)
        self.tasks_received.append(task)
        self.budgets_received.append(budget)
        validated_answer = schema(**self.planned_answer)

        return validated_answer, "fake-test-model"


def first_word(sentence):
    # The fake AI uses the first word as its signal: always in the sentence, so the signal check passes.
    # (These tests check the plumbing, not the quality of the signal: tests/test_schemas.py does that.)
    return sentence.split()[0]


def install_fake_ask(monkeypatch, sentence):
    planned_answer = {"sentence": sentence, "signal": first_word(sentence), "expected_answer": "am",
                      "accepted_answers": ["'m"], "trap": "have", "trap_why": TO_BE_TRAP_WHY,
                      "hint": "the verb for how you feel"}
    fake_ask = FakeAsk(planned_answer)
    monkeypatch.setattr(llm, "ask", fake_ask.ask)

    return fake_ask


# ---------- choices made by the code ----------

def test_choose_random_skill_at_a2_gives_only_a2_fill_the_gap_skills():
    for repetition in range(50):
        skill = exercises.choose_random_skill("A2")

        assert skill["level"] == "A2"
        assert skill["id"] in skills.get_fill_the_gap_skill_ids()


def test_choose_random_skill_at_b1_gives_a2_or_b1_skills():
    chosen_levels = set()

    for repetition in range(200):
        skill = exercises.choose_random_skill("B1")
        chosen_levels.add(skill["level"])

        assert skill["id"] in skills.get_fill_the_gap_skill_ids()

    assert chosen_levels == {"A2", "B1"}


def test_every_topic_has_enough_sub_topics_for_one_batch():
    # A batch gives each exercise a DIFFERENT sub-topic, so a topic needs at least BATCH_SIZE of them.
    for topic, sub_topics in exercises.TOPICS.items():
        assert len(sub_topics) >= exercises.BATCH_SIZE, topic + " needs more sub-topics"


# ---------- create_gap_exercise ----------

def test_create_gap_exercise_saves_one_exercise_with_the_skill_chosen_by_the_code(database_path, monkeypatch):
    install_fake_ask(monkeypatch, "I ___ tired after the flight.")

    exercise, exercise_id = exercises.create_gap_exercise("there_is_are", "A2", "travel", database_path)

    assert exercise.skill_id == "there_is_are"
    assert exercise.level == "A2"
    assert exercise.topic == "travel"
    assert exercise.sub_topic in exercises.TOPICS["travel"]
    assert exercise.accepted_answers == ["'m"]
    assert exercise.hint == "the verb for how you feel"
    assert exercise.model == "fake-test-model"
    assert exercise.prompt_version.startswith("gap_exercise@")
    assert db.get_exercise_sentences("there_is_are", database_path) == ["I ___ tired after the flight."]
    assert exercise_id == 1


def test_create_gap_exercise_sends_the_saved_sentences_to_avoid(database_path, monkeypatch):
    install_fake_ask(monkeypatch, "I ___ tired after the flight.")
    exercises.create_gap_exercise("there_is_are", "A2", "travel", database_path)

    fake_ask = install_fake_ask(monkeypatch, "We ___ late for the meeting.")
    exercises.create_gap_exercise("there_is_are", "A2", "meetings", database_path)

    assert "- I ___ tired after the flight." in fake_ask.prompts_received[0]


def test_a_sentence_already_saved_for_the_skill_is_an_invalid_answer(database_path, monkeypatch):
    # In the real app, llm.ask() catches this ValidationError and retries once (tests/test_llm.py).
    install_fake_ask(monkeypatch, "I ___ tired after the flight.")
    exercises.create_gap_exercise("there_is_are", "A2", "travel", database_path)

    install_fake_ask(monkeypatch, "i ___ TIRED after  the flight.")

    with pytest.raises(ValidationError, match="already used"):
        exercises.create_gap_exercise("there_is_are", "A2", "travel", database_path)

    assert len(db.get_exercise_sentences("there_is_are", database_path)) == 1


def test_the_same_sentence_for_another_skill_is_allowed(database_path, monkeypatch):
    install_fake_ask(monkeypatch, "I ___ tired after the flight.")
    exercises.create_gap_exercise("there_is_are", "A2", "travel", database_path)

    exercise, exercise_id = exercises.create_gap_exercise("present_simple", "A2", "travel", database_path)

    assert exercise.skill_id == "present_simple"


@pytest.mark.parametrize("skill_id", ["capitalization", "listening", "invented_skill"])
def test_create_gap_exercise_refuses_a_skill_that_fill_the_gap_cannot_use(database_path, monkeypatch, skill_id):
    fake_ask = install_fake_ask(monkeypatch, "I ___ tired.")

    with pytest.raises(ValueError, match="cannot be used in fill the gap"):
        exercises.create_gap_exercise(skill_id, "A2", "travel", database_path)

    assert fake_ask.prompts_received == []


def test_create_gap_exercise_refuses_a_skill_above_the_level(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, "Never ___ I seen this.")

    with pytest.raises(ValueError, match="above the level"):
        exercises.create_gap_exercise("inversion", "A2", "meetings", database_path)

    assert fake_ask.prompts_received == []


def test_create_gap_exercise_saves_the_exercise_type_gap(database_path, monkeypatch):
    install_fake_ask(monkeypatch, "I ___ tired after the flight.")

    exercise, exercise_id = exercises.create_gap_exercise("there_is_are", "A2", "travel", database_path)

    assert exercise.exercise_type == "gap"


# ---------- create_gap_exercises (a batch of 5 in one request) ----------

@pytest.fixture
def dropped_log_path(tmp_path, monkeypatch):
    # Tests never write to the real logs/ folder.
    temporary_log_path = tmp_path / "dropped_exercises.jsonl"
    monkeypatch.setattr(exercises, "DROPPED_EXERCISES_LOG_PATH", temporary_log_path)

    return temporary_log_path


def make_batch_item(sentence):
    return {"sentence": sentence, "signal": first_word(sentence), "expected_answer": "am", "accepted_answers": ["'m"],
            "trap": "have", "trap_why": TO_BE_TRAP_WHY, "hint": "how you feel"}


FIVE_GOOD_SENTENCES = ["I ___ tired after the flight.", "I ___ at the hotel now.", "I ___ ready to check in.",
                       "I ___ happy with the room.", "I ___ late for the train."]


def install_fake_batch_ask(monkeypatch, sentences):
    items = []

    for sentence in sentences:
        items.append(make_batch_item(sentence))

    fake_ask = FakeAsk({"exercises": items})
    monkeypatch.setattr(llm, "ask", fake_ask.ask)

    return fake_ask


def read_log_lines(log_path):
    log_lines = []

    for line_text in log_path.read_text(encoding="utf-8").splitlines():
        log_lines.append(json.loads(line_text))

    return log_lines


def test_create_gap_exercises_saves_five_exercises_from_one_request(database_path, monkeypatch, dropped_log_path):
    fake_ask = install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)

    saved_exercises = exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)

    assert len(fake_ask.prompts_received) == 1
    assert fake_ask.tasks_received == ["create"]
    assert len(saved_exercises) == 5

    sub_topics = set()

    for exercise, exercise_id in saved_exercises:
        assert exercise.skill_id == "there_is_are"
        assert exercise.level == "A2"
        assert exercise.exercise_type == "gap"
        assert exercise.prompt_version.startswith("gap_exercise_batch@")
        assert exercise.sub_topic in exercises.TOPICS["travel"]
        sub_topics.add(exercise.sub_topic)

    assert len(sub_topics) == 5
    assert len(db.get_exercise_sentences("there_is_are", database_path)) == 5
    assert not dropped_log_path.exists()


def test_each_exercise_keeps_the_sub_topic_of_its_position(database_path, monkeypatch, dropped_log_path):
    # The 2nd item is bad. The 3rd exercise must still get the 3rd situation of the prompt, not the 2nd.
    sentences = list(FIVE_GOOD_SENTENCES)
    sentences[1] = "No gap in this sentence."
    fake_ask = install_fake_batch_ask(monkeypatch, sentences)

    saved_exercises = exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)
    third_exercise = saved_exercises[1][0]

    assert third_exercise.prompt_text == "I ___ ready to check in."
    assert "3. " + third_exercise.sub_topic in fake_ask.prompts_received[0]


def test_a_bad_item_is_dropped_and_logged_and_the_others_are_saved(database_path, monkeypatch, dropped_log_path):
    sentences = list(FIVE_GOOD_SENTENCES)
    sentences[3] = "No gap in this sentence."
    install_fake_batch_ask(monkeypatch, sentences)

    saved_exercises = exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)
    log_lines = read_log_lines(dropped_log_path)

    assert len(saved_exercises) == 4
    assert len(log_lines) == 1
    assert log_lines[0]["position"] == 3
    assert log_lines[0]["skill_id"] == "there_is_are"
    assert "exactly one gap" in log_lines[0]["reason"]
    assert log_lines[0]["item"]["sentence"] == "No gap in this sentence."


def test_a_sentence_already_saved_is_dropped_from_the_batch(database_path, monkeypatch, dropped_log_path):
    install_fake_ask(monkeypatch, "I ___ tired after the flight.")
    exercises.create_gap_exercise("there_is_are", "A2", "travel", database_path)

    fake_ask = install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)
    saved_exercises = exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)

    assert len(saved_exercises) == 4
    assert "- I ___ tired after the flight." in fake_ask.prompts_received[0]
    assert "already used" in read_log_lines(dropped_log_path)[0]["reason"]


def test_extra_items_beyond_the_batch_size_are_dropped(database_path, monkeypatch, dropped_log_path):
    install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES + ["I ___ hungry after the trip."])

    saved_exercises = exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)
    log_lines = read_log_lines(dropped_log_path)

    assert len(saved_exercises) == 5
    assert log_lines[0]["reason"] == "more exercises than asked for"


def test_a_batch_with_no_valid_item_saves_nothing(database_path, monkeypatch, dropped_log_path):
    # In the real app, llm.ask() catches this ValidationError and retries once (tests/test_llm.py).
    install_fake_batch_ask(monkeypatch, ["No gap here.", "No gap there either."])

    with pytest.raises(ValidationError, match="no valid exercise"):
        exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)

    assert db.get_exercise_sentences("there_is_are", database_path) == []


def test_create_gap_exercises_saves_the_trap_and_its_reason(database_path, monkeypatch, dropped_log_path):
    install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)

    exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)
    # A list of (exercise id, Exercise): [0] is the first exercise, [1] its Exercise model.
    saved_exercise = db.get_unanswered_exercises("gap", "A2", "there_is_are", None, database_path)[0][1]

    assert saved_exercise.trap == "have"
    assert saved_exercise.trap_why == TO_BE_TRAP_WHY


def test_a_trap_gemini_invented_is_saved_unconfirmed(database_path, monkeypatch, dropped_log_path):
    install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)

    exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)
    saved_exercise = db.get_unanswered_exercises("gap", "A2", "there_is_are", None, database_path)[0][1]

    assert saved_exercise.trap_confirmed is False


# ---------- the instruction line above the answer box ----------

def make_gap_exercise(skill_id, sentence):
    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="C1", prompt_text=sentence,
                    expected_answer="x")


@pytest.mark.parametrize("skill_id, sentence, gap_clue", [
    ("past_simple", "Yesterday I ___ (go) home early.", "base_word"),
    ("questions_negatives", "Why ___ (they / not / open) the door?", "words"),
    ("word_choice", "Hurry, or we will ___ (perder) the train.", "portuguese"),
    ("prepositions_time", "We walk ___ (the evening).", "add_words"),
])
def test_the_instruction_comes_from_the_clue_type_of_the_skill(skill_id, sentence, gap_clue):
    instruction = exercises.choose_gap_instruction(make_gap_exercise(skill_id, sentence))

    assert skills.get_gap_clue(skill_id) == gap_clue
    assert instruction == exercises.GAP_INSTRUCTIONS[gap_clue]


def test_a_sentence_without_brackets_gets_the_no_clue_instruction():
    # Even for a base_word skill: an old exercise made before clue types may have no brackets.
    exercise = make_gap_exercise("past_simple", "Yesterday I ___ home early.")

    assert exercises.choose_gap_instruction(exercise) == exercises.GAP_INSTRUCTIONS["none"]


def test_an_old_sentence_with_brackets_for_a_no_clue_skill_gets_the_general_instruction():
    # there_is_are has no clue today, but the Step 1 sentences have "(be)".
    exercise = make_gap_exercise("there_is_are", "I ___ (be) tired today.")

    assert skills.get_gap_clue("there_is_are") == "none"
    assert exercises.choose_gap_instruction(exercise) == exercises.GENERAL_BRACKET_INSTRUCTION


def test_no_instruction_names_a_tense_or_a_rule():
    for instruction in list(exercises.GAP_INSTRUCTIONS.values()) + [exercises.GENERAL_BRACKET_INSTRUCTION]:
        for rule_word in ["past", "present", "perfect", "tense", "article", "preposition", "plural"]:
            assert rule_word not in instruction.lower(), instruction


# ---------- known Portuguese → English traps (word_choice, false_friends) ----------

def make_word_choice_item(word_trap):
    # A good item for one trap pair: the Portuguese word is in the brackets. The answer at the end makes each
    # sentence different ("esperar" is in the list twice, and two equal sentences in a batch are dropped).
    sentence = "Every day ___ (" + word_trap["portuguese"] + ") at the office: " + word_trap["answer"] + "."
    return {"sentence": sentence, "signal": "Every day", "expected_answer": word_trap["answer"],
            "accepted_answers": [], "trap": word_trap["trap"], "trap_why": "Not the same meaning in English.",
            "hint": "a normal day at work"}


def install_fake_word_choice_ask(monkeypatch, chosen_traps):
    # The code's random choice of pairs is replaced, so the test knows which pair each position gets.
    monkeypatch.setattr(exercises, "choose_word_traps", lambda skill_id: chosen_traps)
    items = []

    for word_trap in chosen_traps:
        items.append(make_word_choice_item(word_trap))

    fake_ask = FakeAsk({"exercises": items})
    monkeypatch.setattr(llm, "ask", fake_ask.ask)

    return fake_ask, items


def test_choose_word_traps_gives_one_different_pair_per_exercise():
    chosen_traps = exercises.choose_word_traps("word_choice")

    assert len(chosen_traps) == exercises.BATCH_SIZE

    for word_trap in chosen_traps:
        assert word_trap in skills.WORD_TRAPS["word_choice"]
        assert chosen_traps.count(word_trap) == 1


def test_choose_word_traps_is_empty_for_a_skill_with_no_known_traps():
    assert exercises.choose_word_traps("present_simple") == []


def test_the_word_choice_prompt_gives_one_pair_per_situation(database_path, monkeypatch, dropped_log_path):
    chosen_traps = skills.WORD_TRAPS["word_choice"][:exercises.BATCH_SIZE]
    fake_ask, items = install_fake_word_choice_ask(monkeypatch, chosen_traps)

    saved_exercises = exercises.create_gap_exercises("word_choice", "B1", "travel", database_path)
    prompt_text = fake_ask.prompts_received[0]

    assert len(saved_exercises) == exercises.BATCH_SIZE
    assert "| Portuguese word: perder | answer: miss | trap: lose |" in prompt_text
    assert "| Portuguese word: lembrar | answer: remind | trap: remember |" in prompt_text


def test_an_item_without_the_portuguese_word_of_its_position_is_dropped(database_path, monkeypatch,
                                                                        dropped_log_path):
    chosen_traps = skills.WORD_TRAPS["word_choice"][:exercises.BATCH_SIZE]
    fake_ask, items = install_fake_word_choice_ask(monkeypatch, chosen_traps)

    # Position 1 should use "lembrar"; the AI used another Portuguese word.
    items[1]["sentence"] = "Every day ___ (recordar) at the office: remind."

    saved_exercises = exercises.create_gap_exercises("word_choice", "B1", "travel", database_path)
    log_lines = read_log_lines(dropped_log_path)

    assert len(saved_exercises) == exercises.BATCH_SIZE - 1
    assert log_lines[0]["position"] == 1
    assert "not in the brackets: lembrar" in log_lines[0]["reason"]


def make_safe_copies(word_traps):
    # The same pairs, set to safe, for a test only (no pair in skills.py is safe on 2026-11-22).
    safe_copies = []

    for word_trap in word_traps:
        safe_copy = dict(word_trap)
        safe_copy["safe"] = True
        safe_copies.append(safe_copy)

    return safe_copies


def test_a_trap_of_an_unsafe_pair_gets_the_reviewed_why_but_stays_unconfirmed(database_path, monkeypatch,
                                                                               dropped_log_path):
    # Every pair is unsafe today: the trap keeps the reviewed why, and the AI checks it once (2026-11-22).
    chosen_traps = skills.WORD_TRAPS["word_choice"][:exercises.BATCH_SIZE]
    fake_ask, items = install_fake_word_choice_ask(monkeypatch, chosen_traps)
    items[1]["trap"] = "forget"

    saved_exercises = exercises.create_gap_exercises("word_choice", "B1", "travel", database_path)

    confirmed_values = []
    trap_whys = []

    for exercise, exercise_id in saved_exercises:
        confirmed_values.append(exercise.trap_confirmed)
        trap_whys.append(exercise.trap_why)

    assert confirmed_values == [False, False, False, False, False]
    assert trap_whys[0] == chosen_traps[0]["why"]
    assert trap_whys[1] == "Not the same meaning in English."

    saved_exercise = db.get_exercise(saved_exercises[0][1], database_path)

    assert saved_exercise.trap_why == chosen_traps[0]["why"]
    assert saved_exercise.trap_confirmed is False


def test_a_trap_from_a_safe_pair_is_confirmed_with_the_reviewed_why(database_path, monkeypatch, dropped_log_path):
    chosen_traps = make_safe_copies(skills.WORD_TRAPS["word_choice"][:exercises.BATCH_SIZE])
    fake_ask, items = install_fake_word_choice_ask(monkeypatch, chosen_traps)

    # Position 0 is "perder → miss, trap lose". "lost" is a listed form: confirmed too.
    # Position 1 is "lembrar → remind, trap remember". Gemini wrote a trap that is not in the pair: not confirmed.
    # Position 2 is "emprestar → lend, trap borrow". Gemini wrote the trap of ANOTHER pair (lose): not confirmed,
    # because only the pair of the position counts.
    items[0]["trap"] = "lost"
    items[1]["trap"] = "forget"
    items[2]["trap"] = "lose"

    saved_exercises = exercises.create_gap_exercises("word_choice", "B1", "travel", database_path)

    confirmed_values = []
    trap_whys = []

    for exercise, exercise_id in saved_exercises:
        confirmed_values.append(exercise.trap_confirmed)
        trap_whys.append(exercise.trap_why)

    assert confirmed_values == [True, False, False, True, True]
    # A confirmed trap shows the REVIEWED why of its pair; an unconfirmed one keeps Gemini's text.
    assert trap_whys[0] == chosen_traps[0]["why"]
    assert trap_whys[1] == "Not the same meaning in English."
    assert trap_whys[2] == "Not the same meaning in English."
    assert trap_whys[3] == chosen_traps[3]["why"]

    saved_exercise = db.get_exercise(saved_exercises[0][1], database_path)

    assert saved_exercise.trap_why == chosen_traps[0]["why"]
    assert saved_exercise.trap_confirmed is True


def find_word_trap(skill_id, portuguese, answer):
    for word_trap in skills.WORD_TRAPS[skill_id]:
        if word_trap["portuguese"] == portuguese and word_trap["answer"] == answer:
            return word_trap

    return None


def make_draft_for_pair(sentence, word_trap):
    draft_values = make_word_choice_item(word_trap)
    draft_values["sentence"] = sentence

    return draft_values


@pytest.mark.parametrize("sentence, problem_expected", [
    ("I haven't finished the report ___ (ainda).", False),
    ("Have you sent the email ___ (ainda)?", False),
    ("I ___ (ainda) haven't finished the report.", True),
    ("I haven't ___ (ainda) finished the report.", True),
])
def test_the_yet_pair_needs_the_gap_at_the_end(sentence, problem_expected):
    # "I still haven't finished" is correct English, so the gap must be the last word (your rule, 2026-11-19).
    # find_word_trap_problem() only reads draft.sentence, so a simple object with that one field is enough.
    yet_pair = find_word_trap("word_choice", "ainda", "yet")
    draft = SimpleNamespace(sentence=sentence)

    problem = exercises.find_word_trap_problem(draft, yet_pair)

    assert (problem != "") is problem_expected

    if problem_expected:
        assert "the gap must be the last word" in problem


def test_a_pair_without_gap_at_end_accepts_the_gap_anywhere():
    miss_pair = find_word_trap("word_choice", "perder", "miss")
    draft = SimpleNamespace(sentence="We will ___ (perder) the train if we stay.")

    assert exercises.find_word_trap_problem(draft, miss_pair) == ""


# ---------- the pair of an OLD exercise (scripts/apply_list_trap_whys.py) ----------

def make_old_exercise(skill_id, sentence, expected_answer, trap):
    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="B1", prompt_text=sentence,
                    expected_answer=expected_answer, trap=trap, trap_why="Gemini's old text.")


def test_an_old_exercise_finds_its_only_pair():
    exercise = make_old_exercise("word_choice", "We will ___ (perder) the last bus.", "miss", "lose")

    assert exercises.find_word_trap_for_exercise(exercise) == find_word_trap("word_choice", "perder", "miss")


def test_an_old_exercise_with_a_trap_form_finds_its_pair():
    exercise = make_old_exercise("word_choice", "Yesterday we ___ (perder) the bus.", "missed", "lost")

    assert exercises.find_word_trap_for_exercise(exercise) == find_word_trap("word_choice", "perder", "miss")


def test_two_pairs_with_the_same_word_and_trap_are_told_apart_by_the_answer():
    # esperar → hope and esperar → expect both have the trap wait (exercise #73).
    exercise = make_old_exercise("word_choice", "We should ___ (esperar) a big increase in sales.", "expect", "wait")

    assert exercises.find_word_trap_for_exercise(exercise) == find_word_trap("word_choice", "esperar", "expect")


def test_two_pairs_that_the_answer_cannot_tell_apart_give_none():
    # "waited" matches neither "hope" nor "expect" exactly: the script must skip it, not guess.
    exercise = make_old_exercise("word_choice", "We ___ (esperar) a big increase.", "expected", "wait")

    assert exercises.find_word_trap_for_exercise(exercise) is None


def test_an_old_make_do_exercise_finds_its_pair_by_the_noun():
    # The 8 make pairs all have fazer + trap do + answer make. Since 2026-12-03 the noun tells them apart.
    exercise = make_old_exercise("make_do", "I ___ (fazer) a big mistake.", "made", "did")

    assert exercises.find_word_trap_for_exercise(exercise) == find_make_do_pair("mistake")


def test_an_old_make_do_exercise_without_any_pair_noun_gives_none():
    # #106: dinner is the noun of no pair, so no why can be given to it.
    exercise = make_old_exercise("make_do", EXERCISE_106, "make", "do")

    assert exercises.find_word_trap_for_exercise(exercise) is None


# ---------- make_do: the sentence must contain the noun of its pair (2026-12-03) ----------

EXERCISE_106 = "Every evening at seven o'clock, I ___ (fazer) dinner for my family in the kitchen."
EXERCISE_107 = "On Friday afternoon, we need to ___ (fazer) plans for our trip to the mountains."


def find_make_do_pair(sentence_word):
    for word_trap in skills.WORD_TRAPS["make_do"]:
        if sentence_word in word_trap["sentence_words"]:
            return word_trap

    raise AssertionError("no make_do pair with the word " + sentence_word)


def test_every_make_do_pair_has_sentence_words():
    for word_trap in skills.WORD_TRAPS["make_do"]:
        assert len(word_trap["sentence_words"]) > 0, word_trap["used_for"]


def test_exercise_107_with_the_phone_call_pair_is_dropped():
    # The real case: the sentence is about plans, but it was at the position of the phone-call pair.
    draft = SimpleNamespace(sentence=EXERCISE_107)

    problem = exercises.find_word_trap_problem(draft, find_make_do_pair("call"))

    assert "does not contain the noun of its pair" in problem


def test_exercise_107_with_the_plans_pair_is_kept():
    draft = SimpleNamespace(sentence=EXERCISE_107)

    assert exercises.find_word_trap_problem(draft, find_make_do_pair("plans")) == ""


def test_exercise_106_with_the_mistake_pair_is_dropped():
    draft = SimpleNamespace(sentence=EXERCISE_106)

    assert exercises.find_word_trap_problem(draft, find_make_do_pair("mistake")) != ""


@pytest.mark.parametrize("sentence, sentence_word", [
    ("I always ___ (fazer) sports on Saturday.", "sport"),
    ("She ___ (fazer) her exercises every morning.", "exercise"),
    ("Can you ___ (fazer) me a favor?", "favour"),
    ("They ___ (fazer) many mistakes in the report.", "mistake"),
    ("The Plans for the trip are ready, can you ___ (fazer) them?", "plans"),
])
def test_the_noun_can_be_in_any_listed_form_and_any_case(sentence, sentence_word):
    draft = SimpleNamespace(sentence=sentence)

    assert exercises.find_word_trap_problem(draft, find_make_do_pair(sentence_word)) == ""


def test_the_noun_must_be_a_whole_word():
    # "bedroom" is not "bed".
    draft = SimpleNamespace(sentence="Please ___ (fazer) your bedroom tidy.")

    assert exercises.find_word_trap_problem(draft, find_make_do_pair("bed")) != ""


@pytest.mark.parametrize("skill_id", ["word_choice", "false_friends", "make_do"])
def test_a_batch_never_has_two_pairs_the_code_cannot_tell_apart(skill_id):
    # esperar → hope / expect, assistir a → attend / watch: never both in one batch. make_do pairs all say fazer,
    # but their nouns differ, so they can share a batch.
    for batch_number in range(300):
        chosen_traps = exercises.choose_word_traps(skill_id)
        chosen_keys = []

        for word_trap in chosen_traps:
            chosen_keys.append(exercises.make_word_trap_key(word_trap))

        assert len(chosen_traps) == exercises.BATCH_SIZE
        assert len(set(chosen_keys)) == exercises.BATCH_SIZE


def test_esperar_appears_at_most_once_per_batch():
    for batch_number in range(300):
        portuguese_words = []

        for word_trap in exercises.choose_word_traps("word_choice"):
            portuguese_words.append(word_trap["portuguese"])

        assert portuguese_words.count("esperar") <= 1


def test_an_old_exercise_with_a_trap_from_no_pair_gives_none():
    exercise = make_old_exercise("word_choice", "We will ___ (perder) the bus.", "miss", "forget")

    assert exercises.find_word_trap_for_exercise(exercise) is None


def test_create_gap_exercises_checks_the_clue_of_the_skill(database_path, monkeypatch, dropped_log_path):
    # there_is_are has no clue: an item with a verb in brackets is dropped, the 4 others are saved.
    sentences = list(FIVE_GOOD_SENTENCES)
    sentences[2] = "I ___ (be) ready to check in."
    install_fake_batch_ask(monkeypatch, sentences)

    saved_exercises = exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)
    log_lines = read_log_lines(dropped_log_path)

    assert len(saved_exercises) == 4
    assert "has no clue, but the sentence has brackets" in log_lines[0]["reason"]


@pytest.mark.parametrize("skill_id, level, error_text", [("capitalization", "A2", "cannot be used in fill the gap"),
                                                         ("inversion", "A2", "above the level")])
def test_create_gap_exercises_checks_skill_and_level_before_asking(database_path, monkeypatch, skill_id, level,
                                                                    error_text):
    fake_ask = install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)

    with pytest.raises(ValueError, match=error_text):
        exercises.create_gap_exercises(skill_id, level, "travel", database_path)

    assert fake_ask.prompts_received == []


# ---------- the exercise stock ----------

class BusyAsk:
    """Replaces llm.ask() when Gemini is busy: every request fails, like a 503 after the retries."""

    def __init__(self):
        self.budgets_received = []

    def ask(self, prompt_text, prompt_version, schema, task, budget=None, settings=None):
        self.budgets_received.append(budget)
        raise llm.AIUnavailableError("The AI is busy. Try again in a minute.")


def install_busy_ask(monkeypatch):
    busy_ask = BusyAsk()
    monkeypatch.setattr(llm, "ask", busy_ask.ask)

    return busy_ask


def fill_stock(database_path, skill_id, topic, sentence_count):
    # Unanswered exercises saved directly, without the AI. Returns their ids, oldest first.
    exercise_ids = []

    for sentence_number in range(sentence_count):
        exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2", topic=topic,
                            prompt_text="Stock sentence " + str(sentence_number) + ": I ___ fine.",
                            expected_answer="am")
        exercise_ids.append(db.save_exercise(exercise, database_path))

    return exercise_ids


def test_a_full_stock_gives_the_oldest_exercise_with_no_ai_call(database_path, monkeypatch):
    busy_ask = install_busy_ask(monkeypatch)
    exercise_ids = fill_stock(database_path, "there_is_are", "travel", 3)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", "there_is_are", "travel", database_path)

    assert exercise_id == exercise_ids[0]
    assert notice == ""
    assert busy_ask.budgets_received == []


def test_an_empty_stock_is_refilled_with_a_normal_budget(database_path, monkeypatch, dropped_log_path):
    fake_ask = install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", "there_is_are", "travel", database_path)

    assert exercise.prompt_text == FIVE_GOOD_SENTENCES[0]
    assert notice == ""
    assert fake_ask.budgets_received[0].busy_retries is True
    assert len(db.get_unanswered_exercises("gap", "A2", "there_is_are", "travel", database_path)) == 5


def test_a_low_stock_is_refilled_fail_fast_and_the_oldest_comes_first(database_path, monkeypatch, dropped_log_path):
    fake_ask = install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)
    exercise_ids = fill_stock(database_path, "there_is_are", "travel", 2)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", "there_is_are", "travel", database_path)

    assert exercise_id == exercise_ids[0]
    assert notice == ""
    assert fake_ask.budgets_received[0].busy_retries is False
    assert len(db.get_unanswered_exercises("gap", "A2", "there_is_are", "travel", database_path)) == 7


def test_a_busy_ai_with_a_low_stock_gives_a_notice_not_an_error(database_path, monkeypatch):
    busy_ask = install_busy_ask(monkeypatch)
    exercise_ids = fill_stock(database_path, "there_is_are", "travel", 1)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", "there_is_are", "travel", database_path)

    assert exercise_id == exercise_ids[0]
    assert notice == exercises.BUSY_STOCK_NOTICE
    assert busy_ask.budgets_received[0].busy_retries is False


def test_a_busy_ai_with_an_empty_stock_raises_the_error(database_path, monkeypatch):
    busy_ask = install_busy_ask(monkeypatch)

    with pytest.raises(llm.AIUnavailableError):
        exercises.get_next_gap_exercise("A2", "there_is_are", "travel", database_path)

    assert busy_ask.budgets_received[0].busy_retries is True


def test_the_topic_is_a_filter(database_path, monkeypatch, dropped_log_path):
    # Travel exercises in the stock do not count for "meetings": the stock is empty, so a meetings batch is made.
    fake_ask = install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)
    fill_stock(database_path, "there_is_are", "travel", 3)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", "there_is_are", "meetings", database_path)

    assert exercise.topic == "meetings"
    assert "Topic: meetings" in fake_ask.prompts_received[0]


def pick_the_last_item(items):
    return items[-1]


def test_any_skill_picks_a_random_exercise_not_the_oldest(database_path, monkeypatch):
    install_busy_ask(monkeypatch)
    fill_stock(database_path, "there_is_are", "travel", 2)
    newest_exercise_ids = fill_stock(database_path, "present_simple", "travel", 2)
    monkeypatch.setattr(exercises.random, "choice", pick_the_last_item)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", None, None, database_path)

    assert exercise_id == newest_exercise_ids[-1]


def test_any_skill_and_any_topic_refill_one_random_skill_and_topic(database_path, monkeypatch, dropped_log_path):
    fake_ask = install_fake_batch_ask(monkeypatch, FIVE_GOOD_SENTENCES)
    monkeypatch.setattr(exercises, "choose_random_skill", return_the_to_be_skill)
    monkeypatch.setattr(exercises, "choose_random_topic", return_the_travel_topic)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", None, None, database_path)

    assert exercise.skill_id == "there_is_are"
    assert exercise.topic == "travel"
    assert len(fake_ask.prompts_received) == 1


def return_the_to_be_skill(level, excluded_skill_ids=()):
    return skills.get_skill("there_is_are")


def return_the_travel_topic():
    return "travel"


# ---------- the blind solver in every new batch (2026-12-04) ----------

class FakeAskByTask:
    """Replaces llm.ask() for a batch AND its blind solver request: one planned answer per task."""

    def __init__(self, create_answer, solver_answers):
        # solver_answers: one list of natural answers per item sent to the solver, in order. None = the solver fails.
        self.create_answer = create_answer
        self.solver_answers = solver_answers
        self.tasks_received = []
        self.budgets_received = []

    def ask(self, prompt_text, prompt_version, schema, task, budget=None, settings=None):
        self.tasks_received.append(task)
        self.budgets_received.append(budget)

        if task == "create":
            return schema(**self.create_answer), "fake-test-model"

        if self.solver_answers is None:
            raise llm.AIUnavailableError("busy")

        answers = []

        for item_number in range(len(self.solver_answers)):
            answers.append({"number": item_number + 1, "natural_answers": self.solver_answers[item_number]})

        return schema(answers=answers), "fake-test-model"


def make_to_be_items(count):
    items = []

    for number in range(count):
        sentence = "I ___ tired after flight number " + str(number) + "."
        items.append({"sentence": sentence, "signal": "tired", "expected_answer": "am", "accepted_answers": ["'m"],
                      "trap": "have", "trap_why": TO_BE_TRAP_WHY, "hint": "how you feel"})

    return items


def install_solver_test(monkeypatch, tmp_path, solver_answers, item_count=3):
    monkeypatch.setattr(exercises, "DROPPED_EXERCISES_LOG_PATH", tmp_path / "dropped.jsonl")
    fake_ask = FakeAskByTask({"exercises": make_to_be_items(item_count)}, solver_answers)
    monkeypatch.setattr(llm, "ask", fake_ask.ask)

    return fake_ask


@pytest.mark.real_blind_solver
def test_the_solver_drops_an_ambiguous_item_and_keeps_the_others(database_path, monkeypatch, tmp_path):
    fake_ask = install_solver_test(monkeypatch, tmp_path, [["am"], ["am", "was"], ["'m", "am"]])

    saved_exercises = exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)

    saved_sentences = []

    for exercise, exercise_id in saved_exercises:
        saved_sentences.append(exercise.prompt_text)

    assert saved_sentences == ["I ___ tired after flight number 0.", "I ___ tired after flight number 2."]
    assert fake_ask.tasks_received == ["create", "solve"]

    with open(tmp_path / "dropped.jsonl", encoding="utf-8") as log_file:
        log_line = json.loads(log_file.readline())

    assert log_line["reason"] == "the blind solver found another natural answer: was"


@pytest.mark.real_blind_solver
def test_the_solver_listing_the_trap_drops_the_item(database_path, monkeypatch, tmp_path):
    install_solver_test(monkeypatch, tmp_path, [["am", "have"]], 1)

    assert exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path) == []


@pytest.mark.real_blind_solver
def test_a_failed_solver_saves_nothing_and_raises(database_path, monkeypatch, tmp_path):
    install_solver_test(monkeypatch, tmp_path, None)

    with pytest.raises(llm.AIUnavailableError):
        exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path)

    assert db.get_exercise_sentences("there_is_are", database_path) == []


@pytest.mark.real_blind_solver
def test_the_solver_shares_the_budget_of_the_batch(database_path, monkeypatch, tmp_path):
    fake_ask = install_solver_test(monkeypatch, tmp_path, [["am"]], 1)
    budget = llm.make_fail_fast_budget()

    exercises.create_gap_exercises("there_is_are", "A2", "travel", database_path, budget)

    assert fake_ask.budgets_received == [budget, budget]


@pytest.mark.real_blind_solver
def test_the_solver_never_sees_the_trap_of_a_skill_with_no_trap():
    draft = SimpleNamespace(sentence="___ is raining.", expected_answer="It", accepted_answers=[], hint="weather",
                            trap="Is")

    solver_exercise = exercises.make_solver_exercise(draft, "subject_pronouns", "A2")

    assert solver_exercise.trap is None


@pytest.mark.real_blind_solver
def test_an_empty_stock_whose_new_items_were_all_dropped_raises_a_clear_error(database_path, monkeypatch, tmp_path):
    # Before 2026-12-04, choose_from_stock() crashed on the empty list (IndexError).
    install_solver_test(monkeypatch, tmp_path, [["was"]], 1)

    with pytest.raises(llm.AIInvalidAnswerError, match="no good sentence"):
        exercises.get_next_gap_exercise("A2", "there_is_are", "travel", database_path)
