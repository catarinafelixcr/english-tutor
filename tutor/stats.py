"""The numbers behind the Progress page (Step 8, 2026-12-19). Every calculation is here and returns a DataFrame or a
plain dict; the page only draws. No AI.

One definition of accuracy, the same as mastery (tutor/mastery.py): first tries, targeted rows, partial = half, help =
half, never a reported answer or an answer I saw. One difference: an answer in Review never counts for mastery within 7
days, but here reviews have their own line, so all of them are counted there.

Days and weeks are Lisbon time. A week starts on Monday.
"""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from tutor import daily, db, mastery, skills, style

PERIOD_WEEKS = {"Last 4 weeks": 4, "Last 12 weeks": 12, "All time": None}
SECTION_NAMES = {"practice": "Practice", "listening": "Listening", "translate": "Translate", "writing": "Writing",
                 "speaking": "Speaking", "review": "Review"}

# Fewer answers than this: grey, "not enough data yet".
MINIMUM_ANSWERS = 5
MINIMUM_ANSWERS_IN_A_WEEK = 10

PATTERN_COUNT = 10
PATTERN_DAYS = 30
PATTERN_EXAMPLES = 2
EXPRESSION_COUNT = 10

# My level estimate: this share of the skills of a level must be strong.
LEVEL_STRONG_SHARE = 0.7

# A text or a conversation with no mistakes saves a correct row of these skills, but one with mistakes saves none:
# counting them would make the accuracy too high.
NOT_IN_ACCURACY_SKILL_IDS = ["writing_general", "speaking"]

NEW_EXERCISES = "new exercises"
REVIEWS = "reviews"


# ---------- my answers, ready to count ----------

def load_answers(database_path=db.DEFAULT_DATABASE_PATH):
    # One row per counted answer: the attempt, its points, its day, its week (the Monday), and the level of its skill.
    attempts = db.get_attempts(None, database_path)
    reports = db.get_problem_reports(database_path)
    sentence_keys = mastery.get_sentence_keys(attempts, database_path)
    untrusted_ids = mastery.get_untrusted_ai_exercise_ids(database_path)
    is_review = attempts["section"] == "review"
    mastery_answers = mastery.keep_counted_answers(attempts, reports, sentence_keys, untrusted_ids)
    # Reviews have no 7-day rule here (no sentence keys): see the top of this file.
    review_answers = mastery.keep_counted_answers(attempts[is_review], reports, {}, untrusted_ids)
    answers = pd.concat([mastery_answers[mastery_answers["section"] != "review"], review_answers])
    answers = answers[~answers["skill_id"].isin(NOT_IN_ACCURACY_SKILL_IDS)].sort_values(["created_at", "id"])

    return add_days_and_levels(answers)


def load_mistakes(database_path=db.DEFAULT_DATABASE_PATH):
    # Every wrong or partial row of a first try (targeted and detected), without what I reported and without the study
    # activities.
    attempts = db.get_attempts(None, database_path)
    bad_exercise_ids, wrong_grade_submission_ids = mastery.find_reported_ids(db.get_problem_reports(database_path))
    mistakes = attempts[(attempts["verdict"] != "correct") & (attempts["source"] != "study")
                        & (attempts["try_number"] == 1)]
    mistakes = mistakes[~mistakes["exercise_id"].isin(bad_exercise_ids)]
    mistakes = mistakes[~mistakes["submission_id"].isin(wrong_grade_submission_ids)]

    return add_days_and_levels(mistakes)


def add_days_and_levels(rows):
    rows = rows.copy()
    local_days = []
    weeks = []
    levels = []

    for created_at, skill_id in zip(rows["created_at"], rows["skill_id"], strict=True):
        local_day = date.fromisoformat(mastery.get_local_day(created_at))
        local_days.append(local_day)
        weeks.append(get_week_start(local_day))
        levels.append(skills.get_skill(skill_id)["level"])

    rows["local_day"] = local_days
    rows["week"] = weeks
    rows["level"] = levels

    return rows


