"""Review (Step 7, 2026-12-19): my mistakes come back after 1, 3, 7, 14 and 30 days. The logic, with no screen. No AI.

The box system: a mistake puts the exercise in box 1. A right review moves it one box up, a wrong one sends it back to
box 1. A right review in box 5: learned, and it leaves the reviews.

The schedule is REPLAYED from my saved answers every time (refresh_reviews), then written in the table reviews. So it
can never disagree with the answers: an answer I report as a wrong grade disappears from the schedule too.

What is a mistake here: the FIRST try of an answer with any wrong or partial row (also a detected one: "writed" in a
past simple sentence), or an answer I saw (help step 4). Never a naturalness tip, never the study activities on Learn.

What comes back:
- Practice, Listening and "Explain a word" (Translate, its rows have source "study"): the same exercise;
- Writing, Translate and the conversations: never my old text, but a NEW gap sentence of the skill of each mistake,
  from the stock. The table review_replacements remembers which sentence stands for which mistake, so each mistake
  gets only one;
- a Practice sentence the app no longer uses (an old Gemini sentence of a skill that now has a reviewed bank, an old
  version of a bank sentence): a new sentence too, so the mistake is not lost;
- a word missed in a dictation also comes back alone, on a word card (tutor/word_cards.py).
"""

from datetime import date, datetime, timedelta, timezone

from tutor import capitalization_bank, db, fix_error, fixed_bank, help_ladder, mastery, skills, word_cards, word_order

# Box → the days until the next review.
BOX_DAYS = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}
FIRST_BOX = 1
LAST_BOX = 5

# A bad week must not make a mountain (PLAN.md, Step 7).
REVIEWS_PER_DAY = 20

REVIEW_SECTION = "review"
NEVER_REVIEWED_SECTION = "learn"
SAME_EXERCISE_SECTIONS = ["practice", "listening"]
NEW_SENTENCE_SECTIONS = ["writing", "translate", "speaking"]


# ---------- the boxes ----------

def make_due_date(answered_at, box):
    # The Lisbon day of the answer + the days of the box, as text ("2026-12-20").
    answer_day = date.fromisoformat(mastery.get_local_day(answered_at))

    return (answer_day + timedelta(days=BOX_DAYS[box])).isoformat()


def replay_events(events):
    # events: [(answered at, was it right, was it a review)], oldest first. Returns (box, due date), or None when the
    # exercise is not in the reviews (no mistake yet, or learned).
    current_review = None

    for answered_at, was_right, was_a_review in events:
        if not was_right:
            current_review = (FIRST_BOX, make_due_date(answered_at, FIRST_BOX))
            continue

        # A right answer outside Review does not move a box: only a review on its day shows that I remember.
        if current_review is None or not was_a_review:
            continue

        box, due_date = current_review

        if box == LAST_BOX:
            current_review = None
            continue

        current_review = (box + 1, make_due_date(answered_at, box + 1))

    return current_review


# ---------- reading my answers ----------

def get_first_tries(attempts, reports):
    # The rows of every first try that can be reviewed, without what I reported.
    bad_exercise_ids, wrong_grade_submission_ids = mastery.find_reported_ids(reports)
    first_tries = attempts[(attempts["try_number"] == 1) & (attempts["section"] != NEVER_REVIEWED_SECTION)]
    first_tries = first_tries[~first_tries["exercise_id"].isin(bad_exercise_ids)]

    return first_tries[~first_tries["submission_id"].isin(wrong_grade_submission_ids)]


def find_mistake_rows(first_tries):
    # A wrong or partial row, or an answer I saw. A naturalness row is a correct answer, so it is never here.
    saw_the_answer = first_tries["help_level"] == help_ladder.SHOW_ANSWER

    return first_tries[(first_tries["verdict"] != "correct") | saw_the_answer]


def add_event(events_by_exercise, exercise_id, event):
    if exercise_id not in events_by_exercise:
        events_by_exercise[exercise_id] = []

    events_by_exercise[exercise_id].append(event)


def collect_events(first_tries):
    # {exercise id: [(answered at, was it right, was it a review)]} for Practice, Listening and Review answers.
    mistake_submission_ids = set(find_mistake_rows(first_tries)["submission_id"])
    comes_back_itself = (first_tries["section"].isin(SAME_EXERCISE_SECTIONS + [REVIEW_SECTION])
                         | (first_tries["source"] == "study"))
    same_exercise_rows = first_tries[comes_back_itself]
    events_by_exercise = {}

    # One answer can have several rows (the tested skill + a detected slip): one event per submission.
    for answer_row in same_exercise_rows.drop_duplicates("submission_id").to_dict("records"):
        was_right = answer_row["submission_id"] not in mistake_submission_ids
        add_event(events_by_exercise, answer_row["exercise_id"],
                  (answer_row["created_at"], was_right, answer_row["section"] == REVIEW_SECTION))

    return events_by_exercise


# ---------- sentences the app no longer uses ----------

