"""Writing (Step 4): write a sentence, an email or a message, and see every mistake marked and explained.

One main thing per screen (docs/DESIGN.md): first the box, then the marked text. The page only draws (CLAUDE.md,
rule 7); the logic is in tutor/writing.py. db.DEFAULT_DATABASE_PATH is read at call time, so a test can swap it.
"""

import time

import streamlit as st

from tutor import audio, db, exercises, llm, skills, style, writing, writing_prompts
from tutor.schemas import ProblemReport

# The memory of the text on screen. start_new_text() puts these values back.
TEXT_MEMORY = {
    # What I was asked to write; "" = I chose the subject.
    "writing_assignment": "",
    # My text, kept here too because Streamlit forgets a text box that is not on the screen.
    "writing_draft": "",
    "writing_result": None,
    "writing_error": "",
    # A rewrite is try 2 or 3 of the same exercise.
    "writing_exercise_id": None,
    "writing_try_number": 1,
    "writing_first_submission_id": None,
    "writing_last_checked_text": "",
    "writing_report_sent": False,
}

# The level and the topic stay the same for the next text. Kept here for the same reason as the draft.
CHOICES_MEMORY = {"writing_chosen_level": "A2", "writing_chosen_topic": "daily life"}


# ---------- the memory of the page ----------

def reserve_submission():
    # Reserved before the check, so a double click on Check can never save the same text twice.
    st.session_state.writing_submission_id = db.new_submission_id()
    st.session_state.writing_started_at = time.time()


def start_new_text():
    for memory_key, starting_value in TEXT_MEMORY.items():
        st.session_state[memory_key] = starting_value

    # One prompt of the fixed list is shown at once, not an empty box (browser test, 2026-12-19). "Write about
    # anything" takes it away.
    st.session_state.writing_assignment = writing_prompts.choose_writing_prompt(
        st.session_state.writing_chosen_topic, st.session_state.writing_chosen_level)
    reserve_submission()


def start_page_memory():
    for memory_key, starting_value in CHOICES_MEMORY.items():
        if memory_key not in st.session_state:
            st.session_state[memory_key] = starting_value

    if "writing_submission_id" not in st.session_state:
        start_new_text()


def start_rewrite():
    # The same text again, without the marks: I correct it from memory.
    result = st.session_state.writing_result

    if st.session_state.writing_first_submission_id is None:
        st.session_state.writing_first_submission_id = result.submission_id

    st.session_state.writing_exercise_id = result.exercise_id
    st.session_state.writing_try_number = st.session_state.writing_try_number + 1
    st.session_state.writing_last_checked_text = result.text
    st.session_state.writing_draft = result.text
    st.session_state.writing_result = None
    st.session_state.writing_report_sent = False
    reserve_submission()


# ---------- before the check ----------

def draw_choices():
    # A rewrite keeps the choices and the prompt of its first try, so the choices are not shown again.
    if st.session_state.writing_try_number > 1:
        return

    if "writing_level" not in st.session_state:
        st.session_state.writing_level = st.session_state.writing_chosen_level

    if "writing_topic" not in st.session_state:
        st.session_state.writing_topic = st.session_state.writing_chosen_topic

    with st.expander("Level, topic and other prompts"):
        level_column, topic_column = st.columns(2)
        level = level_column.selectbox("Level", skills.VALID_LEVELS, key="writing_level")
        topic = topic_column.selectbox("Topic", list(exercises.TOPICS), format_func=str.capitalize,
                                       key="writing_topic")
        choices_changed = (level != st.session_state.writing_chosen_level
                           or topic != st.session_state.writing_chosen_topic)
        st.session_state.writing_chosen_level = level
        st.session_state.writing_chosen_topic = topic

        # A new level or topic: a prompt of that level and topic.
        if choices_changed and st.session_state.writing_assignment != "":
            st.session_state.writing_assignment = writing_prompts.choose_writing_prompt(topic, level)

        prompt_column, free_column = st.columns(2)

        if prompt_column.button("Another prompt", key="writing_new_prompt"):
            st.session_state.writing_assignment = writing_prompts.choose_writing_prompt(
                topic, level, st.session_state.writing_assignment)

        if free_column.button("Write about anything", key="writing_free_text"):
            st.session_state.writing_assignment = ""


def check_my_text(text):
    st.session_state.writing_error = ""

    if text.strip() != "" and text.strip() == st.session_state.writing_last_checked_text:
        st.session_state.writing_error = "This is the same text as before. Change something first."
        return

    seconds_taken = time.time() - st.session_state.writing_started_at

    try:
        with st.spinner("Checking..."):
            st.session_state.writing_result = writing.check_writing(
                text, st.session_state.writing_assignment, st.session_state.writing_chosen_level,
                st.session_state.writing_chosen_topic, st.session_state.writing_submission_id, seconds_taken,
                db.DEFAULT_DATABASE_PATH, st.session_state.writing_exercise_id, st.session_state.writing_try_number,
                st.session_state.writing_first_submission_id)
    except llm.AIUnavailableError:
        st.session_state.writing_error = "The checker is busy. Your text is still here: try again in a minute."
    except db.AnswerAlreadySavedError:
        st.session_state.writing_error = "This text is already checked and saved."
    except (writing.WritingTextError, llm.AIError) as error:
        st.session_state.writing_error = str(error)


