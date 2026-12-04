"""Tests for the help ladder (tutor/help_ladder.py) and the rule card checks (tutor/rule_cards.py).

Step 2, Part 3c. The ladder: 1 type, 2 hint, 3 rule, 4 show the answer (the options step was removed on
2026-11-22). The rule card tests use a FAKE card. No AI, no database, except the last tests, which save an answer
in a temporary database to check help_level and hint_used.
"""

import pytest

from tutor import db, grading, help_ladder, rule_cards
from tutor.schemas import Exercise

MISS_SENTENCE = "Hurry up, or we will ___ (perder) the last train."
MISS_TRAP_WHY = "You lose an object, but you miss a bus or a train that leaves without you: miss the train."

FAKE_CARD = {
    "en": {"what": "Be links the subject to a description.", "when": "For age and feelings: I am 32.",
           "examples": ["I am 32 years old.", "We are tired."], "portuguese": "Portuguese uses ter for age.",
           "mistake": "I have 25 years. → I am 25 years old."},
    "pt": {"what": "Be liga o sujeito a uma descrição.", "when": "Para a idade e o que sentes: I am 32.",
           "examples": ["I am 32 years old.", "We are tired."], "portuguese": "Em português usamos ter para a idade.",
           "mistake": "I have 25 years. → I am 25 years old."},
}


# ---------- helpers ----------

def make_exercise(hint, trap_confirmed):
    # A word_choice exercise with the trap "lose".
    return Exercise(section="practice", exercise_type="gap", skill_id="word_choice", level="B1", topic="travel",
                    prompt_text=MISS_SENTENCE, expected_answer="miss", hint=hint, trap="lose",
                    trap_why=MISS_TRAP_WHY, trap_confirmed=trap_confirmed)


def make_full_exercise():
    return make_exercise("The train leaves without you.", True)


# ---------- which steps an exercise offers ----------

def test_an_exercise_with_a_hint_offers_every_step():
    exercise = make_full_exercise()

    assert help_ladder.get_help_steps(exercise) == [2, 3, 4]


def test_no_hint_skips_step_2():
    exercise = make_exercise(None, True)

    assert help_ladder.get_help_steps(exercise) == [3, 4]


def test_a_confirmed_trap_adds_no_step():
    # The 2 options gave the answer away (2026-11-22): a trap no longer changes the ladder.
    with_a_confirmed_trap = make_exercise("The train leaves without you.", True)
    with_an_unconfirmed_trap = make_exercise("The train leaves without you.", False)

    assert help_ladder.get_help_steps(with_a_confirmed_trap) == help_ladder.get_help_steps(with_an_unconfirmed_trap)


# ---------- the next step ----------

def test_the_next_step_goes_up_one_step_at_a_time():
    exercise = make_full_exercise()

    assert help_ladder.get_next_help_step(exercise, 1) == 2
    assert help_ladder.get_next_help_step(exercise, 2) == 3
    assert help_ladder.get_next_help_step(exercise, 3) == 4


def test_there_is_no_step_after_the_answer():
    exercise = make_full_exercise()

    assert help_ladder.get_next_help_step(exercise, 4) is None


def test_the_next_step_jumps_over_the_hint_when_there_is_none():
    exercise = make_exercise(None, False)

    assert help_ladder.get_next_help_step(exercise, 1) == 3


def test_the_steps_reached_stay_on_the_screen():
    exercise = make_full_exercise()

    assert help_ladder.get_steps_reached(exercise, 1) == []
    assert help_ladder.get_steps_reached(exercise, 3) == [2, 3]
    assert help_ladder.get_steps_reached(exercise, 4) == [2, 3, 4]


# ---------- hint_used ----------

def test_the_hint_counts_as_used_from_step_2():
    exercise = make_full_exercise()

    assert help_ladder.hint_was_shown(exercise, 1) is False
    assert help_ladder.hint_was_shown(exercise, 2) is True
    assert help_ladder.hint_was_shown(exercise, 4) is True


def test_an_exercise_with_no_hint_never_counts_the_hint_as_used():
    exercise = make_exercise(None, True)

    assert help_ladder.hint_was_shown(exercise, 4) is False


# ---------- the rule card (a fake one) ----------

def test_the_rule_step_shows_the_skill_name_and_the_card_in_my_language():
    skill_name, card_text = help_ladder.describe_rule("to_be", "English", {"to_be": FAKE_CARD})

    assert skill_name == "Verb to be"
    assert card_text["what"] == "Be links the subject to a description."


