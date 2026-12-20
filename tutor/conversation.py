"""Conversation role-play (Step 9, 2026-12-19), typed for now: the voice part needs a library.

The AI plays the other person and never corrects me during the talk. The first line of each scene is written here, so a
conversation starts at once, with no request. When I finish, the same check as in Writing finds the mistakes in my turns
(it is already tested with a gold file), and one more request gives 3 useful expressions.

One conversation = one exercise and one submission, section "speaking": one detected row per mistake, or one correct row
of the skill "speaking" when there is none. The mistakes come back in Review as new sentences (tutor/srs.py).
"""

from pydantic import BaseModel

from tutor import db, dictation, llm, prompts, schemas, writing
from tutor.schemas import Exercise

SKILL_ID = "speaking"

MAXIMUM_TURNS = 10
# Fewer turns than this say too little about my English.
MINIMUM_TURNS = 3
MAXIMUM_TURN_WORDS = 60
MAXIMUM_REPLY_WORDS = 70

# Who said a message.
LEARNER = "learner"
OTHER_PERSON = "other_person"

ASSIGNMENT = "the learner's side of a spoken conversation, one line for each turn. Short answers are fine."

SCENES = {
    "job_interview": {
        "name": "Job interview", "topic": "data science and work", "ai_role": "a friendly manager who needs a data "
        "scientist", "learner_role": "a person who wants the job",
        "description": "a first job interview for a data scientist, by video call",
        "opening": "Hello, and thank you for your time today. Can you tell me a little about yourself?"},
    "daily_stand_up": {
        "name": "Daily stand-up", "topic": "meetings", "ai_role": "the team lead", "learner_role": "a data scientist "
        "in the team", "description": "the short daily meeting of a data team, in the morning",
        "opening": "Good morning. Let's start with you. What did you work on yesterday?"},
    "explain_a_model": {
        "name": "Explain a model to a manager", "topic": "data science and work", "ai_role": "a manager with no "
        "technical background", "learner_role": "the data scientist who built the model",
        "description": "a data scientist explains a new model to a manager who must decide if the company uses it",
        "opening": "Hi. I heard you have a new model. What does it do, in simple words?"},
    "restaurant": {
        "name": "Restaurant", "topic": "travel", "ai_role": "the waiter", "learner_role": "a customer who is hungry",
        "description": "dinner in a small restaurant in London",
        "opening": "Good evening, and welcome. Do you have a table booked?"},
    "airport": {
        "name": "Airport", "topic": "travel", "ai_role": "a person at the airline's help desk",
        "learner_role": "a passenger whose flight to Lisbon is cancelled",
        "description": "the help desk of an airline, just after a flight was cancelled",
        "opening": "Hello, how can I help you today?"},
}


class ConversationTurnError(Exception):
    """This turn cannot be sent (empty or too long)."""


class ConversationResult(BaseModel):
    """What the page shows after the conversation. The page only draws it."""

    submission_id: str
    exercise_id: int
    my_text: str
    corrected_text: str
    placed_mistakes: list[writing.PlacedMistake]
    natural_tips: list[schemas.NaturalTip]
    expressions: list[schemas.UsefulExpression]


# ---------- the talk ----------

def start_conversation(scene_id):
    # A conversation is a list of messages: {"speaker": ..., "text": ...}.
    return [{"speaker": OTHER_PERSON, "text": SCENES[scene_id]["opening"]}]


def get_my_turns(messages):
    my_turns = []

    for message in messages:
        if message["speaker"] == LEARNER:
            my_turns.append(message["text"])

    return my_turns


def add_my_turn(messages, my_text):
    # Returns a new list with my turn. Raises ConversationTurnError.
    my_text = " ".join(my_text.split())
    word_count = len(dictation.split_words(my_text))

    if word_count == 0:
        raise ConversationTurnError("Write something first.")

    if word_count > MAXIMUM_TURN_WORDS:
        raise ConversationTurnError("This turn has " + str(word_count) + " words. The limit is "
                                    + str(MAXIMUM_TURN_WORDS) + ".")

    return messages + [{"speaker": LEARNER, "text": my_text}]


def is_waiting_for_a_reply(messages):
    return messages[-1]["speaker"] == LEARNER


