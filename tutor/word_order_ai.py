"""Word order made by the AI, part 4 of docs/review/2026-12-10-plan-two-exercise-types.md (2026-12-14).

One request writes 5 sentences on ONE skill (the code chooses the skill, the topic and the 5 situations), each with
every other natural order of its words. Then, like the gap batches:
    1. the code checks each sentence alone (length, one clause, the other orders use the same words, not used before);
    2. the blind solver sees ONLY the mixed words and writes every natural sentence it can make with them. A natural
       sentence that is not in the item's orders = an order the AI forgot: the item is dropped ("when in doubt,
       drop"), because the code grades every order it does not know as wrong;
    3. the good items are saved as word-order exercises, graded by code like the bank sentences (tutor/word_order.py).

A skill gets AI sentences in Practice only when it is in GEMINI_WORD_ORDER_SKILL_IDS: a skill joins after an
experiment with a blind check (scripts/word_order_experiment.py) gives under 30% bad (the rule of the paused skills).
"""

import random

from tutor import blind_solve, db, exercises, fix_error, llm, prompts, schemas, skills, word_order
from tutor.schemas import Exercise

# Skills whose word-order sentences may come from the AI in Practice (see the module text). The experiment of
# 2026-12-14 (three rounds, blind, docs/review/2026-12-14-session.md), kept items: indirect_questions 1 bad of 12,
# adverb_position 0 bad of 7 with the code check of movable words, phrasal_verbs_separable 4 of 16 in all and 0 of 5
# in round 3 (with the check of movable clauses). Not yet: have_something_done 3 of 7 (place phrases that move),
# too_enough 10 of 15 (odd meanings). Under 30% bad is the rule. Since 2026-12-15 these two use hand-written sentences
# (tutor/word_order_bank.py).
GEMINI_WORD_ORDER_SKILL_IDS = ["indirect_questions", "adverb_position", "phrasal_verbs_separable"]

MINIMUM_WORD_COUNT = 5

MAXIMUM_WORD_COUNT = 14

# A sentence with one of these is not one simple sentence, or its mixed words would be confusing.
FORBIDDEN_CHARACTERS = [":", ";", "—", "–", "\"", "“", "”", "___", "(", ")"]

SENTENCE_ENDINGS = (".", "?")

# Experiment of 2026-12-14, round 1: time phrases ("now", "this morning", "on Sunday") can move to the start of
# almost any sentence, and Gemini kept writing them although the prompt said no. The code refuses them, and the
# other words that move the same way ("please", "sometimes", "usually").
MOVABLE_WORDS = {"please", "now", "today", "tonight", "tomorrow", "yesterday", "morning", "mornings", "afternoon",
                 "afternoons", "evening", "evenings", "night", "nights", "week", "weeks", "weekend", "weekends",
                 "month", "months", "year", "years", "monday", "tuesday", "wednesday", "thursday", "friday",
                 "saturday", "sunday", "mondays", "tuesdays", "wednesdays", "thursdays", "fridays", "saturdays",
                 "sundays", "noon", "midnight", "lunch", "breakfast", "dinner", "later", "soon", "recently", "lately",
                 "currently", "immediately", "sometimes", "usually", "occasionally"}

# Round 2: a clause or phrase that starts with one of these can move to the start ("I switch it on before I start" =
# "Before I start, I switch it on"). Not "when" or "if": indirect questions need them ("Nobody knows when it ends").
MOVABLE_PHRASE_STARTERS = {"because", "before", "after", "without", "during", "while", "until", "unless", "although",
                           "since", "though"}

# Skills that never get AI word-order sentences. inversion: almost every inverted sentence has a normal order with
# the same words ("Hardly had the meeting started" = "The meeting had hardly started"), 7 of 8 bad in round 1.
EXCLUDED_SKILL_IDS = ["inversion"]


# ---------- the code checks ----------

def make_words_key(sentence_text):
    # The words in order, small letters, no punctuation: two sentences with the same key are the same order.
    return " ".join(word_order.split_into_clean_words(sentence_text))