def draw_text_box():
    if st.session_state.writing_assignment != "":
        st.markdown("### " + style.escape_markdown(st.session_state.writing_assignment))

    if st.session_state.writing_try_number > 1:
        st.markdown("Correct your text from memory, then check it again.")

    # The key changes with each text, so a new text starts with a new box.
    text_key = "writing_text_" + st.session_state.writing_submission_id

    if text_key not in st.session_state:
        st.session_state[text_key] = st.session_state.writing_draft

    with st.form("writing_form", border=False):
        text = st.text_area("Your text", height=220, key=text_key,
                            placeholder="A sentence, an email or a message, in English")
        st.caption("At most " + str(writing.MAXIMUM_WORDS) + " words.")
        check_clicked = st.form_submit_button("Check", type="primary", key="writing_check")

    st.session_state.writing_draft = text

    if check_clicked:
        check_my_text(text)
        st.rerun()

    if st.session_state.writing_error != "":
        st.markdown(style.attention(st.session_state.writing_error))


# ---------- after the check ----------

def draw_mistakes(result):
    for placed_mistake in result.placed_mistakes:
        mistake = placed_mistake.mistake

        with st.container(border=True):
            st.markdown(style.wrong_form(mistake.mistake_text) + " → " + style.right_form(mistake.correction))
            st.markdown(style.escape_markdown(mistake.why_wrong))
            st.markdown("**Rule:** " + style.escape_markdown(mistake.rule))
            st.caption(skills.get_skill(mistake.skill_id)["name"])


def draw_natural_tips(result):
    if len(result.natural_tips) == 0:
        return

    st.markdown("**More natural like this**")

    for natural_tip in result.natural_tips:
        st.markdown(style.escape_markdown(natural_tip.sentence) + " → "
                    + style.key_word(natural_tip.natural_version))
        st.caption(style.escape_markdown(natural_tip.reason))


def draw_whole_texts(result):
    if len(result.placed_mistakes) > 0:
        with st.expander("The corrected text"):
            st.markdown(writing.make_text_markdown(result.corrected_text))
            audio.listen_button(result.corrected_text, db.DEFAULT_DATABASE_PATH)

    if not writing.changes_nothing(result.corrected_text, result.natural_text):
        with st.expander("A more natural version"):
            st.markdown(writing.make_text_markdown(result.natural_text))
            audio.listen_button(result.natural_text, db.DEFAULT_DATABASE_PATH)


def draw_next_buttons(result):
    rewrite_column, new_text_column = st.columns(2)
    can_rewrite = len(result.placed_mistakes) > 0 and st.session_state.writing_try_number < writing.MAXIMUM_TRIES

    if can_rewrite and rewrite_column.button("Write it again without the marks", type="primary",
                                             key="writing_try_again"):
        start_rewrite()
        st.rerun()

    if new_text_column.button("New text", key="writing_new_text"):
        start_new_text()
        st.rerun()


def draw_report_box(result):
    with st.expander("Report a problem"):
        if st.session_state.writing_report_sent:
            st.caption("Saved: the check is wrong")
            return

        comment = st.text_input("What is wrong in this check? (optional)",
                                key="writing_report_comment_" + result.submission_id)

        if st.button("The check is wrong", key="writing_send_report"):
            report = ProblemReport(exercise_id=result.exercise_id, submission_id=result.submission_id,
                                   kind="wrong_grade", your_answer=result.text, comment=comment.strip())
            db.save_problem_report(report, db.DEFAULT_DATABASE_PATH)
            st.session_state.writing_report_sent = True
            st.rerun()


def draw_result():
    result = st.session_state.writing_result

    if st.session_state.writing_assignment != "":
        st.caption(style.escape_markdown(st.session_state.writing_assignment))

    st.markdown(writing.make_verdict_line(len(result.placed_mistakes)))
    st.markdown(writing.make_marked_text(result.text, result.placed_mistakes))

    if result.good_point != "":
        st.caption("What works: " + style.escape_markdown(result.good_point))

    draw_mistakes(result)
    draw_natural_tips(result)
    draw_whole_texts(result)
    draw_next_buttons(result)
    draw_report_box(result)


# ---------- the page ----------

st.title("Writing")
start_page_memory()

if st.session_state.writing_result is None:
    draw_choices()
    draw_text_box()
else:
    draw_result()