def make_transcript(messages):
    lines = []

    for message in messages:
        speaker_name = "You"

        if message["speaker"] == LEARNER:
            speaker_name = "Learner"

        lines.append(speaker_name + ": " + message["text"])

    return "\n".join(lines)


def add_the_reply(messages, scene_id, level):
    # One request. Returns a new list with the AI's turn. An AI error changes nothing, so the page can try again.
    turns_left = MAXIMUM_TURNS - len(get_my_turns(messages))
    prompt_text, prompt_version = prompts.build_conversation_reply_prompt(SCENES[scene_id], level,
                                                                          make_transcript(messages), turns_left)
    answer, model_returned = llm.ask(prompt_text, prompt_version, schemas.ConversationReply, "create",
                                     llm.make_normal_budget())
    reply = " ".join((answer.reaction + " " + answer.question).split())

    if len(dictation.split_words(reply)) > MAXIMUM_REPLY_WORDS:
        raise llm.AIInvalidAnswerError("The answer was too long. Try again.")

    return messages + [{"speaker": OTHER_PERSON, "text": reply}]


def can_finish(messages):
    return len(get_my_turns(messages)) >= MINIMUM_TURNS


def is_complete(messages):
    return len(get_my_turns(messages)) >= MAXIMUM_TURNS and not is_waiting_for_a_reply(messages)


# ---------- after the talk ----------

def get_useful_expressions(scene_id, level, messages):
    # 3 expressions at most, each really in its example. They are extra: an AI error gives an empty list, and the
    # corrections are still shown.
    transcript = make_transcript(messages)
    prompt_text, prompt_version = prompts.build_useful_expressions_prompt(SCENES[scene_id], level, transcript)

    try:
        answer, model_returned = llm.ask(prompt_text, prompt_version, schemas.UsefulExpressions, "create",
                                         llm.make_fail_fast_budget())
    except llm.AIError:
        return []

    my_words = " ".join(get_my_turns(messages)).lower()
    good_expressions = []

    for useful_expression in answer.expressions:
        is_in_its_example = useful_expression.expression.lower() in useful_expression.example.lower()

        if is_in_its_example and useful_expression.expression.lower() not in my_words:
            good_expressions.append(useful_expression)

    return good_expressions[:3]


def finish_conversation(scene_id, level, messages, submission_id, seconds_taken,
                        database_path=db.DEFAULT_DATABASE_PATH):
    # Checks all my turns together, saves every row and returns a ConversationResult. An AI error in the check saves
    # nothing.
    if db.is_answer_saved(submission_id, database_path):
        raise db.AnswerAlreadySavedError("this conversation is already saved (submission " + submission_id + ")")

    my_text = "\n".join(get_my_turns(messages))
    check, placed_mistakes, model_returned, prompt_version = writing.ask_ai_for_check(
        my_text, ASSIGNMENT, level, prompts.DEFAULT_EXPLANATION_LANGUAGE)
    placed_mistakes = writing.fix_the_tags(my_text, placed_mistakes)
    natural_tips = writing.keep_good_tips(my_text, check.natural_tips, placed_mistakes)
    scene = SCENES[scene_id]
    exercise = Exercise(section="speaking", skill_id=SKILL_ID, level=level, topic=scene["topic"],
                        sub_topic=scene["name"], prompt_text=scene["name"] + "\n" + make_transcript(messages))
    exercise_id = db.save_exercise(exercise, database_path)
    shared_fields = {"submission_id": submission_id, "exercise_id": exercise_id, "section": "speaking",
                     "seconds_taken": seconds_taken, "graded_by": "ai", "model": model_returned,
                     "prompt_version": prompt_version}
    attempt_list = writing.make_attempts(my_text, placed_mistakes, natural_tips, shared_fields, SKILL_ID,
                                         db.get_switched_off_skill_ids(database_path))
    db.save_attempts(attempt_list, database_path)

    return ConversationResult(submission_id=submission_id, exercise_id=exercise_id, my_text=my_text,
                              corrected_text=writing.build_corrected_text(my_text, placed_mistakes),
                              placed_mistakes=placed_mistakes, natural_tips=natural_tips,
                              expressions=get_useful_expressions(scene_id, level, messages))