def test_the_rule_card_follows_the_portuguese_setting():
    skill_name, card_text = help_ladder.describe_rule("to_be", "Portuguese", {"to_be": FAKE_CARD})

    assert card_text["what"] == "Be liga o sujeito a uma descrição."


def test_a_skill_with_no_reviewed_card_gives_no_card_text():
    skill_name, card_text = help_ladder.describe_rule("present_perfect", "English", {"to_be": FAKE_CARD})

    assert skill_name == "Present perfect vs past simple"
    assert card_text is None


def test_the_fake_card_has_no_problems():
    assert rule_cards.find_card_problems("to_be", FAKE_CARD) == []


def test_a_card_for_a_general_skill_is_refused():
    assert rule_cards.find_card_problems("listening", FAKE_CARD) == ["listening: not a learning skill"]


def test_a_card_with_an_empty_part_or_one_example_is_refused():
    broken_card = {"en": dict(FAKE_CARD["en"]), "pt": dict(FAKE_CARD["pt"])}
    broken_card["en"]["portuguese"] = "  "
    broken_card["pt"]["examples"] = ["I am 32 years old."]

    problems = rule_cards.find_card_problems("to_be", broken_card)

    assert "to_be (en): the part 'portuguese' is empty" in problems
    assert "to_be (pt): it needs exactly 2 examples" in problems


def test_a_card_with_only_one_language_is_refused():
    problems = rule_cards.find_card_problems("to_be", {"en": FAKE_CARD["en"]})

    assert problems == ["to_be: the languages must be exactly en, pt"]


def test_every_real_card_has_no_problems():
    for skill_id, card in rule_cards.RULE_CARDS.items():
        assert rule_cards.find_card_problems(skill_id, card) == []


# ---------- the real cards: batch 1, reviewed 2026-11-22 ----------

BATCH_1_SKILL_IDS = ["to_be", "there_is_are", "present_simple", "present_continuous", "past_simple",
                     "articles_a_an", "prepositions_time", "subject_pronouns", "much_many", "questions_negatives"]


def test_the_ten_approved_cards_of_batch_1_are_in_the_list():
    for skill_id in BATCH_1_SKILL_IDS:
        assert skill_id in rule_cards.RULE_CARDS, skill_id


def test_there_is_are_tells_no_word_history():
    # haver and have are a false cognate: the card says only that they look alike (my review, 2026-11-22).
    there_is_are_card = rule_cards.RULE_CARDS["there_is_are"]

    assert "Há looks like have" in there_is_are_card["en"]["portuguese"]
    assert "never uses have to say that something exists" in there_is_are_card["en"]["portuguese"]
    assert "Há parece-se com have" in there_is_are_card["pt"]["portuguese"]

    for language in ["en", "pt"]:
        assert "origin" not in there_is_are_card[language]["portuguese"]
        assert "origem" not in there_is_are_card[language]["portuguese"]
        assert "haver" not in there_is_are_card[language]["portuguese"]


def test_my_review_changes_of_batch_1_are_in_the_cards():
    prepositions_card = rule_cards.RULE_CARDS["prepositions_time"]
    questions_card = rule_cards.RULE_CARDS["questions_negatives"]

    # at night is not a clock time.
    assert "at + a clock time (at 9 o'clock), and also at night" in prepositions_card["en"]["when"]
    assert "at + uma hora (at 9 o'clock), e também at night" in prepositions_card["pt"]["when"]
    # "Onde trabalhas?" has onde: it is not a question made only with the voice.
    assert "Gostas de café? → Do you like coffee?" in questions_card["en"]["portuguese"]
    assert "Gostas de café? → Do you like coffee?" in questions_card["pt"]["portuguese"]
    assert "Onde trabalhas" not in questions_card["en"]["portuguese"]
    assert questions_card["en"]["what"].startswith("In a question, the helper verb (do, be, can...) comes before")


def test_no_card_says_a_portuguese_tense_is_the_same_as_an_english_one():
    # My rule (PLAN.md). The cards that compare tenses must say they are NOT the same.
    for skill_id in ["present_simple", "present_continuous", "past_simple"]:
        assert "not the same" in rule_cards.RULE_CARDS[skill_id]["en"]["portuguese"], skill_id
        assert "não são" in rule_cards.RULE_CARDS[skill_id]["pt"]["portuguese"], skill_id


# ---------- help_level is saved with the answer ----------

