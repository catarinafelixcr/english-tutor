"""Experiment B (2026-12-04): does the reviewed rule card in the CREATION prompt give better sentences?

    python -m scripts.cards_experiment --skills questions_negatives --rounds 4 --max-requests 25

The real prompt (tutor/prompts.py) is NOT changed. In the "card" arm this script wraps
prompts.build_gap_exercise_batch_prompt for one batch: it adds the card's "when" and "typical mistake" lines (English)
after the skill lines, and gives the batch its own version label (the normal version + "+card_b"), so these
exercises are never counted as the real prompt's. The "plain" arm uses the real prompt as it is.

The two arms alternate (card, plain, card, plain, ...), so a stop at the request cap leaves both arms with about the
same number of batches. Every batch goes through the blind solver, like Practice (2 requests, up to 4 with retries).

Everything is saved in a COPY of the real database (data/experiment_b.db, made with SQLite's backup()), so no
sentence from an unreviewed prompt reaches my real stock. The CSV has every item, saved or dropped, with its arm.
A saved sentence that equals a card example (the AI may copy them) is marked "card_copy" in the CSV.
"""

import argparse
import re
import sys
import time
from pathlib import Path

import pandas as pd

from scripts import frames_experiment
from tutor import database_copy, db, exercises, llm, prompts, rule_cards, skills

OUTPUT_PATH = Path("eval/experiments/cards_b_2026-12-04.csv")
EXPERIMENT_DATABASE_PATH = db.PROJECT_FOLDER / "data" / "experiment_b.db"
ARMS = ["card", "plain"]
CARD_VERSION_SUFFIX = "+card_b"

CARD_BLOCK_TEMPLATE = """The reviewed rule card for this skill. Every sentence must follow it:
When to use it: {when}
Typical mistakes: {mistake}
The card's examples and mistakes are only illustrations. Do not reuse their sentences or their words.
"""

# The card block goes just before this line of the real template.
INSERT_BEFORE = "The typical mistake is only an illustration of the skill."

RESULT_COLUMNS = ["arm"] + frames_experiment.RESULT_COLUMNS + ["card_copy"]

real_build_prompt = prompts.build_gap_exercise_batch_prompt


def make_card_block(skill_id):
    card_text = rule_cards.RULE_CARDS[skill_id]["en"]

    return CARD_BLOCK_TEMPLATE.format(when=card_text["when"], mistake=card_text["mistake"])


def build_prompt_with_card(level, topic, sub_topics, skill, sentences_to_avoid, word_traps, chosen_frames=()):
    prompt_text, prompt_version = real_build_prompt(level, topic, sub_topics, skill, sentences_to_avoid, word_traps,
                                                    chosen_frames)

    if INSERT_BEFORE not in prompt_text:
        raise ValueError("The real template changed: the card block has no place to go.")

    prompt_text = prompt_text.replace(INSERT_BEFORE, make_card_block(skill["id"]) + INSERT_BEFORE, 1)

    return prompt_text, prompt_version + CARD_VERSION_SUFFIX


def normalize_sentence(sentence):
    return re.sub(r"[^a-z' ]", "", sentence.lower().replace("’", "'")).strip()


def find_card_sentences(skill_id):
    # The examples and both sides of each typical mistake, normalized.
    card_text = rule_cards.RULE_CARDS[skill_id]["en"]
    card_sentences = set()

    for example in card_text["examples"]:
        card_sentences.add(normalize_sentence(example))

    for mistake_pair in card_text["mistake"].split(" · "):
        for side in mistake_pair.split("→"):
            card_sentences.add(normalize_sentence(side))

    return card_sentences


def is_card_copy(row, card_sentences):
    full_sentence = row["sentence"].replace("___", row["expected_answer"], 1)
    full_sentence = re.sub(r"\s*\([^)]*\)", "", full_sentence)

    return normalize_sentence(full_sentence) in card_sentences


