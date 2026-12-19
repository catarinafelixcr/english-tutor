"""Listening (Step 5, 2026-12-19): dictation, and a short text with one question. The logic, with no screen.

The sentences and texts are written by the AI ONLY for listening. Never a bank sentence (my rule, 2026-12-19: I would
remember it from Fill the gap). One request writes BATCH_SIZE sentences or TEXT_BATCH_SIZE texts; the code checks each
one alone and drops the bad ones (a name, a digit, an abbreviation: nobody can type them from the sound alone).

Dictation is graded by the code, word by word (tutor/dictation.py). The answer to a question is checked in code first
(the same words as the model answer), then the AI decides if I understood the text: the meaning counts, not my grammar.

Every answer is saved with the skill "listening" (category general: it never changes the score of a grammar skill).
The number of times I pressed Play and the words I missed go in the table listening_results.
"""

import random
import re

from pydantic import BaseModel, Field

from tutor import db, dictation, exercises, llm, prompts, schemas
from tutor.answers import answers_match, clean_answer
from tutor.schemas import Attempt, Exercise

SKILL_ID = "listening"

DICTATION = "dictation"
TEXT_QUESTION = "text_question"
MODE_NAMES = {DICTATION: "Dictation", TEXT_QUESTION: "A short text"}

# The name of the prompt that wrote an exercise also says its kind (no new column).
PROMPT_NAMES = {DICTATION: prompts.DICTATION_PROMPT_NAME, TEXT_QUESTION: prompts.LISTENING_TEXT_PROMPT_NAME}

# What I must do; saved as the prompt text of a dictation (the sentence itself is the expected answer).
DICTATION_TASK = "Type the sentence you hear."

# (minimum, maximum) words of one sentence, and of a whole text of 3 sentences.
SENTENCE_WORD_LIMITS = {"A2": (5, 9), "B1": (7, 12), "B2": (9, 15), "C1": (11, 18)}
TEXT_WORD_LIMITS = {"A2": (18, 36), "B1": (22, 45), "B2": (26, 60), "C1": (36, 75)}

BATCH_SIZE = 6
TEXT_BATCH_SIZE = 3
TEXT_SENTENCE_COUNT = 3
MAXIMUM_ANSWER_WORDS = 12
MINIMUM_STOCK = 2
SENTENCES_TO_AVOID = 12

# None of these can be heard, or it is not clear how to type them.
FORBIDDEN_CHARACTERS = [":", ";", "—", "–", "-", "\"", "“", "”", "(", ")", "/", "&", "%", "€", "$", "£", "..."]

# Words with a capital letter inside a sentence that are not names.
WORDS_WITH_A_CAPITAL = {
    "I", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday", "Mondays", "Tuesdays",
    "Wednesdays", "Thursdays", "Fridays", "Saturdays", "Sundays", "January", "February", "March", "April", "May",
    "June", "July", "August", "September", "October", "November", "December", "English", "Portuguese", "Spanish",
    "French", "German", "Italian", "Christmas", "Easter",
}

# With a small letter these are right too: "you may go".
RIGHT_WITH_A_SMALL_LETTER = ["may"]

SENTENCE_PATTERN = re.compile(r"[^.?!]+[.?!]")

NO_ANSWER_MESSAGE = "Type what you heard first. Nothing was saved."


class NoListeningAnswerError(Exception):
    """The answer box was empty: nothing is saved."""


class ListeningResult(BaseModel):
    """What the Listening page shows after one answer. The page only draws it."""

    submission_id: str
    exercise_id: int
    mode: str
    heard_text: str
    your_answer: str
    verdict: str
    # Dictation only.
    right_word_count: int = 0
    word_count: int = 0
    missed_words: list[str] = Field(default_factory=list)
    # A short text only.
    question: str = ""
    right_answer: str = ""
    reason: str = ""


# ---------- the code checks of a new batch ----------

def find_words_problem(text):
    # The reason a text cannot be typed from its sound alone, or None.
    for forbidden_character in FORBIDDEN_CHARACTERS:
        if forbidden_character in text:
            return "it contains " + forbidden_character

    for character in text:
        if character.isdigit():
            return "it contains a digit"

    for sentence in SENTENCE_PATTERN.findall(text):
        for position, word in enumerate(dictation.split_original_words(sentence)):
            word_start = word.split("'")[0]

            if len(word_start) > 1 and word_start.isupper():
                return "it contains an abbreviation: " + word

            if position > 0 and word[0].isupper() and word_start not in WORDS_WITH_A_CAPITAL:
                return "it contains a name: " + word

            if word_start in RIGHT_WITH_A_SMALL_LETTER:
                continue

            if word_start.islower() and word_start.capitalize() in WORDS_WITH_A_CAPITAL:
                return "it needs a capital letter: " + word

    return None


