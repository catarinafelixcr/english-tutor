"""Sort the sentences (Step 3, my decision (b) of 2026-12-07; the plan: docs/review/2026-12-09-session.md).

A study activity on the Learn page: sentences with a gap, and I choose the column of the form the gap needs (present
perfect / past simple, for / since, make / do, much / many). No AI request: the sentences and their columns are a
reviewed set in code (a wrong key would teach a wrong rule).

Saved, never scored: every answer is saved with save_attempt() (rule 3), with source "study". mastery.py counts only
targeted rows and the warnings count only detected rows, so a study row never changes a score (two columns are a 50%
guess, my rule of 2026-11-22). The sentences are saved once as exercises of the section "learn", with the model
SORTING_MODEL and no exercise_type, so they never enter the Practice stock.
"""

import random

from tutor import db, prompts, style
from tutor.schemas import Attempt, Exercise

SORTING_MODEL = "sorting_set"
SENTENCES_PER_ROUND = 8

# pair id → the two columns (label, skill id of the saved attempt), the error type of a wrong answer, and the items:
# (sentence with ___, the index of the right column).
SORTING_PAIRS = {
    "present_perfect_past_simple": {
        "columns": [("present perfect", "present_perfect"), ("past simple", "past_simple")],
        "error_type": "grammar",
        "items": [
            ("I ___ (send) the report to the client yesterday.", 1),
            ("She ___ (live) in Lisbon since she was a child.", 0),
            ("We ___ (visit) Paris in 2019.", 1),
            ("My brother ___ (never / be) to London.", 0),
            ("They ___ (move) to Porto two years ago.", 1),
            ("So far this week, I ___ (read) three books.", 0),
            ("Last night we ___ (watch) a film at home.", 1),
            ("He ___ (work) here since 2018.", 0),
            ("My parents ___ (buy) a new car last month.", 1),
            ("We ___ (know) each other since 2010.", 0),
            ("She ___ (call) me an hour ago.", 1),
            ("Up to now, the team ___ (fix) ten bugs.", 0),
        ],
    },
    "for_since": {
        "columns": [("for", "present_perfect_for_since"), ("since", "present_perfect_for_since")],
        "error_type": "grammar",
        "items": [
            ("I have lived here ___ 2015.", 1),
            ("She has worked at the bank ___ ten years.", 0),
            ("We have known each other ___ we were children.", 1),
            ("They have been married ___ a long time.", 0),
            ("He has been ill ___ last Monday.", 1),
            ("I have had this car ___ six months.", 0),
            ("It has been raining ___ three days.", 0),
            ("Nobody has called ___ this morning.", 1),
            ("We have been waiting here ___ two hours.", 0),
            ("She has studied English ___ January.", 1),
            ("I haven't seen him ___ ages.", 0),
            ("The shop has been closed ___ Christmas.", 1),
        ],
    },
    "make_do": {
        "columns": [("make", "make_do"), ("do", "make_do")],
        "error_type": "vocabulary",
        "items": [
            ("I need to ___ my homework tonight.", 1),
            ("Please don't ___ so much noise.", 0),
            ("Can you ___ me a favour?", 1),
            ("We have to ___ a decision today.", 0),
            ("I always ___ the shopping on Saturdays.", 1),
            ("She wants to ___ a cake for the party.", 0),
            ("Try not to ___ a mistake in the report.", 0),
            ("I usually ___ the washing-up after dinner.", 1),
            ("Let's ___ a plan for the trip.", 0),
            ("He likes to ___ exercise every morning.", 1),
            ("Can I ___ a phone call?", 0),
            ("Who will ___ the cleaning today?", 1),
        ],
    },
    "much_many": {
        "columns": [("much", "much_many"), ("many", "much_many")],
        "error_type": "grammar",
        "items": [
            ("How ___ money do you have with you?", 0),
            ("How ___ people came to the party?", 1),
            ("I don't have ___ time today.", 0),
            ("There aren't ___ chairs in this room.", 1),
            ("Did you drink ___ coffee this morning?", 0),
            ("How ___ books did you read last year?", 1),
            ("We don't have ___ milk left.", 0),
            ("Are there ___ tourists in Lisbon in winter?", 1),
            ("She doesn't eat ___ bread.", 0),
            ("How ___ languages do you speak?", 1),
            ("There isn't ___ traffic on Sundays.", 0),
            ("I don't know ___ words in German.", 1),
        ],
    },
}

