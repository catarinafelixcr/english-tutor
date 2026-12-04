"""The layout of a reviewed rule card, like a page of a grammar book (Step 3b, part c, docs/DESIGN.md section 7).

Learn shows the whole card; Practice shows its start at help step 3 and the whole card under a result. Both use these
sections, so a card looks the same everywhere. The card text itself is the reviewed text of tutor/rule_cards.py:
nothing here changes a word.
"""

from tutor import card_bold, help_ladder, style

# Small headings over each part of the card, in the card's language.
CARD_HEADINGS = {
    "en": {"what": "WHAT IT IS", "when": "WHEN", "examples": "EXAMPLES", "portuguese": "PORTUGUESE",
           "mistake": "TYPICAL MISTAKE"},
    "pt": {"what": "O QUE É", "when": "QUANDO", "examples": "EXEMPLOS", "portuguese": "EM PORTUGUÊS",
           "mistake": "ERRO TÍPICO"},
}

CARD_PARTS = ["what", "when", "examples", "portuguese", "mistake"]

# In a card, two or more mistakes are joined by " · ", and each one is written "wrong → right".
MISTAKE_SEPARATOR = " · "
MISTAKE_ARROW = "→"


def make_mistake_line(mistake_pair):
    # "I have 25 years. → I am 25 years old." → the same marks as a result: only the changed words in colour.
    # A pair that changes too much (or has no arrow) is shown as the whole wrong form → the whole right form.
    if MISTAKE_ARROW not in mistake_pair:
        return style.escape_markdown(mistake_pair)

    wrong_text, right_text = mistake_pair.split(MISTAKE_ARROW, 1)
    marked_line = style.mark_changes(wrong_text.strip(), right_text.strip())

    if marked_line is not None:
        return marked_line

    return style.wrong_form(wrong_text.strip()) + " → " + style.right_form(right_text.strip())


def make_mistake_lines(mistake_text):
    mistake_lines = []

    for mistake_pair in mistake_text.split(MISTAKE_SEPARATOR):
        mistake_lines.append(make_mistake_line(mistake_pair))

    return mistake_lines


def make_card_sections(card_text, explanation_language, skill_id):
    # [(heading, [Markdown lines])] in the order of the card. The card's language gives the headings.
    # The key forms of the skill are bold in WHAT IT IS, WHEN and EXAMPLES (tutor/card_bold.py, Q7).
    language_key = help_ladder.CARD_LANGUAGE_KEYS.get(explanation_language, "en")
    headings = CARD_HEADINGS[language_key]
    card_sections = []

    for card_part in CARD_PARTS:
        if card_part == "examples":
            example_lines = []

            for example in card_text["examples"]:
                example_lines.append(card_bold.make_bold_markdown(example, skill_id, language_key))

            card_sections.append((headings[card_part], example_lines))
            continue

        if card_part == "mistake":
            card_sections.append((headings[card_part], make_mistake_lines(card_text["mistake"])))
            continue

        if card_part in card_bold.BOLD_PARTS:
            card_sections.append((headings[card_part],
                                  [card_bold.make_bold_markdown(card_text[card_part], skill_id, language_key)]))
            continue

        card_sections.append((headings[card_part], [style.escape_markdown(card_text[card_part])]))

    return card_sections