def find_length_problem(text, word_limits):
    minimum_words, maximum_words = word_limits
    word_count = len(dictation.split_words(text))

    if word_count < minimum_words or word_count > maximum_words:
        return "it has " + str(word_count) + " words"

    return None


def split_sentences(text):
    sentences = []

    for sentence in SENTENCE_PATTERN.findall(text):
        sentences.append(sentence.strip())

    return sentences


def ends_like_a_sentence(text):
    return text.strip().endswith((".", "?"))


def find_sentence_problem(sentence, level, used_keys):
    if not ends_like_a_sentence(sentence) or len(split_sentences(sentence)) != 1:
        return "it is not one sentence"

    if dictation.make_text_key(sentence) in used_keys:
        return "it was already used"

    return find_words_problem(sentence) or find_length_problem(sentence, SENTENCE_WORD_LIMITS[level])


def find_text_problem(raw_item, level, used_keys):
    sentences = split_sentences(raw_item.text)

    if not ends_like_a_sentence(raw_item.text) or len(sentences) != TEXT_SENTENCE_COUNT:
        return "the text does not have exactly 3 sentences"

    if dictation.make_text_key(raw_item.text) in used_keys:
        return "the text was already used"

    if not raw_item.question.strip().endswith("?"):
        return "the question has no question mark"

    answer_word_count = len(dictation.split_words(raw_item.expected_answer))

    if answer_word_count < 1 or answer_word_count > MAXIMUM_ANSWER_WORDS:
        return "the answer has " + str(answer_word_count) + " words"

    if dictation.make_text_key(raw_item.expected_answer) in ["yes", "no"]:
        return "the answer is only yes or no"

    sentence_keys = []

    for sentence in sentences:
        sentence_keys.append(dictation.make_text_key(sentence))

    if dictation.make_text_key(raw_item.proof_sentence) not in sentence_keys:
        return "the proof sentence is not in the text"

    # The question already says the answer: nothing is left to hear. Spaces around: "car" is not in "card".
    answer_key = " " + dictation.make_text_key(raw_item.expected_answer) + " "

    if answer_key in " " + dictation.make_text_key(raw_item.question) + " ":
        return "the question gives the answer away"

    return find_words_problem(raw_item.text) or find_length_problem(raw_item.text, TEXT_WORD_LIMITS[level])


# ---------- one new batch ----------

def split_question_prompt(prompt_text):
    # The saved prompt text of a short text = the text, an empty line, the question. Returns (text, question).
    text, question = prompt_text.rsplit("\n\n", 1)

    return text, question


def get_mode(exercise):
    # Which kind of listening exercise this is, from the prompt that wrote it.
    if exercise.prompt_version.startswith(PROMPT_NAMES[DICTATION] + "@"):
        return DICTATION

    return TEXT_QUESTION


def get_heard_text(mode, exercise):
    if mode == DICTATION:
        return exercise.expected_answer

    return split_question_prompt(exercise.prompt_text)[0]


def get_saved_exercises(mode, database_path):
    # (exercise id, Exercise, was it used) of one kind, oldest first.
    return db.get_section_exercises("listening", PROMPT_NAMES[mode], database_path)


def get_used_texts(mode, database_path):
    # Every sentence (or text) ever saved for this mode, oldest first.
    used_texts = []

    for exercise_id, exercise, is_used in get_saved_exercises(mode, database_path):
        used_texts.append(get_heard_text(mode, exercise))

    return used_texts


def make_used_keys(used_texts):
    used_keys = set()

    for used_text in used_texts:
        used_keys.add(dictation.make_text_key(used_text))

    return used_keys


def make_exercise(prompt_text, expected_answer, level, topic, sub_topic, model_returned, prompt_version):
    return Exercise(section="listening", skill_id=SKILL_ID, level=level, topic=topic, sub_topic=sub_topic,
                    prompt_text=prompt_text, expected_answer=expected_answer.strip(), model=model_returned,
                    prompt_version=prompt_version)


