"""Speaking (Step 9): a conversation with a person the AI plays. Typed for now: speaking needs a library (PLAN.md).

Nobody corrects me during the talk. After "Finish", all my mistakes come together. The page only draws (CLAUDE.md,
rule 7); the logic is in tutor/conversation.py.
"""

import time

import streamlit as st

from tutor import audio, conversation, db, llm, mistake_view, skills, style, writing
from tutor.schemas import ProblemReport

BUSY_MESSAGE = "The AI is busy. Nothing is lost: try again in a minute."


# ---------- the memory of the page ----------

def start_page_memory():
    if "speaking_messages" not in st.session_state:
        forget_the_conversation()


def forget_the_conversation():
    st.session_state.speaking_messages = []
    st.session_state.speaking_scene_id = None
    st.session_state.speaking_result = None
    st.session_state.speaking_problem = ""
    st.session_state.speaking_refused_turn = ""
    st.session_state.speaking_report_sent = False


def start_the_conversation(scene_id, level):
    forget_the_conversation()
    st.session_state.speaking_messages = conversation.start_conversation(scene_id)
    st.session_state.speaking_scene_id = scene_id
    st.session_state.speaking_talk_level = level
    # Reserved now, so a double click on Finish can never save the same conversation twice.
    st.session_state.speaking_submission_id = db.new_submission_id()
    st.session_state.speaking_started_at = time.monotonic()


# ---------- before the talk ----------

def get_scene_name(scene_id):
    return conversation.SCENES[scene_id]["name"]


def draw_start():
    st.markdown("Choose a scene and talk. Nobody corrects you during the conversation: your mistakes come at the end.")
    scene_id = st.selectbox("Scene", list(conversation.SCENES), format_func=get_scene_name, key="speaking_scene")
    levels = skills.VALID_LEVELS
    starting_level = st.session_state.get("practice_level") or levels[0]
    level = st.segmented_control("Level", levels, default=starting_level, required=True, key="speaking_level")
    scene = conversation.SCENES[scene_id]
    st.caption("You are " + scene["learner_role"] + ". The other person is " + scene["ai_role"] + ".")

    if st.button("Start", type="primary", key="speaking_start"):
        start_the_conversation(scene_id, level)
        st.rerun()


# ---------- the talk ----------

def draw_messages():
    for message in st.session_state.speaking_messages:
        if message["speaker"] == conversation.LEARNER:
            with st.chat_message("user", avatar=":material/person:"):
                st.markdown(style.escape_markdown(message["text"]))
        else:
            with st.chat_message("assistant", avatar=":material/record_voice_over:"):
                st.markdown(style.escape_markdown(message["text"]))
                audio.listen_button(message["text"], db.DEFAULT_DATABASE_PATH)


def ask_for_the_reply():
    # My turn stays in the conversation when the AI is busy, so nothing has to be typed again.
    memory = st.session_state

    try:
        with st.spinner("..."):
            memory.speaking_messages = conversation.add_the_reply(memory.speaking_messages, memory.speaking_scene_id,
                                                                  memory.speaking_talk_level)
            memory.speaking_problem = ""
    except llm.AIUnavailableError:
        memory.speaking_problem = BUSY_MESSAGE
    except llm.AIError as error:
        memory.speaking_problem = str(error)


def send_my_turn(my_text):
    st.session_state.speaking_refused_turn = ""

    try:
        st.session_state.speaking_messages = conversation.add_my_turn(st.session_state.speaking_messages, my_text)
    except conversation.ConversationTurnError as error:
        st.session_state.speaking_problem = str(error)
        # The chat box is empty after each turn: the text stays on the page, with a copy button, to make it shorter.
        st.session_state.speaking_refused_turn = my_text
        return

    ask_for_the_reply()