def find_sentence_problem(sentence_text):
    # The reason the sentence cannot be used, or None.
    cleaned_sentence = sentence_text.strip()

    if not cleaned_sentence.endswith(SENTENCE_ENDINGS):
        return "the sentence does not end with a full stop or a question mark"

    for forbidden_character in FORBIDDEN_CHARACTERS:
        if forbidden_character in cleaned_sentence:
            return "the sentence contains " + forbidden_character

    for character in cleaned_sentence:
        if character.isdigit():
            return "the sentence contains a number"

    clean_words = word_order.split_into_clean_words(cleaned_sentence)

    for clean_word in clean_words:
        if clean_word in MOVABLE_WORDS:
            return "the sentence has a word that can move to the start or the end: " + clean_word

        if clean_word in MOVABLE_PHRASE_STARTERS:
            return "the sentence has a phrase that can move to the start: " + clean_word

    word_count = len(clean_words)

    if word_count < MINIMUM_WORD_COUNT or word_count > MAXIMUM_WORD_COUNT:
        return "the sentence has " + str(word_count) + " words"

    return None


def find_other_order_problem(other_order, sentence_text, keys_seen):
    if not word_order.has_the_same_words(other_order, sentence_text):
        return "an other order does not use the same words: " + other_order

    if make_words_key(other_order) in keys_seen:
        return "an other order repeats an order: " + other_order

    if other_order.strip().endswith("?") != sentence_text.strip().endswith("?"):
        return "an other order changes a question into a statement (or back): " + other_order

    return None


def find_item_problem(raw_item, used_keys):
    # used_keys: the words keys of the sentences already saved for the skill, and of the batch so far.
    sentence_problem = find_sentence_problem(raw_item.sentence)

    if sentence_problem is not None:
        return sentence_problem

    sentence_key = make_words_key(raw_item.sentence)

    if sentence_key in used_keys:
        return "the sentence was already used"

    keys_seen = {sentence_key}

    for other_order in raw_item.other_orders:
        other_order_problem = find_other_order_problem(other_order, raw_item.sentence, keys_seen)

        if other_order_problem is not None:
            return other_order_problem

        keys_seen.add(make_words_key(other_order))

    return None


def get_used_keys(skill_id, database_path):
    # The words keys of every word-order sentence already saved for the skill (bank or AI, answered or not).
    query = "SELECT expected_answer FROM exercises WHERE exercise_type = 'word_order' AND skill_id = ?"

    with db.connect(database_path) as connection:
        saved_rows = connection.execute(query, (skill_id,)).fetchall()

    used_keys = set()

    for (expected_answer,) in saved_rows:
        used_keys.add(make_words_key(expected_answer))

    return used_keys


def get_recent_sentences(skill_id, database_path):
    query = ("SELECT expected_answer FROM exercises WHERE exercise_type = 'word_order' AND skill_id = ? "
             "ORDER BY id DESC LIMIT ?")

    with db.connect(database_path) as connection:
        saved_rows = connection.execute(query, (skill_id, exercises.SENTENCES_TO_AVOID_IN_PROMPT)).fetchall()

    recent_sentences = []

    for (expected_answer,) in saved_rows:
        recent_sentences.append(expected_answer)

    return recent_sentences


def split_valid_items(raw_items, used_keys):
    # Returns (valid items as (position, raw item), rejected items as dicts for the dropped log).
    valid_items = []
    rejected_items = []
    batch_keys = set(used_keys)

    for position, raw_item in enumerate(raw_items):
        item_problem = find_item_problem(raw_item, batch_keys)

        if item_problem is not None:
            rejected_items.append({"position": position, "reason": item_problem, "item": raw_item.model_dump()})
            continue

        batch_keys.add(make_words_key(raw_item.sentence))
        valid_items.append((position, raw_item))

    return valid_items, rejected_items


# ---------- the blind solver ----------

def make_shown_words(raw_item):
    # Exactly what the learner will see: the mixed words, and "?" for a question.
    mixed_words = word_order.shuffle_words(raw_item.sentence, raw_item.other_orders)
    shown_words = word_order.WORD_SEPARATOR.join(mixed_words)

    if raw_item.sentence.strip().endswith("?"):
        return shown_words + "  ?"

    return shown_words


