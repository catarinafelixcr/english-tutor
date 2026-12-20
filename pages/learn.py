"""Learn: a lesson on one grammar skill, then 5 sentences about it. (Step 3, Part 3; the look of Step 3b part c.)

My rule: a lesson = the reviewed rule card + my last 5 mistakes on that skill + 5 practice sentences. No AI.
The page reads like a page of a grammar book (docs/DESIGN.md, section 7): the rule, then MY mistakes in the same
marks as the results, then the exercises. The 5 sentences run on the Practice page in a lesson mode.
The logic lives in tutor/lessons.py, tutor/card_view.py and tutor/mastery.py; this page only draws (CLAUDE.md, rule 7).
"""

import streamlit as st

from tutor import (
    app_settings,
    audio,
    card_view,
    db,
    help_ladder,
    lessons,
    llm,
    mastery,
    matching,
    other_explanation,
    review_view,
    skills,
    sorting,
    style,
)
from tutor.style import escape_markdown

EXPLANATION_LANGUAGES = app_settings.EXPLANATION_LANGUAGES


def remember_language():
    # Streamlit forgets a widget's value on the other pages, so the choice is copied to a plain key that Practice
    # reads too (the cards under a result and at help step 3).
    st.session_state.chosen_explanation_language = st.session_state.learn_explanation_language


def open_skill(skill_id):
    st.session_state.learn_skill_id = skill_id


def close_skill():
    st.session_state.learn_skill_id = None


# ---------- the skill list ----------

def make_skill_name_markdown(entry):
    return escape_markdown(entry["name"]) + " " + style.level_badge(entry["level"])


def draw_skill_row(entry, button_key):
    name_column, status_column, button_column = st.columns([4, 3, 1])

    with name_column:
        st.markdown(make_skill_name_markdown(entry))

    with status_column:
        st.caption(lessons.describe_status(entry["status"], entry["score"], entry["answers"]))

    with button_column:
        st.button("Open", key=button_key, on_click=open_skill, args=(entry["skill_id"],))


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
        st.caption("Nothing needs work yet. A skill gets a score after 5 answers in Practice.")

    for skill_id in recommended_skill_ids:
        draw_skill_row(entry_by_skill_id[skill_id], "learn_first_" + skill_id)

    st.subheader("All skills")

    for category, category_entries in overview:
        with st.expander(lessons.make_category_title(category, category_entries), key="learn_category_" + category):
            for entry in category_entries:
                draw_skill_row(entry, "learn_open_" + entry["skill_id"])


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
        st.markdown(":material/menu_book: **The rule** · reviewed")

        language_key = help_ladder.CARD_LANGUAGE_KEYS.get(explanation_language, "en")
        examples_heading = card_view.CARD_HEADINGS[language_key]["examples"]

        for heading, section_lines in card_view.make_card_sections(card_text, explanation_language, skill_id):
            st.caption(heading)

            if heading == examples_heading:
                draw_examples_with_listen(section_lines, card_text["examples"])
                continue

            for section_line in section_lines:
                st.markdown(section_line)


def draw_examples_with_listen(section_lines, examples):
    # Each example with its Listen button (Step 5): only the English part is read, not the Portuguese one.
    for section_line, example in zip(section_lines, examples):
        st.markdown(section_line)
        audio.listen_button(audio.get_english_part(example), db.DEFAULT_DATABASE_PATH)


def make_other_explanation(skill_id, explanation_language, picture_to_avoid):
    try:
        with st.spinner("Writing..."):
            other_explanation.create_explanation(skill_id, explanation_language, db.DEFAULT_DATABASE_PATH,
                                                 picture_to_avoid)
    except llm.AIUnavailableError:
        st.markdown(style.attention("The AI is busy. Try again in a minute."))
        return
    except llm.AIError as error:
        st.markdown(style.attention(str(error)))
        return

    st.rerun()


