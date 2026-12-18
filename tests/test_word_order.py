"""Tests for tutor/word_order.py: word order from the reviewed bank sentences (no AI)."""

import random

import pytest

from tutor import db, fix_error, fixed_bank, skills, word_order
from tutor.schemas import Exercise
from tutor.word_order_bank import WORD_ORDER_BANK


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def make_exercise(right_sentence="Do you drink coffee every morning?",
                  accepted_orders=("Every morning do you drink coffee?",)):
    mixed_words = word_order.shuffle_words(right_sentence, list(accepted_orders))

    return Exercise(section="practice", exercise_type="word_order", skill_id="questions_negatives", level="A2",
                    prompt_text=word_order.WORD_SEPARATOR.join(mixed_words), expected_answer=right_sentence,
                    accepted_answers=list(accepted_orders), model=word_order.WORD_ORDER_MODEL)


def save_exercise(database_path, exercise=None):
    if exercise is None:
        exercise = make_exercise()

    return db.save_exercise(exercise, database_path), exercise


def get_attempt_rows(database_path):
    with db.connect(database_path) as connection:
        return connection.execute("SELECT verdict, graded_by, error_type, correction FROM attempts").fetchall()


def get_all_listed_orders():
    # (right sentence, its other natural orders) of the gap-bank sentences and of the written ones.
    listed_orders = list(word_order.OTHER_NATURAL_ORDERS.items())

    for orders_by_sentence in WORD_ORDER_BANK.values():
        listed_orders = listed_orders + list(orders_by_sentence.items())

    return listed_orders


# ---------- the skills ----------

def test_word_order_skills_are_the_category_plus_three():
    word_order_skill_ids = word_order.get_word_order_skill_ids()

    assert "questions_negatives" in word_order_skill_ids
    assert "adjective_position" in word_order_skill_ids
    assert word_order_skill_ids[-3:] == ["too_enough", "phrasal_verbs_separable", "have_something_done"]
    assert len(word_order_skill_ids) == len(set(word_order_skill_ids))

    for skill_id in word_order_skill_ids:
        assert skills.get_skill(skill_id)["active"]


# ---------- the reviewed list ----------

def get_all_right_bank_sentences():
    right_sentences = set()

    for skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        for bank_exercise in fixed_bank.get_bank_exercises(skill_id):
            right_sentences.add(fix_error.make_right_sentence(bank_exercise))

    return right_sentences


def test_no_sentence_written_for_word_order_is_a_gap_bank_sentence():
    # Never a sentence I would remember from Fill the gap (browser test, 2026-12-19).
    right_bank_sentences = get_all_right_bank_sentences()

    for orders_by_sentence in WORD_ORDER_BANK.values():
        for right_sentence in orders_by_sentence:
            assert right_sentence not in right_bank_sentences, right_sentence
            assert right_sentence not in word_order.OTHER_NATURAL_ORDERS, right_sentence


def test_every_other_order_uses_the_same_words_in_another_order():
    for right_sentence, other_orders in get_all_listed_orders():
        for other_order in other_orders:
            assert word_order.has_the_same_words(other_order, right_sentence), other_order
            assert word_order.split_into_clean_words(other_order) != word_order.split_into_clean_words(right_sentence)


def test_every_capital_inside_a_listed_sentence_is_a_known_name():
    for right_sentence, other_orders in get_all_listed_orders():
        words = fix_error.split_into_words(right_sentence)

        for word in words[1:]:
            clean_word = word.strip(word_order.PUNCTUATION_AROUND_WORDS)

            if clean_word[:1].isupper():
                assert clean_word in word_order.WORDS_WITH_A_CAPITAL, clean_word


def test_the_written_sentences_never_use_the_forms_with_two_meanings():
    # "I had my hair cut" = "I had cut my hair", "He drives too fast" = "He drives fast too" (word_order_bank.py).
    for right_sentence in WORD_ORDER_BANK["have_something_done"]:
        clean_words = word_order.split_into_clean_words(right_sentence)

        assert "had" not in clean_words, right_sentence
        assert "has" not in clean_words, right_sentence
        assert "will" not in clean_words, right_sentence

    for right_sentence in WORD_ORDER_BANK["too_enough"]:
        clean_words = word_order.split_into_clean_words(right_sentence)

        assert "not" not in clean_words, right_sentence

        if "too" in clean_words:
            assert "to" in clean_words, right_sentence
            assert "much" not in clean_words and "many" not in clean_words, right_sentence


