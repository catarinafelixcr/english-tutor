"""Refill the exercise stock of the REAL database, with a request cap (2026-12-05).

    python -m scripts.refill_stock --max-requests 80
    python -m scripts.refill_stock --max-requests 20 --skills past_simple wish    (only these skills)

It uses the normal Practice path, exercises.refill_stock(): one create request for a batch of 5, then the blind
solver; only the sentences the code and the solver keep are saved. Not an experiment: nothing is compared, the
prompt is the real one, and the sentences go to my real stock (like Practice does).

Which skills: every fill-the-gap skill, but never a fixed-bank skill (no AI for them) and never a paused skill.
The skill with the FEWEST unanswered sentences first; the counts are read again after every batch. Each batch is
made at the skill's own level (Practice shows the stock of the level I choose), with a random topic.

The cap counts the lines of logs/ai_log.jsonl (every request sent, retries included) and stops BEFORE a batch that
could go over it: one batch can use up to llm.MAX_REQUESTS_PER_BUDGET requests. It also stops after a few busy
batches in a row, and at once at the daily limit.
At the end it prints the ids of the new exercises, for the hand check.
"""

import argparse
import sys
import time

from tutor import db, exercises, fixed_bank, llm, quality, skills

BUSY_BATCHES_BEFORE_STOP = 3
PAUSE_SECONDS = 3


def count_log_lines(log_path=llm.LOG_PATH):
    if not log_path.exists():
        return 0

    with open(log_path, encoding="utf-8") as log_file:
        return len(log_file.readlines())


def choose_refill_skill_ids(paused_skill_ids):
    # Every fill-the-gap skill that may ask the AI: no bank skill, no paused skill. In the order of skills.py.
    refill_skill_ids = []

    for skill in skills.get_fill_the_gap_skills():
        if skill["id"] in fixed_bank.FIXED_BANK_SKILL_IDS:
            continue

        if skill["id"] in paused_skill_ids:
            continue

        refill_skill_ids.append(skill["id"])

    return refill_skill_ids


def count_stock(skill_id, database_path):
    # The unanswered sentences of one skill at its own level (the ones Practice can show), reported ones left out.
    level = skills.get_skill(skill_id)["level"]

    return len(exercises.get_usable_stock(level, skill_id, None, database_path))


def choose_next_skill_id(stock_counts, skill_ids_to_skip):
    # The skill with the fewest sentences; on a tie, the first one in the order of the dict (skills.py order).
    # None when every skill is skipped.
    next_skill_id = None

    for skill_id, stock_count in stock_counts.items():
        if skill_id in skill_ids_to_skip:
            continue

        if next_skill_id is None or stock_count < stock_counts[next_skill_id]:
            next_skill_id = skill_id

    return next_skill_id


def can_start_a_batch(requests_used, max_requests):
    return requests_used + llm.MAX_REQUESTS_PER_BUDGET <= max_requests