def draw_other_explanation(skill_id, explanation_language):
    # The card stays the main lesson; this text is extra, so it comes after it and is marked as not reviewed.
    saved_explanation = other_explanation.get_saved_explanation(skill_id, explanation_language,
                                                                db.DEFAULT_DATABASE_PATH)

    if saved_explanation is None:
        if st.button("Explain it another way", key="learn_other_explanation"):
            make_other_explanation(skill_id, explanation_language, "")

        return

    with st.container(border=True):
        st.markdown(":material/lightbulb: **Another way** · written by the AI")
        st.markdown(escape_markdown(saved_explanation["picture"]))
        st.caption("Step by step")

        for step_number, step in enumerate(saved_explanation["steps"], start=1):
            st.markdown(str(step_number) + ". " + escape_markdown(step))

        st.caption("Examples")

        for example in saved_explanation["examples"]:
            st.markdown("*" + escape_markdown(example["sentence"]) + "*  \n" + escape_markdown(example["note"]))
            audio.listen_button(example["sentence"], db.DEFAULT_DATABASE_PATH)

        if saved_explanation["about_my_mistakes"] != "":
            st.caption("Your mistakes")
            st.markdown(escape_markdown(saved_explanation["about_my_mistakes"]))

        st.caption(other_explanation.NOT_REVIEWED_NOTE)

        if st.button("Write a different one", type="tertiary", key="learn_other_explanation_again"):
            make_other_explanation(skill_id, explanation_language, saved_explanation["picture"])


def draw_recent_mistakes(skill_id):
    st.subheader("Your mistakes")
    recent_mistakes = lessons.get_recent_mistakes(skill_id, db.DEFAULT_DATABASE_PATH)

    if len(recent_mistakes) == 0:
        st.caption("No mistakes on this skill yet.")
        return

    for mistake in recent_mistakes:
        mistake_column, when_column = st.columns([5, 1])

        with mistake_column:
            st.markdown(lessons.make_mistake_markdown(mistake))

        with when_column:
            st.caption(lessons.make_days_ago_text(mistake["created_at"]))


def draw_sorting_form(pair_id, round_state, state_key):
    labels = sorting.get_column_labels(pair_id)
    chosen_labels = []

    with st.form(key=state_key + "_form"):
        for position, item_index in enumerate(round_state["item_indexes"]):
            sentence = sorting.SORTING_PAIRS[pair_id]["items"][item_index][0]
            chosen_labels.append(st.radio(escape_markdown(sentence), labels, index=None, horizontal=True,
                                          key=state_key + "_" + str(position)))

        checked = st.form_submit_button("Check")

    if not checked:
        return

    if None in chosen_labels:
        st.caption("Choose a column for every sentence.")
        return

    results = sorting.check_sorting(pair_id, round_state["item_indexes"], chosen_labels)
    sorting.save_sorting_answers(pair_id, results, db.DEFAULT_DATABASE_PATH)
    round_state["results"] = results
    st.rerun()


def draw_sorting(skill_id):
    # Sort the sentences (my decision (b) of 2026-12-07): saved, never scored. Only for skills with a twin.
    pair_id = sorting.find_pair_for_skill(skill_id)

    if pair_id is None:
        return

    state_key = "sorting_" + pair_id

    if state_key not in st.session_state:
        st.session_state[state_key] = {"item_indexes": sorting.choose_item_indexes(pair_id), "results": None}

    round_state = st.session_state[state_key]
    labels = sorting.get_column_labels(pair_id)

    with st.expander("Sort the sentences: " + " or ".join(labels), key="learn_sorting_" + pair_id):
        st.caption("Choose the form each gap needs. Practice only: it is saved, but your score does not change.")

        if round_state["results"] is None:
            draw_sorting_form(pair_id, round_state, state_key)
            return

        st.markdown(sorting.make_score_text(round_state["results"]))

        for result in round_state["results"]:
            st.markdown(sorting.make_result_markdown(result))

        if st.button("New sentences", key=state_key + "_new"):
            del st.session_state[state_key]
            st.rerun()