@pytest.fixture
def database_path(tmp_path, monkeypatch):
    monkeypatch.setattr(grading, "GRADING_PROBLEMS_LOG_PATH", tmp_path / "grading_problems.jsonl")
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def save_full_exercise(database_path):
    exercise = make_full_exercise()
    exercise_id = db.save_exercise(exercise, database_path)

    return exercise_id, exercise


@pytest.mark.parametrize("help_level, hint_used", [(1, False), (2, True), (3, True), (4, True)])
def test_an_exact_answer_saves_its_help_level(database_path, help_level, hint_used):
    exercise_id, exercise = save_full_exercise(database_path)

    grading.grade_gap_answer(exercise_id, exercise, "miss", help_level, 6.0, "English", database_path)
    saved_attempt = db.get_attempts(database_path=database_path).loc[0]

    assert saved_attempt["help_level"] == help_level
    assert bool(saved_attempt["hint_used"]) is hint_used


def test_a_confirmed_trap_is_still_graded_by_code_with_its_help_level(database_path, monkeypatch):
    # The options are gone, but the trap still grades a typed answer in code, with no AI request.
    def fail_if_called(*arguments):
        raise AssertionError("the AI must not be called for a confirmed trap")

    monkeypatch.setattr(grading.llm, "ask", fail_if_called)
    exercise_id, exercise = save_full_exercise(database_path)

    result = grading.grade_gap_answer(exercise_id, exercise, "lose", 3, 6.0, "English", database_path)
    saved_attempt = db.get_attempts(database_path=database_path).loc[0]

    assert result.state == "wrong"
    assert saved_attempt["help_level"] == 3


def test_a_help_level_above_4_is_refused():
    exercise = make_full_exercise()

    with pytest.raises(ValueError):
        answer_facts = grading.make_answer_facts(exercise, 5, 6.0, 1, None)
        grading.make_code_attempt("submission-1", 1, exercise, "miss", answer_facts)


def test_both_rows_of_a_capitalization_slip_get_the_same_help_level(database_path):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id="prepositions_time", level="A2",
                        topic="work", prompt_text="The meeting is ___ (Monday).", expected_answer="on Monday",
                        hint="A day of the week.")
    exercise_id = db.save_exercise(exercise, database_path)

    grading.grade_gap_answer(exercise_id, exercise, "on monday", 3, 6.0, "English", database_path)
    saved_attempts = db.get_attempts(database_path=database_path)

    assert len(saved_attempts) == 2
    assert list(saved_attempts["help_level"]) == [3, 3]


# ---------- "try again" mode: the try is saved with the answer (database version 5) ----------

def test_a_second_try_saves_its_try_number_and_its_link_to_try_1(database_path):
    exercise_id, exercise = save_full_exercise(database_path)

    first_result = grading.grade_gap_answer(exercise_id, exercise, "lose", 1, 6.0, "English", database_path)
    grading.grade_gap_answer(exercise_id, exercise, "miss", 2, 4.0, "English", database_path, None, 2,
                             first_result.submission_id)
    saved_attempts = db.get_attempts(database_path=database_path)

    assert list(saved_attempts["try_number"]) == [1, 2]
    assert list(saved_attempts["first_submission_id"]) == [first_result.submission_id, first_result.submission_id]
    assert list(saved_attempts["verdict"]) == ["wrong", "correct"]


def test_both_rows_of_a_capitalization_slip_on_try_3_get_the_try_number(database_path):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id="prepositions_time", level="A2",
                        topic="work", prompt_text="The meeting is ___ (Monday).", expected_answer="on Monday",
                        hint="A day of the week.")
    exercise_id = db.save_exercise(exercise, database_path)

    grading.grade_gap_answer(exercise_id, exercise, "on monday", 1, 6.0, "English", database_path, None, 3,
                             "first-try")
    saved_attempts = db.get_attempts(database_path=database_path)

    assert list(saved_attempts["try_number"]) == [3, 3]
    assert list(saved_attempts["first_submission_id"]) == ["first-try", "first-try"]


# ---------- batches 2 to 5, reviewed 2026-12-04 ----------

def test_every_learning_skill_has_a_card():
    for skill in rule_cards.skills.get_learning_skills():
        assert skill["id"] in rule_cards.RULE_CARDS, skill["id"]


