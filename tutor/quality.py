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

from tutor import db, fixed_bank, prompts

MINIMUM_BAD_SENTENCES = 3
MAXIMUM_BAD_RATE = 0.30

# When I have looked at a paused skill: skill_id → "YYYY-MM-DD". Exercises created before that day stop counting,
# so the skill starts again from zero.
# 2026-12-07: present_simple, baseline experiment (the real prompt + the solver): 2 bad of 10 in the blind check
# (eval/experiments/baseline_group1_2026-12-07.csv), under 30%, so it comes back (my rule of 2026-12-07).
# 2026-12-07: there_is_are, the same baseline: 0 bad of 5 (eval/experiments/baseline_group1b_2026-12-07.csv), back.
# 2026-12-07: the code checks of tutor/skill_checks.py measured (eval/experiments/checks_group2_3*_2026-12-07.csv):
# conditional_first 1 bad of 5, conditional_third 1 of 6, irregular_verbs 0 of 5, modals_base_verb 0 of 5: back.
# 2026-12-07: present_continuous with its new signal check: 1 bad of 5
# (eval/experiments/checks_present_continuous_2026-12-07.csv), back.
# 2026-12-07: adverb_position, the real prompt in two runs: 5 bad of 14, then 1 of 15 (6 of 29, 21%), back. The
# clue rule arm (eval/experiments/adverb_clue_2026-12-07.csv) changed nothing: Gemini ignored it.
SKILLS_CHECKED_AFTER_PAUSE = {"present_simple": "2026-12-07", "there_is_are": "2026-12-07",
                              "conditional_first": "2026-12-07", "conditional_third": "2026-12-07",
                              "irregular_verbs": "2026-12-07", "modals_base_verb": "2026-12-07",
                              "present_continuous": "2026-12-07", "adverb_position": "2026-12-07"}

# My rule (2026-12-04): a prompt change resets the counts of rule d, but a skill paused by hand stays paused until
# its experiment passes (a bad rate under 30%, checked by hand); only then is it removed from this list.
# Paused by hand, whatever the numbers say: skill_id → the reason shown on the page (2026-12-04). A new prompt version
# starts a skill from zero, so without this list a changed prompt would un-pause a skill before anybody checked that
# the change works. Take a skill out only after an experiment shows a bad rate under 30%.
# Only refill_stock() reads it: exercises.create_gap_exercises() itself still works, for the experiments.
# 2026-12-04 frames experiment (eval/experiments/frames_2026-12-04.csv): subject_pronouns 2 bad of 10 → un-paused;
# the other two are still bad, for the reasons below.
# 2026-12-04, second frames experiment: possessive_pronouns 11 bad of 15, adjective_position 3 bad of 9. My decision:
# no more Gemini for them; they use the fixed bank (tutor/fixed_bank.py), so they left this list.
MANUALLY_PAUSED_SKILLS = {}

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


def keep_counted_exercises(quality_table, version_for_skill, checked_dates):
    # Only the current prompt version of each skill, and only exercises created on or after the "checked" day of
    # their skill. version_for_skill: a function skill_id → the current version (frames give some skills their own).
    kept_rows = []

    for row_index, exercise_row in quality_table.iterrows():
        if exercise_row["prompt_version"] != version_for_skill(exercise_row["skill_id"]):
            continue

        checked_date = checked_dates.get(exercise_row["skill_id"])

        # ISO dates compare as text: "2026-12-03T18:45:55+00:00" >= "2026-12-04" is False.
        if checked_date is not None and exercise_row["created_at"] < checked_date:
            continue

        kept_rows.append(row_index)

    return quality_table.loc[kept_rows]


def is_paused(exercise_count, bad_count):
    if bad_count < MINIMUM_BAD_SENTENCES:
        return False

    return bad_count / exercise_count > MAXIMUM_BAD_RATE


def compute_skill_quality(quality_table, version_for_skill, checked_dates=SKILLS_CHECKED_AFTER_PAUSE):
    # One row per skill with counted exercises: skill_id, exercises, bad, bad_rate, paused. Worst first.
    counted_table = keep_counted_exercises(quality_table, version_for_skill, checked_dates)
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
    skill_table = compute_skill_quality(quality_table, prompts.get_gap_exercise_batch_prompt_version)
    paused_skill_ids = list(skill_table.loc[skill_table["paused"], "skill_id"])

    # The skills paused by hand, even when their numbers are good (or when they have no counted exercise yet).
    for skill_id in MANUALLY_PAUSED_SKILLS:
        if skill_id not in paused_skill_ids:
            paused_skill_ids.append(skill_id)

    # A fixed-bank skill is never paused (2026-12-04): it asks the AI for nothing, so the page never shows a pause
    # message for it, even when its old Gemini sentences have a bad rate.
    not_bank_skill_ids = []

    for skill_id in paused_skill_ids:
        if skill_id not in fixed_bank.FIXED_BANK_SKILL_IDS:
            not_bank_skill_ids.append(skill_id)

    return not_bank_skill_ids


def describe_pause(skill_id, database_path=db.DEFAULT_DATABASE_PATH):
    # The message for the page, with the numbers behind the pause (or the reason, for a skill paused by hand).
    if skill_id in MANUALLY_PAUSED_SKILLS:
        return ("New sentences for " + skill_id + " are paused: " + MANUALLY_PAUSED_SKILLS[skill_id]
                + ". Choose another skill.")

    quality_table = read_exercise_quality(database_path)
    skill_table = compute_skill_quality(quality_table, prompts.get_gap_exercise_batch_prompt_version)
    skill_row = skill_table[skill_table["skill_id"] == skill_id].iloc[0]

    return ("New sentences for " + skill_id + " are paused: " + str(skill_row["bad"]) + " of its "
            + str(skill_row["exercises"]) + " sentences were reported as bad. Choose another skill.")
