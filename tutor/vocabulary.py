"""Translate, the second direction (Step 6, 2026-12-19): an English word or expression in a sentence, explained by me
in Portuguese.

Creating: the CODE chooses the kind of each expression and its situation, the AI writes the sentence and the Portuguese
meaning, the code checks each item alone, and a second, separate AI request reviews what is left (experiment of
2026-12-19: without it 5 of 24 were bad: missing accents, a wrong extra meaning, a Portuguese word that does not exist).

Grading: an explanation equal to a saved meaning is right, with no AI. Otherwise the AI compares the two meanings
("same", "part", "different") and the CODE makes the verdict.

Vocabulary is not a grammar skill: every answer is saved under word_choice with source "study", so it never changes a
mastery score. A wrong one comes back in Review (tutor/srs.py).
"""

import random
import unicodedata

from pydantic import BaseModel

from tutor import db, dictation, exercises, llm, prompts, schemas, skills, translation
from tutor.answers import clean_answer
from tutor.schemas import Attempt, Exercise

SKILL_ID = "word_choice"
PROMPT_NAME = prompts.VOCABULARY_PROMPT_NAME

# The kinds of one batch, in a random order. The last place is for a false friend from level B1.
KINDS = ["a phrasal verb", "an adjective", "a noun", "a fixed everyday expression", "a verb, not a phrasal verb",
         "a linking word or an adverb"]
FALSE_FRIEND_LEVELS = ["B1", "B2", "C1"]

# False friends that are also an easy everyday word, or whose real meaning is close to the Portuguese word.
NOT_USEFUL_FALSE_FRIENDS = ["pasta", "data", "discussion", "constipation", "parents", "push",
                            "exquisite", "costume"]

# (minimum, maximum) words of the sentence.
WORD_LIMITS = {"A2": (5, 12), "B1": (6, 16), "B2": (8, 20), "C1": (9, 24)}

BATCH_SIZE = 6
MINIMUM_STOCK = 2
EXPRESSIONS_TO_AVOID = 60
MAXIMUM_EXPRESSION_WORDS = 5
MAXIMUM_MEANING_WORDS = 8
MAXIMUM_ANSWER_LENGTH = 300

# The sentence and the expression are saved together in prompt_text.
EXPRESSION_LABEL = "\nExpression: "

VERDICTS = {"same": "correct", "part": "partial", "different": "wrong"}

NO_ANSWER_MESSAGE = "Write your explanation first. Nothing was saved."
TOO_LONG_MESSAGE = "Your explanation is too long. A few words are enough. Nothing was saved."


class VocabularyAnswerError(Exception):
    """The answer cannot be checked (empty or too long): nothing is saved."""


class VocabularyResult(BaseModel):
    """What the page shows after one explanation. The page only draws it."""

    submission_id: str
    exercise_id: int
    sentence: str
    expression: str
    your_answer: str
    verdict: str
    right_meaning: str
    other_meanings: list[str]
    difference: str = ""


# ---------- the sentence and the expression ----------

def make_prompt_text(sentence, expression):
    return sentence + EXPRESSION_LABEL + expression


def split_prompt_text(prompt_text):
    # (sentence, expression)
    sentence, expression = prompt_text.split(EXPRESSION_LABEL)

    return sentence, expression


# ---------- the code checks of a new batch ----------

def count_expression(sentence, expression):
    # How many times the expression is in the sentence, as whole words, ignoring capital letters.
    sentence_words = dictation.split_words(sentence)
    expression_words = dictation.split_words(expression)
    times_found = 0

    for start in range(len(sentence_words) - len(expression_words) + 1):
        if sentence_words[start:start + len(expression_words)] == expression_words:
            times_found = times_found + 1

    return times_found


def find_item_problem(raw_item, level, used_keys):
    # The reason this item is dropped, or None.
    expression_word_count = len(dictation.split_words(raw_item.expression))
    minimum_words, maximum_words = WORD_LIMITS[level]
    sentence_word_count = len(dictation.split_words(raw_item.sentence))

    if expression_word_count == 0 or expression_word_count > MAXIMUM_EXPRESSION_WORDS:
        return "the expression has " + str(expression_word_count) + " words"

    if make_meaning_key(raw_item.expression) in used_keys:
        return "this expression was already used"

    # The page marks the expression in the sentence, so it must be there letter by letter.
    if raw_item.expression.lower() not in raw_item.sentence.lower():
        return "the sentence does not contain the expression"

    if count_expression(raw_item.sentence, raw_item.expression) != 1:
        return "the expression must be in the sentence once, as whole words"

    if sentence_word_count < minimum_words or sentence_word_count > maximum_words:
        return "the sentence has " + str(sentence_word_count) + " words"

    if len(dictation.split_words(raw_item.meaning)) not in range(1, MAXIMUM_MEANING_WORDS + 1):
        return "the meaning is empty or too long"

    for meaning in [raw_item.meaning] + raw_item.other_meanings:
        brazilian_word = translation.find_brazilian_word(meaning)

        if brazilian_word is not None:
            return "Brazilian Portuguese: " + brazilian_word

        if make_meaning_key(meaning) == make_meaning_key(raw_item.expression):
            return "the meaning is the expression itself"

    return None


