"""Today's numbers for Home (Step 3, Part 4, 2026-12-04): answers per day, the daily goal and the streak. No AI.

An "answer" = one finished exercise (one first try), in any section, whatever the verdict, reported or not: the
daily goal is about effort, not the score. Days are Lisbon days (PLAN.md: Steps 3 and 7 count days in Lisbon).
"""

from datetime import datetime, timedelta, timezone

from tutor import db, lessons, mastery

DEFAULT_DAILY_GOAL = 15
MINIMUM_DAILY_GOAL = 1
MAXIMUM_DAILY_GOAL = 200
DAILY_GOAL_SETTING_KEY = "daily_goal"


# ---------- the daily goal ----------

def get_daily_goal(database_path=db.DEFAULT_DATABASE_PATH):
    saved_goal = db.get_setting(DAILY_GOAL_SETTING_KEY, str(DEFAULT_DAILY_GOAL), database_path)

    # A broken value (edited by hand) never breaks Home: the default comes back.
    if not saved_goal.isdigit():
        return DEFAULT_DAILY_GOAL

    goal = int(saved_goal)

    if goal < MINIMUM_DAILY_GOAL or goal > MAXIMUM_DAILY_GOAL:
        return DEFAULT_DAILY_GOAL

    return goal


def save_daily_goal(goal, database_path=db.DEFAULT_DATABASE_PATH):
    if goal < MINIMUM_DAILY_GOAL or goal > MAXIMUM_DAILY_GOAL:
        raise ValueError("the daily goal must be between " + str(MINIMUM_DAILY_GOAL) + " and "
                         + str(MAXIMUM_DAILY_GOAL))

    db.save_setting(DAILY_GOAL_SETTING_KEY, int(goal), database_path)


# In these sections a finished answer may have no targeted row (only detected ones, or a study row).
ALWAYS_AN_ANSWER_SECTIONS = ["writing", "translate", "review", "speaking"]


# ---------- answers per day and the streak ----------

def count_answers_by_day(attempts):
    # {"2026-12-04": 12, ...}: finished exercises per Lisbon day (the targeted row of the first try).
    # A checked text in Writing is one answer too; with mistakes it has only detected rows (Step 4).
    # A word explained in Translate has source "study", also when it comes back in Review.
    is_an_answer = (attempts["source"] == "targeted") | attempts["section"].isin(ALWAYS_AN_ANSWER_SECTIONS)
    first_tries = attempts[is_an_answer & (attempts["try_number"] == 1)]
    answers_by_day = {}

    for answered_at in first_tries.drop_duplicates("submission_id")["created_at"]:
        day = mastery.get_local_day(answered_at)
        answers_by_day[day] = answers_by_day.get(day, 0) + 1

    return answers_by_day


def compute_streak(answers_by_day, goal, today):
    # Days in a row with the goal reached, ending today (if today's goal is reached) or yesterday (if not yet:
    # the streak is not broken until the day ends). today: a date.
    day = today

    if answers_by_day.get(day.isoformat(), 0) < goal:
        day = day - timedelta(days=1)

    streak = 0

    while answers_by_day.get(day.isoformat(), 0) >= goal:
        streak = streak + 1
        day = day - timedelta(days=1)

    return streak


def get_today_numbers(database_path=db.DEFAULT_DATABASE_PATH, now=None):
    # {"answers_today", "goal", "streak", "goal_reached"} for Home.
    if now is None:
        now = datetime.now(timezone.utc)

    answers_by_day = count_answers_by_day(db.get_attempts(None, database_path))
    goal = get_daily_goal(database_path)
    today = now.astimezone(mastery.LOCAL_TIME_ZONE).date()
    answers_today = answers_by_day.get(today.isoformat(), 0)

    return {"answers_today": answers_today, "goal": goal, "streak": compute_streak(answers_by_day, goal, today),
            "goal_reached": answers_today >= goal}


# ---------- the daily bar (Home and Practice, docs/DESIGN.md section 8) ----------

def make_daily_text(today_numbers):
    # Over the thin bar: "Today 12 / 15", and "Today's goal: done." once reached. No colour, no icon.
    daily_text = "Today " + str(today_numbers["answers_today"]) + " / " + str(today_numbers["goal"])

    if today_numbers["goal_reached"]:
        daily_text = daily_text + " · Today's goal: done."

    return daily_text


def get_daily_fraction(today_numbers):
    return min(today_numbers["answers_today"] / today_numbers["goal"], 1.0)


def make_streak_text(streak):
    if streak == 1:
        return "Streak: 1 day"

    return "Streak: " + str(streak) + " days"


# ---------- the AI counter in the menu ----------

NEAR_THE_LIMIT_SHARE = 0.9


def make_ai_usage_text(usage):
    # ("AI today: 37 / 480", near the limit True/False), or None when the counter is hidden
    # (llm.describe_usage_today). My wording (Step 3 decision); a plain grey line, orange near the limit.
    if usage is None:
        return None

    usage_text = "AI today: " + str(usage["used"]) + " / " + str(usage["stop_at"])
    near_the_limit = usage["used"] >= NEAR_THE_LIMIT_SHARE * usage["stop_at"]

    return usage_text, near_the_limit


# ---------- the warnings on Home ----------

def find_warnings(stats, database_path=db.DEFAULT_DATABASE_PATH, now=None):
    # [(skill id, mistakes in 14 days)] for the skills with a warning (3 detected mistakes in 14 days,
    # mastery.find_warning_skill_ids) that I can practise in 5 sentences.
    if now is None:
        now = datetime.now(timezone.utc)

    mistake_counts = mastery.count_recent_detected_mistakes(db.get_attempts(None, database_path), now)
    warnings = []

    for stats_row in stats.to_dict("records"):
        if stats_row["warning"] and lessons.can_practise(stats_row["skill_id"]):
            warnings.append((stats_row["skill_id"], mistake_counts.get(stats_row["skill_id"], 0)))

    return warnings
