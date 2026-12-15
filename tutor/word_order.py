"""Word order, part 3 of the plan (2026-12-13, docs/review/2026-12-10-plan-two-exercise-types.md): no AI.

I see the words of a sentence in a mixed order and type the sentence:
    I see:     "coffee / every / do / you / morning / drink  ?"
    I type:    "Do you drink coffee every morning?"

The sentences are the right sentences of two reviewed banks (adjective_position, questions_negatives). Many sentences
have a second natural order ("In winter I wear warm clothes" = "I wear warm clothes in winter"), so ONLY the sentences
in OTHER_NATURAL_ORDERS are used, each with every other natural order written by hand. A sentence with too many
natural orders is simply not in the list ("when in doubt, drop").

Two more skills have their own sentences, written only for word order: tutor/word_order_bank.py (2026-12-15).

Grading, all in code:
    the same words in the right order or in another listed order → correct
    the same words in another order → wrong (with the right sentence)
    not exactly the given words → nothing is saved, "Use all the words, and only these" (my plan, question 3)
"""

import random

from tutor import db, fix_error, fixed_bank, grading, skills
from tutor.schemas import Attempt, Exercise
from tutor.word_order_bank import WORD_ORDER_BANK

# The model of every word-order exercise. Not fixed_bank.BANK_MODEL: a word-order exercise is never a gap item.
WORD_ORDER_MODEL = "word_order_from_bank"

# Skills that can be practised as word order (PLAN.md, Step 2): the word_order category plus three more.
EXTRA_WORD_ORDER_SKILL_IDS = ["too_enough", "phrasal_verbs_separable", "have_something_done"]

# Punctuation is not part of a word: "morning?" = "morning", "form," = "form".
PUNCTUATION_AROUND_WORDS = ".,?!:;"

# Words that keep their capital letter in the mixed words: "I" and names. Every other word is shown in small letters,
# so the capital letter never gives the first word away. A test checks every capital inside a listed sentence is here.
WORDS_WITH_A_CAPITAL = {"I", "Italian", "London", "Portugal", "Brazilian", "Friday", "Sundays", "Saturdays"}

WORD_SEPARATOR = " / "

INSTRUCTION = "Put the words in the right order and write the sentence."

QUESTION_INSTRUCTION = "Put the words in the right order and write the question."

NOT_THE_SAME_WORDS_MESSAGE = "Use all the words, and only these. Nothing was saved."

WRONG_ORDER_WHY = "The words are right, but they are not in the right order."

NO_SENTENCES_MESSAGE = ("There are no word-order sentences left for these choices. Choose another skill or level, "
                        "or Fill the gap.")