def keep_reviewed_items(good_items, rejected_items, budget):
    # good_items: [(position, raw item)]. Returns the items with no problem, without their wrong other meanings. An
    # item with no review is dropped too: nothing is saved without a review ("when in doubt, drop").
    if len(good_items) == 0:
        return []

    raw_items = []

    for position, raw_item in good_items:
        raw_items.append(raw_item)

    prompt_text, prompt_version = prompts.build_vocabulary_review_prompt(raw_items)
    review, model_returned = llm.ask(prompt_text, prompt_version, schemas.VocabularyReview, "grade", budget)
    reviews_by_number = {}

    for review_item in review.reviews:
        reviews_by_number[review_item.number] = review_item

    kept_items = []

    for number, (position, raw_item) in enumerate(good_items, start=1):
        review_item = reviews_by_number.get(number)
        problem = "no review"

        if review_item is not None:
            problem = (review_item.sentence_problem + " " + review_item.meaning_problem).strip()

        if problem != "":
            rejected_items.append({"position": position, "reason": "review: " + problem,
                                   "item": raw_item.model_dump()})
            continue

        right_meanings = []

        for other_meaning in raw_item.other_meanings:
            if other_meaning not in review_item.wrong_other_meanings:
                right_meanings.append(other_meaning)

        kept_items.append((position, raw_item.model_copy(update={"other_meanings": right_meanings})))

    return kept_items


# ---------- one new batch ----------

def get_used_expressions(database_path):
    used_expressions = []

    for exercise_id, exercise, is_used in db.get_section_exercises("translate", PROMPT_NAME, database_path):
        used_expressions.append(split_prompt_text(exercise.prompt_text)[1])

    return used_expressions


def choose_false_friend(used_keys):
    # An English word that looks like a Portuguese word with another meaning ("actually"), not used before, or None.
    possible_words = []

    for word_trap in skills.WORD_TRAPS["false_friends"]:
        word = word_trap["trap"]

        if word not in possible_words + NOT_USEFUL_FALSE_FRIENDS and make_meaning_key(word) not in used_keys:
            possible_words.append(word)

    if len(possible_words) == 0:
        return None

    return random.choice(possible_words)


def choose_kinds(level, used_keys):
    kinds = random.sample(KINDS, BATCH_SIZE)

    if level not in FALSE_FRIEND_LEVELS:
        return kinds

    false_friend = choose_false_friend(used_keys)

    if false_friend is not None:
        kinds[-1] = 'the word "' + false_friend + '" (in this form or another form), with its real English meaning'

    return kinds


def create_vocabulary_exercises(level, topic, database_path=db.DEFAULT_DATABASE_PATH, budget=None):
    # Two requests (write, then review) for BATCH_SIZE items. Returns ([(exercise id, Exercise)], rejected items).
    used_expressions = get_used_expressions(database_path)
    used_keys = set()

    for used_expression in used_expressions:
        used_keys.add(make_meaning_key(used_expression))

    sub_topics = random.sample(exercises.TOPICS[topic], BATCH_SIZE)
    kinds = choose_kinds(level, used_keys)
    prompt_text, prompt_version = prompts.build_vocabulary_prompt(level, topic, sub_topics, kinds, WORD_LIMITS[level],
                                                                  used_expressions[-EXPRESSIONS_TO_AVOID:])
    batch, model_returned = llm.ask(prompt_text, prompt_version, schemas.VocabularyBatch, "create", budget)
    good_items = []
    rejected_items = []

    for position, raw_item in enumerate(batch.items[:BATCH_SIZE]):
        raw_item = raw_item.model_copy(update={"expression": raw_item.expression.strip(),
                                               "sentence": raw_item.sentence.strip()})
        problem = find_item_problem(raw_item, level, used_keys)

        if problem is not None:
            rejected_items.append({"position": position, "reason": problem, "item": raw_item.model_dump()})
            continue

        used_keys.add(make_meaning_key(raw_item.expression))
        good_items.append((position, raw_item))

    new_exercises = []

    for position, raw_item in keep_reviewed_items(good_items, rejected_items, budget):
        other_meanings = []

        for other_meaning in raw_item.other_meanings:
            if other_meaning.strip() not in other_meanings + ["", raw_item.meaning.strip()]:
                other_meanings.append(other_meaning.strip())

        new_exercises.append(Exercise(section="translate", skill_id=SKILL_ID, level=level, topic=topic,
                                      sub_topic=sub_topics[position],
                                      prompt_text=make_prompt_text(raw_item.sentence, raw_item.expression),
                                      expected_answer=raw_item.meaning.strip(), accepted_answers=other_meanings,
                                      model=model_returned, prompt_version=prompt_version))

    exercise_ids = db.save_exercises(new_exercises, database_path)
    exercises.log_dropped_exercises(rejected_items, SKILL_ID, prompt_version, model_returned)

    return list(zip(exercise_ids, new_exercises, strict=True)), rejected_items