def find_unlisted_orders(raw_item, natural_sentences):
    # The solver's natural sentences that use the same words in an order the item does not list.
    listed_keys = {make_words_key(raw_item.sentence)}

    for other_order in raw_item.other_orders:
        listed_keys.add(make_words_key(other_order))

    unlisted_orders = []

    for natural_sentence in natural_sentences:
        # A sentence with other words is a solver mistake, not a second order of these words.
        if not word_order.has_the_same_words(natural_sentence, raw_item.sentence):
            continue

        if make_words_key(natural_sentence) not in listed_keys:
            unlisted_orders.append(natural_sentence)

    return unlisted_orders


def ask_word_order_solver(raw_items, budget):
    # One request for the whole batch. Returns the natural sentences of each item, in the same order.
    word_lists = []

    for raw_item in raw_items:
        word_lists.append(make_shown_words(raw_item))

    prompt_text, prompt_version = prompts.build_word_order_solve_prompt(word_lists)
    schema = schemas.make_blind_solve_all_schema(len(raw_items))
    solved_batch, model_returned = llm.ask(prompt_text, prompt_version, schema, "solve", budget)
    natural_sentences_by_item = []

    for solved_answer in blind_solve.put_in_number_order(solved_batch.answers):
        natural_sentences_by_item.append(solved_answer.natural_answers)

    return natural_sentences_by_item


def drop_items_with_unlisted_orders(valid_items, rejected_items, budget):
    # No valid item = no request. An AI error goes up: then NOTHING of the batch is saved (never an unchecked batch).
    if len(valid_items) == 0:
        return valid_items

    raw_items = []

    for position, raw_item in valid_items:
        raw_items.append(raw_item)

    natural_sentences_by_item = ask_word_order_solver(raw_items, budget)
    kept_items = []

    for item_number, (position, raw_item) in enumerate(valid_items):
        unlisted_orders = find_unlisted_orders(raw_item, natural_sentences_by_item[item_number])

        if len(unlisted_orders) > 0:
            reason = "the blind solver found another natural order: " + " | ".join(unlisted_orders)
            rejected_items.append({"position": position, "reason": reason, "item": raw_item.model_dump()})
            continue

        kept_items.append((position, raw_item))

    return kept_items


# ---------- one batch ----------

def make_exercise(raw_item, skill_id, level, topic, sub_topic, model_returned, prompt_version):
    mixed_words = word_order.shuffle_words(raw_item.sentence, raw_item.other_orders)

    return Exercise(section="practice", exercise_type="word_order", skill_id=skill_id, level=level, topic=topic,
                    sub_topic=sub_topic, prompt_text=word_order.WORD_SEPARATOR.join(mixed_words),
                    expected_answer=raw_item.sentence.strip(), accepted_answers=list(raw_item.other_orders),
                    model=model_returned, prompt_version=prompt_version)


def create_word_order_exercises(skill_id, level, topic, database_path=db.DEFAULT_DATABASE_PATH, budget=None):
    # ONE request for the sentences + ONE for the blind solver. Saves the good items and logs the dropped ones.
    # Returns (saved exercises as (Exercise, id), rejected items, items dropped by the solver as (position, raw item)).
    # Raises an llm.AIError if a request fails.
    skill = skills.get_skill(skill_id)
    sub_topics = random.sample(exercises.TOPICS[topic], exercises.BATCH_SIZE)
    prompt_text, prompt_version = prompts.build_word_order_batch_prompt(level, topic, sub_topics, skill,
                                                                        get_recent_sentences(skill_id, database_path))
    batch, model_returned = llm.ask(prompt_text, prompt_version, schemas.WordOrderBatch, "create", budget)

    raw_items = batch.sentences[:exercises.BATCH_SIZE]
    valid_items, rejected_items = split_valid_items(raw_items, get_used_keys(skill_id, database_path))
    rejected_before_solver = len(rejected_items)

    try:
        kept_items = drop_items_with_unlisted_orders(valid_items, rejected_items, budget)
    except llm.AIError:
        exercises.log_dropped_exercises(rejected_items, skill_id, prompt_version, model_returned)
        raise

    exercises.log_dropped_exercises(rejected_items, skill_id, prompt_version, model_returned)
    saved_exercises = []

    for position, raw_item in kept_items:
        exercise = make_exercise(raw_item, skill_id, level, topic, sub_topics[position], model_returned,
                                 prompt_version)
        saved_exercises.append((exercise, db.save_exercise(exercise, database_path)))

    return saved_exercises, rejected_items[rejected_before_solver:], rejected_items[:rejected_before_solver]


