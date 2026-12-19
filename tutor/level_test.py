"""The level test (Step 10): up to 20 fill-the-gap sentences, 5 per level, from A2 to C1. No AI.

The sentences come from the reviewed banks (tutor/fixed_bank.py), each from another skill when the level has enough.
The test stops at the first level with fewer than 4 right answers: that is the level to start at.

Only the code checks the answers, so a natural answer that is not in the bank counts as wrong. This makes the test a
little strict, never too kind. Every answer is saved (CLAUDE.md, rule 3) as "study" in the section "learn": it never
changes a mastery score and never comes back in Review.
"""

import random

from tutor import db, fixed_bank, grading, skills
from tutor.schemas import Attempt

SENTENCES_PER_LEVEL = 5
RIGHT_ANSWERS_TO_PASS = 4
NO_ANSWER_TEXT = "(no answer)"


def get_bank_skill_ids(level):
    bank_skill_ids = []

    for skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        if skills.get_skill(skill_id)["level"] == level:
            bank_skill_ids.append(skill_id)

    return bank_skill_ids


def choose_sentences(level, database_path=db.DEFAULT_DATABASE_PATH):
    # [(exercise id, Exercise)]: one sentence per skill, in a random order; a second one per skill only when the level
    # has fewer skills than sentences (C1 has 3).
    skill_ids = get_bank_skill_ids(level)
    random.shuffle(skill_ids)
    exercises_by_skill = {}

    for skill_id in skill_ids[:SENTENCES_PER_LEVEL]:
        bank_exercises = fixed_bank.get_current_bank_exercises(skill_id, database_path)
        random.shuffle(bank_exercises)
        exercises_by_skill[skill_id] = bank_exercises

    chosen_sentences = []

    while len(chosen_sentences) < SENTENCES_PER_LEVEL:
        count_before = len(chosen_sentences)

        for bank_exercises in exercises_by_skill.values():
            if len(bank_exercises) > 0 and len(chosen_sentences) < SENTENCES_PER_LEVEL:
                chosen_sentences.append(bank_exercises.pop())

        # Every sentence of the banks is used or reported: stop with fewer.
        if len(chosen_sentences) == count_before:
            break

    return chosen_sentences


def is_right(my_answer, exercise):
    # A missing capital letter is not a question of level.
    if grading.clean_answer(my_answer) == "":
        return False

    return grading.check_answer_in_code(my_answer, exercise)[0] != grading.NO_MATCH


def check_level(sentences, my_answers, submission_ids, database_path=db.DEFAULT_DATABASE_PATH):
    # Saves one row per sentence and returns how many are right. submission_ids are reserved when the sentences appear,
    # so a double click never saves an answer twice: the second run only counts.
    right_count = 0

    for (exercise_id, exercise), my_answer, submission_id in zip(sentences, my_answers, submission_ids, strict=True):
        mistake_fields = {}
        verdict = "correct"
        my_answer = grading.clean_answer(my_answer) or NO_ANSWER_TEXT

        if my_answer != NO_ANSWER_TEXT and is_right(my_answer, exercise):
            right_count = right_count + 1
        else:
            verdict = "wrong"
            mistake_fields = {"error_type": "grammar", "mistake_text": my_answer,
                              "correction": exercise.expected_answer}

        if db.is_answer_saved(submission_id, database_path):
            continue

        attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="learn",
                          skill_id=exercise.skill_id, source="study", your_answer=my_answer, verdict=verdict,
                          graded_by="code", **mistake_fields)
        db.save_attempts([attempt], database_path)

    return right_count


def passes(right_count, sentence_count):
    # 4 of 5; the same share when a level has fewer sentences.
    return right_count * SENTENCES_PER_LEVEL >= RIGHT_ANSWERS_TO_PASS * sentence_count


def get_next_level(level):
    # The level after this one, or None after C1.
    position = skills.VALID_LEVELS.index(level) + 1

    if position == len(skills.VALID_LEVELS):
        return None

    return skills.VALID_LEVELS[position]


def make_result_text(level, right_counts):
    # right_counts: {level: right answers}, the levels I did.
    parts = []

    for done_level, right_count in right_counts.items():
        parts.append(done_level + ": " + str(right_count) + " of " + str(SENTENCES_PER_LEVEL))

    return "Start at " + level + ". Right answers: " + ", ".join(parts) + "."
