"""Quality per skill: a skill whose new exercises are often bad stops creating new ones (strategy d, 2026-12-03).

Bad rate of a skill = its exercises reported as bad sentences / its exercises created, counting only:
- fill-the-gap Practice exercises made with the CURRENT batch prompt (a new prompt version starts from zero, so a
  fixed prompt is not stopped by the mistakes of the old one);
- exercises created on or after the date in SKILLS_CHECKED_AFTER_PAUSE, when I looked at a paused skill.

A skill is paused (my rule, 2026-12-03, second version): at least 3 bad sentences AND a bad rate above 30%.
No minimum number of exercises: the first version asked for 8, but that kept 3 skills with 5 of 5 bad running.
2 bad of 5 can still be bad luck, so 3 bad sentences are needed. A paused skill still uses its stock; it only
creates no new batch until I look at it.
"""

import pandas as pd

from tutor import db, prompts

MINIMUM_BAD_SENTENCES = 3
MAXIMUM_BAD_RATE = 0.30

# When I have looked at a paused skill: skill_id → "YYYY-MM-DD". Exercises created before that day stop counting,
# so the skill starts again from zero. Empty for now.
SKILLS_CHECKED_AFTER_PAUSE = {}

QUALITY_SQL = """
SELECT exercises.id, exercises.skill_id, exercises.prompt_version, exercises.created_at,
       EXISTS (SELECT 1 FROM problem_reports
               WHERE problem_reports.exercise_id = exercises.id AND problem_reports.kind = 'bad_sentence') AS is_bad
FROM exercises
WHERE exercises.section = 'practice' AND exercises.exercise_type = 'gap'
"""


class SkillPausedError(Exception):
    """New exercises for this skill are paused (too many bad sentences). Not an AI error: trying again does not help."""


def read_exercise_quality(database_path):
    with db.connect(database_path) as connection:
        return pd.read_sql_query(QUALITY_SQL, connection)


def keep_counted_exercises(quality_table, prompt_version, checked_dates):
    # Only the current prompt version, and only exercises created on or after the "checked" day of their skill.
    counted_table = quality_table[quality_table["prompt_version"] == prompt_version]
    kept_rows = []

    for row_index, exercise_row in counted_table.iterrows():
        checked_date = checked_dates.get(exercise_row["skill_id"])

        # ISO dates compare as text: "2026-12-03T18:45:55+00:00" >= "2026-12-04" is False.
        if checked_date is not None and exercise_row["created_at"] < checked_date:
            continue

        kept_rows.append(row_index)

    return counted_table.loc[kept_rows]


def is_paused(exercise_count, bad_count):
    if bad_count < MINIMUM_BAD_SENTENCES:
        return False

    return bad_count / exercise_count > MAXIMUM_BAD_RATE


def compute_skill_quality(quality_table, prompt_version, checked_dates=SKILLS_CHECKED_AFTER_PAUSE):
    # One row per skill with counted exercises: skill_id, exercises, bad, bad_rate, paused. Worst first.
    counted_table = keep_counted_exercises(quality_table, prompt_version, checked_dates)
    skill_rows = []

    for skill_id, skill_exercises in counted_table.groupby("skill_id"):
        exercise_count = len(skill_exercises)
        bad_count = int(skill_exercises["is_bad"].sum())
        skill_rows.append({"skill_id": skill_id, "exercises": exercise_count, "bad": bad_count,
                           "bad_rate": bad_count / exercise_count, "paused": is_paused(exercise_count, bad_count)})

    skill_table = pd.DataFrame(skill_rows, columns=["skill_id", "exercises", "bad", "bad_rate", "paused"])

    return skill_table.sort_values(["bad_rate", "exercises"], ascending=False).reset_index(drop=True)


def find_paused_skill_ids(database_path=db.DEFAULT_DATABASE_PATH):
    quality_table = read_exercise_quality(database_path)
    skill_table = compute_skill_quality(quality_table, prompts.get_gap_exercise_batch_prompt_version())

    return list(skill_table.loc[skill_table["paused"], "skill_id"])


def describe_pause(skill_id, database_path=db.DEFAULT_DATABASE_PATH):
    # The message for the page, with the numbers behind the pause.
    quality_table = read_exercise_quality(database_path)
    skill_table = compute_skill_quality(quality_table, prompts.get_gap_exercise_batch_prompt_version())
    skill_row = skill_table[skill_table["skill_id"] == skill_id].iloc[0]

    return ("New sentences for " + skill_id + " are paused: " + str(skill_row["bad"]) + " of its "
            + str(skill_row["exercises"]) + " sentences were reported as bad. Choose another skill.")
