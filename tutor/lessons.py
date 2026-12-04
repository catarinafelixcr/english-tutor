"""The Learn page's logic (Step 3, Part 3, 2026-12-04). No AI.

My rule: a lesson = the reviewed rule card + my last 5 mistakes on that skill + 5 practice sentences. The card comes
from tutor/rule_cards.py, the mistakes from the attempts table, and the 5 sentences run on the Practice page in a
"lesson mode" (the same tries, help ladder and grading as Practice).
"""

import pandas as pd

from tutor import db, mastery, skills, style

LESSON_SENTENCE_COUNT = 5
RECENT_MISTAKE_COUNT = 5

# The order of the statuses in the skill list: what needs work first.
STATUS_ORDER = ["weak", "learning", "new", "strong"]

CATEGORY_NAMES = {
    "verbs": "Verbs", "modals": "Modals", "articles": "Articles", "nouns_and_quantifiers": "Nouns and quantifiers",
    "prepositions": "Prepositions", "pronouns": "Pronouns", "comparatives": "Comparatives",
    "conditionals": "Conditionals", "passive_voice": "Passive voice", "word_order": "Word order",
    "phrasal_verbs": "Phrasal verbs", "collocations": "Collocations", "vocabulary": "Vocabulary",
    "spelling": "Spelling",
}


# ---------- the skill list ----------

def make_skill_entry(skill, stats_by_skill_id):
    entry = {"skill_id": skill["id"], "name": skill["name"], "level": skill["level"], "status": "new", "score": None,
             "answers": 0}

    if skill["id"] in stats_by_skill_id:
        stats_row = stats_by_skill_id[skill["id"]]
        entry["status"] = stats_row["status"]
        entry["answers"] = stats_row["answers"]

        if stats_row["answers"] > 0:
            entry["score"] = stats_row["score"]

    return entry


def get_entry_sort_key(entry):
    # Weak first, then learning, new, strong; inside a status, the lowest score first (no score last).
    score = entry["score"]

    if score is None:
        score = 2.0

    return (STATUS_ORDER.index(entry["status"]), score)


def build_skill_overview(stats):
    # [(category id, [skill entries])] for every learning skill, in the order of skills.CATEGORIES.
    stats_by_skill_id = {}

    for stats_row in stats.to_dict("records"):
        stats_by_skill_id[stats_row["skill_id"]] = stats_row

    entries_by_category = {}

    for skill in skills.get_learning_skills():
        if skill["category"] not in entries_by_category:
            entries_by_category[skill["category"]] = []

        entries_by_category[skill["category"]].append(make_skill_entry(skill, stats_by_skill_id))

    overview = []

    for category in skills.CATEGORIES:
        if category not in entries_by_category:
            continue

        category_entries = entries_by_category[category]
        category_entries.sort(key=get_entry_sort_key)
        overview.append((category, category_entries))

    return overview


def describe_status(status, score, answers):
    # For lists (docs/DESIGN.md, Q6): "needs work · 4 of 10 right", "3 answers so far", "not practised yet".
    if answers == 0:
        return style.status_words("new")

    if status == "new":
        if answers == 1:
            return "1 answer so far"

        return str(answers) + " answers so far"

    return style.status_words(status) + " · " + mastery.make_short_score_line(score, answers)


def describe_status_long(status, score, answers):
    # Under a lesson title: "needs work · 4 of your last 10 answers were right".
    if answers == 0 or status == "new":
        return describe_status(status, score, answers)

    return style.status_words(status) + " · " + mastery.make_score_line(score, answers)


def read_skill_status(skill_id, stats):
    # (status, score or None, answers) of one skill in a skill_stats() table.
    skill_rows = stats[stats["skill_id"] == skill_id]

    if len(skill_rows) == 0:
        return "new", None, 0

    skill_row = skill_rows.iloc[0]
    score = None

    if skill_row["answers"] > 0:
        score = skill_row["score"]

    return skill_row["status"], score, skill_row["answers"]