@pytest.mark.parametrize("level, skill_id", [("B1", "too_enough"), ("B2", "have_something_done")])
def test_practice_gives_a_written_sentence_of_the_skill(database_path, level, skill_id):
    exercise_id, exercise = word_order.get_next_word_order_exercise(level, skill_id, database_path)
    result = word_order.grade_word_order_answer(exercise_id, exercise, exercise.expected_answer, 1, 5.0,
                                                database_path)

    assert exercise.skill_id == skill_id
    assert exercise.expected_answer in WORD_ORDER_BANK[skill_id]
    assert result.state == "correct"
    assert result.graded_by == "code"


# ---------- the mixed words ----------

def test_the_mixed_words_are_never_a_correct_order():
    for right_sentence, other_orders in get_all_listed_orders():
        mixed_words = word_order.shuffle_words(right_sentence, other_orders)
        mixed_text = " ".join(mixed_words)

        assert word_order.has_the_same_words(mixed_text, right_sentence)
        assert word_order.find_matching_order(mixed_text, make_exercise(right_sentence, other_orders)) is None


def test_the_same_sentence_always_gives_the_same_mix():
    first_mix = word_order.shuffle_words("Do you drink coffee every morning?", [])
    second_mix = word_order.shuffle_words("Do you drink coffee every morning?", [])

    assert first_mix == second_mix


def test_the_first_word_is_shown_in_small_letters_but_i_and_names_keep_their_capital():
    assert "do" in word_order.shuffle_words("Do you drink coffee every morning?", [])
    assert "I" in word_order.shuffle_words("In winter I wear warm clothes.", [])
    assert "Portugal" in word_order.shuffle_words("Portugal has beautiful beaches.", [])
    assert "London" in word_order.shuffle_words("We always look for cheap flights to London.", [])


def test_punctuation_is_not_shown_in_the_words():
    mixed_words = word_order.shuffle_words("Can you help me with this form, please?", [])

    assert "form" in mixed_words
    assert "please" in mixed_words


def test_a_question_shows_its_question_mark_and_its_own_instruction():
    exercise = make_exercise()

    assert word_order.make_words_text(exercise).endswith("  ?")
    assert word_order.choose_instruction(exercise) == word_order.QUESTION_INSTRUCTION


def test_a_statement_has_no_question_mark():
    exercise = make_exercise("Portugal has beautiful beaches.", ())

    assert not word_order.make_words_text(exercise).endswith("?")
    assert word_order.choose_instruction(exercise) == word_order.INSTRUCTION


# ---------- grading ----------

def test_the_right_order_is_correct_by_code(database_path):
    exercise_id, exercise = save_exercise(database_path)

    result = word_order.grade_word_order_answer(exercise_id, exercise, "do you drink coffee every morning", 1, 5.0,
                                                database_path)

    assert result.state == "correct"
    assert result.graded_by == "code"
    assert result.corrected_sentence == "Do you drink coffee every morning?"
    assert get_attempt_rows(database_path) == [("correct", "code", None, None)]


def test_another_listed_order_is_correct(database_path):
    exercise_id, exercise = save_exercise(database_path)

    result = word_order.grade_word_order_answer(exercise_id, exercise, "Every morning, do you drink coffee?", 1, 5.0,
                                                database_path)

    assert result.state == "correct"
    assert result.corrected_sentence == "Every morning do you drink coffee?"


def test_the_same_words_in_another_order_are_wrong_by_code(database_path):
    exercise_id, exercise = save_exercise(database_path)

    result = word_order.grade_word_order_answer(exercise_id, exercise, "You do drink coffee every morning?", 1, 5.0,
                                                database_path)

    assert result.state == "wrong"
    assert result.graded_by == "code"
    assert result.why_wrong == word_order.WRONG_ORDER_WHY
    assert result.correction == "Do you drink coffee every morning?"
    assert get_attempt_rows(database_path) == [("wrong", "code", "word_order", "Do you drink coffee every morning?")]


def test_curly_apostrophes_are_read_as_straight_ones(database_path):
    exercise = make_exercise("Our office doesn't open on Saturdays.", ("On Saturdays our office doesn't open.",))
    exercise_id, exercise = save_exercise(database_path, exercise)

    result = word_order.grade_word_order_answer(exercise_id, exercise, "Our office doesn’t open on Saturdays", 1, 5.0,
                                                database_path)

    assert result.state == "correct"