def start_practice(skill_id, status):
    review_view.stop_the_reviews("practice_review_id")
    st.session_state.practice_lesson = lessons.start_lesson(skill_id, status)
    st.switch_page("pages/practice.py")


def draw_language_choice():
    # The starting value through the memory: a widget with a default AND a memory value makes Streamlit warn.
    if "learn_explanation_language" not in st.session_state:
        st.session_state.learn_explanation_language = st.session_state.get("chosen_explanation_language",
                                                                            EXPLANATION_LANGUAGES[0])

    return st.segmented_control("Explanation", EXPLANATION_LANGUAGES, required=True,
                                key="learn_explanation_language", on_change=remember_language)


def draw_matching_form(group_id, round_state, state_key):
    labels = matching.get_rule_labels(group_id)
    chosen_labels = []

    with st.form(key=state_key + "_form"):
        st.markdown("Rules: " + ", ".join(labels) + ".")

        for position, item in enumerate(round_state["items"]):
            sentence = matching.get_sentence(group_id, item)
            chosen_labels.append(st.selectbox(escape_markdown(sentence), labels, index=None,
                                              placeholder="Choose a rule", key=state_key + "_" + str(position)))

        checked = st.form_submit_button("Check")

    if not checked:
        return

    if None in chosen_labels:
        st.caption("Choose a rule for every sentence.")
        return

    results = matching.check_matching(group_id, round_state["items"], chosen_labels)
    matching.save_matching_answers(group_id, results, db.DEFAULT_DATABASE_PATH)
    round_state["results"] = results
    st.rerun()


def draw_matching(skill_id):
    # Match each sentence to its rule (PLAN.md Step 3): saved, never scored, like sorting.
    group_id = matching.find_group_for_skill(skill_id)

    if group_id is None:
        return

    state_key = "matching_" + group_id

    if state_key not in st.session_state:
        st.session_state[state_key] = {"items": matching.choose_items(group_id), "results": None}

    round_state = st.session_state[state_key]
    title = matching.MATCHING_GROUPS[group_id]["title"]

    with st.expander("Match each sentence to its rule: " + title, key="learn_matching_" + group_id):
        st.caption("Choose the rule each sentence uses. Practice only: it is saved, but your score does not change.")

        if round_state["results"] is None:
            draw_matching_form(group_id, round_state, state_key)
            return

        st.markdown(matching.make_score_text(round_state["results"]))

        for result in round_state["results"]:
            st.markdown(matching.make_result_markdown(result))

        if st.button("New sentences", key=state_key + "_new"):
            del st.session_state[state_key]
            st.rerun()


def draw_lesson(skill_id):
    skill = skills.get_skill(skill_id)
    stats = mastery.load_skill_stats(db.DEFAULT_DATABASE_PATH)
    status, score, answers = lessons.read_skill_status(skill_id, stats)

    st.button("All skills", key="learn_back", on_click=close_skill)

    st.header(skill["name"])
    st.markdown(style.level_badge(skill["level"]) + " " + lessons.describe_status_long(status, score, answers))

    explanation_language = draw_language_choice()
    draw_card(skill_id, explanation_language)

    if help_ladder.find_rule_card_text(skill_id, explanation_language) is not None:
        draw_other_explanation(skill_id, explanation_language)

    draw_recent_mistakes(skill_id)
    draw_sorting(skill_id)
    draw_matching(skill_id)

    if not lessons.can_practise(skill_id):
        st.caption("This skill has no fill-the-gap sentences yet (it comes with Fix the error).")
        return

    if st.button("Practise " + str(lessons.LESSON_SENTENCE_COUNT) + " sentences", type="primary",
                 key="learn_practise"):
        start_practice(skill_id, status)


# ---------- the page ----------

st.title("Learn")
chosen_skill_id = st.session_state.get("learn_skill_id")

if chosen_skill_id is None or skills.get_skill(chosen_skill_id) is None:
    draw_skill_list()
else:
    save_lesson_event_once(chosen_skill_id)
    draw_lesson(chosen_skill_id)
