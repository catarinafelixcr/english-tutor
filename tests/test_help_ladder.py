"""Tests for the help ladder (tutor/help_ladder.py) and the rule card checks (tutor/rule_cards.py).

Step 2, Part 3c. The rule cards are not reviewed yet, so these tests use a FAKE card. No AI, no database, except
the last tests, which save an answer in a temporary database to check help_level and hint_used.
"""

import random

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

def make_exercise(hint, trap, trap_confirmed, accepted_answers=None):
    # A word_choice exercise. trap_why is filled whenever there is a trap (like a real saved exercise).
    trap_why = None

    if trap is not None:
        trap_why = MISS_TRAP_WHY

    if accepted_answers is None:
        accepted_answers = []

    return Exercise(section="practice", exercise_type="gap", skill_id="word_choice", level="B1", topic="travel",
                    prompt_text=MISS_SENTENCE, expected_answer="miss", accepted_answers=accepted_answers, hint=hint,
                    trap=trap, trap_why=trap_why, trap_confirmed=trap_confirmed)


def make_full_exercise():
    # A hint and a confirmed trap: every step is possible.
    return make_exercise("The train leaves without you.", "lose", True)


# ---------- which steps an exercise offers ----------

def test_an_exercise_with_a_hint_and_a_confirmed_trap_offers_every_step():
    exercise = make_full_exercise()

    assert help_ladder.get_help_steps(exercise) == [2, 3, 4, 5]


def test_no_hint_skips_step_2():
    exercise = make_exercise(None, "lose", True)

    assert help_ladder.get_help_steps(exercise) == [3, 4, 5]


def test_an_unconfirmed_trap_skips_step_4():
    exercise = make_exercise("The train leaves without you.", "lose", False)

    assert help_ladder.get_help_steps(exercise) == [2, 3, 5]


def test_no_trap_skips_step_4():
    exercise = make_exercise("The train leaves without you.", None, False)

    assert help_ladder.get_help_steps(exercise) == [2, 3, 5]


def test_a_trap_that_is_also_an_accepted_answer_is_never_an_option():
    # A safety net: a right answer must never be shown as the wrong option.
    exercise = make_exercise("The train leaves without you.", "lose", True, ["Lose"])

    assert help_ladder.can_show_options(exercise) is False
    assert help_ladder.make_answer_options(exercise) == []


def test_a_trap_without_its_reason_is_never_an_option():
    # The code grades a trap only with its trap_why: without it, the option would need the AI. The Exercise model
    # already refuses this; model_copy() skips the checks, to test the second protection in help_ladder.py.
    exercise = make_full_exercise().model_copy(update={"trap_why": None})

    assert help_ladder.can_show_options(exercise) is False


# ---------- the next step ----------

def test_the_next_step_goes_up_one_step_at_a_time():
    exercise = make_full_exercise()

    assert help_ladder.get_next_help_step(exercise, 1) == 2
    assert help_ladder.get_next_help_step(exercise, 2) == 3
    assert help_ladder.get_next_help_step(exercise, 3) == 4
    assert help_ladder.get_next_help_step(exercise, 4) == 5


def test_there_is_no_step_after_the_answer():
    exercise = make_full_exercise()

    assert help_ladder.get_next_help_step(exercise, 5) is None


def test_the_next_step_jumps_over_a_step_the_exercise_cannot_offer():
    # No hint and no confirmed trap: from no help straight to the rule, from the rule straight to the answer.
    exercise = make_exercise(None, "lose", False)

    assert help_ladder.get_next_help_step(exercise, 1) == 3
    assert help_ladder.get_next_help_step(exercise, 3) == 5


def test_the_steps_reached_stay_on_the_screen():
    exercise = make_full_exercise()

    assert help_ladder.get_steps_reached(exercise, 1) == []
    assert help_ladder.get_steps_reached(exercise, 4) == [2, 3, 4]


# ---------- the 2 options ----------

def test_the_options_are_the_expected_answer_and_the_trap():
    exercise = make_full_exercise()

    assert sorted(help_ladder.make_answer_options(exercise)) == ["lose", "miss"]


def test_the_right_answer_is_not_always_the_first_option():
    exercise = make_full_exercise()
    first_options = []
    random.seed(7)

    for repetition in range(30):
        first_options.append(help_ladder.make_answer_options(exercise)[0])

    assert "miss" in first_options
    assert "lose" in first_options


def test_an_unconfirmed_trap_gives_no_options():
    exercise = make_exercise("The train leaves without you.", "lose", False)

    assert help_ladder.make_answer_options(exercise) == []


# ---------- hint_used ----------

def test_the_hint_counts_as_used_from_step_2():
    exercise = make_full_exercise()

    assert help_ladder.hint_was_shown(exercise, 1) is False
    assert help_ladder.hint_was_shown(exercise, 2) is True
    assert help_ladder.hint_was_shown(exercise, 5) is True


def test_an_exercise_with_no_hint_never_counts_the_hint_as_used():
    exercise = make_exercise(None, "lose", True)

    assert help_ladder.hint_was_shown(exercise, 5) is False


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
    # Empty until I approve batch 1; then this test checks every card I add.
    for skill_id, card in rule_cards.RULE_CARDS.items():
        assert rule_cards.find_card_problems(skill_id, card) == []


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


@pytest.mark.parametrize("help_level, hint_used", [(1, False), (2, True), (4, True), (5, True)])
def test_an_exact_answer_saves_its_help_level(database_path, help_level, hint_used):
    exercise_id, exercise = save_full_exercise(database_path)

    grading.grade_gap_answer(exercise_id, exercise, "miss", help_level, 6.0, "English", database_path)
    saved_attempt = db.get_attempts(database_path=database_path).loc[0]

    assert saved_attempt["help_level"] == help_level
    assert bool(saved_attempt["hint_used"]) is hint_used


def test_the_trap_option_is_graded_wrong_by_code_with_help_level_4(database_path, monkeypatch):
    # Choosing the trap among the 2 options: no AI request, wrong, help level 4.
    def fail_if_called(*arguments):
        raise AssertionError("the AI must not be called for an option")

    monkeypatch.setattr(grading.llm, "ask", fail_if_called)
    exercise_id, exercise = save_full_exercise(database_path)

    result = grading.grade_gap_answer(exercise_id, exercise, "lose", 4, 6.0, "English", database_path)
    saved_attempt = db.get_attempts(database_path=database_path).loc[0]

    assert result.state == "wrong"
    assert saved_attempt["help_level"] == 4


def test_both_rows_of_a_capitalization_slip_get_the_same_help_level(database_path):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id="prepositions_time", level="A2",
                        topic="work", prompt_text="The meeting is ___ (Monday).", expected_answer="on Monday",
                        hint="A day of the week.")
    exercise_id = db.save_exercise(exercise, database_path)

    grading.grade_gap_answer(exercise_id, exercise, "on monday", 3, 6.0, "English", database_path)
    saved_attempts = db.get_attempts(database_path=database_path)

    assert len(saved_attempts) == 2
    assert list(saved_attempts["help_level"]) == [3, 3]
