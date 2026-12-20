"""Read aloud (Step 9, 2026-12-20): I read an English sentence aloud, the app writes what it heard and compares.

The sentences are the examples of the reviewed rule cards (100 sentences, every level), so no AI writes them and no AI
request is needed. The comparison is the dictation code (tutor/dictation.py): the same words, the same score.

It checks if my speech is understandable, not my accent sound by sound. One attempt per reading, skill "speaking", in
the section "speaking": never in a grammar score, and never in Review (srs.py skips the general skills).
"""

import random

from pydantic import BaseModel

from tutor import db, dictation, rule_cards, skills
from tutor.schemas import Attempt, Exercise

SKILL_ID = "speaking"
SECTION = "speaking"
READ_ALOUD_TOPIC = "read aloud"


class ReadAloudResult(BaseModel):
    submission_id: str
    sentence: str
    heard_text: str
    verdict: str
    score: int
    missed_words: list[str]


def get_card_sentences(level):
    # [(skill id, sentence)] of the cards at or below my level.
    allowed_levels = skills.VALID_LEVELS[:skills.VALID_LEVELS.index(level) + 1]
    card_sentences = []

    for skill_id, card in rule_cards.RULE_CARDS.items():
        skill = skills.get_skill(skill_id)

        if skill is None or skill["level"] not in allowed_levels:
            continue

        for sentence in card["en"]["examples"]:
            card_sentences.append((skill_id, sentence))

    return card_sentences


def choose_sentence(level, database_path=db.DEFAULT_DATABASE_PATH, random_generator=random):
    # A sentence I have not read yet; when I read them all, any of them.
    read_sentences = db.get_exercise_texts(SECTION, READ_ALOUD_TOPIC, database_path)
    card_sentences = get_card_sentences(level)
    unread_sentences = []

    for skill_id, sentence in card_sentences:
        if sentence not in read_sentences:
            unread_sentences.append((skill_id, sentence))

    if len(unread_sentences) == 0:
        unread_sentences = card_sentences

    return random_generator.choice(unread_sentences)


def make_missed_text(missed_words):
    return "Words the app did not understand: " + ", ".join(missed_words)


def check_reading(card_skill_id, sentence, level, heard_text, submission_id, seconds_taken,
                  database_path=db.DEFAULT_DATABASE_PATH):
    # Saves one exercise and one attempt, and returns what the page shows. Nothing heard = nothing saved.
    heard_text = heard_text.strip()

    if heard_text == "":
        raise ValueError("The app heard nothing. Record again, a little closer to the microphone.")

    if db.is_answer_saved(submission_id, database_path):
        raise db.AnswerAlreadySavedError("this reading is already saved (submission " + submission_id + ")")

    score = dictation.compute_score(sentence, heard_text)
    verdict = dictation.choose_verdict(score)
    missed_words = dictation.get_missed_words(sentence, heard_text)
    exercise = Exercise(section=SECTION, skill_id=SKILL_ID, level=level, topic=READ_ALOUD_TOPIC,
                        sub_topic=card_skill_id, prompt_text=sentence, expected_answer=sentence)
    exercise_id = db.save_exercise(exercise, database_path)
    mistake_fields = {}

    if verdict != "correct":
        mistake_fields = {"error_type": "vocabulary", "mistake_text": heard_text, "correction": sentence,
                          "explanation": make_missed_text(missed_words)}

    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section=SECTION, skill_id=SKILL_ID,
                      source="targeted", your_answer=heard_text, verdict=verdict, seconds_taken=seconds_taken,
                      graded_by="code", **mistake_fields)
    db.save_attempts([attempt], database_path)

    return ReadAloudResult(submission_id=submission_id, sentence=sentence, heard_text=heard_text, verdict=verdict,
                           score=score, missed_words=missed_words)