def is_retired(exercise, current_versions_by_skill):
    # The same rule as Practice: it never shows these again, so Review must not either.
    if exercise.exercise_type == "word_order":
        return word_order.is_a_gap_bank_copy(exercise)

    if exercise.exercise_type != "gap" or exercise.skill_id not in fixed_bank.FIXED_BANK_SKILL_IDS:
        return False

    if exercise.model != fixed_bank.BANK_MODEL:
        return True

    # Each bank is built only once per refresh: building it for every sentence was slow.
    if exercise.skill_id not in current_versions_by_skill:
        current_versions_by_skill[exercise.skill_id] = set(fixed_bank.get_current_versions(exercise.skill_id))

    return exercise.prompt_version not in current_versions_by_skill[exercise.skill_id]


def find_retired_ids(database_path):
    current_versions_by_skill = {}
    retired_ids = set()

    for exercise_id, exercise in db.get_used_practice_exercises(database_path):
        if is_retired(exercise, current_versions_by_skill):
            retired_ids.add(exercise_id)

    return retired_ids


def find_last_mistakes_on_retired(first_tries, events_by_exercise, retired_ids):
    # The submission id of my last mistake on each retired sentence that is still in the reviews (not learned).
    last_mistakes = []

    for answer_row in find_mistake_rows(first_tries).drop_duplicates("exercise_id", keep="last").to_dict("records"):
        exercise_id = answer_row["exercise_id"]

        if exercise_id not in retired_ids or exercise_id not in events_by_exercise:
            continue

        if replay_events(sorted(events_by_exercise[exercise_id])) is not None:
            last_mistakes.append(answer_row["submission_id"])

    return last_mistakes


def keep_usable_replacements(replacements, first_tries, retired_ids):
    # A replacement I never answered, and that is now retired, is chosen again.
    answered_ids = set(first_tries["exercise_id"])
    usable_replacements = {}

    for mistake_key, exercise_id in replacements.items():
        if exercise_id in answered_ids or exercise_id not in retired_ids:
            usable_replacements[mistake_key] = exercise_id

    return usable_replacements


# ---------- Writing, Translate, conversations: a new sentence for each mistake ----------

def get_unused_sentences(skill_id, highest_level, database_path):
    # [exercise id] of sentences of this skill I never answered, at or below the level; the highest level first.
    # Capital letters exist only in fix the error.
    exercise_type = "gap"

    if skill_id == capitalization_bank.SKILL_ID:
        exercise_type = "fix_error"
        fix_error.save_missing_fix_error_exercises(database_path)
    elif skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        return get_unused_bank_sentences(skill_id, database_path)

    unused_ids = []
    allowed_levels = skills.VALID_LEVELS[:skills.VALID_LEVELS.index(highest_level) + 1]

    for level in reversed(allowed_levels):
        for exercise_id, exercise in db.get_unanswered_exercises(exercise_type, level, skill_id, None, database_path):
            unused_ids.append(exercise_id)

    return unused_ids


def get_unused_bank_sentences(skill_id, database_path):
    # A bank has one level (the level of its skill), and old versions of a sentence never come back.
    current_ids = []

    for exercise_id, exercise in fixed_bank.get_current_bank_exercises(skill_id, database_path):
        current_ids.append(exercise_id)

    level = skills.get_skill(skill_id)["level"]
    unused_ids = []

    for exercise_id, exercise in db.get_unanswered_exercises("gap", level, skill_id, None, database_path):
        if exercise_id in current_ids:
            unused_ids.append(exercise_id)

    return unused_ids


def choose_replacement(skill_id, level, taken_exercise_ids, database_path):
    # The first unused sentence that does not stand for another mistake, or None (then: again at the next refresh).
    # The level of the skill is always allowed: an A2 text can have a B1 mistake.
    skill_level = skills.get_skill(skill_id)["level"]
    highest_level = max(level, skill_level, key=skills.VALID_LEVELS.index)

    for exercise_id in get_unused_sentences(skill_id, highest_level, database_path):
        if exercise_id not in taken_exercise_ids:
            return exercise_id

    return None


def add_missing_replacements(first_tries, replacements, last_mistakes_on_retired, database_path):
    # One new sentence per answer and skill: three articles wrong in one text are one review, not three.
    # replacements: {(submission id, skill id): exercise id}, changed here.
    mistake_rows = find_mistake_rows(first_tries)
    needs_a_new_sentence = (mistake_rows["section"].isin(NEW_SENTENCE_SECTIONS)
                            | mistake_rows["submission_id"].isin(last_mistakes_on_retired))
    mistake_rows = mistake_rows[needs_a_new_sentence & (mistake_rows["source"] != "study")]

    for mistake_row in mistake_rows.drop_duplicates(["submission_id", "skill_id"]).to_dict("records"):
        mistake_key = (mistake_row["submission_id"], mistake_row["skill_id"])

        if mistake_key in replacements or skills.get_skill(mistake_row["skill_id"])["category"] == "general":
            continue

        level = db.get_exercise(mistake_row["exercise_id"], database_path).level
        exercise_id = choose_replacement(mistake_row["skill_id"], level, set(replacements.values()), database_path)

        if exercise_id is None:
            continue

        db.save_review_replacement(mistake_row["submission_id"], mistake_row["skill_id"], exercise_id, database_path)
        replacements[mistake_key] = exercise_id


