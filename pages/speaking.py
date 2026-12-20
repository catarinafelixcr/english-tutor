"""Speaking (Step 9): read a sentence aloud, or a conversation with a person the AI plays (typed or spoken).

Voice to text runs on this computer (faster-whisper, tutor/audio.py): no AI request.
Nobody corrects me during the talk. After "Finish", all my mistakes come together. The page only draws (CLAUDE.md,
rule 7); the logic is in tutor/conversation.py.
"""

import time

import streamlit as st

from tutor import (
    audio,
    conversation,
    db,
    dictation,
    llm,
    mistake_view,
    practice_view,
    read_aloud,
    skills,
    style,
    writing,
)
from tutor.schemas import ProblemReport

BUSY_MESSAGE = "The AI is busy. Nothing is lost: try again in a minute."
READ_ALOUD = "Read aloud"
MODES = [READ_ALOUD, "Conversation"]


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


# ---------- read aloud ----------

LIMIT_TEXT = ("This checks if your speech is understandable, not your accent sound by sound. The voice stays on this "
              "computer.")


def start_reading(level, card_skill_id=None, sentence=None):
    # A new sentence, or the same one again (card_skill_id and sentence given).
    if sentence is None:
        card_skill_id, sentence = read_aloud.choose_sentence(level, db.DEFAULT_DATABASE_PATH)

    st.session_state.read_aloud_sentence = (card_skill_id, sentence)
    st.session_state.read_aloud_level = level
    st.session_state.read_aloud_result = None
    st.session_state.read_aloud_problem = ""
    # Reserved now: the same recording is never saved twice. The recorder's key changes with it, so it starts empty.
    st.session_state.read_aloud_submission_id = db.new_submission_id()
    st.session_state.read_aloud_started_at = time.monotonic()


def check_my_recording(recording):
    card_skill_id, sentence = st.session_state.read_aloud_sentence
    seconds_taken = round(time.monotonic() - st.session_state.read_aloud_started_at, 1)

    try:
        with st.spinner("Listening to your recording..."):
            heard_text = audio.transcribe(recording)

        st.session_state.read_aloud_result = read_aloud.check_reading(
            card_skill_id, sentence, st.session_state.read_aloud_level, heard_text,
            st.session_state.read_aloud_submission_id, seconds_taken, db.DEFAULT_DATABASE_PATH)
    except audio.TranscriptionUnavailableError as error:
        st.session_state.read_aloud_problem = str(error)
    except ValueError as error:
        st.session_state.read_aloud_problem = str(error)


def draw_read_aloud_result(result):
    st.markdown(practice_view.make_verdict_line(result.verdict) + " · " + str(result.score) + "% of the words")
    st.markdown("### " + dictation.make_comparison_markdown(result.sentence, result.heard_text))
    st.caption("The app heard: " + style.escape_markdown(result.heard_text))

    if len(result.missed_words) == 0:
        return

    st.caption("Listen to these words, then read the sentence again:")

    for missed_word in result.missed_words:
        word_column, listen_column = st.columns([1, 3])
        word_column.markdown(style.key_word(missed_word))

        with listen_column:
            audio.listen_button(missed_word, db.DEFAULT_DATABASE_PATH)


def draw_read_aloud(level):
    if st.session_state.get("read_aloud_sentence") is None or st.session_state.get("read_aloud_level") != level:
        start_reading(level)

    card_skill_id, sentence = st.session_state.read_aloud_sentence
    st.markdown("Read this sentence aloud, then stop the recording.")
    st.markdown("### " + style.escape_markdown(sentence))
    audio.listen_button(sentence, db.DEFAULT_DATABASE_PATH)
    result = st.session_state.read_aloud_result

    if result is None:
        recording = st.audio_input("Record", key="read_aloud_audio_" + st.session_state.read_aloud_submission_id)

        if recording is not None:
            check_my_recording(recording)
            st.rerun()
    else:
        draw_read_aloud_result(result)

    if st.session_state.read_aloud_problem != "":
        st.markdown(style.attention(st.session_state.read_aloud_problem))

    again_column, next_column = st.columns([1, 3])

    if result is not None and again_column.button("Read it again", key="read_aloud_again"):
        start_reading(level, card_skill_id, sentence)
        st.rerun()

    if next_column.button("Next sentence", type="tertiary", key="read_aloud_next"):
        start_reading(level)
        st.rerun()

    st.caption(LIMIT_TEXT)


# ---------- before the talk ----------

def get_scene_name(scene_id):
    return conversation.SCENES[scene_id]["name"]


def draw_start():
    levels = skills.VALID_LEVELS
    starting_level = st.session_state.get("practice_level") or levels[0]
    mode = st.segmented_control("What to do", MODES, default=MODES[0], required=True, key="speaking_mode")
    level = st.segmented_control("Level", levels, default=starting_level, required=True, key="speaking_level")

    if mode == READ_ALOUD:
        draw_read_aloud(level)
        return

    st.markdown("Choose a scene and talk, typed or spoken. Nobody corrects you during the conversation: your mistakes "
                "come at the end.")
    scene_id = st.selectbox("Scene", list(conversation.SCENES), format_func=get_scene_name, key="speaking_scene")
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

        draw_voice_turn(turn_count)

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


def draw_voice_turn(turn_count):
    # Or say the turn: the app writes what it heard, I can fix a word it misheard, then send. The keys change with each
    # turn, so the recorder and the box start empty.
    recording = st.audio_input("Or say it", key="speaking_voice_" + str(turn_count))

    if recording is None:
        return

    heard_key = "speaking_heard_" + str(turn_count)

    if heard_key not in st.session_state:
        try:
            with st.spinner("Listening to your recording..."):
                st.session_state[heard_key] = audio.transcribe(recording)
        except audio.TranscriptionUnavailableError as error:
            st.markdown(style.attention(str(error)))
            return

    heard_text = st.text_area("The app heard (fix a word it misheard, then send)", key=heard_key)

    if st.button("Send", key="speaking_send_voice_" + str(turn_count)) and heard_text.strip() != "":
        send_my_turn(heard_text)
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
