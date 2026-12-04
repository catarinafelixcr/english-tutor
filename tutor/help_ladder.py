"""The help ladder (Step 2, Part 3c): the help I can ask for, one step at a time, before I check my answer.

    1  I type, with no help
    2  the hint
    3  "What rule is this?": the skill name and the start of its rule card
    4  the answer is shown, and I type it

help_level (saved with every row of the answer) = the highest step I used. Step 3 (mastery) gives it its weight:
an answer I saw does not count.

A step the exercise cannot offer is skipped: no hint → from 1 straight to 3.
The 2 options (the answer and the confirmed trap) were a step until 2026-11-22: in the browser they gave the answer
away (with only 2 choices, I almost always guessed it), so they were removed. The trap still grades answers in code.
No Streamlit here: the page only draws (CLAUDE.md, rule 7).
"""

from tutor import rule_cards, skills

NO_HELP = 1
HINT = 2
RULE = 3
SHOW_ANSWER = 4

HELP_STEP_NAMES = {HINT: "the hint", RULE: "what rule is this?", SHOW_ANSWER: "show the answer"}

# The explanation language setting (prompts.DEFAULT_EXPLANATION_LANGUAGE) → the key of the rule card text.
CARD_LANGUAGE_KEYS = {"English": "en", "Portuguese": "pt"}

NO_CARD_TEXT = "The rule card for this skill is not written yet."


# ---------- which steps this exercise can offer ----------

def get_help_steps(exercise):
    # The help steps this exercise can offer, in order. The rule and the answer are always there.
    help_steps = []

    if exercise.hint:
        help_steps.append(HINT)

    help_steps.append(RULE)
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


# ---------- the rule card ----------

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


# ---------- the reviewed cards under the result (A1, 2026-12-04) ----------

RESULT_CARD_TITLE = "The rule (reviewed): "

RESULT_CARD_NOTE = ("This card was reviewed. If the explanation above disagrees with it, the card is right. You can "
                    "tell me with Report a problem → The grade is wrong.")


def choose_result_card_skill_ids(result_state, tested_skill_id, detected_skill_id):
    # Which reviewed cards go under the result (my decision, 2026-12-04):
    # - wrong or partial: the tested skill, plus the detected skill when it is a different one;
    # - almost, or correct with a slip (spelling, capitalization): only the detected skill (the tested one was right);
    # - correct with no slip: none.
    # Only skills that have a card (writing_general, listening and speaking have none).
    candidate_skill_ids = []

    if result_state in ["wrong", "partial"]:
        candidate_skill_ids.append(tested_skill_id)

    if detected_skill_id != "" and detected_skill_id not in candidate_skill_ids:
        candidate_skill_ids.append(detected_skill_id)

    card_skill_ids = []

    for skill_id in candidate_skill_ids:
        if skill_id in rule_cards.RULE_CARDS:
            card_skill_ids.append(skill_id)

    return card_skill_ids
