"""Tests for tutor/skill_checks.py (2026-12-07): code checks for new exercises of some skills. No AI."""

import pytest
from test_frames import make_draft as make_frame_draft

from tutor import skill_checks


def make_draft(sentence, expected_answer, signal=None, trap="x", accepted_answers=None):
    # The signal must be a word of the sentence outside the gap and the clue: take the first plain word.
    sentence_without_clue = sentence.split("(")[0] + " " + sentence.split(")")[-1]
    plain_words = []

    for word in sentence_without_clue.replace(",", " ").replace(".", " ").split():
        if word.isalpha():
            plain_words.append(word)

    return make_frame_draft(sentence, expected_answer, plain_words[0], trap, "Gemini's why.", accepted_answers)

# ---------- the "not" check (every skill) ----------


@pytest.mark.parametrize("sentence, expected_answer, kept", [
    ("My bag is not here, so I ___ (can / find) it.", "cannot find", False),          # stock check #32
    ("My bag is not here, so I ___ (can / find) it.", "can't find", False),
    ("My bag is lost, so I ___ (can / not / find) it.", "cannot find", True),
    ("If we had left, we ___ (not / miss) the train.", "wouldn't have missed", True),
    ("I ___ (can / find) my keys now.", "can find", True),
    ("She ___ the report yesterday.", "did not send", True),                           # no clue: nothing to check
])
def test_a_negative_answer_needs_not_in_the_clue(sentence, expected_answer, kept):
    checked_draft, problem = skill_checks.apply_skill_check(make_draft(sentence, expected_answer, "now"), "to_be")

    assert (checked_draft is not None) is kept

    if not kept:
        assert "needs not in the clue" in problem


# ---------- past_perfect ----------

@pytest.mark.parametrize("sentence, kept", [
    ("Before I asked my manager for feedback, she ___ (review) my report.", False),     # #209
    ("After the team ___ (discuss) the tasks, we planned the sprint.", False),           # #212
    ("By the time we arrived, the film ___ (start).", True),
])
def test_past_perfect_refuses_before_and_after(sentence, kept):
    checked_draft, problem = skill_checks.apply_skill_check(make_draft(sentence, "had started", "time"),
                                                            "past_perfect")

    assert (checked_draft is not None) is kept


# ---------- conditionals: the other modals are accepted ----------

def test_the_first_conditional_accepts_the_other_modals():
    draft = make_draft("If it is sunny on Saturday, we ___ (go) to the beach.", "will go", "Saturday", "go")

    checked_draft, problem = skill_checks.apply_skill_check(draft, "conditional_first")

    assert problem == ""
    assert checked_draft.accepted_answers == ["can go", "may go", "might go", "could go"]


def test_the_third_conditional_accepts_could_have_and_might_have():
    draft = make_draft("If you had shared it earlier, I ___ (review) it.", "would have reviewed", "earlier",
                       "would review", accepted_answers=["'d have reviewed"])

    checked_draft, problem = skill_checks.apply_skill_check(draft, "conditional_third")

    assert checked_draft.accepted_answers == ["'d have reviewed", "could have reviewed", "might have reviewed"]


def test_a_negative_third_conditional_gets_negative_modals():
    draft = make_draft("If we had left earlier, we ___ (not / miss) the train.", "wouldn't have missed", "earlier",
                       "wouldn't miss")

    checked_draft, problem = skill_checks.apply_skill_check(draft, "conditional_third")

    assert checked_draft.accepted_answers == ["couldn't have missed", "might not have missed"]


def test_an_unusual_answer_gets_no_extra_modal():
    draft = make_draft("If it rains, we ___ (stay) at home.", "are going to stay", "rains", "stay")

    checked_draft, problem = skill_checks.apply_skill_check(draft, "conditional_first")

    assert checked_draft.accepted_answers == []


# ---------- irregular_verbs ----------

