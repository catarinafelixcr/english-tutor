"""Mastery score per skill (new, weak, learning, strong) and "you must study X" recommendations. (Step 3)

Part 1 (2026-12-04): the score and the status of each skill. Plain pandas, no screen, no AI.

Which answers count (PLAN.md, Step 3, and my decisions of 2026-12-04):
- One answer = one submission: only its TARGETED row (the tested skill), and only the FIRST try (try_number = 1).
- Left out: an answer I saw (help level 4); every answer on an exercise reported as a bad sentence; an answer
  reported as a wrong grade (by submission id); a fixed-bank sentence seen again less than 7 days after the last
  time, in ANY exercise type (Fill the gap, Fix the error, Word order: my rule, 2026-12-19). I might remember the
  sentence, not the rule; the first time always counts.
- Old rows with no help level are read as level 1 (no help).

Points: correct = 1; correct after the hint or the rule (help level 2 or 3) = 0.5; partial = 0.5; wrong = 0.

The score of a skill is the average of the points of its last 10 counted answers, so old mistakes do not count
forever. Status: new (under 5 counted answers), weak (under 60%), strong (over 85% AND at least 10 counted answers:
5 right answers can be luck or easy sentences), learning (the rest; exactly 60% and exactly 85% are learning).

Detected rows never change the score. A skill with 3 detected mistakes in the last 14 days gets a warning;
naturalness rows never count. The rows stay in the attempts table: only this file leaves them out.

Part 2 (2026-12-04): recommend() (the weakest skills), and after each finished exercise in Practice the "you must
study X" box (when the tested skill is weak, once per skill per Lisbon day) and the "seen" line (a bank answer that
does not count).
"""

import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd

from tutor import db, fixed_bank, help_ladder, skills, style

SCORE_WINDOW = 10
MINIMUM_ANSWERS = 5
MINIMUM_ANSWERS_FOR_STRONG = 10
WEAK_BELOW = 0.60
STRONG_ABOVE = 0.85

BANK_REPEAT_MINIMUM_DAYS = 7
WARNING_DAYS = 14
WARNING_MISTAKES = 3

STATS_COLUMNS = ["skill_id", "answers", "score", "status", "last_answer", "warning"]

# My rule 4 of the plan for the two new types (2026-12-11): an answer of these types graded by the AI does not count
# until the AI grading of the type agrees with 10 gold rows at 90% or more. Answers graded by code always count.
AI_GRADING_NOT_TRUSTED_YET_TYPES = ["fix_error", "word_order"]

AI_NOT_COUNTED_LINE = "Graded by the AI: in Fix the error this does not count for your score yet."

RECOMMENDED_SKILL_COUNT = 3
RECOMMENDED_STATUSES = ["weak", "learning"]

# Days for "once a day" are Lisbon days (PLAN.md, Step 1: Steps 3 and 7 count days in Europe/Lisbon).
LOCAL_TIME_ZONE = ZoneInfo("Europe/Lisbon")
STUDY_NOTICE_KIND = "study_now"


# ---------- one answer ----------

def count_points(verdict, help_level):
    if verdict == "wrong":
        return 0.0

    if verdict == "partial":
        return 0.5

    # Right, but after the hint or the rule: half, like partial (my decision, 2026-12-04).
    if help_level in [help_ladder.HINT, help_ladder.RULE]:
        return 0.5

    return 1.0


# ---------- which answers count ----------

def find_reported_ids(reports):
    # The exercises reported as a bad sentence, and the submissions reported as a wrong grade.
    bad_sentence_reports = reports[reports["kind"] == "bad_sentence"]
    wrong_grade_reports = reports[reports["kind"] == "wrong_grade"]

    return set(bad_sentence_reports["exercise_id"]), set(wrong_grade_reports["submission_id"])


def find_early_bank_repeats(first_tries, bank_sentence_keys):
    # The submissions of a bank sentence seen again less than 7 days after the time before, in any exercise type.
    # bank_sentence_keys: exercise id → sentence key (fixed_bank.get_bank_sentence_keys()).
    bank_tries = first_tries[first_tries["exercise_id"].isin(list(bank_sentence_keys))].copy()
    bank_tries["sentence_key"] = bank_tries["exercise_id"].map(bank_sentence_keys)
    bank_tries = bank_tries.sort_values(["sentence_key", "created_at", "id"])

    # For each answer, the time of the answer before it on the same sentence (empty for the first time).
    previous_seen_at = bank_tries.groupby("sentence_key")["created_at"].shift(1)
    time_since_last_seen = bank_tries["created_at"] - previous_seen_at
    seen_too_soon = time_since_last_seen < pd.Timedelta(days=BANK_REPEAT_MINIMUM_DAYS)

    return set(bank_tries.loc[seen_too_soon, "submission_id"])