def create_dictation_exercises(level, topic, database_path=db.DEFAULT_DATABASE_PATH, budget=None):
    # ONE request. Saves the good sentences, logs the dropped ones. Returns ([(exercise id, Exercise)], rejected).
    used_texts = get_used_texts(DICTATION, database_path)
    used_keys = make_used_keys(used_texts)
    sub_topics = random.sample(exercises.TOPICS[topic], BATCH_SIZE)
    prompt_text, prompt_version = prompts.build_dictation_prompt(level, topic, sub_topics,
                                                                 SENTENCE_WORD_LIMITS[level],
                                                                 used_texts[-SENTENCES_TO_AVOID:])
    batch, model_returned = llm.ask(prompt_text, prompt_version, schemas.DictationBatch, "create", budget)
    saved_exercises = []
    rejected_items = []

    for position, sentence in enumerate(batch.sentences[:BATCH_SIZE]):
        problem = find_sentence_problem(sentence, level, used_keys)

        if problem is not None:
            rejected_items.append({"position": position, "reason": problem, "item": {"sentence": sentence}})
            continue

        used_keys.add(dictation.make_text_key(sentence))
        exercise = make_exercise(DICTATION_TASK, sentence, level, topic, sub_topics[position], model_returned,
                                 prompt_version)
        saved_exercises.append((db.save_exercise(exercise, database_path), exercise))

    exercises.log_dropped_exercises(rejected_items, SKILL_ID, prompt_version, model_returned)

    return saved_exercises, rejected_items


def get_recent_questions(database_path):
    questions = []

    for exercise_id, exercise, is_used in get_saved_exercises(TEXT_QUESTION, database_path):
        questions.append(split_question_prompt(exercise.prompt_text)[1])

    return questions[-SENTENCES_TO_AVOID:]


def create_text_exercises(level, topic, database_path=db.DEFAULT_DATABASE_PATH, budget=None):
    # ONE request, like create_dictation_exercises().
    used_keys = make_used_keys(get_used_texts(TEXT_QUESTION, database_path))
    sub_topics = random.sample(exercises.TOPICS[topic], TEXT_BATCH_SIZE)
    prompt_text, prompt_version = prompts.build_listening_text_prompt(level, topic, sub_topics,
                                                                      TEXT_WORD_LIMITS[level],
                                                                      get_recent_questions(database_path))
    batch, model_returned = llm.ask(prompt_text, prompt_version, schemas.ListeningTextBatch, "create", budget)
    saved_exercises = []
    rejected_items = []

    for position, raw_item in enumerate(batch.items[:TEXT_BATCH_SIZE]):
        problem = find_text_problem(raw_item, level, used_keys)

        if problem is not None:
            rejected_items.append({"position": position, "reason": problem, "item": raw_item.model_dump()})
            continue

        used_keys.add(dictation.make_text_key(raw_item.text))
        saved_prompt_text = raw_item.text.strip() + "\n\n" + raw_item.question.strip()
        exercise = make_exercise(saved_prompt_text, raw_item.expected_answer, level, topic, sub_topics[position],
                                 model_returned, prompt_version)
        saved_exercises.append((db.save_exercise(exercise, database_path), exercise))

    exercises.log_dropped_exercises(rejected_items, SKILL_ID, prompt_version, model_returned)

    return saved_exercises, rejected_items


# ---------- the next exercise, from the stock ----------

def get_stock(mode, level, topic, database_path=db.DEFAULT_DATABASE_PATH):
    # [(exercise id, Exercise)] never answered and never reported, at this level. topic None = any topic.
    stock = []

    for exercise_id, exercise, is_used in get_saved_exercises(mode, database_path):
        if is_used or exercise.level != level:
            continue

        if topic is not None and exercise.topic != topic:
            continue

        stock.append((exercise_id, exercise))

    return stock


def get_next_exercise(mode, level, topic, database_path=db.DEFAULT_DATABASE_PATH):
    # Returns (exercise id, Exercise), the oldest of the stock. A low stock is refilled first; a busy AI matters
    # only when the stock is empty (then the AIError goes up to the page).
    stock = get_stock(mode, level, topic, database_path)

    if len(stock) >= MINIMUM_STOCK:
        return stock[0]

    budget = llm.make_normal_budget()

    if len(stock) > 0:
        budget = llm.make_fail_fast_budget()

    new_topic = topic or exercises.choose_random_topic()

    try:
        if mode == DICTATION:
            create_dictation_exercises(level, new_topic, database_path, budget)
        else:
            create_text_exercises(level, new_topic, database_path, budget)
    except llm.AIError:
        if len(stock) == 0:
            raise

    stock = get_stock(mode, level, topic, database_path)

    if len(stock) == 0:
        raise llm.AIInvalidAnswerError("The AI wrote nothing usable this time. Try again.")

    return stock[0]


# ---------- checking my answer ----------

def check_before_grading(typed_text, submission_id, database_path):
    if len(dictation.split_words(typed_text)) == 0:
        raise NoListeningAnswerError(NO_ANSWER_MESSAGE)

    if db.is_answer_saved(submission_id, database_path):
        raise db.AnswerAlreadySavedError("this answer is already saved (submission " + submission_id + ")")


def make_missed_text(missed_words):
    if len(missed_words) == 0:
        return "You typed extra words."

    return "Missed: " + ", ".join(missed_words) + "."


