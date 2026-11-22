"""The "try again" mode (Step 2, Part 3d, 2026-11-22): the logic of the tries, with no screen.

When my answer is wrong or partial, the page does not show the answer yet: only a short message, and I try again.
I get MAX_TRIES tries in all. The exercise is finished when:
- the answer is right (correct, or "almost": the tested skill is right + a slip of another skill), or
- I saw the answer (help step 4): I type it once, and that try ends the exercise, or
- it was the last try, or
- the mode is off (one try, as before).

Each try is its own submission, linked to try 1 (database version 5). Only try 1 counts for mastery (Step 3).
"""

from tutor import help_ladder
from tutor.answers import answers_match

MAX_TRIES = 3

# The result states that end the exercise at once: the tested skill is right.
RIGHT_STATES = ["correct", "almost"]

# Between tries: a short message, with no explanation, no hint and no answer.
TRY_AGAIN_MESSAGES = {"wrong": "Not right yet. Try again.", "partial": "Partly right. Try again."}


def exercise_is_finished(try_again_mode, result_state, try_number, help_level):
    if not try_again_mode:
        return True

    if result_state in RIGHT_STATES:
        return True

    # "Show the answer" ends the tries: after I saw it, one typed answer finishes the exercise.
    if help_level == help_ladder.SHOW_ANSWER:
        return True

    if try_number >= MAX_TRIES:
        return True

    return False


def make_try_again_message(result_state):
    # Only for an unfinished exercise: its result is wrong or partial.
    if result_state not in TRY_AGAIN_MESSAGES:
        raise ValueError("no try-again message for the state " + result_state)

    return TRY_AGAIN_MESSAGES[result_state]


def is_a_repeated_answer(your_answer, earlier_answers):
    # True if I already tried this answer (capital letters, spaces and a final full stop do not matter).
    # The page does not send it again: no new row, no AI request.
    for earlier_answer in earlier_answers:
        if answers_match(your_answer, earlier_answer):
            return True

    return False


def make_tries_counter_text(try_number):
    # "Try 2 of 3", shown between tries.
    return "Try " + str(try_number) + " of " + str(MAX_TRIES)