def run_refill(max_requests, database_path=db.DEFAULT_DATABASE_PATH, only_skill_ids=None):
    # Returns (the ids of the new exercises, the requests used, the reason it stopped).
    # only_skill_ids: refill only these skills (None = every skill that may ask the AI).
    paused_skill_ids = quality.find_paused_skill_ids(database_path)
    refill_skill_ids = choose_refill_skill_ids(paused_skill_ids)
    stock_counts = {}

    if only_skill_ids is not None:
        refill_skill_ids = [skill_id for skill_id in refill_skill_ids if skill_id in only_skill_ids]

    for skill_id in refill_skill_ids:
        stock_counts[skill_id] = count_stock(skill_id, database_path)

    print("Paused skills (left out):", ", ".join(paused_skill_ids) or "none")
    print("Skills to refill:", len(refill_skill_ids), "| stock before:", sum(stock_counts.values()), "sentences")

    log_lines_at_start = count_log_lines()
    largest_id_at_start = read_largest_exercise_id(database_path)
    skill_ids_to_skip = []
    busy_batches_in_a_row = 0
    stop_reason = "every skill was tried"

    while True:
        requests_used = count_log_lines() - log_lines_at_start

        if not can_start_a_batch(requests_used, max_requests):
            stop_reason = "the request cap (" + str(requests_used) + " of " + str(max_requests) + " used)"
            break

        skill_id = choose_next_skill_id(stock_counts, skill_ids_to_skip)

        if skill_id is None:
            break

        level = skills.get_skill(skill_id)["level"]
        print("Batch for", skill_id, "(" + level + "), stock", stock_counts[skill_id], "...", end=" ", flush=True)

        try:
            exercises.refill_stock(skill_id, level, None, True, database_path)
        except llm.AIDailyLimitError as error:
            stop_reason = "the daily limit: " + str(error)
            print("daily limit")
            break
        except llm.AIConfigurationError as error:
            stop_reason = "a configuration error: " + str(error)
            print("configuration error")
            break
        except quality.SkillPausedError as error:
            # A skill can become paused during the run only if its numbers change; never ask for it again.
            print("paused:", error)
            skill_ids_to_skip.append(skill_id)
            continue
        except llm.AIError as error:
            print(type(error).__name__ + ":", error)
            busy_batches_in_a_row = busy_batches_in_a_row + 1

            if busy_batches_in_a_row >= BUSY_BATCHES_BEFORE_STOP:
                stop_reason = str(BUSY_BATCHES_BEFORE_STOP) + " failed batches in a row"
                break

            time.sleep(PAUSE_SECONDS)
            continue

        busy_batches_in_a_row = 0
        new_count = count_stock(skill_id, database_path)
        print("kept", new_count - stock_counts[skill_id])

        # A batch that kept nothing is not asked again in this run: the next request goes to another skill.
        if new_count == stock_counts[skill_id]:
            skill_ids_to_skip.append(skill_id)

        stock_counts[skill_id] = new_count
        time.sleep(PAUSE_SECONDS)

    new_exercise_ids = read_new_exercise_ids(largest_id_at_start, database_path)
    requests_used = count_log_lines() - log_lines_at_start

    return new_exercise_ids, requests_used, stop_reason


def read_largest_exercise_id(database_path):
    with db.connect(database_path) as connection:
        largest_id = connection.execute("SELECT MAX(id) FROM exercises").fetchone()[0]

    if largest_id is None:
        return 0

    return largest_id


def read_new_exercise_ids(largest_id_at_start, database_path):
    with db.connect(database_path) as connection:
        id_rows = connection.execute("SELECT id FROM exercises WHERE id > ? ORDER BY id",
                                     (largest_id_at_start,)).fetchall()

    new_exercise_ids = []

    for id_row in id_rows:
        new_exercise_ids.append(id_row[0])

    return new_exercise_ids


def main():
    parser = argparse.ArgumentParser(description="Refill the stock of the real database, with a request cap.")
    parser.add_argument("--max-requests", type=int, required=True, help="the most AI requests this run may send")
    parser.add_argument("--skills", nargs="+", choices=[skill["id"] for skill in skills.SKILLS], default=None,
                        help="refill only these skills")
    arguments = parser.parse_args()

    new_exercise_ids, requests_used, stop_reason = run_refill(arguments.max_requests, db.DEFAULT_DATABASE_PATH,
                                                              arguments.skills)

    print()
    print("Stopped:", stop_reason)
    print("Requests used:", requests_used)
    id_texts = []

    for exercise_id in new_exercise_ids:
        id_texts.append(str(exercise_id))

    print("New exercises:", len(new_exercise_ids), "| ids:", " ".join(id_texts))


if __name__ == "__main__":
    # PowerShell can give Python a cp1252 output, which has no "→".
    sys.stdout.reconfigure(encoding="utf-8")
    main()