def check_dictation(exercise_id, exercise, typed_text, play_counts, submission_id, seconds_taken,
                    database_path=db.DEFAULT_DATABASE_PATH):
    # The code compares the words, with no AI. Saves one attempt and one listening_results row.
    check_before_grading(typed_text, submission_id, database_path)
    heard_text = exercise.expected_answer
    typed_text = typed_text.strip()
    verdict = dictation.choose_verdict(dictation.compute_score(heard_text, typed_text))
    missed_words = dictation.get_missed_words(heard_text, typed_text)
    mistake_fields = {}

    if verdict != "correct":
        mistake_fields = {"error_type": "vocabulary", "mistake_text": typed_text, "correction": heard_text,
                          "explanation": make_missed_text(missed_words)}

    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section=exercise.section, skill_id=SKILL_ID,
                      source="targeted", your_answer=typed_text, verdict=verdict, seconds_taken=seconds_taken,
                      graded_by="code", **mistake_fields)
    db.save_attempts([attempt], database_path)
    db.save_listening_result(submission_id, exercise_id, play_counts["normal"], play_counts["slow"], missed_words,
                             database_path)

    return ListeningResult(submission_id=submission_id, exercise_id=exercise_id, mode=DICTATION,
                           heard_text=heard_text, your_answer=typed_text, verdict=verdict,
                           right_word_count=dictation.count_right_words(heard_text, typed_text),
                           word_count=len(dictation.split_words(heard_text)), missed_words=missed_words)


def choose_question_verdict(facts):
    # Every fact said = correct. Nothing right = wrong. Anything between = partial.
    learner_labels = []

    for listening_fact in facts:
        learner_labels.append(listening_fact.learner)

    if set(learner_labels) == {"said"}:
        return "correct"

    if "said" in learner_labels or "less_exact" in learner_labels:
        return "partial"

    return "wrong"


def grade_question_answer(text, question, expected_answer, my_answer):
    # Returns (verdict, reason, model, prompt version). The last two are None when the code graded (no request).
    if answers_match(my_answer, expected_answer):
        return "correct", "", None, None

    prompt_text, prompt_version = prompts.build_listening_grade_prompt(text, question, expected_answer,
                                                                       clean_answer(my_answer))
    grade, model_returned = llm.ask(prompt_text, prompt_version, schemas.ListeningGrade, "grade")

    return choose_question_verdict(grade.facts), grade.reason, model_returned, prompt_version


def check_question_answer(exercise_id, exercise, my_answer, play_counts, submission_id, seconds_taken,
                          database_path=db.DEFAULT_DATABASE_PATH):
    # Code first, then the AI. An AI error saves nothing, so I can press Check again.
    check_before_grading(my_answer, submission_id, database_path)
    text, question = split_question_prompt(exercise.prompt_text)
    my_answer = my_answer.strip()
    verdict, reason, model, prompt_version = grade_question_answer(text, question, exercise.expected_answer, my_answer)
    error_type = None
    graded_by = "ai"

    if verdict != "correct":
        error_type = "vocabulary"

    if model is None:
        graded_by = "code"

    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section=exercise.section, skill_id=SKILL_ID,
                      source="targeted", your_answer=my_answer, verdict=verdict, error_type=error_type,
                      explanation=reason, seconds_taken=seconds_taken, graded_by=graded_by, model=model,
                      prompt_version=prompt_version)
    db.save_attempts([attempt], database_path)
    db.save_listening_result(submission_id, exercise_id, play_counts["normal"], play_counts["slow"], [],
                             database_path)

    return ListeningResult(submission_id=submission_id, exercise_id=exercise_id, mode=TEXT_QUESTION, heard_text=text,
                           your_answer=my_answer, verdict=verdict, question=question,
                           right_answer=exercise.expected_answer, reason=reason)


# ---------- the texts of the page ----------

def make_score_text(result):
    # "7 of 9 words right. Missed: garden, quiet."
    score_text = str(result.right_word_count) + " of " + str(result.word_count) + " words right."

    if result.verdict == "correct":
        return score_text

    return score_text + " " + make_missed_text(result.missed_words)


def make_plays_text(play_counts):
    # "Played 3 times, 1 of them slowly." Nothing when Play was never pressed.
    total_plays = play_counts["normal"] + play_counts["slow"]

    if total_plays == 0:
        return ""

    plays_text = "Played " + str(total_plays) + " times"

    if total_plays == 1:
        plays_text = "Played once"

    if play_counts["slow"] == 0:
        return plays_text + "."

    if play_counts["slow"] == total_plays:
        return plays_text + ", slowly."

    return plays_text + ", " + str(play_counts["slow"]) + " of them slowly."
