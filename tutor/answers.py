"""Cleaning and comparing short answers: ONE place, so every part of the app compares answers the same way.

grading.py (my answer, the trap) and skills.py (a trap from a reviewed list) both use answers_match().
This file imports nothing from tutor/, so any module can import it without a circular import.
"""

# Curly apostrophes that phone keyboards type. They all become the straight one: ’ → '
CURLY_APOSTROPHES = ["’", "‘", "ʼ"]

# Punctuation removed at the END of an answer only: "goes." = "goes". Never inside ("don't", "e.g").
FINAL_PUNCTUATION = ".,"


def clean_answer(answer_text):
    # Keeps the capital letters (the capitalization check needs them). Changes only what never matters:
    # curly apostrophes, spaces at the ends, several spaces between words, a final full stop or comma.
    cleaned_text = answer_text

    for curly_apostrophe in CURLY_APOSTROPHES:
        cleaned_text = cleaned_text.replace(curly_apostrophe, "'")

    cleaned_text = " ".join(cleaned_text.split())
    cleaned_text = cleaned_text.rstrip(FINAL_PUNCTUATION).strip()

    return cleaned_text


def answers_match(first_answer, second_answer):
    # True if two answers are the same once cleaned, ignoring capital letters: "Lose." = "lose", "don’t" = "don't".
    # An empty or missing answer never matches.
    if not first_answer or not second_answer:
        return False

    return clean_answer(first_answer).lower() == clean_answer(second_answer).lower()
