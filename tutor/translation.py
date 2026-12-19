"""Translate (Step 6, 2026-12-19): read a sentence in European Portuguese and write it in English.

Creating: the CODE chooses one skill per sentence (two of my weak skills first), the AI writes the Portuguese sentence
and its natural English translations, the code checks each item alone, and a second, separate AI request reviews what is
left (experiment of 2026-12-19: without the review, 32% were bad, also wrong English given as the right answer).

Grading: an answer equal to a saved translation is correct, with no AI. Otherwise the AI says what changed in the
meaning and lists the mistakes, and the CODE decides the result, with the same tools as Writing (tutor/writing.py):
- "correct": same meaning, no mistake (any words);
- "almost": same meaning, a mistake, but not in the tested skill;
- "wrong": a mistake in the tested skill, or another meaning.

The rows, all with one submission_id:
- the tested skill: one targeted row, correct or wrong. It is the only row that counts for mastery;
- every other mistake: one detected row with its own skill;
- another meaning and no mistake in the tested skill: a detected row of word_choice, and NO targeted row, because such
  an answer does not show if I know the rule.
"""

import random

from pydantic import BaseModel, Field

from tutor import db, dictation, exercises, llm, mastery, prompts, schemas, skills, writing
from tutor.answers import answers_match
from tutor.grading import write_grading_problem
from tutor.schemas import Attempt, Exercise

PROMPT_NAME = prompts.TRANSLATION_PROMPT_NAME

# The skills a translation really tests: the Portuguese sentence leads straight to the typical mistake. Left out:
# spelling and capitalization (no sentence can ask for them), inversion and passive_reporting (always another right
# way to say it), past_continuous and modals_deduction (too many right forms).
TRANSLATION_SKILL_IDS = [
    "to_be", "there_is_are", "present_simple", "present_continuous", "past_simple", "irregular_verbs",
    "present_perfect", "present_perfect_for_since", "future_forms", "used_to", "gerund_infinitive", "past_perfect",
    "reported_speech", "modals_base_verb", "modals_obligation", "articles_a_an", "articles_no_article",
    "uncountable_nouns", "much_many", "prepositions_time", "prepositions_place", "dependent_prepositions",
    "subject_pronouns", "possessive_pronouns", "relative_pronouns", "comparatives_superlatives", "too_enough",
    "conditional_first", "conditional_second", "conditional_third", "wish", "mixed_conditionals", "passive_voice",
    "have_something_done", "questions_negatives", "adjective_position", "adverb_position", "indirect_questions",
    "phrasal_verbs_common", "make_do", "common_collocations", "word_choice", "false_friends",
]

# The code gives each sentence of a batch another person, because the AI wrote "tu" every time (experiment of
# 2026-12-19). The work topics have their own people: "the sprint while my parents wait for the bus" was the result.
PEOPLE = ["I", "we", "my sister", "the neighbours", "a friend", "you, as a question", "my parents",
          "a thing or a place, no person", "I, in a negative sentence", "my friends"]
WORK_PEOPLE = ["I", "we", "my manager", "two colleagues", "the client", "you, as a question", "the team",
               "a thing, no person", "I, in a negative sentence", "a new colleague"]
WORK_TOPICS = ["data science and work", "meetings"]

# "Tu compras", "Nós temos": people in Portugal leave these pronouns out, and the code can too.
SUBJECT_PRONOUNS = ["Eu ", "Tu ", "Nós "]

MEANING_SKILL_ID = "word_choice"

# (minimum, maximum) words of the English translation.
WORD_LIMITS = {"A2": (3, 11), "B1": (5, 15), "B2": (7, 19), "C1": (9, 24)}

BATCH_SIZE = 5
WEAK_SKILLS_IN_A_BATCH = 2
MINIMUM_STOCK = 2
SENTENCES_TO_AVOID = 12
MAXIMUM_ANSWER_LENGTH = 300

