"""Tests for tutor/answers.py: one way to clean and compare short answers in the whole app."""

import pytest

from tutor import answers, grading, skills


@pytest.mark.parametrize("first_answer, second_answer", [
    ("lose", "lose"), ("Lose", "lose"), (" lose. ", "lose"), ("don’t know", "don't know"),
    ("listen  to", "listen to"), ("in the evening,", "In the evening"),
])
def test_answers_that_differ_only_in_what_never_matters_match(first_answer, second_answer):
    assert answers.answers_match(first_answer, second_answer) is True


@pytest.mark.parametrize("first_answer, second_answer", [
    ("lose", "lost"), ("listen", "listen to"), ("", "lose"), (None, "lose"), ("lose", None),
])
def test_different_or_missing_answers_do_not_match(first_answer, second_answer):
    assert answers.answers_match(first_answer, second_answer) is False


def test_grading_and_skills_use_the_same_comparison():
    # Risk 6 of the session review: two different comparisons could disagree on the same trap.
    assert grading.clean_answer is answers.clean_answer
    assert skills.is_trap_from_the_list("word_choice", "Lose.") is True
