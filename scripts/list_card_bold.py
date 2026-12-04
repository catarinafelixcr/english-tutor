"""Writes docs/review/card_bold_words.md: every word that gets bold in the rule cards, card by card (Q7).

    python -m scripts.list_card_bold

Made from the same code the app uses (tutor/card_bold.py), so the list and the screen always agree.
Run it again after any change to card_bold.KEY_FORMS.
"""

from pathlib import Path

from tutor import card_bold, rule_cards, skills

OUTPUT_PATH = Path("docs/review/card_bold_words.md")
PART_NAMES = {"what": "WHAT IT IS", "when": "WHEN", "examples": "EXAMPLES"}
LANGUAGE_NAMES = {"en": "English", "pt": "Portuguese"}

HEADER = """# Bold key words in the rule cards (Q7, 2026-12-04)

Your rule: only bold, no word of the reviewed text changes. The card text in `tutor/rule_cards.py` is not edited:
the key forms of each skill are listed in `tutor/card_bold.py`, and the app adds the bold when it draws the card,
in WHAT IT IS, WHEN and EXAMPLES. PORTUGUESE and TYPICAL MISTAKE have no bold (the mistake already has the red and
green marks). A test proves that each card without the bold is exactly the reviewed text.

Your rules (2026-12-04, after the first list): a form is bold only the first time in a section, and at most 4 bold
forms per section; only the part that IS the rule is bold (in the key forms, [brackets] show it: "depend [on]");
in a Portuguese card, a, do, as and no are bold only next to another English form ("do, does ou did").

What to check: is each bold word a key word of the rule? A word that should not be bold, or a missing one: write it
next to the card, and I change the list (never the card).

Made by `python -m scripts.list_card_bold`.
"""


def make_part_line(card_text, skill_id, language_key, part):
    texts = card_text[part]

    if part != "examples":
        texts = [texts]

    bold_words = card_bold.list_section_bold_words(texts, skill_id, language_key, part)

    if len(bold_words) == 0:
        return "  - " + PART_NAMES[part] + ": (none)"

    return "  - " + PART_NAMES[part] + ": " + ", ".join(bold_words)


def main():
    lines = [HEADER]

    for skill_id, card in rule_cards.RULE_CARDS.items():
        lines.append("## " + skills.get_skill(skill_id)["name"] + " (`" + skill_id + "`)")
        lines.append("")
        lines.append("Key forms: " + " · ".join(card_bold.KEY_FORMS[skill_id]))

        if skill_id in card_bold.EXAMPLE_ONLY_FORMS:
            lines.append("")
            lines.append("Only in EXAMPLES: " + " · ".join(card_bold.EXAMPLE_ONLY_FORMS[skill_id]))
        lines.append("")

        for language_key in ["en", "pt"]:
            lines.append("- " + LANGUAGE_NAMES[language_key])

            for part in card_bold.BOLD_PARTS:
                lines.append(make_part_line(card[language_key], skill_id, language_key, part))

        lines.append("")

    OUTPUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print("Written:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