def test_my_review_changes_of_batches_2_to_5_are_in_the_cards():
    cards = rule_cards.RULE_CARDS

    # 14: the transport tip.
    assert "on for big transport where you can stand and walk" in cards["prepositions_place"]["en"]["when"]
    assert "in para os pequenos, onde só vais sentado" in cards["prepositions_place"]["pt"]["when"]
    # 15: a male manager shows that "her" comes from the owner.
    assert "(A Ana ligou ao chefe dela.)" in cards["possessive_pronouns"]["pt"]["examples"][1]
    # 16: short adjectives, and in / of after a superlative.
    assert "one syllable, or two syllables ending in -y" in cards["comparatives_superlatives"]["en"]["when"]
    assert "of + a period of time (of the week, of my life)" in cards["comparatives_superlatives"]["en"]["when"]
    assert "a place takes in" not in cards["comparatives_superlatives"]["en"]["when"]
    # 24: not "formal in speech".
    assert "not used much in everyday speech" in cards["future_forms"]["en"]["portuguese"]
    assert "formal" not in cards["future_forms"]["en"]["portuguese"]
    # 29: If I was you.
    second_conditional_when = cards["conditional_second"]["en"]["when"]
    assert "you will also hear If I was you; If I were you is always correct" in second_conditional_when
    # 32: discutir has no preposition either; the real mistake comes from falar sobre.
    prepositions_when = cards["dependent_prepositions"]["en"]["when"]
    assert "discuss the plan, not discuss about the plan (think of falar sobre)" in prepositions_when
    assert "discutir o plano" not in prepositions_when
    # 44: mandar + verb.
    assert "mandar + verb (mandei arranjar o carro)" in cards["have_something_done"]["en"]["portuguese"]
    # 47: American English.
    assert "have a shower (take a shower in American English)" in cards["common_collocations"]["en"]["when"]


def test_the_review_file_converter_reads_a_card():
    from scripts import rule_cards_from_review

    review_text = """## 1. `to_be` — Verb to be (A2)

**English**

- **What it is:** The verb be links the subject
  to a description.
- **When to use it:** For your age. **Never have.**
- **Examples:** I am 32. · We are tired.
- **Compared with Portuguese:** Portuguese uses ter.
- **Typical mistake:** I have 25 years. → I am 25 years old.

**Português (pt-PT)**

- **O que é:** O verbo be.
- **Quando se usa:** Para a idade.
- **Exemplos:** I am 32. (Tenho 32 anos.) · We are tired. (Estamos cansados.)
- **Comparação com o português:** Usamos ter.
- **Erro típico:** I have 25 years. → I am 25 years old.

My review (2026-12-04): OK.
"""
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as folder:
        review_path = Path(folder) / "batch.md"
        review_path.write_text(review_text, encoding="utf-8")
        cards = rule_cards_from_review.parse_review_file(review_path)

    assert cards["to_be"]["en"]["what"] == "The verb be links the subject to a description."
    assert cards["to_be"]["en"]["when"] == "For your age. Never have."
    assert cards["to_be"]["en"]["examples"] == ["I am 32.", "We are tired."]
    assert cards["to_be"]["pt"]["examples"] == ["I am 32. (Tenho 32 anos.)", "We are tired. (Estamos cansados.)"]
    assert cards["to_be"]["pt"]["mistake"] == "I have 25 years. → I am 25 years old."


# ---------- the reviewed cards under the result (A1, 2026-12-04) ----------

@pytest.mark.parametrize("result_state, tested_skill_id, detected_skill_id, card_skill_ids", [
    ("wrong", "to_be", "", ["to_be"]),
    ("partial", "present_perfect", "", ["present_perfect"]),
    ("wrong", "past_simple", "spelling", ["past_simple", "spelling"]),
    ("wrong", "past_simple", "past_simple", ["past_simple"]),          # the same skill: one card
    ("almost", "past_simple", "irregular_verbs", ["irregular_verbs"]),  # the tested skill was right
    ("correct", "present_perfect", "spelling", ["spelling"]),
    ("correct", "prepositions_time", "capitalization", ["capitalization"]),
    ("correct", "to_be", "", []),
])
def test_the_cards_under_the_result(result_state, tested_skill_id, detected_skill_id, card_skill_ids):
    assert help_ladder.choose_result_card_skill_ids(result_state, tested_skill_id, detected_skill_id) == card_skill_ids


def test_a_skill_with_no_card_is_never_shown_under_the_result():
    assert help_ladder.choose_result_card_skill_ids("wrong", "writing_general", "") == []