# Words a person from Portugal would not write (Brazilian Portuguese).
BRAZILIAN_WORDS = [
    "você", "vocês", "ônibus", "trem", "trens", "celular", "banheiro", "geladeira", "aeromoça", "xícara", "suco",
    "sorvete", "terno", "esporte", "esportes", "equipe", "time", "registro", "fato", "contato", "econômico", "gênero",
    "tênis", "bonde", "açougue", "grama", "usuário", "usuários", "arquivo", "tela", "planejamento", "gerenciar",
    "academia", "café da manhã", "faxineira", "pedágio", "atrasado pra", "pra", "pro",
    "percepção", "recepção", "concepção", "decepção",
]

NO_ANSWER_MESSAGE = "Write your translation first. Nothing was saved."
TOO_LONG_MESSAGE = "Your answer is too long for one sentence. Nothing was saved."


class TranslationAnswerError(Exception):
    """The answer cannot be checked (empty or too long). The message is for the screen."""


class TranslationResult(BaseModel):
    """What the Translate page shows after one answer. The page only draws it."""

    submission_id: str
    exercise_id: int
    portuguese: str
    your_answer: str
    state: str
    corrected_answer: str
    natural_version: str
    meaning_problem: str = ""
    placed_mistakes: list[writing.PlacedMistake] = Field(default_factory=list)


# ---------- choosing the skills ----------

def get_translation_skill_ids(level):
    # The translation skills at or below the level.
    highest_position = skills.VALID_LEVELS.index(level)
    skill_ids = []

    for skill_id in TRANSLATION_SKILL_IDS:
        skill = skills.get_skill(skill_id)

        if skill["active"] and skills.VALID_LEVELS.index(skill["level"]) <= highest_position:
            skill_ids.append(skill_id)

    return skill_ids


def choose_batch_skills(level, database_path):
    # Two weak skills (if I have them), then random skills: one skill per sentence, never twice in a batch.
    allowed_skill_ids = get_translation_skill_ids(level)
    chosen_skill_ids = []

    for skill_id in mastery.recommend(mastery.load_skill_stats(database_path), level):
        if skill_id in allowed_skill_ids and len(chosen_skill_ids) < WEAK_SKILLS_IN_A_BATCH:
            chosen_skill_ids.append(skill_id)

    other_skill_ids = []

    for skill_id in allowed_skill_ids:
        if skill_id not in chosen_skill_ids:
            other_skill_ids.append(skill_id)

    return chosen_skill_ids + random.sample(other_skill_ids, BATCH_SIZE - len(chosen_skill_ids))


# ---------- the code checks of a new batch ----------

def choose_word_trap(skill_id):
    # One random reviewed pair for word_choice, false_friends and make_do; None for the other skills.
    word_traps = skills.get_word_traps(skill_id)

    if len(word_traps) == 0:
        return None

    return random.choice(word_traps)


def choose_people(topic):
    if topic in WORK_TOPICS:
        return random.sample(WORK_PEOPLE, BATCH_SIZE)

    return random.sample(PEOPLE, BATCH_SIZE)


def remove_subject_pronoun(portuguese):
    # "Tu concordas com a regra?" → "Concordas com a regra?"
    portuguese = portuguese.strip()

    for subject_pronoun in SUBJECT_PRONOUNS:
        if portuguese.startswith(subject_pronoun):
            rest = portuguese[len(subject_pronoun):]

            return rest[0].upper() + rest[1:]

    return portuguese


def find_brazilian_word(portuguese):
    padded_text = " " + " ".join(dictation.split_words(portuguese)) + " "

    for brazilian_word in BRAZILIAN_WORDS:
        if " " + brazilian_word + " " in padded_text:
            return brazilian_word

    return None


