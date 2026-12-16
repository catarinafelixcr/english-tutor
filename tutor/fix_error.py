"""Fix the error, part 1 (2026-12-11, plan in docs/review/2026-12-10-plan-two-exercise-types.md): no AI.

A gap exercise with a CONFIRMED trap already holds a sentence with one mistake: the gap filled with the trap.
    gap exercise:  "She ___ (go) to work by bus."   expected "goes"   trap "go"
    I see:         "She go to work by bus."
    I fix it:      "She goes to work by bus."
The fix-the-error exercise is a copy of the gap exercise (exercise_type "fix_error"), so the gap sentence, the
answers and the trap stay as they are. To grade my sentence, the code cuts out the words where the gap was and
grades them with the normal gap grading (code first, the confirmed trap, then the tested gap grader).

Where the copies come from: the current fixed banks (reviewed) and the Gemini gap exercises whose trap is confirmed
(by a reviewed list or by the grader). Old bank versions never come back.
"""

import random
import sqlite3

from tutor import capitalization_bank, db, fixed_bank, grading, skills
from tutor.answers import CURLY_APOSTROPHES

# The model of every copy. NOT fixed_bank.BANK_MODEL: the bank code finds its items by that model, and a copy must
# never be shown as a gap item.
FIX_ERROR_MODEL = "fix_error_from_trap"

# Punctuation at the END of the sentence does not count: "She goes to work by bus" = "...by bus."
FINAL_SENTENCE_PUNCTUATION = ".,?!"

NO_SENTENCES_MESSAGE = ("There are no fix-the-error sentences left for these choices. Choose another skill or "
                        "level, or Fill the gap.")


INSTRUCTION = "One part of this sentence is wrong. Correct it."

OUTSIDE_CHANGE_MESSAGE = "Change only the wrong words: the rest of the sentence is right. Nothing was saved."


class NoFixErrorSentencesError(Exception):
    """No unanswered copy for the chosen level and skill. Fix the error never asks the AI (part 1)."""


def make_wrong_sentence(exercise):
    # "She ___ (go) to work by bus." + trap "go" → "She go to work by bus." (the clue in brackets is removed).
    return grading.build_sentence_with_answer(exercise.prompt_text, exercise.trap)


def make_right_sentence(exercise):
    return grading.build_sentence_with_answer(exercise.prompt_text, exercise.expected_answer)


def split_into_words(sentence_text):
    # Curly apostrophes become straight ones, and the final punctuation goes: only the words are compared.
    cleaned_text = sentence_text

    for curly_apostrophe in CURLY_APOSTROPHES:
        cleaned_text = cleaned_text.replace(curly_apostrophe, "'")

    cleaned_text = cleaned_text.strip().rstrip(FINAL_SENTENCE_PUNCTUATION)

    return cleaned_text.split()


def words_are_equal(first_words, second_words):
    # Capital letters ignored here: the gap grading checks them for the words of the gap.
    if len(first_words) != len(second_words):
        return False

    for first_word, second_word in zip(first_words, second_words):
        if first_word.lower() != second_word.lower():
            return False

    return True


def find_gap_answer(exercise, my_sentence):
    # The words I wrote where the gap was, or None when I changed a word OUTSIDE the gap (or deleted the gap words).
    # "She goes to work by bus" → "goes"; "He goes to work by bus" → None.
    sentence_with_marker = grading.build_sentence_with_answer(exercise.prompt_text, "___")
    text_before_gap, text_after_gap = sentence_with_marker.split("___", 1)
    words_before_gap = split_into_words(text_before_gap)
    words_after_gap = split_into_words(text_after_gap)
    my_words = split_into_words(my_sentence)
    gap_word_count = len(my_words) - len(words_before_gap) - len(words_after_gap)

    if gap_word_count < 1:
        return None

    if not words_are_equal(my_words[:len(words_before_gap)], words_before_gap):
        return None

    if not words_are_equal(my_words[len(my_words) - len(words_after_gap):], words_after_gap):
        return None

    gap_words = my_words[len(words_before_gap):len(words_before_gap) + gap_word_count]

    return " ".join(gap_words)


def grade_fix_error_answer(exercise_id, exercise, my_sentence, help_level, seconds_taken,
                           database_path=db.DEFAULT_DATABASE_PATH, submission_id=None, try_number=1,
                           first_submission_id=None):
    # Returns the GapResult of the gap grading, or None when I changed a word outside the mistake: then NOTHING is
    # saved and the page asks me to change only the wrong words (my plan, question 3, also used here).
    gap_answer = find_gap_answer(exercise, my_sentence)

    if gap_answer is None:
        return None

    return grading.grade_gap_answer(exercise_id, exercise, gap_answer, help_level, seconds_taken,
                                    database_path=database_path, submission_id=submission_id,
                                    try_number=try_number, first_submission_id=first_submission_id)


def can_become_fix_error(exercise):
    # A copy needs a confirmed trap, and the wrong sentence must really differ from the right one.
    if not exercise.trap_confirmed or not exercise.trap or not exercise.expected_answer:
        return False

    wrong_words = split_into_words(make_wrong_sentence(exercise))
    right_words = split_into_words(make_right_sentence(exercise))

    # Capitalization: "monday" and "Monday" ARE different (the code compares capital letters exactly for this skill).
    if exercise.skill_id == capitalization_bank.SKILL_ID:
        return wrong_words != right_words

    return not words_are_equal(wrong_words, right_words)