def get_sentence_keys(attempts, database_path):
    # exercise id → sentence key, for every sentence where "seen less than 7 days ago" matters: the bank sentences (in
    # every exercise type), and every exercise that came back in Review (Step 7): the next day I may remember the
    # sentence, not the rule.
    sentence_keys = fixed_bank.get_bank_sentence_keys(database_path)

    for exercise_id in attempts[attempts["section"] == "review"]["exercise_id"].unique():
        if exercise_id not in sentence_keys:
            sentence_keys[exercise_id] = "exercise " + str(exercise_id)

    return sentence_keys


def keep_counted_answers(attempts, reports, bank_sentence_keys, untrusted_ai_exercise_ids=()):
    # The answers that count for mastery, oldest first, with a "points" column.
    first_tries = attempts[(attempts["source"] == "targeted") & (attempts["try_number"] == 1)].copy()
    first_tries["help_level"] = first_tries["help_level"].fillna(help_ladder.NO_HELP).astype(int)

    bad_exercise_ids, wrong_grade_submission_ids = find_reported_ids(reports)
    early_repeat_submission_ids = find_early_bank_repeats(first_tries, bank_sentence_keys)

    saw_the_answer = first_tries["help_level"] == help_ladder.SHOW_ANSWER
    on_a_bad_sentence = first_tries["exercise_id"].isin(bad_exercise_ids)
    reported_as_wrong_grade = first_tries["submission_id"].isin(wrong_grade_submission_ids)
    early_bank_repeat = first_tries["submission_id"].isin(early_repeat_submission_ids)
    graded_by_untrusted_ai = (first_tries["exercise_id"].isin(list(untrusted_ai_exercise_ids))
                              & (first_tries["graded_by"] == "ai"))
    left_out = saw_the_answer | on_a_bad_sentence | reported_as_wrong_grade | early_bank_repeat | graded_by_untrusted_ai

    counted_answers = first_tries[~left_out].sort_values(["created_at", "id"]).copy()
    points = []

    for verdict, help_level in zip(counted_answers["verdict"], counted_answers["help_level"]):
        points.append(count_points(verdict, help_level))

    counted_answers["points"] = points

    return counted_answers


def get_untrusted_ai_exercise_ids(database_path=db.DEFAULT_DATABASE_PATH):
    untrusted_ai_exercise_ids = []

    for exercise_type in AI_GRADING_NOT_TRUSTED_YET_TYPES:
        untrusted_ai_exercise_ids = untrusted_ai_exercise_ids + db.get_exercise_ids_by_type(exercise_type,
                                                                                              database_path)

    return untrusted_ai_exercise_ids


# ---------- one skill ----------

def get_status(answer_count, score):
    if answer_count < MINIMUM_ANSWERS:
        return "new"

    if score < WEAK_BELOW:
        return "weak"

    if score > STRONG_ABOVE and answer_count >= MINIMUM_ANSWERS_FOR_STRONG:
        return "strong"

    return "learning"


def count_recent_detected_mistakes(attempts, now):
    # {skill id: detected mistakes in the last 14 days}. Never naturalness. Counted once per exercise on screen
    # (first_submission_id): the same slip in a rewrite of the same text (Step 4) is not a second mistake.
    since = now - timedelta(days=WARNING_DAYS)
    detected_mistakes = attempts[(attempts["source"] == "detected") & (attempts["verdict"] != "correct")
                                 & (attempts["error_type"] != "naturalness") & (attempts["created_at"] >= since)]

    return detected_mistakes.groupby("skill_id")["first_submission_id"].nunique().to_dict()


def find_warning_skill_ids(attempts, now):
    # Skills with at least 3 detected mistakes in the last 14 days.
    warning_skill_ids = set()

    for skill_id, mistake_count in count_recent_detected_mistakes(attempts, now).items():
        if mistake_count >= WARNING_MISTAKES:
            warning_skill_ids.add(skill_id)

    return warning_skill_ids


