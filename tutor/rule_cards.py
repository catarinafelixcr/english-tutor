"""Rule cards (Step 2, Part 3c): one short card per learning skill, in English and European Portuguese.

Shown at step 3 of the help ladder (tutor/help_ladder.py). The texts are REVIEWED by me before they come here:
each batch is first written in docs/review/rule_cards_batch_N.md. Batch 1 is waiting for my review (2026-11-22),
so the list is still empty and the page says "The rule card for this skill is not written yet."

The shape of one card (both languages have the same 5 parts):

    "to_be": {
        "en": {"what": "...", "when": "...", "examples": ["...", "..."], "portuguese": "...", "mistake": "..."},
        "pt": {"what": "...", "when": "...", "examples": ["...", "..."], "portuguese": "...", "mistake": "..."},
    }

Rule from PLAN.md: the "portuguese" part never says a Portuguese tense equals an English one when the meaning
differs ("pretérito perfeito composto" is not the present perfect).
"""

from tutor import skills

CARD_LANGUAGES = ["en", "pt"]

CARD_TEXT_PARTS = ["what", "when", "portuguese", "mistake"]

EXAMPLES_PER_CARD = 2

RULE_CARDS = {}


def find_card_problems(skill_id, card):
    # A list of problems with one card ([] = the card is fine). The test checks every card in RULE_CARDS.
    learning_skill_ids = []

    for skill in skills.get_learning_skills():
        learning_skill_ids.append(skill["id"])

    if skill_id not in learning_skill_ids:
        return [skill_id + ": not a learning skill"]

    problems = []

    if sorted(card) != sorted(CARD_LANGUAGES):
        problems.append(skill_id + ": the languages must be exactly " + ", ".join(CARD_LANGUAGES))
        return problems

    for language in CARD_LANGUAGES:
        card_text = card[language]

        for text_part in CARD_TEXT_PARTS:
            if not isinstance(card_text.get(text_part), str) or card_text[text_part].strip() == "":
                problems.append(skill_id + " (" + language + "): the part '" + text_part + "' is empty")

        examples = card_text.get("examples")

        if not isinstance(examples, list) or len(examples) != EXAMPLES_PER_CARD:
            problems.append(skill_id + " (" + language + "): it needs exactly " + str(EXAMPLES_PER_CARD) + " examples")
            continue

        for example in examples:
            if not isinstance(example, str) or example.strip() == "":
                problems.append(skill_id + " (" + language + "): an example is empty")

    return problems
