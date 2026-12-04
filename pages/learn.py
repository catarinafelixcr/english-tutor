"""Learn: a lesson on one grammar skill, then 5 sentences about it. (Step 3, Part 3, 2026-12-04)

My rule: a lesson = the reviewed rule card + my last 5 mistakes on that skill + 5 practice sentences. No AI.
The 5 sentences run on the Practice page in a lesson mode (the same tries, help and grading). The logic lives in
tutor/lessons.py and tutor/mastery.py; this page only draws (CLAUDE.md, rule 7).
"""

import streamlit as st

from tutor import db, help_ladder, lessons, mastery, skills

# Characters that Markdown reads as formatting (the same list as the Practice page).
MARKDOWN_SPECIAL_CHARACTERS = ["\\", "`", "*", "_", "$", "#", "|", "~", "[", "]", "<", ">"]

# The colour of each status. The word is always written too (the Step 8 rule: never the colour alone).
STATUS_COLORS = {"weak": "red", "learning": "orange", "new": "gray", "strong": "green"}

EXPLANATION_LANGUAGES = ["English", "Portuguese"]


def escape_markdown(text):
    escaped_text = text

    for special_character in MARKDOWN_SPECIAL_CHARACTERS:
        escaped_text = escaped_text.replace(special_character, "\\" + special_character)

    return escaped_text


def make_status_text(status, score, answers):
    return ":" + STATUS_COLORS[status] + "[" + lessons.describe_status(status, score, answers) + "]"


def remember_language():
    # Streamlit forgets a widget's value on the other pages, so the choice is copied to a plain key that Practice
    # reads too (the cards under a result and at help step 3).
    st.session_state.chosen_explanation_language = st.session_state.learn_explanation_language


def open_skill(skill_id):
    st.session_state.learn_skill_id = skill_id


# ---------- the skill list ----------

def draw_skill_button(entry, button_key):
    name_column, status_column = st.columns([3, 2])

    with name_column:
        st.button(entry["name"] + " (" + entry["level"] + ")", key=button_key, on_click=open_skill,
                  args=(entry["skill_id"],))

    with status_column:
        st.markdown(make_status_text(entry["status"], entry["score"], entry["answers"]))


def draw_skill_list():
    stats = mastery.load_skill_stats(db.DEFAULT_DATABASE_PATH)
    overview = lessons.build_skill_overview(stats)
    entry_by_skill_id = {}

    for category, category_entries in overview:
        for entry in category_entries:
            entry_by_skill_id[entry["skill_id"]] = entry

    # "Study first" uses the level chosen in Practice (A2 if none yet).
    level = st.session_state.get("practice_level") or "A2"
    recommended_skill_ids = mastery.recommend(stats, level)

    st.subheader("Study first")

    if len(recommended_skill_ids) == 0:
        st.caption("No weak skill yet. A skill needs 5 answers in Practice before it gets a score.")

    for skill_id in recommended_skill_ids:
        draw_skill_button(entry_by_skill_id[skill_id], "learn_first_" + skill_id)

    st.subheader("All skills")

    for category, category_entries in overview:
        with st.expander(lessons.CATEGORY_NAMES.get(category, category)):
            for entry in category_entries:
                draw_skill_button(entry, "learn_open_" + entry["skill_id"])


# ---------- one lesson ----------

def save_lesson_event_once(skill_id):
    # One row each time I OPEN a lesson; a rerun of the same lesson saves nothing.
    if st.session_state.get("learn_logged_skill_id") == skill_id:
        return

    db.save_lesson_event(skill_id, db.DEFAULT_DATABASE_PATH)
    st.session_state.learn_logged_skill_id = skill_id


def draw_card(skill_id, explanation_language):
    skill_name, card_text = help_ladder.describe_rule(skill_id, explanation_language)

    if card_text is None:
        st.caption(help_ladder.NO_CARD_TEXT)
        return

    with st.container(border=True):
        st.caption(":material/verified: The rule (reviewed)")
        st.markdown(escape_markdown(card_text["what"]))
        st.markdown(escape_markdown(card_text["when"]))

        for example in card_text["examples"]:
            st.markdown("- " + escape_markdown(example))

        st.markdown(escape_markdown(card_text["portuguese"]))
        st.markdown("**" + escape_markdown(card_text["mistake"]) + "**")


def draw_recent_mistakes(skill_id):
    st.subheader("Your last mistakes")
    recent_mistakes = lessons.get_recent_mistakes(skill_id, db.DEFAULT_DATABASE_PATH)

    if len(recent_mistakes) == 0:
        st.caption("No mistakes on this skill yet.")
        return

    for mistake in recent_mistakes:
        with st.container(border=True):
            st.markdown(escape_markdown(mistake["sentence"]))
            mistake_line = "You wrote: **" + escape_markdown(mistake["mistake_text"]) + "**"

            if mistake["correction"] != "":
                mistake_line = mistake_line + " → **" + escape_markdown(mistake["correction"]) + "**"

            st.markdown(mistake_line)


def start_practice(skill_id, status):
    st.session_state.practice_lesson = lessons.start_lesson(skill_id, status)
    st.switch_page("pages/practice.py")


def draw_lesson(skill_id):
    skill = skills.get_skill(skill_id)
    stats = mastery.load_skill_stats(db.DEFAULT_DATABASE_PATH)
    skill_rows = stats[stats["skill_id"] == skill_id]
    status, score, answers = "new", None, 0

    if len(skill_rows) == 1:
        status = skill_rows.iloc[0]["status"]
        answers = skill_rows.iloc[0]["answers"]

        if answers > 0:
            score = skill_rows.iloc[0]["score"]

    if st.button("All skills", icon=":material/arrow_back:", key="learn_back"):
        st.session_state.learn_skill_id = None
        st.rerun()

    st.header(skill["name"] + " (" + skill["level"] + ")")
    st.markdown(make_status_text(status, score, answers))

    saved_language = st.session_state.get("chosen_explanation_language", EXPLANATION_LANGUAGES[0])
    explanation_language = st.radio("Explanation language", EXPLANATION_LANGUAGES, horizontal=True,
                                    index=EXPLANATION_LANGUAGES.index(saved_language),
                                    key="learn_explanation_language", on_change=remember_language)
    draw_card(skill_id, explanation_language)
    draw_recent_mistakes(skill_id)

    st.subheader("Practise")

    if not lessons.can_practise(skill_id):
        st.caption("This skill has no fill-the-gap sentences yet (it comes with Fix the error).")
        return

    if st.button("Practise " + str(lessons.LESSON_SENTENCE_COUNT) + " sentences", type="primary",
                 icon=":material/edit:", key="learn_practise"):
        start_practice(skill_id, status)


# ---------- the page ----------

st.title("Learn")
chosen_skill_id = st.session_state.get("learn_skill_id")

if chosen_skill_id is None or skills.get_skill(chosen_skill_id) is None:
    draw_skill_list()
else:
    save_lesson_event_once(chosen_skill_id)
    draw_lesson(chosen_skill_id)
