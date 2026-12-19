"""Listening (Step 5): hear a sentence and type it (dictation), or hear a short text and answer one question.

The sentence is never written on the page before the check. The logic lives in tutor/listening.py and
tutor/dictation.py; the player is in tutor/audio.py. Review also opens the word cards here (tutor/word_cards.py).
"""

import time

import streamlit as st

from tutor import (
    audio,
    db,
    dictation,
    exercises,
    listening,
    llm,
    mistake_view,
    practice_view,
    review_view,
    skills,
    srs,
    style,
    word_cards,
    writing,
)
from tutor.schemas import ProblemReport

ANY_TOPIC = "any topic"

# A word I missed, opened only from Review: never in the choices.
WORD_CARD = "word_card"

BUSY_MESSAGE = "The AI is busy and nothing is saved for these choices. Try again in a minute."


# ---------- the memory of the page ----------

def start_page_memory():
    starting_values = {"listening_choices": None, "listening_review_id": None,
                       "listening_chosen_mode": listening.DICTATION,
                       "listening_chosen_level": st.session_state.get("practice_level") or "A2",
                       "listening_chosen_topic": ANY_TOPIC}

    for memory_key, starting_value in starting_values.items():
        if memory_key not in st.session_state:
            st.session_state[memory_key] = starting_value

    if "listening_exercise" not in st.session_state:
        forget_the_exercise()


def forget_the_exercise():
    st.session_state.listening_exercise = None
    st.session_state.listening_exercise_id = None
    st.session_state.listening_result = None
    st.session_state.listening_message = ""
    st.session_state.listening_report_sent = False
    st.session_state.listening_play_counts = {"normal": 0, "slow": 0}


def load_the_review(exercise_id):
    start_the_exercise(exercise_id, srs.make_review_exercise(exercise_id, db.DEFAULT_DATABASE_PATH))


def load_the_next_exercise(mode, level, topic):
    if topic == ANY_TOPIC:
        topic = None

    try:
        with st.spinner("Preparing..."):
            exercise_id, exercise = listening.get_next_exercise(mode, level, topic, db.DEFAULT_DATABASE_PATH)
    except llm.AIUnavailableError:
        st.session_state.listening_message = BUSY_MESSAGE
        return
    except llm.AIError as error:
        st.session_state.listening_message = str(error)
        return

    start_the_exercise(exercise_id, exercise)


def start_the_exercise(exercise_id, exercise):
    st.session_state.listening_exercise_id = exercise_id
    st.session_state.listening_exercise = exercise
    # Reserved before the check, so a double click on Check can never save the same answer twice.
    st.session_state.listening_submission_id = db.new_submission_id()
    st.session_state.listening_started_at = time.monotonic()


# ---------- the choices ----------

def draw_choices():
    # Returns (mode, level, topic). One closed box, titled with what is chosen, as in Practice (DESIGN.md).
    memory = st.session_state

    # Streamlit forgets a choice when I open another page: the "chosen" keys bring it back.
    for choice_name in ["mode", "level", "topic"]:
        if "listening_" + choice_name not in memory:
            memory["listening_" + choice_name] = memory["listening_chosen_" + choice_name]

    title = " · ".join([listening.MODE_NAMES[memory.listening_mode], memory.listening_level,
                        memory.listening_topic.capitalize()])

    with st.expander(title, key="listening_choices_box"):
        mode = st.segmented_control("Exercise", list(listening.MODE_NAMES), required=True,
                                    format_func=listening.MODE_NAMES.get, key="listening_mode")
        level = st.segmented_control("Level", skills.VALID_LEVELS, required=True, key="listening_level")
        topic = st.selectbox("Topic", [ANY_TOPIC] + list(exercises.TOPICS), format_func=str.capitalize,
                             key="listening_topic")

    memory.listening_chosen_mode = mode
    memory.listening_chosen_level = level
    memory.listening_chosen_topic = topic

    return mode, level, topic


# ---------- before the check ----------

def check_my_answer(mode, my_answer):
    seconds_taken = round(time.monotonic() - st.session_state.listening_started_at, 1)
    check_function = listening.check_dictation

    if mode == listening.TEXT_QUESTION:
        check_function = listening.check_question_answer

    if mode == WORD_CARD:
        check_function = check_word_card

    try:
        with st.spinner("Checking..."):
            st.session_state.listening_result = check_function(
                st.session_state.listening_exercise_id, st.session_state.listening_exercise, my_answer,
                st.session_state.listening_play_counts, st.session_state.listening_submission_id, seconds_taken,
                db.DEFAULT_DATABASE_PATH)
            st.session_state.listening_message = ""
    except llm.AIUnavailableError:
        st.session_state.listening_message = "The checker is busy. Your answer is still here: try again in a minute."
    except db.AnswerAlreadySavedError:
        st.session_state.listening_message = "This answer is already checked and saved."
    except (listening.NoListeningAnswerError, word_cards.WordCardAnswerError, llm.AIError) as error:
        st.session_state.listening_message = str(error)


def check_word_card(exercise_id, card, my_answer, play_counts, submission_id, seconds_taken, database_path):
    # Nothing is played on a word card, so there is nothing to count.
    return word_cards.check_word_sentence(exercise_id, card, my_answer, submission_id, seconds_taken, database_path)


def save_report(kind, submission_id, my_answer):
    report = ProblemReport(exercise_id=st.session_state.listening_exercise_id, submission_id=submission_id, kind=kind,
                           your_answer=my_answer)
    db.save_problem_report(report, db.DEFAULT_DATABASE_PATH)