# Reviewed by Claude on 2026-12-13 (and by one reviewer subagent): every natural order of each sentence. The key is
# the bank's right sentence, word for word; a changed bank item is no longer found, so it is never used unchecked.
OTHER_NATURAL_ORDERS = {
    # adjective_position
    "I always buy red peppers for my salad.": ["For my salad I always buy red peppers."],
    "We drink cold water when it is very hot.": ["When it is very hot we drink cold water."],
    "My father loves Italian food.": [],
    "In winter I wear warm clothes.": ["I wear warm clothes in winter."],
    "She prefers white wine with fish.": ["With fish she prefers white wine."],
    "The supermarket sells fresh bread every morning.": ["Every morning the supermarket sells fresh bread."],
    "I can't sleep because my neighbours play loud music.": ["Because my neighbours play loud music I can't sleep."],
    "My team writes short emails to save time.": ["To save time my team writes short emails."],
    "He drinks green tea every afternoon.": ["Every afternoon he drinks green tea."],
    "We always look for cheap flights to London.": [],
    "Do you like spicy food?": [],
    "For long walks you need comfortable shoes.": ["You need comfortable shoes for long walks."],
    "I don't like long meetings on Friday afternoons.": ["On Friday afternoons I don't like long meetings."],
    "The model needs clean data to work well.": ["To work well the model needs clean data."],
    "She listens to Brazilian music when she cooks.": ["When she cooks she listens to Brazilian music."],
    "We work with friendly colleagues.": [],
    "I never answer important emails on my phone.": ["On my phone I never answer important emails."],
    "My grandmother makes delicious cakes.": [],
    "Portugal has beautiful beaches.": [],
    "At the market they sell local fruit.": ["They sell local fruit at the market."],
    "I prefer strong coffee in the morning.": ["In the morning I prefer strong coffee."],
    "The company is looking for creative people.": [],
    "We had sunny weather all week.": ["All week we had sunny weather."],
    "My son reads funny books before bed.": ["Before bed my son reads funny books."],
    "Big cities have busy streets.": [],
    # questions_negatives
    "Do you drink coffee every morning?": ["Every morning do you drink coffee?"],
    "What does she usually eat for lunch?": ["For lunch what does she usually eat?",
                                             "Usually what does she eat for lunch?"],
    "Does the shop open on Sundays?": ["On Sundays does the shop open?"],
    "How many hours does your team work every week?": ["Every week how many hours does your team work?"],
    "Where do your parents spend every summer?": [],
    "How often does your brother go to the gym?": [],
    "Does your manager check the reports every Friday?": ["Every Friday does your manager check the reports?"],
    "When does the museum close on weekdays?": ["On weekdays when does the museum close?"],
    "How do your children get to school every morning?": ["Every morning how do your children get to school?"],
    "What time did the meeting start yesterday?": ["Yesterday what time did the meeting start?"],
    "Did you see the email from the client yesterday?": ["Yesterday did you see the email from the client?"],
    "What did you have for dinner yesterday?": ["Yesterday what did you have for dinner?",
                                                "What did you have yesterday for dinner?"],
    "How long did the flight take last Friday?": ["Last Friday how long did the flight take?"],
    "Our office doesn't open on Saturdays.": ["On Saturdays our office doesn't open."],
    "She didn't come to the meeting yesterday.": ["Yesterday she didn't come to the meeting."],
    "The client didn't answer my email last week.": ["Last week the client didn't answer my email."],
    "Where is he from?": [],
    "Can you help me with this form, please?": ["Please can you help me with this form?",
                                                "Can you please help me with this form?"],
}


class NoWordOrderSentencesError(Exception):
    """No unanswered word-order exercise for the chosen level and skill. Word order never asks the AI (part 3)."""


def get_word_order_skill_ids():
    # The active skills of the word_order category, then the three extra skills (PLAN.md, Step 2).
    word_order_skill_ids = []

    for skill in skills.SKILLS:
        if skill["category"] == "word_order" and skill["active"]:
            word_order_skill_ids.append(skill["id"])

    for skill_id in EXTRA_WORD_ORDER_SKILL_IDS:
        word_order_skill_ids.append(skill_id)

    return word_order_skill_ids


def split_into_clean_words(sentence_text):
    # "Can you help me with this form, please?" → ["can", "you", "help", "me", "with", "this", "form", "please"]
    words = fix_error.split_into_words(sentence_text)
    clean_words = []

    for word in words:
        clean_word = word.strip(PUNCTUATION_AROUND_WORDS).lower()

        if clean_word != "":
            clean_words.append(clean_word)

    return clean_words


def has_the_same_words(my_sentence, right_sentence):
    # The same words, each as many times, in any order.
    return sorted(split_into_clean_words(my_sentence)) == sorted(split_into_clean_words(right_sentence))


def find_matching_order(my_sentence, exercise):
    # The right sentence or the accepted order my words follow, or None.
    my_words = split_into_clean_words(my_sentence)

    for correct_sentence in [exercise.expected_answer] + exercise.accepted_answers:
        if my_words == split_into_clean_words(correct_sentence):
            return correct_sentence

    return None


def is_a_question(exercise):
    return exercise.expected_answer.strip().endswith("?")


