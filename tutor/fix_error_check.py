"""Fix the error for more skills (2026-12-14): Gemini gap exercises whose trap is NOT confirmed yet, checked blind.

Fix the error part 1 uses only confirmed traps (7 skills, mostly banks). Many Gemini gap exercises have a trap that
nobody checked: the gap filled with it may even be correct English (8 of 28 demo traps were, 2026-11-22). So no new
sentence is created here: a blind fixer (one Gemini request for 5 sentences) sees only the wrong sentences and writes
EVERY natural correction. A sentence is kept only when every correction it writes is the right sentence (or one of
the accepted right sentences):
    wrong "She go to work by bus."   fixer ["She goes to work by bus."]                 → kept
    wrong "I am agree with you."     fixer ["I agree with you.", "I am in agreement..."] → dropped (two fixes)
    wrong "I have lived here."       fixer ["I have lived here."]                        → dropped (already correct)
A kept sentence is saved as a fix-the-error copy with its trap confirmed (like a trap the grader confirmed). A dropped
one is written in a small file next to the database, so it is never asked again.
"""

import json
import sqlite3
from pathlib import Path

from tutor import blind_solve, db, fix_error, fixed_bank, grading, llm, prompts, quality, schemas

CHECKED_MODEL = "fix_error_checked_trap"
BATCH_SIZE = 5
DROPPED_FILE_SUFFIX = ".fix_error_dropped.jsonl"


def get_dropped_file_path(database_path):
    database_path = Path(database_path)

    return database_path.with_name(database_path.stem + DROPPED_FILE_SUFFIX)


def make_source_key(exercise):
    return (exercise.skill_id, exercise.prompt_text)


def get_dropped_keys(database_path):
    dropped_file_path = get_dropped_file_path(database_path)
    dropped_keys = set()

    if not dropped_file_path.exists():
        return dropped_keys

    with open(dropped_file_path, encoding="utf-8") as dropped_file:
        for line in dropped_file:
            dropped_line = json.loads(line)
            dropped_keys.add((dropped_line["skill_id"], dropped_line["prompt_text"]))

    return dropped_keys


def get_checked_keys(database_path):
    query = "SELECT skill_id, prompt_text FROM exercises WHERE exercise_type = 'fix_error' AND model = ?"

    with db.connect(database_path) as connection:
        copy_rows = connection.execute(query, (CHECKED_MODEL,)).fetchall()

    checked_keys = set()

    for skill_id, prompt_text in copy_rows:
        checked_keys.add((skill_id, prompt_text))

    return checked_keys


def can_be_checked(exercise):
    # The same rule as a confirmed copy: a trap, an answer, and a wrong sentence that really differs.
    exercise_with_trap = exercise.model_copy()
    exercise_with_trap.trap_confirmed = True

    return fix_error.can_become_fix_error(exercise_with_trap)


def get_unchecked_sources(database_path=db.DEFAULT_DATABASE_PATH):
    # Gemini gap exercises with an unconfirmed trap, never reported as bad, not a bank skill, not a paused skill,
    # never checked before. Oldest first.
    query = """
    SELECT * FROM exercises
    WHERE section = 'practice' AND exercise_type = 'gap' AND trap_confirmed = 0 AND trap IS NOT NULL AND trap != ''
      AND model != ?
      AND NOT EXISTS (SELECT 1 FROM problem_reports
                      WHERE problem_reports.exercise_id = exercises.id AND problem_reports.kind = 'bad_sentence')
    ORDER BY id
    """

    with db.connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        exercise_rows = connection.execute(query, (fixed_bank.BANK_MODEL,)).fetchall()

    paused_skill_ids = quality.find_paused_skill_ids(database_path)
    done_keys = get_checked_keys(database_path) | get_dropped_keys(database_path)
    sources = []

    for exercise_row in exercise_rows:
        exercise = db.row_to_exercise(exercise_row)

        if exercise.skill_id in fixed_bank.FIXED_BANK_SKILL_IDS or exercise.skill_id in paused_skill_ids:
            continue

        if make_source_key(exercise) in done_keys or not can_be_checked(exercise):
            continue

        sources.append(exercise)

    return sources


def get_right_sentences(exercise):
    right_sentences = [fix_error.make_right_sentence(exercise)]

    for accepted_answer in exercise.accepted_answers:
        right_sentences.append(grading.build_sentence_with_answer(exercise.prompt_text, accepted_answer))

    return right_sentences


def is_one_of(sentence_text, sentence_list):
    sentence_words = fix_error.split_into_words(sentence_text)

    for listed_sentence in sentence_list:
        if fix_error.words_are_equal(sentence_words, fix_error.split_into_words(listed_sentence)):
            return True

    return False


def judge_corrections(exercise, corrections):
    # Returns "" when the sentence is kept, or the reason to drop it.
    right_sentences = get_right_sentences(exercise)
    wrong_sentence = fix_error.make_wrong_sentence(exercise)

    for correction in corrections:
        if is_one_of(correction, [wrong_sentence]):
            return "the fixer found the wrong sentence correct"

        if not is_one_of(correction, right_sentences):
            return "the fixer found another correction: " + correction

    return ""


def ask_fixer(exercise_list, budget=None):
    # One request for the whole list. Returns the corrections of each exercise, in the same order.
    wrong_sentences = []

    for exercise in exercise_list:
        wrong_sentences.append(fix_error.make_wrong_sentence(exercise))

    prompt_text, prompt_version = prompts.build_fix_error_check_prompt(wrong_sentences)
    schema = schemas.make_blind_solve_all_schema(len(exercise_list))
    solved_batch, model_returned = llm.ask(prompt_text, prompt_version, schema, "solve", budget)
    corrections_by_exercise = []

    for solved_answer in blind_solve.put_in_number_order(solved_batch.answers):
        corrections_by_exercise.append(solved_answer.natural_answers)

    return corrections_by_exercise


def make_checked_copy(exercise):
    checked_copy = fix_error.make_fix_error_copy(exercise)
    checked_copy.model = CHECKED_MODEL
    checked_copy.trap_confirmed = True

    return checked_copy


def write_dropped(exercise, reason, database_path):
    dropped_line = {"time_utc": db.to_iso_text(db.utc_now()), "skill_id": exercise.skill_id,
                    "prompt_text": exercise.prompt_text, "wrong_sentence": fix_error.make_wrong_sentence(exercise),
                    "reason": reason}

    with open(get_dropped_file_path(database_path), "a", encoding="utf-8") as dropped_file:
        dropped_file.write(json.dumps(dropped_line, ensure_ascii=False) + "\n")


def check_one_batch(exercise_list, database_path=db.DEFAULT_DATABASE_PATH, budget=None):
    # Returns (kept exercises, [(dropped exercise, reason)]). An AI error goes up and NOTHING is saved or written.
    corrections_by_exercise = ask_fixer(exercise_list, budget)
    kept_exercises = []
    dropped_exercises = []

    for exercise, corrections in zip(exercise_list, corrections_by_exercise):
        reason = judge_corrections(exercise, corrections)

        if reason:
            dropped_exercises.append((exercise, reason))
        else:
            kept_exercises.append(exercise)

    for exercise in kept_exercises:
        db.save_exercise(make_checked_copy(exercise), database_path)

    for exercise, reason in dropped_exercises:
        write_dropped(exercise, reason, database_path)

    return kept_exercises, dropped_exercises