def run_one_batch(arm, skill_id, batch_number, result_rows):
    level = skills.get_skill(skill_id)["level"]
    topic = exercises.choose_random_topic()
    line_count_before = frames_experiment.count_log_lines(exercises.DROPPED_EXERCISES_LOG_PATH)
    batch_rows = []

    print("Batch", batch_number, arm, "of", skill_id, "(" + level + "), topic:", topic)

    if arm == "card":
        prompts.build_gap_exercise_batch_prompt = build_prompt_with_card

    try:
        saved_exercises = exercises.create_gap_exercises(skill_id, level, topic, EXPERIMENT_DATABASE_PATH)
    finally:
        prompts.build_gap_exercise_batch_prompt = real_build_prompt

    for exercise, exercise_id in saved_exercises:
        batch_rows.append(frames_experiment.make_saved_row(skill_id, batch_number, exercise, exercise_id))
        print("  saved   #" + str(exercise_id), exercise.prompt_text, "→", exercise.expected_answer)

    for dropped_item in frames_experiment.read_new_dropped_items(line_count_before):
        batch_rows.append(frames_experiment.make_dropped_row(skill_id, batch_number, dropped_item))
        print("  dropped", dropped_item["item"].get("sentence", ""), "|", dropped_item["reason"])

    card_sentences = find_card_sentences(skill_id)

    for row in batch_rows:
        row["arm"] = arm
        row["card_copy"] = row["status"] == "saved" and is_card_copy(row, card_sentences)
        result_rows.append(row)


def main(arguments):
    parser = argparse.ArgumentParser(description="Experiment B: the rule card in the creation prompt.")
    parser.add_argument("--skills", nargs="+", required=True)
    parser.add_argument("--rounds", type=int, default=2, help="batches per arm and per skill")
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--max-requests", type=int, required=True)
    options = parser.parse_args(arguments)

    database_copy.make_test_copy(db.REAL_DATABASE_PATH, EXPERIMENT_DATABASE_PATH)
    db.init_db(EXPERIMENT_DATABASE_PATH)
    print("Working on the copy:", EXPERIMENT_DATABASE_PATH)

    result_rows = []
    busy_in_a_row = 0
    log_lines_at_start = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH)
    batch_number = 0
    stopped = False

    for round_number in range(1, options.rounds + 1):
        for skill_id in options.skills:
            for arm in ARMS:
                requests_used = frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start

                if busy_in_a_row >= frames_experiment.BUSY_STOPS_IN_A_ROW:
                    print("Stopped: the AI was busy", busy_in_a_row, "times in a row.")
                    stopped = True
                elif requests_used + frames_experiment.MAX_REQUESTS_PER_BATCH > options.max_requests:
                    print("Stopped: the next batch could go over the cap (" + str(requests_used) + " used of "
                          + str(options.max_requests) + ").")
                    stopped = True

                if stopped:
                    break

                batch_number = batch_number + 1

                try:
                    run_one_batch(arm, skill_id, batch_number, result_rows)
                    busy_in_a_row = 0
                except llm.AIUnavailableError as error:
                    busy_in_a_row = busy_in_a_row + 1
                    print("  busy:", error)
                except llm.AIError as error:
                    print("  AI error (" + type(error).__name__ + "):", error)

                # Written after every batch, so a stop loses nothing.
                options.output.parent.mkdir(parents=True, exist_ok=True)
                pd.DataFrame(result_rows, columns=RESULT_COLUMNS).to_csv(options.output, index=False,
                                                                         encoding="utf-8")
                time.sleep(frames_experiment.PAUSE_SECONDS)

            if stopped:
                break

        if stopped:
            break

    print("Requests used:", frames_experiment.count_log_lines(frames_experiment.AI_LOG_PATH) - log_lines_at_start)
    print("Results:", options.output)


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→": print() would crash (UnicodeEncodeError).
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