def get_week_start(day):
    return day - timedelta(days=day.weekday())


def get_today(now=None):
    return date.fromisoformat(mastery.get_local_day(now or datetime.now(timezone.utc)))


def filter_rows(rows, period, section, level, today):
    # section or level None = all.
    week_count = PERIOD_WEEKS[period]

    if week_count is not None:
        first_week = get_week_start(today) - timedelta(weeks=week_count - 1)
        rows = rows[rows["week"] >= first_week]

    if section is not None:
        rows = rows[rows["section"] == section]

    if level is not None:
        rows = rows[rows["level"] == level]

    return rows


# ---------- the four numbers ----------

def count_week(answers, week):
    # (answers, accuracy or None) of one week.
    week_answers = answers[answers["week"] == week]

    if len(week_answers) == 0:
        return 0, None

    return len(week_answers), float(week_answers["points"].mean())


def get_top_numbers(answers, skill_stats, today):
    this_week = get_week_start(today)
    answer_count, accuracy = count_week(answers, this_week)
    last_count, last_accuracy = count_week(answers, this_week - timedelta(weeks=1))

    return {"answers": answer_count, "accuracy": accuracy, "last_week_answers": last_count,
            "last_week_accuracy": last_accuracy, "strong_skills": int((skill_stats["status"] == "strong").sum())}


def make_week_sentence(numbers):
    # Better or worse than last week, in words. Both weeks need enough answers, or the comparison is only luck.
    enough_now = numbers["answers"] >= MINIMUM_ANSWERS_IN_A_WEEK
    enough_before = numbers["last_week_answers"] >= MINIMUM_ANSWERS_IN_A_WEEK

    if not enough_now or not enough_before:
        return ("Not enough answers to compare this week with last week: each needs "
                + str(MINIMUM_ANSWERS_IN_A_WEEK) + ".")

    difference = round(100 * numbers["accuracy"]) - round(100 * numbers["last_week_accuracy"])

    if difference == 0:
        return "This week is the same as last week."

    if difference > 0:
        return "This week is better than last week: " + str(difference) + " points more."

    return "This week is lower than last week: " + str(-difference) + " points less."


# ---------- the level estimate ----------

def estimate_level(skill_stats):
    # The highest level where at least 70% of the skills are strong, or None.
    strong_skill_ids = set(skill_stats[skill_stats["status"] == "strong"]["skill_id"])
    estimated_level = None

    for level in skills.VALID_LEVELS:
        level_skill_ids = get_level_skill_ids(level)
        strong_count = len(strong_skill_ids.intersection(level_skill_ids))

        if len(level_skill_ids) > 0 and strong_count / len(level_skill_ids) >= LEVEL_STRONG_SHARE:
            estimated_level = level

    return estimated_level


def get_level_skill_ids(level):
    level_skill_ids = []

    for skill in skills.get_learning_skills():
        if skill["level"] == level:
            level_skill_ids.append(skill["id"])

    return level_skill_ids


# ---------- chart 1: accuracy by level ----------

def accuracy_by_level(answers):
    # One row per level: level, accuracy (0 to 1, or empty), answers, skills. The average of the SKILL accuracies, so a
    # skill I practise more does not weigh more.
    learning_skill_ids = []

    for skill in skills.get_learning_skills():
        learning_skill_ids.append(skill["id"])

    grammar_answers = answers[answers["skill_id"].isin(learning_skill_ids)]
    level_rows = []

    for level in skills.VALID_LEVELS:
        level_answers = grammar_answers[grammar_answers["level"] == level]
        accuracy = None

        if len(level_answers) > 0:
            accuracy = float(level_answers.groupby("skill_id")["points"].mean().mean())

        level_rows.append({"level": level, "accuracy": accuracy, "answers": len(level_answers),
                           "skills": level_answers["skill_id"].nunique(),
                           "enough": len(level_answers) >= MINIMUM_ANSWERS})

    return pd.DataFrame(level_rows)