def skill_stats(counted_answers, attempts, now):
    # One row per skill with a counted answer or a warning: skill_id, answers, score (0 to 1, empty with no
    # answer), status, last_answer, warning.
    warning_skill_ids = find_warning_skill_ids(attempts, now)
    skill_ids = sorted(set(counted_answers["skill_id"]) | warning_skill_ids)
    stats_rows = []

    for skill_id in skill_ids:
        skill_answers = counted_answers[counted_answers["skill_id"] == skill_id]
        answer_count = len(skill_answers)
        score = None
        last_answer = None

        if answer_count > 0:
            score = skill_answers["points"].tail(SCORE_WINDOW).mean()
            last_answer = skill_answers["created_at"].max()

        stats_rows.append({"skill_id": skill_id, "answers": answer_count, "score": score,
                           "status": get_status(answer_count, score), "last_answer": last_answer,
                           "warning": skill_id in warning_skill_ids})

    return pd.DataFrame(stats_rows, columns=STATS_COLUMNS)


def load_skill_stats(database_path=db.DEFAULT_DATABASE_PATH, now=None):
    # The stats of every skill, from the database.
    if now is None:
        now = datetime.now(timezone.utc)

    attempts = db.get_attempts(None, database_path)
    reports = db.get_problem_reports(database_path)
    bank_sentence_keys = get_sentence_keys(attempts, database_path)
    untrusted_ai_exercise_ids = get_untrusted_ai_exercise_ids(database_path)
    counted_answers = keep_counted_answers(attempts, reports, bank_sentence_keys, untrusted_ai_exercise_ids)

    return skill_stats(counted_answers, attempts, now)


# ---------- recommendations (Part 2) ----------

def get_recommend_sort_key(stats_row):
    # Weak before learning; my level and below before higher levels; then the lowest score first.
    status_position = RECOMMENDED_STATUSES.index(stats_row["status"])
    above_my_level = stats_row["above_my_level"]

    return (status_position, above_my_level, stats_row["score"], stats_row["skill_id"])


def recommend(stats, level):
    # The skill ids to study first (at most 3). Never new or strong skills (not enough answers, or nothing to fix),
    # never the general skills (writing_general, listening, speaking).
    allowed_levels = skills.VALID_LEVELS[:skills.VALID_LEVELS.index(level) + 1]
    candidate_rows = []

    for stats_row in stats.to_dict("records"):
        if stats_row["status"] not in RECOMMENDED_STATUSES:
            continue

        skill = skills.get_skill(stats_row["skill_id"])

        if skill["category"] == "general":
            continue

        stats_row["above_my_level"] = skill["level"] not in allowed_levels
        candidate_rows.append(stats_row)

    candidate_rows.sort(key=get_recommend_sort_key)
    recommended_skill_ids = []

    for stats_row in candidate_rows[:RECOMMENDED_SKILL_COUNT]:
        recommended_skill_ids.append(stats_row["skill_id"])

    return recommended_skill_ids


# ---------- after one finished exercise in Practice (Part 2) ----------

def get_local_day(moment):
    return moment.astimezone(LOCAL_TIME_ZONE).date().isoformat()


def find_early_bank_repeat(attempts, bank_sentence_keys, first_submission_id):
    # The days since I last saw this bank sentence (in any exercise type), when this answer does NOT count (seen less
    # than 7 days ago); None when it counts or is not a bank sentence. Whole days, rounded down: 0 = earlier today or
    # less than 24 hours.
    first_tries = attempts[(attempts["source"] == "targeted") & (attempts["try_number"] == 1)]
    this_answer = first_tries[first_tries["submission_id"] == first_submission_id]

    if len(this_answer) == 0:
        return None

    exercise_id = this_answer["exercise_id"].iloc[0]

    if exercise_id not in bank_sentence_keys:
        return None

    same_sentence_ids = []

    for other_exercise_id, sentence_key in bank_sentence_keys.items():
        if sentence_key == bank_sentence_keys[exercise_id]:
            same_sentence_ids.append(other_exercise_id)

    answered_at = this_answer["created_at"].iloc[0]
    earlier_tries = first_tries[first_tries["exercise_id"].isin(same_sentence_ids)
                                & (first_tries["created_at"] < answered_at)]

    if len(earlier_tries) == 0:
        return None

    time_since_last_seen = answered_at - earlier_tries["created_at"].max()

    if time_since_last_seen >= pd.Timedelta(days=BANK_REPEAT_MINIMUM_DAYS):
        return None

    return math.floor(time_since_last_seen / pd.Timedelta(days=1))


def was_graded_by_untrusted_ai(attempts, untrusted_ai_exercise_ids, first_submission_id):
    # True when the first try of this exercise is a fix-the-error (or word-order) answer graded by the AI.
    first_try_rows = attempts[(attempts["submission_id"] == first_submission_id) & (attempts["source"] == "targeted")]

    for exercise_id, graded_by in zip(first_try_rows["exercise_id"], first_try_rows["graded_by"]):
        if graded_by == "ai" and exercise_id in untrusted_ai_exercise_ids:
            return True

    return False


