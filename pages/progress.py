"""Progress (Step 8): how my English is going. First the two answers I need (what to study next, and is this week better
than the last), then the charts.

The page only draws (CLAUDE.md, rule 7): the numbers come from tutor/stats.py, the figures from
tutor/progress_charts.py.
"""

from datetime import datetime, timezone

import streamlit as st

from tutor import db, lessons, llm, mastery, progress_charts, skills, stats, style, weekly_report

ALL_SECTIONS = "All sections"
ALL_LEVELS = "All levels"


def open_lesson(skill_id):
    st.session_state.learn_skill_id = skill_id
    st.switch_page("pages/learn.py")


# ---------- the answer in 10 seconds ----------

def draw_top_numbers(numbers, streak):
    answers_column, accuracy_column, streak_column, strong_column = st.columns(4)
    answers_column.metric("Answers this week", numbers["answers"])
    accuracy_text = "–"

    if numbers["accuracy"] is not None:
        accuracy_text = progress_charts.make_percent(numbers["accuracy"])

    accuracy_column.metric("Right this week", accuracy_text)
    streak_column.metric("Streak (days)", streak)
    strong_column.metric("Strong skills", numbers["strong_skills"])
    st.markdown(stats.make_week_sentence(numbers))


def draw_study_next(skill_stats):
    recommended_skill_ids = mastery.recommend(skill_stats, skills.VALID_LEVELS[-1])

    if len(recommended_skill_ids) == 0:
        st.markdown("**Study next:** no skill needs work yet. A skill gets a score after 5 answers.")
        return

    skill_id = recommended_skill_ids[0]
    status, score, answers = lessons.read_skill_status(skill_id, skill_stats)
    text_column, button_column = st.columns([6, 2])
    text_column.markdown("**Study next:** " + style.escape_markdown(skills.get_skill(skill_id)["name"]) + " · "
                         + lessons.describe_status(status, score, answers))

    if button_column.button("Open the lesson", type="primary", key="progress_study_next"):
        open_lesson(skill_id)


# ---------- the charts ----------

def draw_filters():
    # Returns (period, section or None, level or None).
    period_column, section_column, level_column = st.columns(3)
    period = period_column.selectbox("Period", list(stats.PERIOD_WEEKS), index=1, key="progress_period")
    section = section_column.selectbox("Section", [ALL_SECTIONS] + list(stats.SECTION_NAMES), key="progress_section",
                                       format_func=make_section_label)
    level = level_column.selectbox("Level", [ALL_LEVELS] + skills.VALID_LEVELS, key="progress_level")

    if section == ALL_SECTIONS:
        section = None

    if level == ALL_LEVELS:
        level = None

    return period, section, level


def make_section_label(section):
    return stats.SECTION_NAMES.get(section, section)


def draw_figure(figure, key):
    st.plotly_chart(figure, key=key, theme=None, config={"displayModeBar": False})


def draw_week_chart(answers):
    st.subheader("Right answers per week")
    week_table = stats.accuracy_by_week(answers)

    if len(week_table) == 0:
        st.caption("No answers for these choices yet.")
        return

    draw_figure(progress_charts.make_week_chart(week_table), "progress_week_chart")
    st.caption("Grey = fewer than " + str(stats.MINIMUM_ANSWERS_IN_A_WEEK) + " answers in that week. "
               "If the line goes down, do the reviews first and fewer new sentences.")


def draw_level_chart(answers):
    st.subheader("Right answers per level")
    draw_figure(progress_charts.make_level_chart(stats.accuracy_by_level(answers)), "progress_level_chart")
    st.caption("The average of the skills of each level. Study the lowest level under 60% first.")