def finish_the_talk():
    memory = st.session_state
    seconds_taken = round(time.monotonic() - memory.speaking_started_at, 1)

    try:
        with st.spinner("Checking..."):
            memory.speaking_result = conversation.finish_conversation(
                memory.speaking_scene_id, memory.speaking_talk_level, memory.speaking_messages,
                memory.speaking_submission_id, seconds_taken, db.DEFAULT_DATABASE_PATH)
            memory.speaking_problem = ""
    except llm.AIUnavailableError:
        memory.speaking_problem = BUSY_MESSAGE
    except db.AnswerAlreadySavedError:
        memory.speaking_problem = "This conversation is already checked and saved."
    except llm.AIError as error:
        memory.speaking_problem = str(error)


def draw_talk():
    messages = st.session_state.speaking_messages
    turn_count = len(conversation.get_my_turns(messages))
    st.caption(get_scene_name(st.session_state.speaking_scene_id) + " · your turns: " + str(turn_count) + " of "
               + str(conversation.MAXIMUM_TURNS))
    draw_messages()

    if st.session_state.speaking_problem != "":
        st.markdown(style.attention(st.session_state.speaking_problem))

    if st.session_state.speaking_refused_turn != "":
        st.caption("Your text, to copy and make shorter:")
        st.code(st.session_state.speaking_refused_turn, language=None, wrap_lines=True)

    if conversation.is_waiting_for_a_reply(messages):
        if st.button("Try again", key="speaking_try_again"):
            ask_for_the_reply()
            st.rerun()
    elif not conversation.is_complete(messages):
        my_text = st.chat_input("Your turn", key="speaking_turn")

        if my_text:
            send_my_turn(my_text)
            st.rerun()

    finish_column, stop_column = st.columns([1, 3])

    if conversation.can_finish(messages):
        if finish_column.button("Finish", type="primary", key="speaking_finish"):
            finish_the_talk()
            st.rerun()
    else:
        finish_column.caption("Finish after " + str(conversation.MINIMUM_TURNS) + " turns.")

    if stop_column.button("Stop without checking", type="tertiary", key="speaking_stop"):
        forget_the_conversation()
        st.rerun()


# ---------- after the talk ----------

def draw_expressions(result):
    if len(result.expressions) == 0:
        return

    st.markdown("**Useful expressions for next time**")

    for useful_expression in result.expressions:
        st.markdown(style.key_word(useful_expression.expression) + " · "
                    + style.portuguese(useful_expression.meaning))
        st.caption(style.escape_markdown(useful_expression.example))


def draw_tips(result):
    if len(result.natural_tips) == 0:
        return

    st.markdown("**More natural like this**")

    for natural_tip in result.natural_tips:
        st.markdown(style.escape_markdown(natural_tip.sentence) + " → "
                    + style.key_word(natural_tip.natural_version))
        st.caption(style.escape_markdown(natural_tip.reason))


def draw_report_box(result):
    with st.expander("Report a problem", key="speaking_report_box"):
        if st.session_state.speaking_report_sent:
            st.caption("Saved.")
            return

        if st.button("The check is wrong", key="speaking_report_grade"):
            report = ProblemReport(exercise_id=result.exercise_id, submission_id=result.submission_id,
                                   kind="wrong_grade", your_answer=result.my_text)
            db.save_problem_report(report, db.DEFAULT_DATABASE_PATH)
            st.session_state.speaking_report_sent = True
            st.rerun()


def draw_result(result):
    st.markdown(writing.make_verdict_line(len(result.placed_mistakes)))
    st.markdown("**What you said**")
    st.markdown(writing.make_marked_text(result.my_text, result.placed_mistakes))
    mistake_view.draw_mistakes(result.placed_mistakes)
    draw_tips(result)
    draw_expressions(result)

    with st.expander("The whole conversation"):
        draw_messages()

    if st.button("Another conversation", type="primary", key="speaking_next"):
        forget_the_conversation()
        st.rerun()

    draw_report_box(result)


# ---------- the page ----------

st.title("Speaking")
start_page_memory()

if st.session_state.speaking_result is not None:
    draw_result(st.session_state.speaking_result)
elif len(st.session_state.speaking_messages) > 0:
    draw_talk()
else:
    draw_start()
