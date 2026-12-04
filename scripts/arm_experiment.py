"""The shared loop of a prompt experiment with arms (2026-12-04, PLAN.md "Rules for every experiment").

An arm is a name and a prompt builder: None = the real prompt; otherwise a function with the arguments of
prompts.build_gap_exercise_batch_prompt that returns (prompt text, version). The builder is swapped in only for
one batch, so tutor/prompts.py is never changed.

- The arms alternate (arm 1, arm 2, arm 1, ...), so a stop at the request limit leaves them even.
- Everything is saved in a COPY of the real database.
- The limit counts the lines of logs/ai_log.jsonl (every request sent, retries included) and stops before a batch
  that could go over it (a batch can use up to 4 requests: the create request, the blind solver, their retries).
- Blind: this loop prints only counts, never a sentence next to its arm. The sentences go to the CSV, and the hand
  check uses scripts/blind_check.py.
"""

import time

import pandas as pd

from scripts import frames_experiment
from tutor import database_copy, db, exercises, llm, prompts, skills

RESULT_COLUMNS = ["arm"] + frames_experiment.RESULT_COLUMNS

real_build_prompt = prompts.build_gap_exercise_batch_prompt


def make_inserting_builder(make_block, insert_before, version_suffix):
    # A builder that puts make_block(skill_id) into the real prompt, just before the text insert_before.
    def build_prompt(level, topic, sub_topics, skill, sentences_to_avoid, word_traps, chosen_frames=()):
        prompt_text, prompt_version = real_build_prompt(level, topic, sub_topics, skill, sentences_to_avoid,
                                                        word_traps, chosen_frames)

        if insert_before not in prompt_text:
            raise ValueError("The real template changed: the arm's block has no place to go.")

        prompt_text = prompt_text.replace(insert_before, make_block(skill["id"]) + insert_before, 1)

        return prompt_text, prompt_version + version_suffix

    return build_prompt


def run_one_batch(arm, builder, skill_id, batch_number, database_path, result_rows):
    level = skills.get_skill(skill_id)["level"]
    topic = exercises.choose_random_topic()
    line_count_before = frames_experiment.count_log_lines(exercises.DROPPED_EXERCISES_LOG_PATH)
    batch_rows = []

    if builder is not None:
        prompts.build_gap_exercise_batch_prompt = builder

    try:
        saved_exercises = exercises.create_gap_exercises(skill_id, level, topic, database_path)
    finally:
        prompts.build_gap_exercise_batch_prompt = real_build_prompt

    for exercise, exercise_id in saved_exercises:
        batch_rows.append(frames_experiment.make_saved_row(skill_id, batch_number, exercise, exercise_id))

    for dropped_item in frames_experiment.read_new_dropped_items(line_count_before):
        batch_rows.append(frames_experiment.make_dropped_row(skill_id, batch_number, dropped_item))

    for row in batch_rows:
        row["arm"] = arm
        result_rows.append(row)

    print("Batch", batch_number, "(" + arm + ", " + topic + "):", len(saved_exercises), "saved,",
          len(batch_rows) - len(saved_exercises), "dropped by the code")


def run_experiment(skill_ids, arms, rounds, max_requests, output_path, database_path):
    # arms: a list of (arm name, builder or None). Returns the number of requests used.
    database_copy.make_test_copy(db.REAL_DATABASE_PATH, database_path)
    db.init_db(database_path)
    print("Working on the copy:", database_path)

    result_rows = []
    busy_in_a_row = 0
    log_lines_at_start = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH)
    batch_number = 0

    for round_number in range(1, rounds + 1):
        for skill_id in skill_ids:
            for arm, builder in arms:
                requests_used = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start

                if busy_in_a_row >= frames_experiment.BUSY_STOPS_IN_A_ROW:
                    print("Stopped: the AI was busy", busy_in_a_row, "times in a row.")
                    return requests_used

                if requests_used + frames_experiment.MAX_REQUESTS_PER_BATCH > max_requests:
                    print("Stopped: the next batch could go over the limit (" + str(requests_used) + " used of "
                          + str(max_requests) + ").")
                    return requests_used

                batch_number = batch_number + 1

                try:
                    run_one_batch(arm, builder, skill_id, batch_number, database_path, result_rows)
                    busy_in_a_row = 0
                except llm.AIUnavailableError:
                    busy_in_a_row = busy_in_a_row + 1
                    print("Batch", batch_number, "(" + arm + "): the AI was busy.")
                except llm.AIError as error:
                    print("Batch", batch_number, "(" + arm + "): AI error", type(error).__name__)

                # Written after every batch, so a stop loses nothing.
                output_path.parent.mkdir(parents=True, exist_ok=True)
                pd.DataFrame(result_rows, columns=RESULT_COLUMNS).to_csv(output_path, index=False, encoding="utf-8")
                time.sleep(frames_experiment.PAUSE_SECONDS)

    return frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start