# ---------- the next exercise, from the stock ----------

def get_stock(level, topic, database_path=db.DEFAULT_DATABASE_PATH):
    # [(exercise id, Exercise)] never answered and never reported, at this level. topic None = any topic.
    stock = []

    for exercise_id, exercise, is_used in db.get_section_exercises("translate", PROMPT_NAME, database_path):
        if is_used or exercise.level != level:
            continue

        if topic is not None and exercise.topic != topic:
            continue

        stock.append((exercise_id, exercise))

    return stock


def get_next_exercise(level, topic, database_path=db.DEFAULT_DATABASE_PATH):
    # Like translation.get_next_exercise(): a low stock is refilled first; a busy AI matters only when it is empty.
    stock = get_stock(level, topic, database_path)

    if len(stock) >= MINIMUM_STOCK:
        return stock[0]

    budget = llm.make_normal_budget()

    if len(stock) > 0:
        budget = llm.make_fail_fast_budget()

    try:
        create_vocabulary_exercises(level, topic or exercises.choose_random_topic(), database_path, budget)
    except llm.AIError:
        if len(stock) == 0:
            raise

    stock = get_stock(level, topic, database_path)

    if len(stock) == 0:
        raise llm.AIInvalidAnswerError("The AI wrote nothing usable this time. Try again.")

    return stock[0]


# ---------- checking my explanation ----------

def make_meaning_key(text):
    # "Constipação." = "constipacao": capital letters, accents and the final full stop never matter here.
    plain_text = unicodedata.normalize("NFKD", clean_answer(text).lower())
    letters = []

    for character in plain_text:
        if not unicodedata.combining(character):
            letters.append(character)

    return "".join(letters)


def matches_a_saved_meaning(my_answer, exercise):
    for meaning in [exercise.expected_answer] + exercise.accepted_answers:
        if make_meaning_key(my_answer) == make_meaning_key(meaning):
            return True

    return False


def ask_ai_for_grade(my_answer, exercise):
    # Returns (verdict, difference, model returned, prompt version).
    sentence, expression = split_prompt_text(exercise.prompt_text)
    meanings = [exercise.expected_answer] + exercise.accepted_answers
    prompt_text, prompt_version = prompts.build_vocabulary_grade_prompt(sentence, expression, meanings, my_answer)
    grade, model_returned = llm.ask(prompt_text, prompt_version, schemas.VocabularyGrade, "grade",
                                    llm.make_normal_budget())
    verdict = VERDICTS[grade.comparison]
    difference = grade.difference.strip()

    if verdict == "correct":
        difference = ""

    return verdict, difference, model_returned, prompt_version


def check_explanation(exercise_id, exercise, my_answer, submission_id, seconds_taken,
                      database_path=db.DEFAULT_DATABASE_PATH):
    # Code first, then the AI. Saves one row and returns a VocabularyResult. An AI error saves nothing.
    my_answer = " ".join(my_answer.split())

    if len(dictation.split_words(my_answer)) == 0:
        raise VocabularyAnswerError(NO_ANSWER_MESSAGE)

    if len(my_answer) > MAXIMUM_ANSWER_LENGTH:
        raise VocabularyAnswerError(TOO_LONG_MESSAGE)

    if db.is_answer_saved(submission_id, database_path):
        raise db.AnswerAlreadySavedError("this answer is already saved (submission " + submission_id + ")")

    sentence, expression = split_prompt_text(exercise.prompt_text)
    verdict, difference = "correct", ""
    grader_fields = {"graded_by": "code"}

    if make_meaning_key(my_answer) == make_meaning_key(expression):
        # The same word again explains nothing: no AI needed to see it.
        verdict, difference = "wrong", "You wrote the English expression again."
    elif not matches_a_saved_meaning(my_answer, exercise):
        verdict, difference, model_returned, prompt_version = ask_ai_for_grade(my_answer, exercise)
        grader_fields = {"graded_by": "ai", "model": model_returned, "prompt_version": prompt_version}

    attempt_fields = {"submission_id": submission_id, "exercise_id": exercise_id, "section": exercise.section,
                      "skill_id": SKILL_ID, "source": "study", "your_answer": my_answer, "verdict": verdict,
                      "seconds_taken": seconds_taken}
    attempt_fields.update(grader_fields)

    if verdict != "correct":
        attempt_fields.update({"error_type": "vocabulary", "mistake_text": my_answer,
                               "correction": exercise.expected_answer, "explanation": difference})

    db.save_attempts([Attempt(**attempt_fields)], database_path)

    return VocabularyResult(submission_id=submission_id, exercise_id=exercise_id, sentence=sentence,
                            expression=expression, your_answer=my_answer, verdict=verdict,
                            right_meaning=exercise.expected_answer, other_meanings=exercise.accepted_answers,
                            difference=difference)
