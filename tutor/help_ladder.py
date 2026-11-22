"""The help ladder (Step 2, Part 3c): the help I can ask for, one step at a time, before I check my answer.

    1  I type, with no help
    2  the hint
    3  "What rule is this?": the skill name and the start of its rule card
    4  2 options: the expected answer and the confirmed trap
    5  the answer is shown, and I type it

help_level (saved with every row of the answer) = the highest step I used. Step 3 (mastery) gives it its weight:
an answer found with the options counts 0.5, a shown answer does not count.

A step the exercise cannot offer is skipped: no hint → no step 2; no confirmed trap → no step 4 (an unchecked trap
could be a right answer shown as a wrong option, decided 2026-11-22). No third option for now (PLAN.md, Part 3c).
No Streamlit here: the page only draws (CLAUDE.md, rule 7).
"""

import random

from tutor import rule_cards, skills
from tutor.answers import answers_match

NO_HELP = 1
HINT = 2
RULE = 3
OPTIONS = 4
SHOW_ANSWER = 5

HELP_STEP_NAMES = {HINT: "the hint", RULE: "what rule is this?", OPTIONS: "2 options", SHOW_ANSWER: "show the answer"}

# The explanation language setting (prompts.DEFAULT_EXPLANATION_LANGUAGE) → the key of the rule card text.
CARD_LANGUAGE_KEYS = {"English": "en", "Portuguese": "pt"}

NO_CARD_TEXT = "The rule card for this skill is not written yet."


# ---------- which steps this exercise can offer ----------

def can_show_options(exercise):
    # The 2 options must be graded by the CODE, with no AI request: the expected answer is an exact match, and the
    # trap is a confirmed trap with its reason. A trap that is also a right answer is never shown as an option.
    if not exercise.trap_confirmed:
        return False

    if not exercise.trap or not exercise.trap_why:
        return False

    if answers_match(exercise.trap, exercise.expected_answer):
        return False

    for accepted_answer in exercise.accepted_answers:
        if answers_match(exercise.trap, accepted_answer):
            return False

    return True


def get_help_steps(exercise):
    # The help steps this exercise can offer, in order. The rule and the answer are always there.
    help_steps = []

    if exercise.hint:
        help_steps.append(HINT)

    help_steps.append(RULE)

    if can_show_options(exercise):
        help_steps.append(OPTIONS)

    help_steps.append(SHOW_ANSWER)

    return help_steps


def get_next_help_step(exercise, help_level):
    # The first step above the one I reached, or None when the answer is already shown.
    for help_step in get_help_steps(exercise):
        if help_step > help_level:
            return help_step

    return None


def get_steps_reached(exercise, help_level):
    # Every step I can see now: help stays on the screen when I go up (the hint is still there at step 4).
    steps_reached = []

    for help_step in get_help_steps(exercise):
        if help_step <= help_level:
            steps_reached.append(help_step)

    return steps_reached


def hint_was_shown(exercise, help_level):
    # The old hint_used column: True when the ladder reached the hint (and the exercise has one).
    if not exercise.hint:
        return False

    return help_level >= HINT


# ---------- the content of a step ----------

def make_answer_options(exercise):
    # The expected answer and the confirmed trap, in a random order (the first button is not always the right one).
    # An empty list when step 4 is not possible for this exercise.
    if not can_show_options(exercise):
        return []

    answer_options = [exercise.expected_answer, exercise.trap]
    random.shuffle(answer_options)

    return answer_options


def find_rule_card_text(skill_id, explanation_language, card_list=None):
    # The card text in my explanation language, or None when the skill has no reviewed card yet.
    # card_list: a dict like rule_cards.RULE_CARDS (the tests pass a fake one). None = the real cards.
    if card_list is None:
        card_list = rule_cards.RULE_CARDS

    if skill_id not in card_list:
        return None

    language_key = CARD_LANGUAGE_KEYS.get(explanation_language, "en")

    return card_list[skill_id][language_key]


def describe_rule(skill_id, explanation_language, card_list=None):
    # What step 3 shows: the skill name, and the card text (None = "not written yet").
    skill_name = skills.get_skill(skill_id)["name"]
    card_text = find_rule_card_text(skill_id, explanation_language, card_list)

    return skill_name, card_text