# The lesson of each of these skills shows the pair (PLAN.md Step 3: "skills that look alike").
PAIR_BY_LESSON_SKILL = {"present_perfect": "present_perfect_past_simple", "past_simple": "present_perfect_past_simple",
                        "present_perfect_for_since": "for_since", "make_do": "make_do", "much_many": "much_many"}


def find_pair_for_skill(skill_id):
    # The pair id for the lesson of this skill, or None (no sorting box on that lesson).
    return PAIR_BY_LESSON_SKILL.get(skill_id)


def get_column_labels(pair_id):
    labels = []

    for label, skill_id in SORTING_PAIRS[pair_id]["columns"]:
        labels.append(label)

    return labels


def choose_item_indexes(pair_id, random_generator=random):
    # SENTENCES_PER_ROUND items, half from each column, in a random order.
    items = SORTING_PAIRS[pair_id]["items"]
    indexes_by_column = {0: [], 1: []}

    for item_index, (sentence, column_index) in enumerate(items):
        indexes_by_column[column_index].append(item_index)

    chosen_indexes = []

    for column_index in [0, 1]:
        chosen_indexes.extend(random_generator.sample(indexes_by_column[column_index], SENTENCES_PER_ROUND // 2))

    random_generator.shuffle(chosen_indexes)

    return chosen_indexes


def check_sorting(pair_id, item_indexes, chosen_labels):
    # One result per sentence: the sentence, my label, the right label, and whether it is right. No AI.
    pair = SORTING_PAIRS[pair_id]
    labels = get_column_labels(pair_id)
    results = []

    for item_index, chosen_label in zip(item_indexes, chosen_labels):
        sentence, right_column = pair["items"][item_index]
        right_label = labels[right_column]
        results.append({"item_index": item_index, "sentence": sentence, "chosen_label": chosen_label,
                        "right_label": right_label, "is_right": chosen_label == right_label})

    return results


def make_sorting_exercise(pair_id, item_index):
    pair = SORTING_PAIRS[pair_id]
    sentence, right_column = pair["items"][item_index]
    right_label, skill_id = pair["columns"][right_column]
    version = prompts.make_prompt_version(SORTING_MODEL, pair_id + "|" + sentence + "|" + right_label)

    return Exercise(section="learn", skill_id=skill_id, level="A2", prompt_text=sentence, expected_answer=right_label,
                    model=SORTING_MODEL, prompt_version=version)


def find_or_save_exercise(exercise, database_path):
    # The exercise id of this sentence, saved the first time it is answered (like the fixed bank).
    for exercise_id, saved_exercise in db.get_exercises_by_model(exercise.skill_id, SORTING_MODEL, database_path):
        if saved_exercise.prompt_version == exercise.prompt_version:
            return exercise_id

    return db.save_exercise(exercise, database_path)


def save_sorting_answers(pair_id, results, database_path=db.DEFAULT_DATABASE_PATH):
    # One "study" attempt per sentence (rule 3). Never counted for mastery, never a review.
    error_type = SORTING_PAIRS[pair_id]["error_type"]

    for result in results:
        exercise = make_sorting_exercise(pair_id, result["item_index"])
        exercise_id = find_or_save_exercise(exercise, database_path)
        submission_id = db.new_submission_id()
        verdict = "correct"
        wrong_error_type = None

        if not result["is_right"]:
            verdict = "wrong"
            wrong_error_type = error_type

        attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="learn",
                          skill_id=exercise.skill_id, source="study", your_answer=result["chosen_label"],
                          verdict=verdict, error_type=wrong_error_type, try_number=1,
                          first_submission_id=submission_id, graded_by="code")
        db.save_attempt(attempt, database_path)


# ---------- the texts of the Learn box (the page only draws them) ----------

def make_result_markdown(result):
    # "I ___ (send) the report yesterday. → past simple" in green when right; my choice struck through when wrong.
    sentence_text = style.escape_markdown(result["sentence"])

    if result["is_right"]:
        return sentence_text + " → " + style.right_form(result["right_label"])

    my_choice = style.wrong_form(result["chosen_label"])

    return sentence_text + " → " + my_choice + " " + style.right_form(result["right_label"])


def make_score_text(results):
    right_count = 0

    for result in results:
        if result["is_right"]:
            right_count = right_count + 1

    return str(right_count) + " of " + str(len(results)) + " right. Practice only: your score does not change."