@pytest.mark.parametrize("my_sentence", ["Do you drink coffee morning?", "Do you drink tea every morning?",
                                         "Do you drink coffee every single morning?"])
def test_not_exactly_the_given_words_saves_nothing(database_path, my_sentence):
    # A word missing, a word changed, a word added.
    exercise_id, exercise = save_exercise(database_path)

    result = word_order.grade_word_order_answer(exercise_id, exercise, my_sentence, 1, 5.0, database_path)

    assert result is None
    assert get_attempt_rows(database_path) == []


def test_one_answer_is_never_saved_twice(database_path):
    exercise_id, exercise = save_exercise(database_path)
    submission_id = db.new_submission_id()
    word_order.grade_word_order_answer(exercise_id, exercise, "Do you drink coffee every morning?", 1, 5.0,
                                       database_path, submission_id)

    with pytest.raises(db.AnswerAlreadySavedError):
        word_order.grade_word_order_answer(exercise_id, exercise, "Do you drink coffee every morning?", 1, 5.0,
                                           database_path, submission_id)


# ---------- the exercises in the database ----------

def test_the_bank_sentences_are_saved_once(database_path):
    first_count = word_order.save_missing_word_order_exercises(database_path)
    second_count = word_order.save_missing_word_order_exercises(database_path)

    assert first_count == len(get_all_listed_orders()) - len(word_order.OTHER_NATURAL_ORDERS)
    assert second_count == 0


def test_a_saved_exercise_has_the_right_sentence_and_no_hint_or_trap(database_path):
    word_order.save_missing_word_order_exercises(database_path)
    exercise_id, exercise = word_order.get_next_word_order_exercise("B1", "too_enough", database_path)

    assert exercise.exercise_type == "word_order"
    assert exercise.model == word_order.WORD_ORDER_MODEL
    assert exercise.expected_answer in WORD_ORDER_BANK["too_enough"]
    assert exercise.accepted_answers == WORD_ORDER_BANK["too_enough"][exercise.expected_answer]
    assert exercise.hint is None
    assert exercise.trap is None
    assert not exercise.trap_confirmed


def test_word_order_exercises_are_never_read_as_bank_gap_items(database_path):
    word_order.save_missing_word_order_exercises(database_path)

    for skill_id in ["adjective_position", "questions_negatives"]:
        for bank_exercise in fixed_bank.get_bank_exercises(skill_id):
            assert bank_exercise.exercise_type == "gap"


def save_an_old_gap_bank_copy(database_path):
    # A copy saved before 2026-12-19: "red / I / for / peppers..." (adjective bank item 1).
    right_sentence = "I always buy red peppers for my salad."
    old_copy = Exercise(section="practice", exercise_type="word_order", skill_id="adjective_position", level="A2",
                        prompt_text="red / I / for / peppers / salad / always / buy / my",
                        expected_answer=right_sentence,
                        accepted_answers=word_order.OTHER_NATURAL_ORDERS[right_sentence],
                        model=word_order.WORD_ORDER_MODEL)

    return db.save_exercise(old_copy, database_path)


def test_an_old_gap_bank_copy_is_never_chosen_and_its_skill_is_not_offered(database_path):
    save_an_old_gap_bank_copy(database_path)

    with pytest.raises(word_order.NoWordOrderSentencesError):
        word_order.get_next_word_order_exercise("A2", "adjective_position", database_path)

    # Choosing saved the sentences written for word order: only their skills are offered.
    assert word_order.get_skill_ids_with_sentences(database_path) == ["have_something_done", "too_enough"]


def test_a_skill_with_no_word_order_sentences_raises_a_clear_error(database_path):
    with pytest.raises(word_order.NoWordOrderSentencesError):
        word_order.get_next_word_order_exercise("C1", "inversion", database_path)


def test_any_skill_chooses_a_skill_at_random(database_path):
    chosen_skill_ids = set()

    for seed in range(20):
        exercise_id, exercise = word_order.get_next_word_order_exercise("B2", None, database_path,
                                                                        random.Random(seed))
        chosen_skill_ids.add(exercise.skill_id)

    assert chosen_skill_ids == {"too_enough", "have_something_done"}