def find_item_problem(raw_item, level, used_keys):
    # The reason to drop an item, or None.
    if dictation.make_text_key(raw_item.portuguese) in used_keys:
        return "the sentence was already used"

    if not raw_item.portuguese.strip().endswith((".", "?", "!")):
        return "the Portuguese sentence has no end"

    brazilian_word = find_brazilian_word(raw_item.portuguese)

    if brazilian_word is not None:
        return "a Brazilian word: " + brazilian_word

    # Brackets or a slash: a note for the learner, not a sentence.
    for character in "()/[]":
        if character in raw_item.portuguese + raw_item.english:
            return "it contains " + character

    minimum_words, maximum_words = WORD_LIMITS[level]
    word_count = len(dictation.split_words(raw_item.english))

    if word_count < minimum_words or word_count > maximum_words:
        return "the translation has " + str(word_count) + " words"

    if len(writing.find_spans(raw_item.english, raw_item.tested_words, 0, len(raw_item.english))) == 0:
        return "the tested words are not in the translation"

    return None


def review_items(raw_items, budget=None):
    # ONE request: a second, separate AI looks for wrong English, another meaning and bad Portuguese. Returns a dict
    # {position: TranslationReviewItem}.
    prompt_text, prompt_version = prompts.build_translation_review_prompt(raw_items)
    review, model_returned = llm.ask(prompt_text, prompt_version, schemas.TranslationReview, "solve", budget)
    reviews_by_position = {}

    for review_item in review.reviews:
        reviews_by_position[review_item.number - 1] = review_item

    return reviews_by_position


def find_review_problem(review_item):
    # An item with no review is dropped too: when in doubt, drop.
    if review_item is None:
        return "no review"

    for problem in [review_item.meaning_problem, review_item.english_problem, review_item.portuguese_problem]:
        if problem.strip() != "":
            return "review: " + problem.strip()

    return None


def keep_reviewed_items(good_items, rejected_items, budget):
    # good_items: [(position in the batch, raw item)]. Returns the items with no problem, without their wrong other
    # translations. The others go to rejected_items. An AI error goes up: nothing is saved without a review.
    if len(good_items) == 0:
        return []

    raw_items = []

    for position, raw_item in good_items:
        raw_items.append(raw_item)

    reviews_by_position = review_items(raw_items, budget)
    reviewed_items = []

    for review_position, (position, raw_item) in enumerate(good_items):
        review_item = reviews_by_position.get(review_position)
        problem = find_review_problem(review_item)

        if problem is not None:
            rejected_items.append({"position": position, "reason": problem, "item": raw_item.model_dump()})
            continue

        good_translations = []

        for other_translation in raw_item.other_translations:
            if other_translation not in review_item.wrong_other_translations:
                good_translations.append(other_translation)

        reviewed_items.append((position, raw_item.model_copy(update={"other_translations": good_translations})))

    return reviewed_items


# ---------- one new batch ----------

def get_used_sentences(database_path):
    used_sentences = []

    for exercise_id, exercise, is_used in db.get_section_exercises("translate", PROMPT_NAME, database_path):
        used_sentences.append(exercise.prompt_text)

    return used_sentences


def make_accepted_answers(raw_item):
    # The other natural translations, with no repeats.
    accepted_answers = []

    for other_translation in raw_item.other_translations:
        other_translation = other_translation.strip()
        is_new = other_translation != "" and not answers_match(other_translation, raw_item.english)

        for accepted_answer in accepted_answers:
            if answers_match(other_translation, accepted_answer):
                is_new = False

        if is_new:
            accepted_answers.append(other_translation)

    return accepted_answers