def draw_skill_map(skill_stats):
    st.subheader("All skills today")
    figure = progress_charts.make_skill_map_chart(stats.make_skill_map(skill_stats))
    event = st.plotly_chart(figure, key="progress_skill_map", theme=None, config={"displayModeBar": False},
                            on_select="rerun", selection_mode="points")
    st.caption("Click a square to open its lesson. Start with the dark ones. ! = small mistakes in other exercises. "
               "The filters do not change this chart.")

    if len(event.selection.points) > 0:
        open_lesson(read_clicked_skill(event.selection.points[0]))


def read_clicked_skill(point):
    # Plotly gives customdata as a value or as a list with one value.
    skill_id = point["customdata"]

    if isinstance(skill_id, (list, tuple)):
        return skill_id[0]

    return skill_id


def draw_level_estimate(skill_stats):
    estimated_level = stats.estimate_level(skill_stats)

    if estimated_level is None:
        st.markdown("**Level estimate:** not yet. It needs 70% of the skills of a level to be strong.")
    else:
        st.markdown("**Level estimate:** " + style.level_badge(estimated_level))

    st.caption("An estimate from the exercises here, not an official test.")


# ---------- the lists ----------

def draw_patterns(mistakes, today):
    st.subheader("Mistakes that come back")
    patterns = stats.get_mistake_patterns(mistakes, today)

    if len(patterns) == 0:
        st.caption("No mistakes in the last 30 days for these choices.")
        return

    for pattern in patterns:
        name_column, example_column = st.columns([3, 5])
        name_column.markdown(style.escape_markdown(skills.get_skill(pattern["skill_id"])["name"]) + " · **"
                             + str(pattern["count"]) + "**")
        example_lines = []

        for mistake_text, correction in pattern["examples"]:
            example_lines.append(style.wrong_form(mistake_text) + " → " + style.right_form(correction))

        example_column.markdown("  \n".join(example_lines))

    st.caption("The number of mistakes in the last 30 days, for the choices above. "
               "Read the rule of the first one again.")


def draw_lesson_chart(answers):
    st.subheader("Before and after a lesson")
    lesson_table = stats.before_and_after_lessons(answers, db.get_lesson_events(db.DEFAULT_DATABASE_PATH))

    if len(lesson_table) == 0:
        st.caption("No lesson opened yet. Open a skill in Learn to see here what changed after it.")
        return

    draw_figure(progress_charts.make_lesson_chart(lesson_table), "progress_lesson_chart")
    st.caption("Your last " + str(stats.LESSON_WINDOW) + " answers before the first time you opened the lesson, and "
               "your first " + str(stats.LESSON_WINDOW) + " after it. When the dot after is not further right, open "
               "the lesson again and try Explain it another way.")