def show_word(word, word_position):
    # "I" and names keep their capital letter; every other word is shown in small letters.
    clean_word = word.strip(PUNCTUATION_AROUND_WORDS)

    if clean_word in WORDS_WITH_A_CAPITAL:
        return clean_word

    if word_position > 0 and clean_word[:1].isupper():
        return clean_word

    return clean_word.lower()


def shuffle_words(right_sentence, accepted_orders):
    # The same sentence always gives the same mixed order (the seed is the sentence), and the mix is never a
    # correct order. Returns the mixed words as they are shown.
    words = fix_error.split_into_words(right_sentence)
    shown_words = []

    for word_position, word in enumerate(words):
        shown_words.append(show_word(word, word_position))

    random_generator = random.Random(right_sentence)
    correct_word_lists = []

    for correct_sentence in [right_sentence] + accepted_orders:
        correct_word_lists.append(split_into_clean_words(correct_sentence))

    mixed_words = list(shown_words)

    while split_into_clean_words(" ".join(mixed_words)) in correct_word_lists:
        random_generator.shuffle(mixed_words)

    return mixed_words


def make_words_text(exercise):
    # What I see: "coffee / every / do / you / morning / drink  ?" (the question mark says it is a question).
    if is_a_question(exercise):
        return exercise.prompt_text + "  ?"

    return exercise.prompt_text


def choose_instruction(exercise):
    if is_a_question(exercise):
        return QUESTION_INSTRUCTION

    return INSTRUCTION


def make_word_order_exercise(bank_exercise):
    # A new exercise from a bank item: the right sentence is the expected answer, the mixed words are the prompt.
    right_sentence = fix_error.make_right_sentence(bank_exercise)
    accepted_orders = OTHER_NATURAL_ORDERS[right_sentence]
    mixed_words = shuffle_words(right_sentence, accepted_orders)
    word_order_exercise = bank_exercise.model_copy()
    word_order_exercise.exercise_type = "word_order"
    word_order_exercise.prompt_text = WORD_SEPARATOR.join(mixed_words)
    word_order_exercise.expected_answer = right_sentence
    word_order_exercise.accepted_answers = list(accepted_orders)
    word_order_exercise.hint = None
    word_order_exercise.trap_confirmed = False
    word_order_exercise.trap = None
    word_order_exercise.trap_why = None
    word_order_exercise.model = WORD_ORDER_MODEL
    word_order_exercise.created_at = None

    return word_order_exercise


def get_bank_sources():
    # The bank items of the word-order skills whose right sentence is in the reviewed list.
    sources = []

    for skill_id in get_word_order_skill_ids():
        if skill_id not in fixed_bank.FIXED_BANK_SKILL_IDS:
            continue

        for bank_exercise in fixed_bank.get_bank_exercises(skill_id):
            if fix_error.make_right_sentence(bank_exercise) in OTHER_NATURAL_ORDERS:
                sources.append(bank_exercise)

    return sources


def make_written_exercises():
    # One exercise per sentence of tutor/word_order_bank.py (sentences written only for word order).
    written_exercises = []

    for skill_id, orders_by_sentence in WORD_ORDER_BANK.items():
        skill_level = skills.get_skill(skill_id)["level"]

        for right_sentence, accepted_orders in orders_by_sentence.items():
            mixed_words = shuffle_words(right_sentence, accepted_orders)
            written_exercises.append(Exercise(section="practice", exercise_type="word_order", skill_id=skill_id,
                                              level=skill_level, prompt_text=WORD_SEPARATOR.join(mixed_words),
                                              expected_answer=right_sentence, accepted_answers=list(accepted_orders),
                                              model=WORD_ORDER_MODEL))

    return written_exercises


def make_all_word_order_exercises():
    # The copies of the gap bank items, then the sentences written only for word order.
    word_order_exercises = []

    for bank_exercise in get_bank_sources():
        word_order_exercises.append(make_word_order_exercise(bank_exercise))

    return word_order_exercises + make_written_exercises()