def create_translation_exercises(level, topic, database_path=db.DEFAULT_DATABASE_PATH, budget=None):
    # Two requests (write, then review) for BATCH_SIZE sentences, one skill each.
    # Returns ([(exercise id, Exercise)], rejected items).
    used_sentences = get_used_sentences(database_path)
    used_keys = set()

    for used_sentence in used_sentences:
        used_keys.add(dictation.make_text_key(used_sentence))

    skill_ids = choose_batch_skills(level, database_path)
    word_traps = []

    for skill_id in skill_ids:
        word_traps.append(choose_word_trap(skill_id))

    sub_topics = random.sample(exercises.TOPICS[topic], BATCH_SIZE)
    people = choose_people(topic)
    prompt_text, prompt_version = prompts.build_translation_prompt(level, topic, sub_topics, people, skill_ids,
                                                                   word_traps, WORD_LIMITS[level],
                                                                   used_sentences[-SENTENCES_TO_AVOID:])
    batch, model_returned = llm.ask(prompt_text, prompt_version, schemas.TranslationBatch, "create", budget)
    good_items = []
    rejected_items = []

    for position, raw_item in enumerate(batch.items[:BATCH_SIZE]):
        raw_item = raw_item.model_copy(update={"portuguese": remove_subject_pronoun(raw_item.portuguese)})
        problem = find_item_problem(raw_item, level, used_keys)

        if problem is not None:
            rejected_items.append({"position": position, "reason": problem, "item": raw_item.model_dump()})
            continue

        used_keys.add(dictation.make_text_key(raw_item.portuguese))
        good_items.append((position, raw_item))

    reviewed_items = keep_reviewed_items(good_items, rejected_items, budget)
    new_exercises = []

    for position, raw_item in reviewed_items:
        new_exercises.append(Exercise(section="translate", skill_id=skill_ids[position], level=level, topic=topic,
                                      sub_topic=sub_topics[position], prompt_text=raw_item.portuguese.strip(),
                                      expected_answer=raw_item.english.strip(),
                                      accepted_answers=make_accepted_answers(raw_item), model=model_returned,
                                      prompt_version=prompt_version))

    exercise_ids = db.save_exercises(new_exercises, database_path)
    # The log keeps one skill per line; a batch here has several, so the first one is written.
    exercises.log_dropped_exercises(rejected_items, skill_ids[0], prompt_version, model_returned)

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
    # Returns (exercise id, Exercise), the oldest of the stock. A low stock is refilled first; a busy AI matters only
    # when the stock is empty (then the AIError goes up to the page).
    stock = get_stock(level, topic, database_path)

    if len(stock) >= MINIMUM_STOCK:
        return stock[0]

    budget = llm.make_normal_budget()

    if len(stock) > 0:
        budget = llm.make_fail_fast_budget()

    try:
        create_translation_exercises(level, topic or exercises.choose_random_topic(), database_path, budget)
    except llm.AIError:
        if len(stock) == 0:
            raise

    stock = get_stock(level, topic, database_path)

    if len(stock) == 0:
        raise llm.AIInvalidAnswerError("The AI wrote nothing usable this time. Try again.")

    return stock[0]


# ---------- checking my translation ----------

def matches_a_saved_translation(my_answer, exercise):
    for good_answer in [exercise.expected_answer] + exercise.accepted_answers:
        if answers_match(my_answer, good_answer):
            return True

    return False


def get_meaning_problem(grade, exercise):
    if grade.same_meaning:
        return ""

    return grade.meaning_problem.strip() or "The Portuguese sentence means: " + exercise.expected_answer


def ask_ai_for_grade(my_answer, exercise):
    # Returns (grade, placed mistakes, model returned, prompt version). One retry when a quote is not in my answer,
    # as in Writing. All the requests share one budget.
    prompt_text, prompt_version = prompts.build_translation_grade_prompt(my_answer, exercise)
    grade_schema = schemas.make_translation_grade_schema()
    shared_budget = llm.make_normal_budget()
    grade, model_returned = llm.ask(prompt_text, prompt_version, grade_schema, "grade", shared_budget)
    placed_mistakes, not_found, dropped = place_real_mistakes(my_answer, grade)

    if len(not_found) > 0:
        bad_quotes = writing.get_quotes(not_found)
        write_grading_problem("translation_bad_quotes", None, exercise, my_answer, grade, bad_quotes)
        retry_prompt_text = prompts.add_writing_retry_note(prompt_text, bad_quotes)

        try:
            grade, model_returned = llm.ask(retry_prompt_text, prompt_version, grade_schema, "grade", shared_budget)
            placed_mistakes, not_found, dropped = place_real_mistakes(my_answer, grade)
        except llm.AIError as error:
            write_grading_problem("translation_retry_failed", None, exercise, my_answer, grade, str(error))

    # A mistake I cannot show, and nothing else wrong: never call the answer correct by accident.
    if len(not_found) > 0 and len(placed_mistakes) == 0 and grade.same_meaning:
        raise llm.AIInvalidAnswerError("The check was not usable. Nothing was saved. Try again.")

    return grade, writing.fix_the_tags(my_answer, placed_mistakes), model_returned, prompt_version


