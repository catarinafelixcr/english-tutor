"""Home: today's plan (Step 3, Part 4, 2026-12-04). No AI.

The daily goal and the streak, reviews due (Step 7), the skill to study first, and the skills with small mistakes
in other exercises. The logic lives in tutor/daily.py and tutor/mastery.py; this page only draws.
"""

import streamlit as st

from tutor import daily, db, lessons, mastery, skills


def open_lesson(skill_id):
    st.session_state.learn_skill_id = skill_id
    st.switch_page("pages/learn.py")


def start_five_sentences(skill_id, status):
    st.session_state.practice_lesson = lessons.start_lesson(skill_id, status)
    st.switch_page("pages/practice.py")


def draw_goal_and_streak(today_numbers):
    goal_column, streak_column = st.columns(2)

    with goal_column:
        st.metric("Answers today", str(today_numbers["answers_today"]) + " / " + str(today_numbers["goal"]))
        st.progress(min(today_numbers["answers_today"] / today_numbers["goal"], 1.0))

        if today_numbers["goal_reached"]:
            st.caption(":green[:material/check_circle: Daily goal reached.]")

    with streak_column:
        st.metric("Streak", str(today_numbers["streak"]) + " days")
        st.caption("Days in a row with the daily goal reached.")


def draw_study_first(stats):
    level = st.session_state.get("practice_level") or "A2"
    recommended_skill_ids = mastery.recommend(stats, level)

    st.subheader("Study first")

    if len(recommended_skill_ids) == 0:
        st.caption("No weak skill yet. A skill needs 5 answers in Practice before it gets a score.")
        return

    skill_id = recommended_skill_ids[0]
    stats_row = stats[stats["skill_id"] == skill_id].iloc[0]

    with st.container(border=True):
        st.markdown("**" + skills.get_skill(skill_id)["name"] + "** · "
                    + lessons.describe_status(stats_row["status"], stats_row["score"], stats_row["answers"]))

        if st.button("Study now", type="primary", icon=":material/menu_book:", key="home_study_now"):
            open_lesson(skill_id)


def draw_warnings(stats):
    warning_skill_ids = daily.find_warning_skill_ids(stats)

    if len(warning_skill_ids) == 0:
        return

    st.subheader("Small mistakes that come back")
    st.caption("3 or more mistakes in other exercises in the last 14 days.")

    for skill_id in warning_skill_ids:
        name_column, button_column = st.columns([3, 2])

        with name_column:
            st.markdown("**" + skills.get_skill(skill_id)["name"] + "**")

        with button_column:
            if st.button("Practise 5 sentences", key="home_warning_" + skill_id, icon=":material/edit:"):
                start_five_sentences(skill_id, mastery.get_skill_status(stats, skill_id))


def draw_goal_setting(goal):
    with st.expander("Settings"):
        new_goal = st.number_input("Daily goal (answers)", min_value=daily.MINIMUM_DAILY_GOAL,
                                   max_value=daily.MAXIMUM_DAILY_GOAL, value=goal, step=1, key="home_goal")

        if st.button("Save", key="home_save_goal"):
            daily.save_daily_goal(int(new_goal), db.DEFAULT_DATABASE_PATH)
            st.rerun()


# ---------- the page ----------

st.title("Home")
today_numbers = daily.get_today_numbers(db.DEFAULT_DATABASE_PATH)
stats = mastery.load_skill_stats(db.DEFAULT_DATABASE_PATH)

draw_goal_and_streak(today_numbers)

st.subheader("Reviews due")
st.caption("Review comes in Step 7: your wrong sentences will come back here on a schedule.")

draw_study_first(stats)
draw_warnings(stats)
draw_goal_setting(today_numbers["goal"])