# ---------- chart 2: the skill map ----------

def make_skill_map(skill_stats):
    # One row per learning skill: its category, its place in the category, and its status now.
    stats_by_skill_id = {}

    for stats_row in skill_stats.to_dict("records"):
        stats_by_skill_id[stats_row["skill_id"]] = stats_row

    places = {}
    map_rows = []

    for skill in skills.get_learning_skills():
        stats_row = stats_by_skill_id.get(skill["id"], {"status": "new", "answers": 0, "score": None,
                                                        "warning": False})
        category = skills.make_category_title(skill["category"])
        places[category] = places.get(category, 0) + 1
        map_rows.append({"skill_id": skill["id"], "name": skill["name"], "level": skill["level"],
                         "category": category, "place": places[category], "status": stats_row["status"],
                         "answers": stats_row["answers"], "score": stats_row["score"],
                         "warning": bool(stats_row["warning"])})

    return pd.DataFrame(map_rows)


# ---------- chart 3: accuracy per week ----------

def accuracy_by_week(answers):
    # One row per week and kind (new exercises, reviews), with the empty weeks between them: week, kind, accuracy,
    # answers, enough.
    if len(answers) == 0:
        return pd.DataFrame(columns=["week", "kind", "accuracy", "answers", "enough"])

    week_rows = []
    week = answers["week"].min()
    last_week = answers["week"].max()

    while week <= last_week:
        for kind in [NEW_EXERCISES, REVIEWS]:
            is_this_kind = (answers["section"] == "review") == (kind == REVIEWS)
            answer_count, accuracy = count_week(answers[is_this_kind], week)
            week_rows.append({"week": week, "kind": kind, "accuracy": accuracy, "answers": answer_count,
                              "enough": answer_count >= MINIMUM_ANSWERS_IN_A_WEEK})

        week = week + timedelta(weeks=1)

    return pd.DataFrame(week_rows)


# ---------- chart 5: before and after a lesson (a "later" chart, 2026-12-20) ----------

LESSON_WINDOW = 10
LESSON_CHART_SKILLS = 10


def before_and_after_lessons(answers, lesson_events):
    # One row per skill whose lesson I opened, newest lesson first (at most 10 skills): my last 10 counted answers
    # before the FIRST time I opened its lesson, and my first 10 after it. The first time, because later visits are
    # already "after". enough = at least 5 answers on both sides.
    first_events = lesson_events.drop_duplicates("skill_id", keep="first")
    first_events = first_events.sort_values("opened_at", ascending=False).head(LESSON_CHART_SKILLS)
    lesson_rows = []

    for event in first_events.to_dict("records"):
        skill = skills.get_skill(event["skill_id"])

        if skill is None:
            continue

        skill_answers = answers[answers["skill_id"] == event["skill_id"]]
        before_answers = skill_answers[skill_answers["created_at"] < event["opened_at"]].tail(LESSON_WINDOW)
        after_answers = skill_answers[skill_answers["created_at"] >= event["opened_at"]].head(LESSON_WINDOW)
        lesson_rows.append({"skill_id": event["skill_id"], "name": skill["name"], "opened_at": event["opened_at"],
                            "before_accuracy": get_mean_or_none(before_answers["points"]),
                            "before_answers": len(before_answers),
                            "after_accuracy": get_mean_or_none(after_answers["points"]),
                            "after_answers": len(after_answers),
                            "enough": len(before_answers) >= MINIMUM_ANSWERS and len(after_answers) >= MINIMUM_ANSWERS})

    columns = ["skill_id", "name", "opened_at", "before_accuracy", "before_answers", "after_accuracy", "after_answers",
               "enough"]

    return pd.DataFrame(lesson_rows, columns=columns)


def get_mean_or_none(points):
    if len(points) == 0:
        return None

    return float(points.mean())


# ---------- chart 6: seconds per answer by skill (a "later" chart, 2026-12-20) ----------