def draw_exercise(mode):
    exercise = st.session_state.listening_exercise
    submission_id = st.session_state.listening_submission_id
    answer_label = "Type the sentence you hear"

    if mode == listening.TEXT_QUESTION:
        question = listening.split_question_prompt(exercise.prompt_text)[1]
        st.markdown("### " + style.escape_markdown(question))
        answer_label = "Your answer (a few words are enough)"

    if mode == WORD_CARD:
        answer_label = "Write your own sentence with this word"
        st.markdown("### " + style.escape_markdown(exercise.expected_answer))
        st.caption("You missed it in: " + style.escape_markdown(exercise.prompt_text))
        audio.listen_button(exercise.expected_answer, db.DEFAULT_DATABASE_PATH)
    else:
        st.session_state.listening_play_counts = audio.play_button(listening.get_heard_text(mode, exercise),
                                                                   submission_id, db.DEFAULT_DATABASE_PATH)

    # The key changes with each exercise, so a new exercise starts with an empty box.
    with st.form("listening_form", border=False):
        my_answer = st.text_input(answer_label, key="listening_answer_" + submission_id, autocomplete="off")
        check_clicked = st.form_submit_button("Check", type="primary", key="listening_check")

    if check_clicked:
        check_my_answer(mode, my_answer)
        st.rerun()

    if st.button("Skip: this one is bad", type="tertiary", key="listening_skip"):
        save_report("bad_sentence", submission_id, "")
        forget_the_exercise()
        review_view.go_to_the_next_review("listening_review_id")
        st.rerun()


# ---------- after the check ----------

def draw_dictation_result(result):
    st.markdown("### " + dictation.make_comparison_markdown(result.heard_text, result.your_answer))
    st.markdown(style.escape_markdown(listening.make_score_text(result)))


def draw_question_result(result):
    st.markdown("### " + style.escape_markdown(result.question))
    st.markdown("You wrote: " + style.escape_markdown(result.your_answer))

    if result.verdict != "correct":
        st.markdown(style.escape_markdown(result.reason))

    st.markdown("Answer: " + style.right_form(result.right_answer))
    st.markdown("**What you heard**")
    st.markdown(style.escape_markdown(result.heard_text))


def draw_word_card_result(result):
    st.markdown("### " + style.escape_markdown(result.word))
    st.markdown("You wrote: " + writing.make_marked_text(result.your_answer, result.placed_mistakes))

    if len(result.placed_mistakes) > 0:
        st.markdown("Corrected: " + style.escape_markdown(result.corrected_sentence))

    if not writing.changes_nothing(result.corrected_sentence.lower(), result.natural_sentence.lower()):
        st.markdown("Natural: " + style.escape_markdown(result.natural_sentence))

    audio.listen_button(result.natural_sentence, db.DEFAULT_DATABASE_PATH)
    mistake_view.draw_mistakes(result.placed_mistakes)


def draw_report_box(mode, result):
    with st.expander("Report a problem", key="listening_report_box"):
        if st.session_state.listening_report_sent:
            st.caption("Saved.")
            return

        if st.button("The sentence is bad", key="listening_report_sentence"):
            save_report("bad_sentence", result.submission_id, result.your_answer)
            st.session_state.listening_report_sent = True
            st.rerun()

        # The code grades a dictation, so only the AI's grade of an answer can be wrong.
        if mode != listening.DICTATION and st.button("The grade is wrong", key="listening_report_grade"):
            save_report("wrong_grade", result.submission_id, result.your_answer)
            st.session_state.listening_report_sent = True
            st.rerun()


def draw_heard_result(mode, result):
    if mode == listening.DICTATION:
        draw_dictation_result(result)
    else:
        draw_question_result(result)

    audio.listen_button(result.heard_text, db.DEFAULT_DATABASE_PATH)
    plays_text = listening.make_plays_text(st.session_state.listening_play_counts)

    if plays_text != "":
        st.caption(plays_text)


def draw_result(mode, result):
    st.markdown(practice_view.make_verdict_line(result.verdict))

    if mode == WORD_CARD:
        draw_word_card_result(result)
    else:
        draw_heard_result(mode, result)

    review_view.draw_moved_line(st.session_state.listening_review_id)

    if st.button("Next", type="primary", key="listening_next"):
        forget_the_exercise()
        review_view.go_to_the_next_review("listening_review_id")
        st.rerun()

    draw_report_box(mode, result)


# ---------- the page ----------

st.title("Listening")
start_page_memory()
review_id = st.session_state.listening_review_id

if review_id is not None:
    # Opened from Review: this exercise, and no choices.
    if st.session_state.listening_exercise_id != review_id:
        forget_the_exercise()
        load_the_review(review_id)

    review_view.draw_review_header("listening_review_id", forget_the_exercise)
    current_mode = WORD_CARD

    if not word_cards.is_a_card(st.session_state.listening_exercise):
        current_mode = listening.get_mode(st.session_state.listening_exercise)
else:
    current_choices = draw_choices()
    current_mode = current_choices[0]

    # Other choices: another exercise. The old one stays in the stock.
    if current_choices != st.session_state.listening_choices:
        forget_the_exercise()
        st.session_state.listening_choices = current_choices

    if st.session_state.listening_exercise is None and st.session_state.listening_message == "":
        load_the_next_exercise(*current_choices)

if st.session_state.listening_message != "":
    st.markdown(style.attention(st.session_state.listening_message))

if st.session_state.listening_exercise is None:
    if st.button("Try again", key="listening_try_again"):
        forget_the_exercise()
        st.rerun()
elif st.session_state.listening_result is None:
    draw_exercise(current_mode)
else:
    draw_result(current_mode, st.session_state.listening_result)