@pytest.mark.parametrize("sentence, expected_answer, kept", [
    ("Yesterday, we ___ (bring) all the data into one file.", "brought", True),
    ("Yesterday, we ___ (be) all the data into one file.", "brought", False),          # #27
    ("She has ___ (write) three reports this week.", "written", True),
    ("They ___ (be) very tired last night.", "were", True),
    ("Yesterday, I ___ (walk) to work.", "walked", False),                              # not irregular
])
def test_irregular_verbs_need_a_past_form_of_the_clue(sentence, expected_answer, kept):
    checked_draft, problem = skill_checks.apply_skill_check(make_draft(sentence, expected_answer, "Yesterday"),
                                                            "irregular_verbs")

    assert (checked_draft is not None) is kept


# ---------- a whole batch ----------

def test_apply_skill_checks_keeps_the_good_items_and_logs_the_others():
    good_draft = make_draft("By the time we arrived, the film ___ (start).", "had started", "time")
    bad_draft = make_draft("Before I asked, she ___ (review) it.", "had reviewed", "asked")
    rejected_items = []

    kept_items = skill_checks.apply_skill_checks([(0, good_draft), (1, bad_draft)], "past_perfect", rejected_items)

    assert kept_items == [(0, good_draft)]
    assert rejected_items[0]["position"] == 1
    assert "before" in rejected_items[0]["reason"]


def test_a_negative_first_conditional_accepts_only_may_not_and_might_not():
    # Blind check of 2026-12-07: "the client can't be happy" is unnatural, so can't / cannot are not added.
    draft = make_draft("If we miss the deadline, the client ___ (not / be) happy.", "won't be", None, "isn't")

    checked_draft, problem = skill_checks.apply_skill_check(draft, "conditional_first")

    assert checked_draft.accepted_answers == ["may not be", "might not be"]


@pytest.mark.parametrize("sentence, signal, kept", [
    ("Be quiet, the baby ___ (sleep) right now.", "right now", True),
    ("Listen, somebody ___ (knock) at the door.", "Listen", True),
    ("The team lead ___ (test) a new tool to improve our pipeline.", "improve our pipeline", False),   # open tense
    ("My father ___ (cook) soup on the stove currently.", "currently", False),
])
def test_present_continuous_needs_a_now_signal(sentence, signal, kept):
    draft = make_frame_draft(sentence, "is sleeping", signal, "sleeps", "Gemini's why.", None)

    checked_draft, problem = skill_checks.apply_skill_check(draft, "present_continuous")

    assert (checked_draft is not None) is kept


@pytest.mark.parametrize("sentence, expected_answer, kept", [
    ("We do not have ___ (time / enough) for all these features.", "enough time", True),
    ("The director arrived ___ (late / too) to see the slides.", "too late", True),
    ("John is not ___ (experienced / as) the other members.", "as experienced as", False),   # another skill
])
def test_too_enough_needs_too_or_enough_in_the_clue(sentence, expected_answer, kept):
    checked_draft, problem = skill_checks.apply_skill_check(make_draft(sentence, expected_answer), "too_enough")

    assert (checked_draft is not None) is kept


# ---------- the hint check (every skill, browser test 2026-12-19) ----------

@pytest.mark.parametrize("sentence, hint, kept", [
    # #21: the hint talks about a manager who is not in the sentence.
    ("Can you speak louder? I ___ (listen) to your ideas about the project.",
     "You are paying attention to the manager right now.", False),
    ("Last Monday, the dentist ___ (check) my teeth.", "Think about an appointment at the doctor's office.", False),
    ("Our manager ___ (call) the clients every Monday.", "The manager talks to the clients on the phone.", True),
    ("The waiters ___ (be) very busy tonight.", "The waiter has many tables.", True),
    ("We ___ (need) more tasks for the next sprint.", "Ask if your team needs more work.", True),
    ("I ___ (meet) Ana at six tonight.", "A plan with a friend", True),
])
def test_the_hint_never_names_a_person_who_is_not_in_the_sentence(sentence, hint, kept):
    draft = make_draft(sentence, "right answer").model_copy(update={"hint": hint})

    checked_draft, problem = skill_checks.apply_skill_check(draft, "present_simple")

    assert (checked_draft is not None) == kept
    assert (problem == "") == kept