# More than about 3 minutes: I probably left the page (my rule, 2026-11-16). The database keeps the real seconds.
LONGEST_SECONDS = 180
SPEED_SECTIONS = ["practice", "review"]
SPEED_CHART_SKILLS = 10


def seconds_by_skill(answers):
    # One row per skill, the slowest first (at most 10): the median seconds of my answers in Practice and Review.
    # The median, so one slow answer does not move it much. enough = at least 5 answers.
    timed_answers = answers[answers["section"].isin(SPEED_SECTIONS)]
    timed_answers = timed_answers[timed_answers["seconds_taken"].notna()]
    timed_answers = timed_answers[(timed_answers["seconds_taken"] > 0)
                                  & (timed_answers["seconds_taken"] <= LONGEST_SECONDS)]
    speed_rows = []

    for skill_id, skill_answers in timed_answers.groupby("skill_id"):
        skill = skills.get_skill(skill_id)

        if skill is None:
            continue

        speed_rows.append({"skill_id": skill_id, "name": skill["name"],
                           "median_seconds": float(skill_answers["seconds_taken"].median()),
                           "answers": len(skill_answers), "enough": len(skill_answers) >= MINIMUM_ANSWERS})

    speed_table = pd.DataFrame(speed_rows, columns=["skill_id", "name", "median_seconds", "answers", "enough"])
    speed_table = speed_table.sort_values(["enough", "median_seconds"], ascending=[False, False])

    return speed_table.head(SPEED_CHART_SKILLS).reset_index(drop=True)


# ---------- chart 7: AI requests per day against the limit (a "later" chart, 2026-12-20) ----------

REQUEST_CHART_DAYS = 30


def requests_per_day(request_counts, last_day, day_count=REQUEST_CHART_DAYS):
    # One row per Gemini day (Los Angeles), the last day_count days up to last_day, with 0 for a day with no request.
    day_rows = []
    day = last_day - timedelta(days=day_count - 1)

    while day <= last_day:
        day_rows.append({"day": day, "requests": request_counts.get(day, 0)})
        day = day + timedelta(days=1)

    return pd.DataFrame(day_rows, columns=["day", "requests"])


# ---------- chart 8: grader agreement per prompt version (a "later" chart, 2026-12-20) ----------

GRADER_RESULTS_PATH = db.PROJECT_FOLDER / "eval" / "results.csv"
GRADER_NAMES = {"gap": "Fill the gap", "writing": "Writing", "listening": "A short text", "translation": "Translate",
                "vocabulary": "Explain a word", "fix_error": "Fix the error"}
GRADER_TARGET = 0.9


def load_grader_results(results_path=GRADER_RESULTS_PATH):
    # The runs of the grader tests (eval/results.csv, one line per run). No file = no runs.
    if not Path(results_path).exists():
        return pd.DataFrame(columns=["date_utc", "eval_set", "prompt_version", "split", "rows", "agreement"])

    return pd.read_csv(results_path)


def grader_agreement(results_table):
    # Only COMPLETE runs: a run that stopped early (Gemini busy, a request cap) has fewer rows than the full set of its
    # grader and split. One row per run, oldest first: grader, date, prompt version, split, rows, agreement.
    if len(results_table) == 0:
        return pd.DataFrame(columns=["grader", "date", "prompt_version", "split", "rows", "agreement"])

    full_rows = results_table.groupby(["eval_set", "split"])["rows"].transform("max")
    complete_runs = results_table[results_table["rows"] == full_rows].copy()
    complete_runs["grader"] = complete_runs["eval_set"].map(GRADER_NAMES).fillna(complete_runs["eval_set"])
    complete_runs["date"] = pd.to_datetime(complete_runs["date_utc"], utc=True)
    complete_runs = complete_runs.sort_values("date")
    columns = ["grader", "date", "prompt_version", "split", "rows", "agreement"]

    return complete_runs[columns].reset_index(drop=True)


# ---------- list 4: the mistakes that come back ----------