def get_saved_keys(database_path):
    # (skill id, right sentence) of every word-order exercise already saved, so one is never saved twice.
    query = "SELECT skill_id, expected_answer FROM exercises WHERE exercise_type = 'word_order' AND model = ?"

    with db.connect(database_path) as connection:
        saved_rows = connection.execute(query, (WORD_ORDER_MODEL,)).fetchall()

    saved_keys = set()

    for skill_id, expected_answer in saved_rows:
        saved_keys.add((skill_id, expected_answer))

    return saved_keys


def save_missing_word_order_exercises(database_path=db.DEFAULT_DATABASE_PATH):
    # Safe to run many times. Returns the number of new exercises.
    saved_keys = get_saved_keys(database_path)
    new_exercise_count = 0

    for word_order_exercise in make_all_word_order_exercises():
        exercise_key = (word_order_exercise.skill_id, word_order_exercise.expected_answer)

        if exercise_key in saved_keys:
            continue

        db.save_exercise(word_order_exercise, database_path)
        saved_keys.add(exercise_key)
        new_exercise_count = new_exercise_count + 1

    return new_exercise_count


def get_next_word_order_exercise(level, skill_id=None, database_path=db.DEFAULT_DATABASE_PATH,
                                 random_generator=random):
    # Returns (exercise id, Exercise), like fix_error.get_next_fix_error_exercise(). The topic is not used.
    save_missing_word_order_exercises(database_path)
    candidates = []

    for candidate_level in fix_error.get_levels_up_to(level):
        candidates = candidates + db.get_unanswered_exercises("word_order", candidate_level, skill_id,
                                                              database_path=database_path)

    if not candidates:
        raise NoWordOrderSentencesError(NO_SENTENCES_MESSAGE)

    return fix_error.choose_one_skill_at_random(candidates, random_generator)


def make_wrong_order_explanation(my_sentence, right_sentence):
    return "You wrote: " + my_sentence + "\nWhy: " + WRONG_ORDER_WHY + " The right sentence: " + right_sentence


def grade_word_order_answer(exercise_id, exercise, my_sentence, help_level, seconds_taken,
                            database_path=db.DEFAULT_DATABASE_PATH, submission_id=None, try_number=1,
                            first_submission_id=None):
    # Returns a GapResult (the page draws it like a gap result), or None when I did not use exactly the given words:
    # then NOTHING is saved. No AI request in any case.
    if not has_the_same_words(my_sentence, exercise.expected_answer):
        return None

    if submission_id is None:
        submission_id = db.new_submission_id()

    if db.is_answer_saved(submission_id, database_path):
        raise db.AnswerAlreadySavedError("this answer is already saved (submission " + submission_id + ")")

    answer_facts = grading.make_answer_facts(exercise, help_level, seconds_taken, try_number, first_submission_id)
    my_clean_sentence = grading.clean_answer(my_sentence)
    matching_order = find_matching_order(my_sentence, exercise)

    if matching_order is not None:
        attempt = grading.make_code_attempt(submission_id, exercise_id, exercise, my_sentence, answer_facts)
        db.save_attempts([attempt], database_path)

        return grading.GapResult(submission_id=submission_id, state="correct", graded_by="code",
                                 your_answer=my_sentence, corrected_sentence=matching_order)

    right_sentence = exercise.expected_answer
    explanation = make_wrong_order_explanation(my_clean_sentence, right_sentence)
    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section=exercise.section,
                      skill_id=exercise.skill_id, source="targeted", your_answer=my_sentence, verdict="wrong",
                      error_type="word_order", explanation=explanation, mistake_text=my_clean_sentence,
                      correction=right_sentence, graded_by="code", **answer_facts)
    db.save_attempts([attempt], database_path)

    return grading.GapResult(submission_id=submission_id, state="wrong", graded_by="code", your_answer=my_sentence,
                             corrected_sentence=right_sentence, mistake_text=my_clean_sentence,
                             correction=right_sentence, why_wrong=WRONG_ORDER_WHY)
