"""Home: today's plan (Step 3, Part 4; the look of Step 3b part d, docs/DESIGN.md sections 8 and 9). No AI.

The thin bar of the daily goal and the streak, reviews due (Step 7), the skill to study first, and the skills with
small mistakes in other exercises. The logic lives in tutor/daily.py, tutor/lessons.py and tutor/mastery.py; this
page only draws.
"""

import streamlit as st

from tutor import audio, daily, db, lessons, mastery, skills, srs, style
from tutor.style import escape_markdown


def open_lesson(skill_id):
    st.session_state.learn_skill_id = skill_id
    st.switch_page("pages/learn.py")


def start_five_sentences(skill_id, status):
    st.session_state.practice_lesson = lessons.start_lesson(skill_id, status)
    st.switch_page("pages/practice.py")


def make_skill_name_markdown(skill_id):
    skill = skills.get_skill(skill_id)

    return escape_markdown(skill["name"]) + " " + style.level_badge(skill["level"])


def draw_goal_and_streak(today_numbers):
    # The same thin bar as Practice, and one plain line for the streak. No colour, no icon.
    st.progress(daily.get_daily_fraction(today_numbers), text=daily.make_daily_text(today_numbers))
    st.markdown(daily.make_streak_text(today_numbers["streak"]))
    st.caption("Days in a row with the daily goal reached.")


def draw_reviews_due():
    srs.refresh_reviews(db.DEFAULT_DATABASE_PATH)
    due_count = len(srs.get_due_exercise_ids(db.DEFAULT_DATABASE_PATH))
    st.subheader("Reviews due")

    if due_count == 0:
        st.caption(srs.make_due_text(0) + " "
                   + srs.make_next_review_text(db.get_next_due_date(db.DEFAULT_DATABASE_PATH)))
        return

    text_column, button_column = st.columns([6, 2])
    text_column.markdown(srs.make_due_text(due_count))

    if button_column.button("Start reviews", key="home_start_reviews"):
        st.session_state.review_continue = True
        st.switch_page("pages/review.py")


def draw_study_first(stats):
    level = st.session_state.get("practice_level") or "A2"
    recommended_skill_ids = mastery.recommend(stats, level)

    st.subheader("Study first")

    if len(recommended_skill_ids) == 0:
        st.caption("Nothing needs work yet. A skill gets a score after 5 answers in Practice.")
        return

    skill_id = recommended_skill_ids[0]
    status, score, answers = lessons.read_skill_status(skill_id, stats)
    name_column, status_column, button_column = st.columns([3, 3, 2])

    with name_column:
        st.markdown(make_skill_name_markdown(skill_id))

    with status_column:
        st.caption(lessons.describe_status(status, score, answers))

    with button_column:
        if st.button("Open the lesson", key="home_study_now"):
            open_lesson(skill_id)


def draw_warnings(stats):
    warnings = daily.find_warnings(stats, db.DEFAULT_DATABASE_PATH)

    if len(warnings) == 0:
        return

    st.subheader("Small mistakes that come back")
    st.caption("Mistakes in other exercises, 3 or more in the last 14 days.")

    for skill_id, mistake_count in warnings:
        name_column, count_column, button_column = st.columns([3, 3, 2])

        with name_column:
            st.markdown(make_skill_name_markdown(skill_id))

        with count_column:
            st.caption(str(mistake_count) + " in the last 14 days")

        with button_column:
            if st.button("Practise 5 sentences", key="home_warning_" + skill_id):
                start_five_sentences(skill_id, mastery.get_skill_status(stats, skill_id))


def draw_goal_setting(goal):
    with st.expander("Settings"):
        new_goal = st.number_input("Daily goal (answers)", min_value=daily.MINIMUM_DAILY_GOAL,
                                   max_value=daily.MAXIMUM_DAILY_GOAL, value=goal, step=1, key="home_goal")

        if st.button("Save", key="home_save_goal"):
            daily.save_daily_goal(int(new_goal), db.DEFAULT_DATABASE_PATH)
            st.rerun()

        draw_voice_setting()


def draw_voice_setting():
    # The voice of the Listen buttons (Step 5). Saved at once, no Save button needed.
    voices = list(audio.VOICE_LANGUAGE_CODES)
    saved_voice = audio.get_voice(db.DEFAULT_DATABASE_PATH)
    chosen_voice = st.radio("Voice of the Listen buttons", voices, index=voices.index(saved_voice), horizontal=True,
                            key="home_voice")

    if chosen_voice != saved_voice:
        audio.save_voice(chosen_voice, db.DEFAULT_DATABASE_PATH)


# ---------- the page ----------

st.title("Home")
today_numbers = daily.get_today_numbers(db.DEFAULT_DATABASE_PATH)
stats = mastery.load_skill_stats(db.DEFAULT_DATABASE_PATH)

draw_goal_and_streak(today_numbers)

# The one clear way in (browser test, 2026-12-19): the only primary button of the page.
if st.button("Start practice", type="primary", key="home_start_practice", icon=":material/edit:"):
    st.switch_page("pages/practice.py")

draw_reviews_due()

draw_study_first(stats)
draw_warnings(stats)
draw_goal_setting(today_numbers["goal"])