# ---------- my last mistakes on a skill ----------

def text_or_default(value, default):
    # An empty database column comes back as None or NaN (pandas).
    if value is None or pd.isna(value) or value == "":
        return default

    return value


def get_recent_mistakes(skill_id, database_path=db.DEFAULT_DATABASE_PATH, count=RECENT_MISTAKE_COUNT):
    # My last wrong or partial answers on this skill (targeted or detected rows), newest first, one per answer.
    # Never a reported answer (a bad sentence or a wrong grade) and never a naturalness row.
    attempts = db.get_attempts(skill_id, database_path)
    reports = db.get_problem_reports(database_path)
    bad_exercise_ids, wrong_grade_submission_ids = mastery.find_reported_ids(reports)

    mistakes = attempts[(attempts["verdict"] != "correct") & (attempts["error_type"] != "naturalness")]
    mistakes = mistakes[~mistakes["exercise_id"].isin(bad_exercise_ids)]
    mistakes = mistakes[~mistakes["submission_id"].isin(wrong_grade_submission_ids)]
    mistakes = mistakes.sort_values(["created_at", "id"], ascending=False)
    mistakes = mistakes.drop_duplicates("submission_id").head(count)

    recent_mistakes = []

    for mistake_row in mistakes.to_dict("records"):
        exercise = db.get_exercise(mistake_row["exercise_id"], database_path)
        mistake_text = text_or_default(mistake_row["mistake_text"], mistake_row["your_answer"])
        correction = text_or_default(mistake_row["correction"], "")
        recent_mistakes.append({"sentence": exercise.prompt_text, "your_answer": mistake_row["your_answer"],
                                "mistake_text": mistake_text, "correction": correction,
                                "created_at": mistake_row["created_at"]})

    return recent_mistakes


# ---------- the lesson mode in Practice ----------

def start_lesson(skill_id, status_before):
    # The page memory of one lesson: the skill, its status when the lesson started (for "needs work → learning" at
    # the end), and how many of its 5 sentences are finished.
    return {"skill_id": skill_id, "status_before": status_before, "finished": 0, "filters_applied": False}


def count_finished_sentence(lesson):
    lesson["finished"] = lesson["finished"] + 1

    return lesson


def lesson_is_complete(lesson):
    return lesson["finished"] >= LESSON_SENTENCE_COUNT


def make_progress_text(lesson):
    sentence_number = min(lesson["finished"] + 1, LESSON_SENTENCE_COUNT)

    return "Lesson: sentence " + str(sentence_number) + " of " + str(LESSON_SENTENCE_COUNT)


def make_lesson_summary(lesson, database_path=db.DEFAULT_DATABASE_PATH):
    # At the end of the 5 sentences, one plain line: "Verb to be: needs work → learning · 7 of your last 10 answers
    # were right." With no change: "Verb to be: learning · 7 of ...".
    skill_id = lesson["skill_id"]
    status, score, answers = read_skill_status(skill_id, mastery.load_skill_stats(database_path))
    status_line = mastery.make_status_change_line(skill_id, lesson["status_before"], status)

    if status_line == "":
        status_line = skills.get_skill(skill_id)["name"] + ": " + style.status_words(status)

    if answers == 0:
        return status_line + "."

    if status == "new":
        return status_line + " · " + describe_status(status, score, answers) + "."

    return status_line + " · " + mastery.make_score_line(score, answers) + "."


def choose_practice_level(current_level, skill_id):
    # Practice only lists skills at or below the chosen level: a higher skill needs a higher level.
    skill_level = skills.get_skill(skill_id)["level"]

    if current_level is None:
        return skill_level

    if skills.VALID_LEVELS.index(skill_level) > skills.VALID_LEVELS.index(current_level):
        return skill_level

    return current_level


def can_practise(skill_id):
    # The 5 sentences use fill the gap: a skill with no fill-the-gap exercise (capitalization) has none yet.
    for skill in skills.get_fill_the_gap_skills():
        if skill["id"] == skill_id:
            return True

    return False