def make_seen_line(days_since_seen):
    if days_since_seen is None:
        return ""

    if days_since_seen == 0:
        seen_text = "Seen earlier today"
    elif days_since_seen == 1:
        seen_text = "Seen 1 day ago"
    else:
        seen_text = "Seen " + str(days_since_seen) + " days ago"

    return seen_text + ": this answer does not count for your score."


# ---------- the words on the screen (Step 3b, docs/DESIGN.md sections 2 and 8) ----------

def make_points_text(points):
    # 4.0 → "4", 4.5 → "4.5" (a partial answer, or a right answer after a hint, counts as half).
    rounded_points = round(points * 2) / 2

    if rounded_points == int(rounded_points):
        return str(int(rounded_points))

    return str(rounded_points)


def count_answers_in_score(answers):
    return min(answers, SCORE_WINDOW)


def make_score_line(score, answers):
    # "4 of your last 10 answers were right": easier to picture than "40%".
    answers_in_score = count_answers_in_score(answers)

    return (make_points_text(score * answers_in_score) + " of your last " + str(answers_in_score)
            + " answers were right")


def make_short_score_line(score, answers):
    # "4 of 10 right", for lists.
    answers_in_score = count_answers_in_score(answers)

    return make_points_text(score * answers_in_score) + " of " + str(answers_in_score) + " right"


def get_skill_status(stats, skill_id):
    # The status of one skill in a skill_stats() table; a skill with no counted answer is "new".
    skill_rows = stats[stats["skill_id"] == skill_id]

    if len(skill_rows) == 0:
        return "new"

    return skill_rows.iloc[0]["status"]


def make_status_change_line(skill_id, status_before, status_after):
    # "Verb to be: needs work → learning", or "" when the status did not change.
    if status_before == status_after:
        return ""

    return (skills.get_skill(skill_id)["name"] + ": " + style.status_words(status_before) + " → "
            + style.status_words(status_after))


def make_study_message(stats_row):
    skill_name = skills.get_skill(stats_row["skill_id"])["name"]

    return "**" + skill_name + "** needs work: " + make_score_line(stats_row["score"], stats_row["answers"]) + "."


def check_after_answer(first_submission_id, skill_id, database_path=db.DEFAULT_DATABASE_PATH, now=None):
    # After one finished exercise: {"study_message": "" or the box text, "seen_line": "" or the caption,
    # "status_change": "" or "Verb to be: needs work → learning"}.
    # The box: the tested skill is weak after this answer, and the box was not shown for it today (my rule,
    # 2026-12-04: new → weak shows it too, and a skill that stays weak gets one reminder per day). Calling this
    # records the box as shown.
    # The status before = the same calculation without the rows of this exercise (all its tries).
    if now is None:
        now = datetime.now(timezone.utc)

    attempts = db.get_attempts(None, database_path)
    reports = db.get_problem_reports(database_path)
    bank_sentence_keys = get_sentence_keys(attempts, database_path)
    untrusted_ai_exercise_ids = get_untrusted_ai_exercise_ids(database_path)
    counted_answers = keep_counted_answers(attempts, reports, bank_sentence_keys, untrusted_ai_exercise_ids)
    stats = skill_stats(counted_answers, attempts, now)

    attempts_before = attempts[attempts["first_submission_id"] != first_submission_id]
    counted_answers_before = keep_counted_answers(attempts_before, reports, bank_sentence_keys,
                                                  untrusted_ai_exercise_ids)
    stats_before = skill_stats(counted_answers_before, attempts_before, now)
    status_change = make_status_change_line(skill_id, get_skill_status(stats_before, skill_id),
                                            get_skill_status(stats, skill_id))

    seen_line = make_seen_line(find_early_bank_repeat(attempts, bank_sentence_keys, first_submission_id))

    if seen_line == "" and was_graded_by_untrusted_ai(attempts, untrusted_ai_exercise_ids, first_submission_id):
        seen_line = AI_NOT_COUNTED_LINE
    study_message = ""
    skill_rows = stats[stats["skill_id"] == skill_id]
    today = get_local_day(now)

    if len(skill_rows) == 1 and skill_rows.iloc[0]["status"] == "weak":
        if not db.notice_was_shown(skill_id, STUDY_NOTICE_KIND, today, database_path):
            study_message = make_study_message(skill_rows.iloc[0])
            db.save_notice_shown(skill_id, STUDY_NOTICE_KIND, today, database_path)

    return {"study_message": study_message, "seen_line": seen_line, "status_change": status_change}