def draw_speed_chart(answers):
    st.subheader("Seconds per answer")
    speed_table = stats.seconds_by_skill(answers)

    if len(speed_table) == 0:
        st.caption("No timed answers in Practice or Review for these choices yet.")
        return

    draw_figure(progress_charts.make_speed_chart(speed_table), "progress_speed_chart")
    st.caption("The middle time of your answers in Practice and Review, the slowest skills first. Answers over "
               + str(stats.LONGEST_SECONDS // 60) + " minutes are left out (you probably left the page). A slow skill "
               "with a good score: the rule is not automatic yet, so practise it a little every day.")


def draw_request_chart():
    # Hidden when .env has no model or no daily limit, like the counter in the menu.
    usage = llm.describe_usage_today()

    if usage is None:
        return

    st.subheader("AI requests per day")
    model = llm.read_ai_settings()["model"]
    last_day = datetime.now(timezone.utc).astimezone(llm.QUOTA_TIME_ZONE).date()
    request_table = stats.requests_per_day(llm.count_requests_per_day(model), last_day)
    draw_figure(progress_charts.make_request_chart(request_table, usage["stop_at"]), "progress_request_chart")
    st.caption("Gemini's days start at midnight in Los Angeles (8:00 in Lisbon in winter). It counts only the requests "
               "of this app. A day near the line: practise from the saved sentences, they need no request.")


def draw_grader_chart():
    agreement_table = stats.grader_agreement(stats.load_grader_results())

    if len(agreement_table) == 0:
        return

    with st.expander("How good the AI graders are"):
        draw_figure(progress_charts.make_grader_chart(agreement_table), "progress_grader_chart")
        st.caption("Each dot is one full test of a grader on answers labelled before it saw them (eval/results.csv). "
                   "Diamonds: the unseen answers, graded once. Under the dashed line, trust that grader less and "
                   "report a wrong grade when you see one.")


def draw_expressions():
    expressions = stats.get_expressions_to_learn(db.DEFAULT_DATABASE_PATH)

    if len(expressions) == 0:
        return

    st.subheader("Expressions to learn")

    for my_sentence, natural_sentence in expressions:
        st.markdown(style.escape_markdown(my_sentence) + " → " + style.key_word(natural_sentence))

    st.caption("Your sentences were correct. The second version is more natural. Use one of them in your next text.")


# ---------- the weekly report and the export ----------

def draw_weekly_report(answers, mistakes, skill_stats, streak, today):
    st.subheader("Weekly report")
    report = weekly_report.get_saved_report(db.DEFAULT_DATABASE_PATH)

    if report is not None:
        st.caption("Written on " + report["date"])
        st.markdown(style.escape_markdown(report["improved"]))
        st.markdown(style.escape_markdown(report["still_weak"]))

        for step in report["plan"]:
            st.markdown("- " + style.escape_markdown(step))

    if stats.count_week(answers, stats.get_week_start(today))[0] < stats.MINIMUM_ANSWERS:
        st.caption("A new report needs at least " + str(stats.MINIMUM_ANSWERS) + " answers this week.")
        return

    if not st.button("Write this week's report", key="progress_write_report"):
        return

    fact_lines = stats.make_report_facts(answers, mistakes, skill_stats, streak, today)

    try:
        with st.spinner("Writing..."):
            weekly_report.create_report(fact_lines, today, db.DEFAULT_DATABASE_PATH)
    except llm.AIUnavailableError:
        st.markdown(style.attention("The AI is busy. Try again in a minute."))
        return
    except llm.AIError as error:
        st.markdown(style.attention(str(error)))
        return

    st.rerun()


def draw_export():
    # utf-8-sig: Excel reads the Portuguese accents only with this mark at the start of the file.
    table = db.get_attempts(None, db.DEFAULT_DATABASE_PATH)
    st.download_button("Download all my answers (CSV)", table.to_csv(index=False).encode("utf-8-sig"),
                       "my_answers.csv", "text/csv", key="progress_export")


# ---------- the page ----------

st.title("Progress")
today = stats.get_today()
all_answers = stats.load_answers(db.DEFAULT_DATABASE_PATH)
all_mistakes = stats.load_mistakes(db.DEFAULT_DATABASE_PATH)
skill_stats = mastery.load_skill_stats(db.DEFAULT_DATABASE_PATH)
streak = stats.get_streak(db.DEFAULT_DATABASE_PATH)

draw_top_numbers(stats.get_top_numbers(all_answers, skill_stats, today), streak)
draw_study_next(skill_stats)

st.divider()
chosen_period, chosen_section, chosen_level = draw_filters()
chosen_answers = stats.filter_rows(all_answers, chosen_period, chosen_section, chosen_level, today)
chosen_mistakes = stats.filter_rows(all_mistakes, chosen_period, chosen_section, chosen_level, today)

draw_week_chart(chosen_answers)
draw_level_chart(chosen_answers)
draw_patterns(chosen_mistakes, today)
draw_speed_chart(chosen_answers)
draw_skill_map(skill_stats)
draw_level_estimate(skill_stats)
draw_lesson_chart(all_answers)
draw_expressions()
draw_weekly_report(all_answers, all_mistakes, skill_stats, streak, today)
draw_request_chart()
draw_grader_chart()
draw_export()
