"""Word cards (Step 7, 2026-12-19): a word I missed in a dictation comes back in Review, and I write a sentence with it.

One card per word, for the whole app: an exercise of the section "listening". The cards need no table of their own: the
missed words are already saved with every dictation (listening_results), and each time I miss a word again its card goes
back to box 1 (tutor/srs.py).

Grading: the code checks that the word is in my sentence; the AI check of Writing finds the mistakes; the code decides.
The word gets one row with source "study" (never in a mastery score), and every mistake one detected row, as in Writing.
"""

from pydantic import BaseModel

from tutor import db, dictation, prompts, writing
from tutor.schemas import Attempt, Exercise

SKILL_ID = "word_choice"
CARD_VERSION = "listening_word@1"
CARD_PROMPT_NAME = "listening_word"

# A dictation with many missed words must not fill the reviews.
CARDS_PER_DICTATION = 2
MINIMUM_SENTENCE_WORDS = 4
MAXIMUM_SENTENCE_WORDS = 40

# The small words of every sentence: I missed the sound, not the word, so there is nothing to learn on a card. The
# dictation itself comes back anyway.
SMALL_WORDS = set("""
a an the this that these those i you he she it we they me him her us them my your his its our their mine yours
am is are was were be been being have has had having do does did done will would can could shall should may might must
not no yes and or but so if than then because as at by for from in into of off on onto out over to up with about after
before under through there here what which who whom whose when where why how all any some each every both more most
many much few very too also just only still now again one two three four five six seven eight nine ten
go goes went get gets got make makes made take takes took come comes came say says said see sees saw
monday tuesday wednesday thursday friday saturday sunday
""".split())


class WordCardAnswerError(Exception):
    """The sentence cannot be checked (too short, too long, or without the word): nothing is saved."""


class WordCardResult(BaseModel):
    """What the page shows after one sentence. The page only draws it."""

    submission_id: str
    exercise_id: int
    word: str
    your_answer: str
    verdict: str
    corrected_sentence: str
    natural_sentence: str
    placed_mistakes: list[writing.PlacedMistake]


# ---------- the cards ----------

def choose_card_words(missed_words):
    # The words worth a card, in the order of the sentence, at most CARDS_PER_DICTATION.
    card_words = []

    for missed_word in missed_words:
        if "'" in missed_word or missed_word.lower() in SMALL_WORDS:
            continue

        card_words.append(missed_word)

    return card_words[:CARDS_PER_DICTATION]


def get_cards(database_path=db.DEFAULT_DATABASE_PATH):
    # {word in small letters: exercise id}
    cards = {}

    for exercise_id, exercise, is_used in db.get_section_exercises("listening", CARD_PROMPT_NAME, database_path):
        cards[exercise.expected_answer.lower()] = exercise_id

    return cards


def is_a_card(exercise):
    return exercise.prompt_version == CARD_VERSION


def make_card(word, dictation_exercise):
    # The dictation sentence is the prompt: it shows the word in use.
    return Exercise(section="listening", skill_id=SKILL_ID, level=dictation_exercise.level,
                    topic=dictation_exercise.topic, sub_topic=dictation_exercise.sub_topic,
                    prompt_text=dictation_exercise.expected_answer, expected_answer=word,
                    prompt_version=CARD_VERSION)


def find_card_mistakes(answered_at_by_submission, database_path=db.DEFAULT_DATABASE_PATH):
    # [(card exercise id, when I missed the word)], for the dictations in answered_at_by_submission ({submission id:
    # answered at}, without the reported ones). A word missed for the first time gets its card here.
    listening_results = db.get_listening_results(database_path)
    cards = get_cards(database_path)
    card_mistakes = []

    for result_row in listening_results.to_dict("records"):
        if result_row["submission_id"] not in answered_at_by_submission:
            continue

        for word in choose_card_words(result_row["missed_words"]):
            if word.lower() not in cards:
                dictation_exercise = db.get_exercise(result_row["exercise_id"], database_path)
                cards[word.lower()] = db.save_exercise(make_card(word, dictation_exercise), database_path)

            card_mistakes.append((cards[word.lower()], answered_at_by_submission[result_row["submission_id"]]))

    return card_mistakes


