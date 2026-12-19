"""Translate (Step 6): read a sentence in Portuguese (Portugal) and write it in English.

Any translation with the same meaning and correct grammar is right. The page only draws (CLAUDE.md, rule 7); the logic
is in tutor/translation.py.
"""

import time

import streamlit as st

from tutor import audio, db, exercises, llm, mistake_view, practice_view, skills, style, translation, writing
from tutor.schemas import ProblemReport

ANY_TOPIC = "any topic"

BUSY_MESSAGE = "The AI is busy and nothing is saved for these choices. Try again in a minute."


# ---------- the memory of the page ----------

def start_page_memory():
    starting_values = {"translate_choices": None, "translate_chosen_topic": ANY_TOPIC,
                       "translate_chosen_level": st.session_state.get("practice_level") or "A2"}

    for memory_key, starting_value in starting_values.items():
        if memory_key not in st.session_state:
            st.session_state[memory_key] = starting_value

    if "translate_exercise" not in st.session_state:
        forget_the_exercise()


def forget_the_exercise():
    st.session_state.translate_exercise = None
    st.session_state.translate_exercise_id = None
    st.session_state.translate_result = None
    st.session_state.translate_message = ""
    st.session_state.translate_report_sent = False


def load_the_next_exercise(level, topic):
    if topic == ANY_TOPIC:
        topic = None

    try:
        with st.spinner("Preparing..."):
            exercise_id, exercise = translation.get_next_exercise(level, topic, db.DEFAULT_DATABASE_PATH)
    except llm.AIUnavailableError:
        st.session_state.translate_message = BUSY_MESSAGE
        return
    except llm.AIError as error:
        st.session_state.translate_message = str(error)
        return

    st.session_state.translate_exercise_id = exercise_id
    st.session_state.translate_exercise = exercise
    # Reserved before the check, so a double click on Check can never save the same answer twice.
    st.session_state.translate_submission_id = db.new_submission_id()
    st.session_state.translate_started_at = time.monotonic()


# ---------- the choices ----------

def draw_choices():
    # Returns (level, topic). One closed box, titled with what is chosen, as in Practice (DESIGN.md).
    memory = st.session_state

    # Streamlit forgets a choice when I open another page: the "chosen" keys bring it back.
    for choice_name in ["level", "topic"]:
        if "translate_" + choice_name not in memory:
            memory["translate_" + choice_name] = memory["translate_chosen_" + choice_name]

    with st.expander(memory.translate_level + " · " + memory.translate_topic.capitalize(),
                     key="translate_choices_box"):
        level = st.segmented_control("Level", skills.VALID_LEVELS, required=True, key="translate_level")
        topic = st.selectbox("Topic", [ANY_TOPIC] + list(exercises.TOPICS), format_func=str.capitalize,
                             key="translate_topic")

    memory.translate_chosen_level = level
    memory.translate_chosen_topic = topic

    return level, topic


# ---------- before the check ----------

def check_my_answer(my_answer):
    seconds_taken = round(time.monotonic() - st.session_state.translate_started_at, 1)

    try:
        with st.spinner("Checking..."):
            st.session_state.translate_result = translation.check_translation(
                st.session_state.translate_exercise_id, st.session_state.translate_exercise, my_answer,
                st.session_state.translate_submission_id, seconds_taken, db.DEFAULT_DATABASE_PATH)
            st.session_state.translate_message = ""
    except llm.AIUnavailableError:
        st.session_state.translate_message = "The checker is busy. Your answer is still here: try again in a minute."
    except db.AnswerAlreadySavedError:
        st.session_state.translate_message = "This answer is already checked and saved."
    except (translation.TranslationAnswerError, llm.AIError) as error:
        st.session_state.translate_message = str(error)


def save_report(kind, my_answer):
    report = ProblemReport(exercise_id=st.session_state.translate_exercise_id,
                           submission_id=st.session_state.translate_submission_id, kind=kind, your_answer=my_answer)
    db.save_problem_report(report, db.DEFAULT_DATABASE_PATH)


def draw_exercise():
    st.markdown("### " + style.escape_markdown(st.session_state.translate_exercise.prompt_text))

    # The key changes with each exercise, so a new exercise starts with an empty box.
    with st.form("translate_form", border=False):
        my_answer = st.text_input("Write it in English", autocomplete="off",
                                  key="translate_answer_" + st.session_state.translate_submission_id)
        check_clicked = st.form_submit_button("Check", type="primary", key="translate_check")

    if check_clicked:
        check_my_answer(my_answer)
        st.rerun()

    if st.button("Skip: this sentence is bad", type="tertiary", key="translate_skip"):
        save_report("bad_sentence", "")
        forget_the_exercise()
        st.rerun()


# ---------- after the check ----------

def draw_three_versions(result):
    # Mine (with the marks), corrected, natural. A version equal to the one before is not repeated.
    st.markdown("You wrote: " + writing.make_marked_text(result.your_answer, result.placed_mistakes))

    if len(result.placed_mistakes) > 0:
        st.markdown("Corrected: " + style.escape_markdown(result.corrected_answer))

    if not writing.changes_nothing(result.corrected_answer.lower(), result.natural_version.lower()):
        st.markdown("Natural: " + style.escape_markdown(result.natural_version))

    audio.listen_button(result.natural_version, db.DEFAULT_DATABASE_PATH)


def draw_report_box(result):
    with st.expander("Report a problem", key="translate_report_box"):
        if st.session_state.translate_report_sent:
            st.caption("Saved.")
            return

        sentence_column, grade_column = st.columns(2)
        sentence_clicked = sentence_column.button("The sentence is bad", key="translate_report_sentence")
        grade_clicked = grade_column.button("The grade is wrong", key="translate_report_grade")

        if sentence_clicked:
            save_report("bad_sentence", result.your_answer)

        if grade_clicked:
            save_report("wrong_grade", result.your_answer)

        if sentence_clicked or grade_clicked:
            st.session_state.translate_report_sent = True
            st.rerun()


def draw_result(result):
    st.markdown(practice_view.make_verdict_line(result.state))
    st.markdown("### " + style.escape_markdown(result.portuguese))

    if result.meaning_problem != "":
        st.markdown("**The meaning is different:** " + style.escape_markdown(result.meaning_problem))

    draw_three_versions(result)
    mistake_view.draw_mistakes(result.placed_mistakes)

    if st.button("Next", type="primary", key="translate_next"):
        forget_the_exercise()
        st.rerun()

    draw_report_box(result)


# ---------- the page ----------

st.title("Translate")
start_page_memory()
current_choices = draw_choices()

# Other choices: another exercise. The old one stays in the stock.
if current_choices != st.session_state.translate_choices:
    forget_the_exercise()
    st.session_state.translate_choices = current_choices

if st.session_state.translate_exercise is None and st.session_state.translate_message == "":
    load_the_next_exercise(*current_choices)

if st.session_state.translate_message != "":
    st.markdown(style.attention(st.session_state.translate_message))

if st.session_state.translate_exercise is None:
    if st.button("Try again", key="translate_try_again"):
        forget_the_exercise()
        st.rerun()
elif st.session_state.translate_result is None:
    draw_exercise()
else:
    draw_result(st.session_state.translate_result)