def get_mistake_patterns(mistakes, today):
    # The 10 skills with most mistakes in the last 30 days: [{"skill_id", "count", "examples": [(wrong, right)]}].
    recent_mistakes = mistakes[mistakes["local_day"] > today - timedelta(days=PATTERN_DAYS)]
    recent_mistakes = recent_mistakes.sort_values(["created_at", "id"], ascending=False)
    patterns = []

    for skill_id, skill_mistakes in recent_mistakes.groupby("skill_id"):
        if skills.get_skill(skill_id)["category"] == "general":
            continue

        examples = []

        for mistake_text, correction in zip(skill_mistakes["mistake_text"], skill_mistakes["correction"],
                                            strict=True):
            is_complete = isinstance(mistake_text, str) and isinstance(correction, str)

            if is_complete and (mistake_text, correction) not in examples and len(examples) < PATTERN_EXAMPLES:
                examples.append((mistake_text, correction))

        patterns.append({"skill_id": skill_id, "count": len(skill_mistakes), "examples": examples})

    patterns.sort(key=get_pattern_sort_key)

    return patterns[:PATTERN_COUNT]


def get_pattern_sort_key(pattern):
    # Most mistakes first; the same number: by name, so the order never jumps.
    return (-pattern["count"], skills.get_skill(pattern["skill_id"])["name"])


def get_expressions_to_learn(database_path=db.DEFAULT_DATABASE_PATH):
    # My correct sentences that a native speaker says in another way: [(mine, natural)], newest first.
    attempts = db.get_attempts(None, database_path)
    bad_exercise_ids, wrong_grade_submission_ids = mastery.find_reported_ids(db.get_problem_reports(database_path))
    tips = attempts[(attempts["error_type"] == "naturalness")
                    & ~attempts["submission_id"].isin(wrong_grade_submission_ids)]
    tips = tips.sort_values(["created_at", "id"], ascending=False)
    expressions = []

    for mistake_text, correction in zip(tips["mistake_text"], tips["correction"], strict=True):
        if (mistake_text, correction) not in expressions:
            expressions.append((mistake_text, correction))

    return expressions[:EXPRESSION_COUNT]


# ---------- the weekly report ----------

def make_report_facts(answers, mistakes, skill_stats, streak, today):
    # The facts the AI may use, as lines of text. Only numbers and skill names, never my sentences.
    this_week = get_week_start(today)
    numbers = get_top_numbers(answers, skill_stats, today)
    fact_lines = ["This week: " + describe_week(numbers["answers"], numbers["accuracy"]),
                  "Last week: " + describe_week(numbers["last_week_answers"], numbers["last_week_accuracy"]),
                  "Days in a row with the daily goal reached: " + str(streak)]
    week_answers = answers[answers["week"] == this_week]

    for skill_id, skill_answers in week_answers.groupby("skill_id"):
        if len(skill_answers) >= MINIMUM_ANSWERS:
            fact_lines.append("This week, " + skills.get_skill(skill_id)["name"] + ": "
                              + describe_week(len(skill_answers), float(skill_answers["points"].mean())))

    for skill_id in mastery.recommend(skill_stats, skills.VALID_LEVELS[-1]):
        stats_row = skill_stats[skill_stats["skill_id"] == skill_id].iloc[0]
        fact_lines.append("Skill to study, " + skills.get_skill(skill_id)["name"] + ": "
                          + style.status_words(stats_row["status"]))

    for pattern in get_mistake_patterns(mistakes[mistakes["week"] == this_week], today)[:3]:
        fact_lines.append("Mistakes this week in " + skills.get_skill(pattern["skill_id"])["name"] + ": "
                          + str(pattern["count"]))

    return fact_lines


def describe_week(answer_count, accuracy):
    if answer_count == 0:
        return "0 answers"

    return str(answer_count) + " answers, " + str(round(100 * accuracy)) + "% right"


def get_streak(database_path=db.DEFAULT_DATABASE_PATH):
    return daily.get_today_numbers(database_path)["streak"]
