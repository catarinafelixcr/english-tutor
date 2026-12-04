"""Turn the reviewed rule cards of a review file into the Python text of tutor/rule_cards.py.

Run it from the project folder:
    python -m scripts.rule_cards_from_review docs/review/rule_cards_batch_2.md          print the Python text
    python -m scripts.rule_cards_from_review docs/review/rule_cards_batch_2.md --check  compare with the code

Why a script: 40 cards in two languages copied by hand would surely get a typo. The review file stays the reviewed
source; the script copies it exactly. --check shows every card whose text in the code differs from the file.
No AI request.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from tutor import rule_cards

# The label of each bullet in the review file → the part of the card.
PART_LABELS = {
    "What it is": "what", "When to use it": "when", "Examples": "examples", "Compared with Portuguese": "portuguese",
    "Typical mistake": "mistake",
    "O que é": "what", "Quando se usa": "when", "Exemplos": "examples", "Comparação com o português": "portuguese",
    "Erro típico": "mistake",
}

CARD_HEADING_PATTERN = re.compile(r"^## \d+\. `([a-z_]+)`")
BULLET_PATTERN = re.compile(r"^- \*\*([^*]+):\*\* (.*)$")

LINE_WIDTH = 120


def clean_text(text):
    # The review file uses **bold** for emphasis; the cards on the page are plain text.
    return text.replace("**", "").strip()


def parse_review_file(review_path):
    # skill_id → {"en": {...}, "pt": {...}}, with the 5 parts of each language.
    cards = {}
    skill_id = None
    language = None
    part_name = None

    for line in Path(review_path).read_text(encoding="utf-8").split("\n"):
        heading = CARD_HEADING_PATTERN.match(line)

        if heading:
            skill_id = heading.group(1)
            cards[skill_id] = {"en": {}, "pt": {}}
            language = None
            part_name = None
            continue

        if skill_id is None:
            continue

        if line.startswith("**English**"):
            language = "en"
            continue

        if line.startswith("**Português"):
            language = "pt"
            continue

        bullet = BULLET_PATTERN.match(line)

        if bullet and language is not None and bullet.group(1) in PART_LABELS:
            part_name = PART_LABELS[bullet.group(1)]
            cards[skill_id][language][part_name] = bullet.group(2)
            continue

        # A continuation line of the current bullet starts with two spaces.
        if line.startswith("  ") and part_name is not None and language is not None:
            cards[skill_id][language][part_name] = cards[skill_id][language][part_name] + " " + line.strip()
            continue

        part_name = None

    for skill_id in cards:
        for language in ["en", "pt"]:
            card_text = cards[skill_id][language]

            for part_name in card_text:
                card_text[part_name] = clean_text(card_text[part_name])

            card_text["examples"] = card_text["examples"].split(" · ")

    return cards


def split_into_chunks(text, width):
    # Pieces of at most width characters, cut after a space, so they can be written as adjacent string literals.
    chunks = []
    rest = text

    while len(json.dumps(rest, ensure_ascii=False)) > width:
        cut_position = rest.rfind(" ", 0, width - 2)

        # An escaped quote (\") is one character more in the file: measure the written string, not the text.
        while cut_position > 0 and len(json.dumps(rest[:cut_position + 1], ensure_ascii=False)) > width:
            cut_position = rest.rfind(" ", 0, cut_position)

        if cut_position <= 0:
            break

        chunks.append(rest[:cut_position + 1])
        rest = rest[cut_position + 1:]

    chunks.append(rest)

    return chunks


def format_string(prefix, text, suffix):
    # prefix + "text" + suffix, wrapped like the rest of tutor/rule_cards.py (continuation under the first quote).
    indent = " " * len(prefix)
    chunks = split_into_chunks(text, LINE_WIDTH - len(prefix) - len(suffix))
    lines = []

    for chunk_number in range(len(chunks)):
        start = prefix

        if chunk_number > 0:
            start = indent

        end = ""

        if chunk_number == len(chunks) - 1:
            end = suffix

        lines.append(start + json.dumps(chunks[chunk_number], ensure_ascii=False) + end)

    return lines


def format_card(skill_id, card):
    lines = ["    " + json.dumps(skill_id) + ": {"]

    for language in ["en", "pt"]:
        card_text = card[language]
        lines.append("        " + json.dumps(language) + ": {")

        for part_name in ["what", "when"]:
            lines.extend(format_string("            " + json.dumps(part_name) + ": ", card_text[part_name], ","))

        examples = card_text["examples"]
        example_prefix = "            \"examples\": ["
        lines.extend(format_string(example_prefix, examples[0], ","))
        lines.extend(format_string(" " * len(example_prefix), examples[1], "],"))

        for part_name in ["portuguese", "mistake"]:
            lines.extend(format_string("            " + json.dumps(part_name) + ": ", card_text[part_name], ","))

        lines.append("        },")

    lines.append("    },")

    return "\n".join(lines)


def check_against_code(cards):
    # The skills whose card in tutor/rule_cards.py is missing or differs from the review file.
    differences = []

    for skill_id in cards:
        if skill_id not in rule_cards.RULE_CARDS:
            differences.append(skill_id + ": not in the code")
            continue

        for language in ["en", "pt"]:
            for part_name in ["what", "when", "examples", "portuguese", "mistake"]:
                in_the_file = cards[skill_id][language][part_name]
                in_the_code = rule_cards.RULE_CARDS[skill_id][language][part_name]

                if in_the_file != in_the_code:
                    differences.append(skill_id + " (" + language + ", " + part_name + ")\n    file: "
                                       + str(in_the_file) + "\n    code: " + str(in_the_code))

    return differences


def main():
    parser = argparse.ArgumentParser(description="Reviewed rule cards → Python text.")
    parser.add_argument("review_path", type=Path)
    parser.add_argument("--check", action="store_true")
    arguments = parser.parse_args()

    cards = parse_review_file(arguments.review_path)

    if arguments.check:
        differences = check_against_code(cards)
        print(str(len(cards)) + " cards in the file, " + str(len(differences)) + " differences with the code")

        for difference in differences:
            print(difference)

        return

    for skill_id in cards:
        print(format_card(skill_id, cards[skill_id]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
