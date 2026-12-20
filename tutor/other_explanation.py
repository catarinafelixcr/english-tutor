""""Explain it another way" (Step 3, Learn, a "later" item built on 2026-12-20).

The reviewed card stays the main lesson. This button asks the AI to explain the same card again: one everyday picture,
the steps to choose the form, 3 new examples, and why my own last mistakes are wrong. The AI text is not reviewed, so
the page says that the card is right when the two disagree.

One text is paid once: it is saved in the table lessons (as JSON, with its language) and shown again on the next visit.
"Write a different one" makes a new text, with a different picture.

Checks in code (one retry): the examples are not the card's examples, the part about my mistakes quotes one of my wrong
words, and it is empty when I have no mistakes.
"""

import json

from tutor import answers, db, help_ladder, lessons, llm, prompts, schemas

LANGUAGE_NAMES = {"English": "English", "Portuguese": "European Portuguese (Portugal, never Brazil)"}
CARD_LINE_NAMES = {"what": "What it is", "when": "When to use it", "portuguese": "Compared with Portuguese",
                   "mistake": "The typical mistake"}

NOT_REVIEWED_NOTE = ("Written by the AI for you, not reviewed. If it disagrees with the card above, the card is right. "
                     "Report it under Report a problem in Practice if you see a wrong rule.")


def make_card_lines(card_text):
    card_lines = []

    for key, line_name in CARD_LINE_NAMES.items():
        card_lines.append(line_name + ": " + card_text[key])

    card_lines.append("Examples: " + " / ".join(card_text["examples"]))

    return card_lines


def make_mistake_lines(recent_mistakes):
    mistake_lines = []

    for mistake in recent_mistakes:
        mistake_line = '"' + mistake["mistake_text"] + '"'

        if mistake["correction"] != "":
            mistake_line = mistake_line + ' → "' + mistake["correction"] + '"'

        mistake_lines.append(mistake_line)

    return mistake_lines


# Small words that every Portuguese text has and English texts do not (2026-12-20: one "Portuguese" text came back in
# English). "a" is left out: it is an English word too.
PORTUGUESE_WORDS = {"o", "os", "as", "é", "não", "que", "um", "uma", "para", "com", "se", "do", "da", "no", "na"}


def looks_portuguese(text):
    words = text.lower().replace(",", " ").replace(".", " ").split()
    portuguese_word_count = 0

    for word in words:
        if word in PORTUGUESE_WORDS:
            portuguese_word_count = portuguese_word_count + 1

    return portuguese_word_count >= 2


def find_problem(explanation, card_text, recent_mistakes, language="English"):
    # A short reason why the text is refused, or "" when it is fine.
    if language == "Portuguese" and not looks_portuguese(explanation.picture + " " + " ".join(explanation.steps)):
        return "the explanation is not in European Portuguese"

    card_examples = []

    for card_example in card_text["examples"]:
        card_examples.append(answers.clean_answer(card_example))

    for example in explanation.examples:
        if answers.clean_answer(example.sentence) in card_examples:
            return "an example is the card's own example: " + example.sentence

    about_text = explanation.about_my_mistakes.strip()

    if len(recent_mistakes) == 0:
        if about_text != "":
            return "about_my_mistakes must be empty: the learner has no mistakes"

        return ""

    if about_text == "":
        return "about_my_mistakes is empty, but the learner has mistakes"

    lower_about_text = about_text.lower()

    for mistake in recent_mistakes:
        if mistake["mistake_text"].strip().lower() in lower_about_text:
            return ""

    return "about_my_mistakes does not quote any of the learner's wrong words"


def create_explanation(skill_id, language, database_path=db.DEFAULT_DATABASE_PATH, picture_to_avoid=""):
    # One request (two when the first text is refused). Saves and returns the explanation as a dict.
    skill_name, card_text = help_ladder.describe_rule(skill_id, "English")

    if card_text is None:
        raise ValueError("this skill has no reviewed card: " + skill_id)

    recent_mistakes = lessons.get_recent_mistakes(skill_id, database_path)
    prompt_text, prompt_version = prompts.build_other_explanation_prompt(
        skill_name, make_card_lines(card_text), make_mistake_lines(recent_mistakes), LANGUAGE_NAMES[language],
        picture_to_avoid)
    budget = llm.make_normal_budget()
    problem = ""

    for attempt_number in range(2):
        explanation, model_returned = llm.ask(prompt_text, prompt_version, schemas.OtherExplanation, "create", budget)
        problem = find_problem(explanation, card_text, recent_mistakes, language)

        if problem == "":
            saved_explanation = {"language": language, "model": model_returned, "prompt_version": prompt_version,
                                 **explanation.model_dump()}
            db.save_lesson(skill_id, json.dumps(saved_explanation, ensure_ascii=False), database_path)

            return saved_explanation

    raise llm.AIInvalidAnswerError("The explanation was not good enough (" + problem + "). Try again.")


def get_saved_explanation(skill_id, language, database_path=db.DEFAULT_DATABASE_PATH):
    # The newest saved explanation in this language, or None.
    for lesson_text in db.get_lesson_texts(skill_id, database_path):
        try:
            saved_explanation = json.loads(lesson_text)
        except json.JSONDecodeError:
            continue

        if isinstance(saved_explanation, dict) and saved_explanation.get("language") == language:
            return saved_explanation

    return None