def place_real_mistakes(my_answer, grade):
    # A "mistake" that is only style is not a mistake here: the natural version already shows the other way to say it.
    real_mistakes, style_tips = writing.split_style_from_mistakes(grade.mistakes)

    return writing.place_mistakes(my_answer, real_mistakes)


def choose_state(tested_skill_id, placed_mistakes, meaning_problem):
    if meaning_problem != "":
        return "wrong"

    for placed_mistake in placed_mistakes:
        if placed_mistake.mistake.skill_id == tested_skill_id:
            return "wrong"

    if len(placed_mistakes) > 0:
        return "almost"

    return "correct"


def make_attempts(exercise, placed_mistakes, meaning_problem, shared_fields):
    attempt_list = []
    tested_skill_is_saved = False

    for placed_mistake in placed_mistakes:
        mistake = placed_mistake.mistake
        source = "detected"

        # One targeted row per answer: a second mistake of the same skill is only detected.
        if mistake.skill_id == exercise.skill_id and not tested_skill_is_saved:
            source = "targeted"
            tested_skill_is_saved = True

        attempt_list.append(Attempt(skill_id=mistake.skill_id, source=source, verdict="wrong",
                                    error_type=mistake.error_type, explanation=writing.make_explanation(mistake),
                                    mistake_text=mistake.mistake_text, correction=mistake.correction,
                                    **shared_fields))

    if meaning_problem != "":
        attempt_list.append(Attempt(skill_id=MEANING_SKILL_ID, source="detected", verdict="wrong",
                                    error_type="vocabulary", explanation=meaning_problem,
                                    mistake_text=shared_fields["your_answer"], correction=exercise.expected_answer,
                                    **shared_fields))

    if meaning_problem == "" and not tested_skill_is_saved:
        attempt_list.insert(0, Attempt(skill_id=exercise.skill_id, source="targeted", verdict="correct",
                                       **shared_fields))

    return attempt_list


def check_translation(exercise_id, exercise, my_answer, submission_id, seconds_taken,
                      database_path=db.DEFAULT_DATABASE_PATH):
    # Code first, then the AI. Saves every row and returns a TranslationResult. An AI error saves nothing.
    my_answer = " ".join(my_answer.split())

    if len(dictation.split_words(my_answer)) == 0:
        raise TranslationAnswerError(NO_ANSWER_MESSAGE)

    if len(my_answer) > MAXIMUM_ANSWER_LENGTH:
        raise TranslationAnswerError(TOO_LONG_MESSAGE)

    if db.is_answer_saved(submission_id, database_path):
        raise db.AnswerAlreadySavedError("this answer is already saved (submission " + submission_id + ")")

    shared_fields = {"submission_id": submission_id, "exercise_id": exercise_id, "section": "translate",
                     "your_answer": my_answer, "seconds_taken": seconds_taken, "graded_by": "code"}
    placed_mistakes = []
    meaning_problem = ""
    natural_version = exercise.expected_answer

    if not matches_a_saved_translation(my_answer, exercise):
        grade, placed_mistakes, model_returned, prompt_version = ask_ai_for_grade(my_answer, exercise)
        meaning_problem = get_meaning_problem(grade, exercise)
        natural_version = grade.natural_version
        shared_fields.update({"graded_by": "ai", "model": model_returned, "prompt_version": prompt_version})

    db.save_attempts(make_attempts(exercise, placed_mistakes, meaning_problem, shared_fields), database_path)

    return TranslationResult(submission_id=submission_id, exercise_id=exercise_id, portuguese=exercise.prompt_text,
                             your_answer=my_answer,
                             state=choose_state(exercise.skill_id, placed_mistakes, meaning_problem),
                             corrected_answer=writing.build_corrected_text(my_answer, placed_mistakes),
                             natural_version=natural_version, meaning_problem=meaning_problem,
                             placed_mistakes=placed_mistakes)
