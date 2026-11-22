"""Tests for "try again" mode (tutor/tries.py): when the tries end, the messages and repeated answers. No database."""

import pytest

from tutor import tries

# ---------- when the exercise is finished ----------

@pytest.mark.parametrize("result_state", ["correct", "almost"])
def test_a_right_answer_ends_the_exercise_at_the_first_try(result_state):
    assert tries.exercise_is_finished(True, result_state, 1, 1) is True


@pytest.mark.parametrize("result_state", ["wrong", "partial"])
def test_a_wrong_or_partial_first_try_gives_another_try(result_state):
    assert tries.exercise_is_finished(True, result_state, 1, 1) is False


def test_the_second_wrong_try_still_gives_another_try():
    assert tries.exercise_is_finished(True, "wrong", 2, 1) is False


def test_the_third_try_is_the_last_one():
    assert tries.exercise_is_finished(True, "wrong", 3, 1) is True
    assert tries.exercise_is_finished(True, "partial", 3, 1) is True


def test_with_the_mode_off_every_answer_ends_the_exercise():
    assert tries.exercise_is_finished(False, "wrong", 1, 1) is True


def test_an_answer_typed_after_the_answer_was_shown_ends_the_exercise():
    # My rule: "show the answer" ends the tries, even when the typed answer is still wrong.
    assert tries.exercise_is_finished(True, "wrong", 1, 4) is True
    assert tries.exercise_is_finished(True, "wrong", 2, 4) is True


@pytest.mark.parametrize("help_level", [2, 3])
def test_the_hint_and_the_rule_do_not_end_the_tries(help_level):
    assert tries.exercise_is_finished(True, "wrong", 1, help_level) is False


# ---------- the messages ----------

def test_a_wrong_try_says_not_right_yet():
    assert tries.make_try_again_message("wrong") == "Not right yet. Try again."


def test_a_partial_try_says_partly_right():
    # Not "Almost": that word is the yellow "right + a slip" result.
    assert tries.make_try_again_message("partial") == "Partly right. Try again."


def test_a_right_answer_has_no_try_again_message():
    with pytest.raises(ValueError):
        tries.make_try_again_message("correct")


def test_the_counter_says_which_try_it_is():
    assert tries.make_tries_counter_text(2) == "Try 2 of 3"


# ---------- repeated answers ----------

def test_the_same_answer_again_is_a_repeat():
    assert tries.is_a_repeated_answer("Have.", ["is", "have"]) is True


def test_a_new_answer_is_not_a_repeat():
    assert tries.is_a_repeated_answer("am", ["is", "have"]) is False


def test_nothing_is_a_repeat_at_the_first_try():
    assert tries.is_a_repeated_answer("am", []) is False