def make_fix_error_copy(exercise):
    # The same exercise with another type and model. The prompt version of the source stays, to trace it back.
    fix_error_exercise = exercise.model_copy()
    fix_error_exercise.exercise_type = "fix_error"
    fix_error_exercise.model = FIX_ERROR_MODEL
    fix_error_exercise.created_at = None

    return fix_error_exercise


def get_gemini_sources(database_path):
    # Gemini gap exercises with a confirmed trap, never reported as bad. Bank skills are left out: their old Gemini
    # sentences never come back (Step 2, Part 3e), and the current bank is read from the code.
    query = """
    SELECT * FROM exercises
    WHERE section = 'practice' AND exercise_type = 'gap' AND trap_confirmed = 1 AND model != ?
      AND NOT EXISTS (SELECT 1 FROM problem_reports
                      WHERE problem_reports.exercise_id = exercises.id AND problem_reports.kind = 'bad_sentence')
    ORDER BY id
    """

    with db.connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        exercise_rows = connection.execute(query, (fixed_bank.BANK_MODEL,)).fetchall()

    sources = []

    for exercise_row in exercise_rows:
        if exercise_row["skill_id"] in fixed_bank.FIXED_BANK_SKILL_IDS:
            continue

        sources.append(db.row_to_exercise(exercise_row))

    return sources


def get_bank_sources():
    sources = []
    gap_only_sentences = fixed_bank.get_gap_only_sentences()

    for skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        for exercise in fixed_bank.get_bank_exercises(skill_id):
            if exercise.prompt_text not in gap_only_sentences:
                sources.append(exercise)

    # Capitalization exists only in fix the error (never in fill the gap), so its bank is separate.
    for exercise in capitalization_bank.get_capitalization_exercises():
        sources.append(exercise)

    return sources


def get_saved_copy_keys(database_path):
    # (skill id, gap sentence) of every copy already saved, answered or not, so a copy is never saved twice.
    query = "SELECT skill_id, prompt_text FROM exercises WHERE exercise_type = 'fix_error' AND model = ?"

    with db.connect(database_path) as connection:
        copy_rows = connection.execute(query, (FIX_ERROR_MODEL,)).fetchall()

    saved_keys = set()

    for skill_id, prompt_text in copy_rows:
        saved_keys.add((skill_id, prompt_text))

    return saved_keys


def save_missing_fix_error_exercises(database_path=db.DEFAULT_DATABASE_PATH):
    # Safe to run many times. Returns the number of new copies.
    saved_keys = get_saved_copy_keys(database_path)
    sources = get_bank_sources() + get_gemini_sources(database_path)
    new_copy_count = 0

    for source_exercise in sources:
        copy_key = (source_exercise.skill_id, source_exercise.prompt_text)

        if copy_key in saved_keys or not can_become_fix_error(source_exercise):
            continue

        db.save_exercise(make_fix_error_copy(source_exercise), database_path)
        saved_keys.add(copy_key)
        new_copy_count = new_copy_count + 1

    return new_copy_count


def get_offered_skill_ids(database_path=db.DEFAULT_DATABASE_PATH):
    # The skills the Practice selector shows for fix the error: the ones with sentences. A skill whose sentences were
    # all answered stays in the list (the page then says there are none left).
    save_missing_fix_error_exercises(database_path)

    return db.get_skill_ids_by_type("fix_error", database_path)


def get_levels_up_to(level):
    # "B1" → ["A2", "B1"]: a skill of a lower level is still practice at my level.
    levels_up_to = []

    for valid_level in skills.VALID_LEVELS:
        levels_up_to.append(valid_level)

        if valid_level == level:
            break

    return levels_up_to


def get_next_fix_error_exercise(level, skill_id=None, database_path=db.DEFAULT_DATABASE_PATH,
                                random_generator=random):
    # Returns (exercise id, Exercise). With "any skill" (None), one skill is chosen at random first, so 40
    # questions_negatives copies in a row never fill the session; then its oldest unanswered copy.
    # The topic is not used: the bank sentences have no topic.
    save_missing_fix_error_exercises(database_path)
    candidates = []

    for candidate_level in get_levels_up_to(level):
        candidates = candidates + db.get_unanswered_exercises("fix_error", candidate_level, skill_id,
                                                              database_path=database_path)

    if not candidates:
        raise NoFixErrorSentencesError(NO_SENTENCES_MESSAGE)

    return choose_one_skill_at_random(candidates, random_generator)


def choose_one_skill_at_random(candidates, random_generator):
    # candidates: (exercise id, Exercise) pairs, oldest first. One skill at random, then its oldest exercise.
    # Also used by word order (tutor/word_order.py).
    first_candidate_by_skill = {}

    for exercise_id, exercise in candidates:
        if exercise.skill_id not in first_candidate_by_skill:
            first_candidate_by_skill[exercise.skill_id] = (exercise_id, exercise)

    chosen_skill_id = random_generator.choice(sorted(first_candidate_by_skill))

    return first_candidate_by_skill[chosen_skill_id]