# ---------- Practice: the next exercise, with a refill for the AI skills ----------

def count_stock(level, skill_id, database_path):
    stock_count = 0

    for candidate_level in fix_error.get_levels_up_to(level):
        stock_count = stock_count + len(db.get_unanswered_exercises("word_order", candidate_level, skill_id,
                                                                    database_path=database_path))

    return stock_count


def get_enabled_skill_ids(level):
    levels_up_to = fix_error.get_levels_up_to(level)
    enabled_skill_ids = []

    for skill_id in GEMINI_WORD_ORDER_SKILL_IDS:
        if skills.get_skill(skill_id)["level"] in levels_up_to:
            enabled_skill_ids.append(skill_id)

    return enabled_skill_ids


def get_offered_skill_ids(database_path=db.DEFAULT_DATABASE_PATH):
    # The skills the Practice selector shows for word order: the ones with sentences, and the AI skills (refilled).
    word_order.save_missing_word_order_exercises(database_path)
    offered_skill_ids = db.get_skill_ids_by_type("word_order", database_path)

    for skill_id in GEMINI_WORD_ORDER_SKILL_IDS:
        if skill_id not in offered_skill_ids:
            offered_skill_ids.append(skill_id)

    return offered_skill_ids


def choose_skill_for_any_skill(level, database_path, random_generator):
    # A skill at random among the skills with sentences ready and the AI skills of my level (they can be refilled).
    skill_ids = set(get_enabled_skill_ids(level))

    for skill_id in word_order.get_word_order_skill_ids():
        if count_stock(level, skill_id, database_path) > 0:
            skill_ids.add(skill_id)

    if len(skill_ids) == 0:
        return None

    return random_generator.choice(sorted(skill_ids))


def refill_if_needed(level, skill_id, database_path):
    # Only an AI skill, and only when its stock is low. With sentences still in the stock, a busy AI is ignored.
    if skill_id not in get_enabled_skill_ids(level):
        return

    stock_count = count_stock(level, skill_id, database_path)

    if stock_count >= exercises.MINIMUM_STOCK:
        return

    # An empty stock is worth the normal retries; with sentences left, a busy AI stops at once.
    if stock_count == 0:
        budget = llm.make_normal_budget()
    else:
        budget = llm.make_fail_fast_budget()

    skill_level = skills.get_skill(skill_id)["level"]

    try:
        create_word_order_exercises(skill_id, skill_level, exercises.choose_random_topic(), database_path, budget)
    except llm.AIError:
        if stock_count == 0:
            raise


def get_next_word_order_exercise(level, skill_id=None, database_path=db.DEFAULT_DATABASE_PATH,
                                 random_generator=random):
    # Returns (exercise id, Exercise). The bank sentences first go into the database (no AI).
    word_order.save_missing_word_order_exercises(database_path)

    if skill_id is not None:
        refill_if_needed(level, skill_id, database_path)

        return word_order.get_next_word_order_exercise(level, skill_id, database_path, random_generator)

    skill_id = choose_skill_for_any_skill(level, database_path, random_generator)

    if skill_id is None:
        raise word_order.NoWordOrderSentencesError(word_order.NO_SENTENCES_MESSAGE)

    # With "any skill", a busy AI never stops me while another skill has sentences ready.
    try:
        refill_if_needed(level, skill_id, database_path)
    except llm.AIError:
        ready_count = count_stock(level, None, database_path)

        if ready_count == 0:
            raise

        skill_id = None

    return word_order.get_next_word_order_exercise(level, skill_id, database_path, random_generator)