# ---------- checking my sentence ----------

def check_the_sentence_itself(my_sentence, word):
    # What the code can see alone. Raises WordCardAnswerError.
    sentence_words = dictation.split_words(my_sentence)

    if len(sentence_words) < MINIMUM_SENTENCE_WORDS:
        raise WordCardAnswerError("Write a whole sentence, at least " + str(MINIMUM_SENTENCE_WORDS)
                                  + " words. Nothing was saved.")

    if len(sentence_words) > MAXIMUM_SENTENCE_WORDS:
        raise WordCardAnswerError("One sentence is enough. Nothing was saved.")

    if word.lower() not in sentence_words:
        raise WordCardAnswerError('Use the word "' + word + '" in your sentence, in this form. Nothing was saved.')


def check_not_the_same_sentence(my_sentence, card):
    if dictation.make_text_key(my_sentence) == dictation.make_text_key(card.prompt_text):
        raise WordCardAnswerError("Write your own sentence, not the one you heard. Nothing was saved.")


def check_word_sentence(exercise_id, card, my_sentence, submission_id, seconds_taken,
                        database_path=db.DEFAULT_DATABASE_PATH):
    # Saves every row and returns a WordCardResult. An AI error saves nothing.
    my_sentence = " ".join(my_sentence.split())
    word = card.expected_answer
    check_the_sentence_itself(my_sentence, word)
    check_not_the_same_sentence(my_sentence, card)

    if db.is_answer_saved(submission_id, database_path):
        raise db.AnswerAlreadySavedError("this sentence is already saved (submission " + submission_id + ")")

    assignment = 'Write one sentence with the word "' + word + '".'
    check, placed_mistakes, model_returned, prompt_version = writing.ask_ai_for_check(
        my_sentence, assignment, card.level, prompts.DEFAULT_EXPLANATION_LANGUAGE)
    placed_mistakes = writing.fix_the_tags(my_sentence, placed_mistakes)
    shared_fields = {"submission_id": submission_id, "exercise_id": exercise_id, "section": card.section,
                     "seconds_taken": seconds_taken, "graded_by": "ai", "model": model_returned,
                     "prompt_version": prompt_version}
    verdict = choose_verdict(word, placed_mistakes)
    db.save_attempts(make_attempts(my_sentence, verdict, placed_mistakes, shared_fields), database_path)

    return WordCardResult(submission_id=submission_id, exercise_id=exercise_id, word=word, your_answer=my_sentence,
                          verdict=verdict, placed_mistakes=placed_mistakes, natural_sentence=check.natural_text,
                          corrected_sentence=writing.build_corrected_text(my_sentence, placed_mistakes))


def choose_verdict(word, placed_mistakes):
    # Wrong: a mistake with the word of the card, in any form that starts like it ("luggages"). Partly right: the word
    # is right, another part is not.
    if len(placed_mistakes) == 0:
        return "correct"

    for placed_mistake in placed_mistakes:
        for mistake_word in dictation.split_words(placed_mistake.mistake.mistake_text):
            if mistake_word.startswith(word.lower()):
                return "wrong"

    return "partial"


def make_attempts(my_sentence, verdict, placed_mistakes, shared_fields):
    word_fields = {}

    if verdict != "correct":
        word_fields = {"error_type": "vocabulary"}

    attempt_list = [Attempt(skill_id=SKILL_ID, source="study", verdict=verdict, your_answer=my_sentence,
                            **word_fields, **shared_fields)]

    for placed_mistake in placed_mistakes:
        mistake = placed_mistake.mistake
        attempt_list.append(Attempt(skill_id=mistake.skill_id, source="detected", verdict="wrong",
                                    error_type=mistake.error_type, explanation=writing.make_explanation(mistake),
                                    mistake_text=mistake.mistake_text, correction=mistake.correction,
                                    your_answer=my_sentence, **shared_fields))

    return attempt_list
