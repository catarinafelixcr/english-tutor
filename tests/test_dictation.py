"""Tests for the dictation comparison (Step 5, part 2). No AI."""

from tutor import dictation


def get_kinds(heard_text, typed_text):
    kinds = []

    for step in dictation.compare_words(heard_text, typed_text):
        kinds.append(step["kind"])

    return kinds


# ---------- words ----------

def test_capital_letters_punctuation_and_curly_apostrophes_are_ignored():
    assert dictation.split_words("It’s 5 o'clock, John!") == ["it's", "5", "o'clock", "john"]
    assert dictation.split_original_words("It’s 5 o'clock, John!") == ["It's", "5", "o'clock", "John"]
    assert dictation.compute_score("Hello, John. How are you?", "hello john how are you") == 100


def test_words_with_accents_stay_whole():
    assert dictation.split_words("Você não está no café?") == ["você", "não", "está", "no", "café"]


def test_a_perfect_dictation_is_correct():
    score = dictation.compute_score("I missed the bus this morning.", "I missed the bus this morning")

    assert score == 100
    assert dictation.choose_verdict(score) == "correct"


# ---------- the comparison ----------

def test_a_wrong_word_is_paired_with_the_word_i_heard():
    comparison = dictation.compare_words("I missed the bus", "I mist the bus")

    assert comparison[1] == {"kind": "wrong", "heard": "missed", "typed": "mist"}
    assert dictation.compare_words("Hello John", "hello Jon")[1] == {"kind": "wrong", "heard": "John", "typed": "Jon"}
    assert get_kinds("I missed the bus", "I mist the bus") == ["right", "wrong", "right", "right"]


def test_a_missing_word_and_an_extra_word_are_found():
    assert get_kinds("She is very tired today", "She is tired today") == ["right", "right", "missing", "right",
                                                                           "right"]
    assert get_kinds("She is tired", "She is so tired") == ["right", "right", "extra", "right"]


def test_two_heard_words_typed_as_one_give_a_wrong_and_a_missing_word():
    assert get_kinds("I want to go", "I wanna go") == ["right", "wrong", "missing", "right"]


# ---------- score and verdict ----------

def test_one_wrong_word_in_ten_is_partial_and_three_are_wrong():
    heard_text = "We are going to visit our friends in Porto next week"
    one_mistake = "We are going to visit our friend in Porto next week"
    three_mistakes = "We are going to visits are friend in Porto next weak"

    assert dictation.compute_score(heard_text, one_mistake) == 91
    assert dictation.choose_verdict(dictation.compute_score(heard_text, one_mistake)) == "partial"
    assert dictation.choose_verdict(dictation.compute_score(heard_text, three_mistakes)) == "wrong"


def test_extra_words_lower_the_score_so_typing_more_never_helps():
    assert dictation.compute_score("I like tea", "I like tea and coffee and milk") == 43


def test_an_empty_answer_scores_zero():
    assert dictation.compute_score("I like tea", "") == 0
    assert dictation.compute_score("", "") == 0


def test_the_verdict_limits_are_100_and_80():
    assert dictation.choose_verdict(100) == "correct"
    assert dictation.choose_verdict(80) == "partial"
    assert dictation.choose_verdict(79) == "wrong"


# ---------- missed words and the marks ----------

def test_the_missed_words_are_the_wrong_and_missing_ones_once_each():
    assert dictation.get_missed_words("the cat and the dog", "a cat and dog") == ["the"]
    assert dictation.get_missed_words("I bought bread yesterday", "I bot bread") == ["bought", "yesterday"]


def test_the_marks_use_red_only_for_my_words_and_green_only_for_the_right_ones():
    markdown = dictation.make_comparison_markdown("I missed the bus", "I mist bus today")

    assert markdown == "I :red[~~mist~~] :green[**missed the**] bus :red[~~today~~]"


def test_the_missed_words_keep_their_capital_letters_except_the_first_word():
    assert dictation.get_missed_words("My friend and I left on Friday", "") == ["my", "friend", "and", "I", "left",
                                                                                "on", "Friday"]
    assert dictation.get_missed_words("I'm late", "late") == ["I'm"]


def test_mistakes_side_by_side_make_one_mark():
    marked_text = dictation.make_comparison_markdown("My tooth hurts today", "Can you help today")

    assert marked_text == ":red[~~Can you help~~] :green[**My tooth hurts**] today"