def add_replacement_events(events_by_exercise, first_tries, replacements):
    # The new sentence starts in box 1 from the day of the mistake it stands for. A mistake I reported later is not in
    # first_tries any more, so its sentence leaves the reviews.
    answered_at_by_submission = {}

    for answer_row in find_mistake_rows(first_tries).to_dict("records"):
        answered_at_by_submission[(answer_row["submission_id"], answer_row["skill_id"])] = answer_row["created_at"]

    for mistake_key, exercise_id in replacements.items():
        if mistake_key in answered_at_by_submission:
            add_event(events_by_exercise, exercise_id, (answered_at_by_submission[mistake_key], False, False))


def add_word_card_events(events_by_exercise, first_tries, database_path):
    answered_at_by_submission = dict(zip(first_tries["submission_id"], first_tries["created_at"], strict=True))

    for exercise_id, answered_at in word_cards.find_card_mistakes(answered_at_by_submission, database_path):
        add_event(events_by_exercise, exercise_id, (answered_at, False, False))


# ---------- the schedule ----------

def refresh_reviews(database_path=db.DEFAULT_DATABASE_PATH):
    # Computes the whole schedule from my answers and writes it in the table reviews. Safe to run many times.
    reports = db.get_problem_reports(database_path)
    first_tries = get_first_tries(db.get_attempts(None, database_path), reports)
    events_by_exercise = collect_events(first_tries)
    retired_ids = find_retired_ids(database_path)
    last_mistakes_on_retired = find_last_mistakes_on_retired(first_tries, events_by_exercise, retired_ids)
    replacements = keep_usable_replacements(db.get_review_replacements(database_path), first_tries, retired_ids)
    add_missing_replacements(first_tries, replacements, last_mistakes_on_retired, database_path)

    add_replacement_events(events_by_exercise, first_tries, replacements)
    add_word_card_events(events_by_exercise, first_tries, database_path)
    bad_exercise_ids, wrong_grade_submission_ids = mastery.find_reported_ids(reports)
    review_rows = []

    for exercise_id, events in events_by_exercise.items():
        # A sentence I reported as bad never comes back, and a retired one comes back as a new sentence (above).
        if exercise_id in bad_exercise_ids or exercise_id in retired_ids:
            continue

        current_review = replay_events(sorted(events))

        if current_review is not None:
            review_rows.append((exercise_id, current_review[0], current_review[1]))

    db.replace_reviews(review_rows, database_path)


def count_reviews_done_today(database_path=db.DEFAULT_DATABASE_PATH, now=None):
    today = mastery.get_local_day(now or datetime.now(timezone.utc))
    attempts = db.get_attempts(None, database_path)
    review_answers = attempts[(attempts["section"] == REVIEW_SECTION) & (attempts["try_number"] == 1)]
    done_count = 0

    for answered_at in review_answers.drop_duplicates("submission_id")["created_at"]:
        if mastery.get_local_day(answered_at) == today:
            done_count = done_count + 1

    return done_count


def get_due_exercise_ids(database_path=db.DEFAULT_DATABASE_PATH, now=None):
    # The exercises to review now, the longest waiting first, at most REVIEWS_PER_DAY in one day.
    # It reads the table only: refresh_reviews() first when my answers changed.
    now = now or datetime.now(timezone.utc)
    places_left = max(0, REVIEWS_PER_DAY - count_reviews_done_today(database_path, now))

    return db.get_due_reviews(mastery.get_local_day(now), database_path)[:places_left]


def make_review_exercise(exercise_id, database_path=db.DEFAULT_DATABASE_PATH):
    # The same exercise, but its answers are saved in the section "review" (the grading copies the section of the
    # exercise into every row).
    return db.get_exercise(exercise_id, database_path).model_copy(update={"section": REVIEW_SECTION})


# ---------- the texts ----------

def make_due_text(due_count):
    if due_count == 0:
        return "Nothing to review now."

    if due_count == 1:
        return "1 sentence to review."

    return str(due_count) + " sentences to review."


def make_next_review_text(next_review_day, now=None):
    # "The next one comes tomorrow." / "The next one comes on 26 December."
    if next_review_day is None:
        return "A sentence you get wrong comes back here the next day."

    today = date.fromisoformat(mastery.get_local_day(now or datetime.now(timezone.utc)))
    next_day = date.fromisoformat(next_review_day)

    if next_day <= today:
        return "That is enough for today: at most " + str(REVIEWS_PER_DAY) + " a day. The others wait for tomorrow."

    if next_day == today + timedelta(days=1):
        return "The next one comes tomorrow."

    return "The next one comes on " + str(next_day.day) + " " + next_day.strftime("%B") + "."


def make_moved_text(exercise_id, database_path=db.DEFAULT_DATABASE_PATH):
    # After a review, where the sentence is now: "It comes back in 3 days."
    review_row = db.get_review(exercise_id, database_path)

    if review_row is None:
        return "Learned: it does not come back."

    day_count = BOX_DAYS[review_row[0]]

    if day_count == 1:
        return "It comes back tomorrow."

    return "It comes back in " + str(day_count) + " days."
