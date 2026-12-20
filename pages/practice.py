"""Practice: fill the gap (Step 2, Part 3; the look of Step 3b part b, docs/DESIGN.md) and fix the error (part 1,
2026-12-11, tutor/fix_error.py: no AI, graded by the gap grading) and word order (part 3, 2026-12-13,
tutor/word_order.py: no AI, graded by code).

One main thing per screen: the sentence and the answer box. The choices, the options and the reports stay closed.

The page only draws (CLAUDE.md, rule 7). The logic lives in tutor/exercises.py (the next exercise, from the stock)
and tutor/grading.py (check the answer, save every row).

Streamlit runs this whole file again after every click. st.session_state is the page's memory between two runs.
The page passes db.DEFAULT_DATABASE_PATH in every call: it is read at call time, so the page test can swap it
for a temporary database.
"""

import time

import streamlit as st

from tutor import (
    audio,
    card_view,
    daily,
    db,
    exercises,
    fix_error,
    grading,
    help_ladder,
    lessons,
    llm,
    mastery,
    practice_view,
    prompts,
    quality,
    review_view,
    skills,
    srs,
    style,
    tries,
    word_order,
    word_order_ai,
)
from tutor.schemas import ProblemReport
from tutor.style import escape_markdown

REPORT_KIND_LABELS = {"bad_sentence": "The sentence is bad (it will not come back)",
                      "wrong_grade": "The grade is wrong"}

# The AI errors where "Try again" can help. A daily limit, a wrong key or a refused request need something else.
ERRORS_WORTH_RETRYING = (llm.AIUnavailableError, llm.AIInvalidAnswerError)

# No sentence left for these choices: its own message and no "Try again" (it would give the same answer).
NO_SENTENCES_ERRORS = (quality.SkillPausedError, fix_error.NoFixErrorSentencesError,
                       word_order.NoWordOrderSentencesError)

# The memory of this page, with the starting value of each key.
STARTING_MEMORY = {
    "practice_filters": None,
    # Step 3, Part 3: the lesson mode (5 sentences of one skill, opened from Learn), or None.
    "practice_lesson": None,
    # Step 7: the exercise opened from Review (its id), or None.
    "practice_review_id": None,
    # A short message for the NEXT run (after st.rerun), shown once. Kept outside EXERCISE_MEMORY on purpose:
    # it must survive forget_current_exercise().
    "practice_flash_message": "",
    # The "Try again mode" switch (Step 2, Part 3d): on by default.
    "practice_try_again_mode": True,
}

# The choices of the box at the top. Streamlit forgets a widget's value when I open another page (and in a review, which
# draws no choices), so a copy stays in "practice_last_choices".
CHOICE_KEYS = ["practice_exercise_type", "practice_level", "practice_skill_id", "practice_topic",
               "practice_try_again_mode"]

# The memory of ONE exercise on screen. forget_current_exercise() puts these values back.
EXERCISE_MEMORY = {
    "practice_exercise_id": None,
    "practice_exercise": None,
    "practice_notice": "",
    # Reserved when the exercise appears, and again for each new try: a double click on Check can never save
    # the same try twice.
    "practice_submission_id": None,
    "practice_shown_at": None,
    # "Try again" mode: which try is on screen, the submission of try 1 (it links the tries), and my earlier tries
    # (a list of dicts: submission_id, your_answer), shown as words only, and used by "The grade is wrong".
    "practice_try_number": 1,
    "practice_first_submission_id": None,
    "practice_earlier_tries": [],
    "practice_try_message": "",
    # The highest step of the help ladder I used (tutor/help_ladder.py): 1 = no help yet.
    "practice_help_level": help_ladder.NO_HELP,
    "practice_result": None,
    # Step 3, Part 2: the "you must study X" box and the "seen" line, computed ONCE when the exercise is finished
    # (computing it again would find the box already shown today, and it would disappear).
    "practice_after_answer": None,
    "practice_already_saved": False,
    "practice_load_error": None,
    "practice_grade_error": None,
    "practice_reports_sent": [],
}


# ---------- memory between runs ----------

def start_page_memory():
    # Only the first run of the session finds the keys missing.
    for memory_key, starting_value in STARTING_MEMORY.items():
        if memory_key not in st.session_state:
            st.session_state[memory_key] = starting_value

    if "practice_exercise_id" not in st.session_state:
        forget_current_exercise()


def forget_current_exercise():
    # The exercise stays in the database: if I did not answer it, it is still in the stock.
    for memory_key, starting_value in EXERCISE_MEMORY.items():
        st.session_state[memory_key] = starting_value

    # New lists, so two exercises never share the same list object.
    st.session_state.practice_reports_sent = []
    st.session_state.practice_earlier_tries = []


# ---------- small text helpers ----------

def get_skill_name(skill_id):
    return skills.get_skill(skill_id)["name"]


def make_skill_option_labels(skill_options, level):
    # {skill id: label} for the skill selector. A dict made when the selector is drawn, so a label never depends
    # on the page memory (Streamlit and AppTest may call format_func outside the page run).
    skill_option_labels = {None: "Any skill"}

    for skill_id in skill_options:
        if skill_id is not None:
            skill_option_labels[skill_id] = skills.make_skill_label_for_level(skills.get_skill(skill_id), level)

    return skill_option_labels


def make_topic_option_label(topic):
    if topic is None:
        return "Any topic"

    return topic.capitalize()


# ---------- the filters ----------

def apply_lesson_filters():
    # A lesson opened from Learn chooses its skill (and a level high enough for it) once, BEFORE the selectboxes
    # are drawn (Streamlit refuses a change to a widget's value after the widget is on the page).
    lesson = st.session_state.practice_lesson

    if lesson is None or lesson["filters_applied"]:
        return

    st.session_state.practice_level = lessons.choose_practice_level(st.session_state.get("practice_level"),
                                                                    lesson["skill_id"])
    st.session_state.practice_skill_id = lesson["skill_id"]
    # A lesson is always 5 fill-the-gap sentences: the skill may have none in the other exercise types.
    st.session_state.practice_exercise_type = "gap"
    lesson["filters_applied"] = True


def bring_back_the_choices():
    # Before any widget, and before the starting values: only the choices Streamlit forgot.
    for choice_key, last_value in st.session_state.get("practice_last_choices", {}).items():
        if choice_key not in st.session_state:
            st.session_state[choice_key] = last_value


def remember_the_choices():
    last_choices = {}

    for choice_key in CHOICE_KEYS:
        last_choices[choice_key] = st.session_state[choice_key]

    st.session_state.practice_last_choices = last_choices


def set_starting_choices():
    # The starting values of the two buttons rows, set once through the memory (a widget with BOTH a default and a
    # memory value makes Streamlit show a warning).
    if "practice_exercise_type" not in st.session_state:
        st.session_state.practice_exercise_type = practice_view.EXERCISE_TYPES[0]

    if "practice_level" not in st.session_state:
        st.session_state.practice_level = skills.VALID_LEVELS[0]


def make_skill_options(exercise_type, level):
    # "Any skill" (None), then the skills of the level that have sentences of this exercise type.
    skill_options = [None]
    level_skill_ids = []

    for skill in skills.get_fill_the_gap_skills_for_level(level):
        level_skill_ids.append(skill["id"])

    if exercise_type == "gap":
        return skill_options + level_skill_ids

    if exercise_type == "fix_error":
        offered_skill_ids = fix_error.get_offered_skill_ids(db.DEFAULT_DATABASE_PATH)
        # Capital letters exist only in fix the error (an A2 skill, so it fits every level).
        level_skill_ids.append("capitalization")
    else:
        offered_skill_ids = word_order_ai.get_offered_skill_ids(db.DEFAULT_DATABASE_PATH)

    for skill_id in level_skill_ids:
        if skill_id in offered_skill_ids:
            skill_options.append(skill_id)

    return skill_options


def draw_choices():
    # Returns (skill id or None, level, topic or None). The order (DESIGN.md, section 6): the exercise type, then
    # the level, then the skill. Everything in one box, always closed at first (browser test, 2026-12-19: open on the
    # first visit, it pushed the sentence off the screen), titled with what is chosen, so the sentence is the first
    # thing on the page. The key keeps the box open or closed when its title changes.
    set_starting_choices()
    apply_lesson_filters()

    current_skill_id = st.session_state.get("practice_skill_id")
    title = practice_view.make_choices_title(st.session_state.practice_exercise_type, st.session_state.practice_level,
                                             current_skill_id, st.session_state.get("practice_topic"),
                                             st.session_state.practice_lesson)
    with st.expander(title, expanded=False, key="practice_choices"):
        st.segmented_control("Exercise", practice_view.EXERCISE_TYPES, required=True,
                             format_func=practice_view.EXERCISE_TYPE_NAMES.get, key="practice_exercise_type")
        level = st.segmented_control("Level", skills.VALID_LEVELS, required=True, key="practice_level")

        skill_options = make_skill_options(st.session_state.practice_exercise_type, level)

        # The skill I had is above the new level, or has no sentences of this exercise type: back to "Any skill".
        # This must happen BEFORE the selectbox is drawn (Streamlit refuses a change to a widget's value after the
        # widget is on the page).
        if st.session_state.get("practice_skill_id") not in skill_options:
            st.session_state.practice_skill_id = None

        skill_option_labels = make_skill_option_labels(skill_options, level)
        skill_id = st.selectbox("Skill", skill_options, format_func=skill_option_labels.get, key="practice_skill_id")

        topic_options = [None] + list(exercises.TOPICS)
        topic = st.selectbox("Topic", topic_options, format_func=make_topic_option_label, key="practice_topic")

        # An option of how I practise, so it lives with the choices. Always drawn, so Streamlit keeps its value.
        st.toggle("Try again mode", key="practice_try_again_mode",
                  help="A wrong or partial answer shows only 'Try again'. You get 3 tries; only the first counts.")

    remember_the_choices()

    return skill_id, level, topic


def draw_daily_bar():
    # The thin bar of the daily goal (DESIGN.md, section 8). It replaces the session counter.
    today_numbers = daily.get_today_numbers(db.DEFAULT_DATABASE_PATH)
    st.progress(daily.get_daily_fraction(today_numbers), text=daily.make_daily_text(today_numbers))


# ---------- loading the next exercise ----------

def load_next_exercise(level, skill_id, topic):
    forget_current_exercise()

    try:
        with st.spinner("Getting the next sentence..."):
            if st.session_state.practice_exercise_type == "fix_error":
                exercise_id, exercise = fix_error.get_next_fix_error_exercise(level, skill_id,
                                                                              db.DEFAULT_DATABASE_PATH)
                notice = ""
            elif st.session_state.practice_exercise_type == "word_order":
                exercise_id, exercise = word_order_ai.get_next_word_order_exercise(level, skill_id,
                                                                                db.DEFAULT_DATABASE_PATH)
                notice = ""
            else:
                exercise_id, exercise, notice = exercises.get_next_gap_exercise(level, skill_id, topic,
                                                                                db.DEFAULT_DATABASE_PATH)
    except (llm.AIError, quality.SkillPausedError, fix_error.NoFixErrorSentencesError,
            word_order.NoWordOrderSentencesError) as error:
        # Only an EMPTY stock + an AI error (or a paused skill) comes here. It is shown once; "Try again" asks again.
        st.session_state.practice_load_error = error
        return

    start_the_exercise(exercise_id, exercise, notice)


def load_the_review(exercise_id):
    # The same exercise as before; its answers are saved in the section "review".
    forget_current_exercise()
    start_the_exercise(exercise_id, srs.make_review_exercise(exercise_id, db.DEFAULT_DATABASE_PATH), "")


def start_the_exercise(exercise_id, exercise, notice):
    st.session_state.practice_exercise_id = exercise_id
    st.session_state.practice_exercise = exercise
    st.session_state.practice_notice = notice
    st.session_state.practice_submission_id = db.new_submission_id()
    st.session_state.practice_shown_at = time.monotonic()


def make_error_text(error):
    # The page names the AI only to say what to do (DESIGN.md, section 2).
    if isinstance(error, llm.AIUnavailableError):
        message = "The checker is busy."

        if error.retry_after_seconds is not None:
            return message + " Try again in about " + str(round(error.retry_after_seconds)) + " seconds."

        return message + " Try again in a minute."

    return str(error)


def draw_ai_error(error, extra_text):
    # Orange = attention about the app itself, never about my English (DESIGN.md, section 4).
    with st.container(border=True):
        st.markdown(":material/cloud_off: " + style.attention(make_error_text(error) + " " + extra_text))


def draw_load_error():
    error = st.session_state.practice_load_error

    # A paused skill is not an AI problem: its own message, and no "Try again" (it would give the same answer).
    # No fix-the-error sentence left: the same, it never asks the AI.
    if isinstance(error, NO_SENTENCES_ERRORS):
        with st.container(border=True):
            st.markdown(style.attention(str(error)))

        return

    draw_ai_error(error, "There are no saved sentences for these choices, and no new ones could be made now.")

    if not isinstance(error, ERRORS_WORTH_RETRYING):
        return

    if st.button("Try again", key="practice_try_again_load"):
        forget_current_exercise()
        st.rerun()


# ---------- the exercise and the answer ----------

def make_exercise_caption(exercise, chosen_skill_id):
    # With "any skill", the skill name stays hidden until I answer: it would name the rule (a free hint).
    # The skill name is escaped here; the level badge is Markdown on purpose.
    caption_parts = []
    answer_is_done = st.session_state.practice_result is not None or st.session_state.practice_already_saved

    if chosen_skill_id is not None or answer_is_done:
        caption_parts.append(escape_markdown(get_skill_name(exercise.skill_id)))

    caption_parts.append(style.level_badge(exercise.level))

    if exercise.topic:
        caption_parts.append(escape_markdown(exercise.topic.capitalize()))

    return "  ".join(caption_parts)


def draw_exercise(chosen_skill_id):
    exercise = st.session_state.practice_exercise

    # Fix the error shows the gap filled with the trap (the clue in brackets is removed).
    if exercise.exercise_type == "fix_error":
        st.markdown("### " + escape_markdown(fix_error.make_wrong_sentence(exercise)))
    elif exercise.exercise_type == "word_order":
        st.markdown("### " + escape_markdown(word_order.make_words_text(exercise)))
    else:
        st.markdown("### " + practice_view.make_sentence_markdown(exercise))
    st.caption(make_exercise_caption(exercise, chosen_skill_id))

    if st.session_state.practice_notice != "":
        st.caption(escape_markdown(st.session_state.practice_notice))

    if st.session_state.practice_flash_message != "":
        st.caption(escape_markdown(st.session_state.practice_flash_message))
        st.session_state.practice_flash_message = ""


def get_earlier_answers():
    earlier_answers = []

    for earlier_try in st.session_state.practice_earlier_tries:
        earlier_answers.append(earlier_try["your_answer"])

    return earlier_answers


def grade_the_answer(exercise_id, exercise, your_answer, help_level, seconds_taken, explanation_language,
                     database_path, submission_id, try_number, first_submission_id):
    # Word order is graded by its own code; fill the gap and fix the error by the gap grading.
    if exercise.exercise_type == "word_order":
        return word_order.grade_word_order_answer(exercise_id, exercise, your_answer, help_level, seconds_taken,
                                                  database_path, submission_id, try_number, first_submission_id)

    return grading.grade_gap_answer(exercise_id, exercise, your_answer, help_level, seconds_taken,
                                    explanation_language, database_path, submission_id, try_number,
                                    first_submission_id)


def check_answer(your_answer):
    if grading.clean_answer(your_answer) == "":
        st.caption("Type an answer first.")
        return

    # Fix the error: only the words where the mistake is are graded, with the gap grading. A change outside it
    # saves nothing (my plan, question 3).
    if st.session_state.practice_exercise.exercise_type == "fix_error":
        your_answer = fix_error.find_gap_answer(st.session_state.practice_exercise, your_answer)

        if your_answer is None:
            st.caption(fix_error.OUTSIDE_CHANGE_MESSAGE)
            return

    # Word order: not exactly the given words saves nothing (my plan, question 3).
    if st.session_state.practice_exercise.exercise_type == "word_order":
        if not word_order.has_the_same_words(your_answer, st.session_state.practice_exercise.expected_answer):
            st.caption(word_order.NOT_THE_SAME_WORDS_MESSAGE)
            return

    # The same answer as an earlier try is not sent again: no new row, no AI request.
    if tries.is_a_repeated_answer(your_answer, get_earlier_answers()):
        st.caption("You already tried this answer.")
        return

    st.session_state.practice_grade_error = None

    # Counted from the moment this try appeared. After an AI error, "Check" again keeps counting: honest time.
    seconds_taken = round(time.monotonic() - st.session_state.practice_shown_at, 1)

    try:
        with st.spinner("Checking..."):
            result = grade_the_answer(st.session_state.practice_exercise_id,
                                              st.session_state.practice_exercise, your_answer,
                                              st.session_state.practice_help_level, seconds_taken,
                                              prompts.DEFAULT_EXPLANATION_LANGUAGE, db.DEFAULT_DATABASE_PATH,
                                              st.session_state.practice_submission_id,
                                              st.session_state.practice_try_number,
                                              st.session_state.practice_first_submission_id)
    except db.AnswerAlreadySavedError:
        # A rerun while the AI was grading: the first run saved it. Nothing new is saved, no request is spent.
        st.session_state.practice_already_saved = True
        st.rerun()
    except llm.AIError as error:
        # Nothing was saved. The answer stays in the box, and "Check" grades it again.
        st.session_state.practice_grade_error = error
        return

    if st.session_state.practice_try_number == 1:
        st.session_state.practice_first_submission_id = result.submission_id

    finished = tries.exercise_is_finished(st.session_state.practice_try_again_mode, result.state,
                                          st.session_state.practice_try_number,
                                          st.session_state.practice_help_level)

    if not finished:
        start_the_next_try(result)

    finish_the_exercise(result)


def start_the_next_try(result):
    # Only a short message: no explanation, no hint, no answer. The new submission id gives a new, empty box.
    # The whole result is kept: the final screen explains the FIRST try (browser test, 2026-12-19).
    st.session_state.practice_earlier_tries.append({"submission_id": result.submission_id,
                                                    "your_answer": result.your_answer, "result": result})
    st.session_state.practice_try_message = tries.make_try_again_message(result.state)
    st.session_state.practice_try_number = st.session_state.practice_try_number + 1
    st.session_state.practice_submission_id = db.new_submission_id()
    st.session_state.practice_shown_at = time.monotonic()

    st.rerun()


def finish_the_exercise(result):
    st.session_state.practice_result = result
    lesson = st.session_state.practice_lesson

    # A review opened during a lesson is not one of its 5 sentences.
    if (lesson is not None and st.session_state.practice_review_id is None
            and st.session_state.practice_exercise.skill_id == lesson["skill_id"]):
        lessons.count_finished_sentence(lesson)

    st.session_state.practice_after_answer = mastery.check_after_answer(
        st.session_state.practice_first_submission_id, st.session_state.practice_exercise.skill_id,
        db.DEFAULT_DATABASE_PATH)
    st.session_state.practice_try_message = ""

    # Draws the page again from the top, now with the result instead of the answer box.
    st.rerun()


def draw_try_message():
    # Between tries: the short message, which try this is, and my earlier answers (only the words).
    if st.session_state.practice_try_message == "":
        return

    st.markdown("**" + st.session_state.practice_try_message + "**")
    earlier_answers = []

    # My earlier answers were not right: the wrong-form style.
    for earlier_answer in get_earlier_answers():
        earlier_answers.append(style.wrong_form(earlier_answer))

    st.caption(tries.make_tries_counter_text(st.session_state.practice_try_number) + " · Before: "
               + " · ".join(earlier_answers))


def draw_answer_form():
    # A form: Enter sends the answer. The key changes with each exercise, so the box starts empty.
    submission_id = st.session_state.practice_submission_id

    exercise = st.session_state.practice_exercise

    # What to do, from the clue type: the task, never the rule (Step 2, Part 3b).
    # Fix the error: the box starts with the wrong sentence, so I change only the wrong part (my plan, question 2).
    if exercise.exercise_type == "fix_error":
        instruction = fix_error.INSTRUCTION
        starting_text = fix_error.make_wrong_sentence(exercise)
        placeholder = "Correct the sentence and press Enter"
    elif exercise.exercise_type == "word_order":
        instruction = word_order.choose_instruction(exercise)
        starting_text = ""
        placeholder = "Type the sentence and press Enter"
    else:
        instruction = exercises.choose_gap_instruction(exercise)
        starting_text = ""
        placeholder = "Type the missing word(s) and press Enter"

    st.caption(escape_markdown(instruction))
    draw_try_message()

    with st.form("practice_answer_form", border=False):
        your_answer = st.text_input("Your answer", value=starting_text, key="practice_answer_" + submission_id,
                                    placeholder=placeholder)
        check_clicked = st.form_submit_button("Check", type="primary", key="practice_check")

    if check_clicked:
        check_answer(your_answer)

    grade_error = st.session_state.practice_grade_error

    if grade_error is None:
        return

    if isinstance(grade_error, ERRORS_WORTH_RETRYING):
        draw_ai_error(grade_error, "Your answer was not saved. Press Check to try again.")
    else:
        draw_ai_error(grade_error, "Your answer was not saved.")

    # The exercise stays in the stock. An exact answer still works without the AI.
    if st.button("Skip this sentence", key="practice_skip"):
        if st.session_state.practice_review_id is not None:
            review_view.leave_for_later("practice_review_id", forget_current_exercise)

        forget_current_exercise()
        st.rerun()


def skip_bad_sentence():
    # A bad sentence is often impossible to answer: I report it without typing anything. No attempt is saved
    # (there is no answer); the report uses the submission id reserved for this exercise.
    report = ProblemReport(exercise_id=st.session_state.practice_exercise_id,
                           submission_id=st.session_state.practice_submission_id, kind="bad_sentence")
    db.save_problem_report(report, db.DEFAULT_DATABASE_PATH)

    st.session_state.practice_flash_message = "Thanks. That sentence will not come back."
    forget_current_exercise()
    review_view.go_to_the_next_review("practice_review_id")
    st.rerun()


def go_up_one_help_step(next_help_step):
    st.session_state.practice_help_level = next_help_step

    # Draws the page again, so the button shows the NEXT step and the new help appears.
    st.rerun()


def draw_help():
    # One quiet button: the NEXT step of the ladder (one step at a time, Step 2 Part 3c). What it shows appears under
    # the button, so the sentence never moves.
    exercise = st.session_state.practice_exercise
    next_help_step = help_ladder.get_next_help_step(exercise, st.session_state.practice_help_level)

    # No button after the last step: the answer is on the screen.
    if next_help_step is not None:
        button_label = "More help: " + help_ladder.HELP_STEP_NAMES[next_help_step]

        if st.button(button_label, key="practice_more_help"):
            go_up_one_help_step(next_help_step)

    # Every step I reached stays on the screen, in order.
    for help_step in help_ladder.get_steps_reached(exercise, st.session_state.practice_help_level):
        draw_help_step(help_step, exercise)


def draw_help_step(help_step, exercise):
    if help_step == help_ladder.HINT:
        st.markdown(":material/lightbulb: " + escape_markdown(exercise.hint))
        return

    if help_step == help_ladder.RULE:
        draw_rule_card(exercise.skill_id)
        return

    st.markdown("The answer is " + style.key_word(exercise.expected_answer) + ". Type it to finish.")


def get_card_language():
    # The language chosen on Learn (Step 3, Part 3). Only the reviewed cards follow it; the grader's explanation
    # stays in prompts.DEFAULT_EXPLANATION_LANGUAGE for now.
    return st.session_state.get("chosen_explanation_language", prompts.DEFAULT_EXPLANATION_LANGUAGE)


def draw_card_sections(card_sections):
    # The card like a page of a grammar book (tutor/card_view.py): small headings, the mistake in the result marks.
    for heading, section_lines in card_sections:
        st.caption(heading)

        for section_line in section_lines:
            st.markdown(section_line)


def draw_rule_card(skill_id):
    # Help step 3, "What rule is this?": the skill name and the start of its card; the rest is in a closed box.
    skill_name, card_text = help_ladder.describe_rule(skill_id, get_card_language())

    with st.container(border=True):
        st.markdown(":material/menu_book: **" + escape_markdown(skill_name) + "**")

        if card_text is None:
            st.caption(help_ladder.NO_CARD_TEXT)
            return

        card_sections = card_view.make_card_sections(card_text, get_card_language(), skill_id)
        draw_card_sections(card_sections[:2])

        with st.expander("See the whole card"):
            draw_card_sections(card_sections[2:])


def draw_result_rule_cards(result, tested_skill_id):
    # A1 (2026-12-04): the reviewed card of the skill to learn, closed, under the full result. Gemini's line explains
    # MY sentence; the card is the reference I can trust.
    card_skill_ids = help_ladder.choose_result_card_skill_ids(result.state, tested_skill_id, result.detected_skill_id)

    for skill_id in card_skill_ids:
        skill_name, card_text = help_ladder.describe_rule(skill_id, get_card_language())

        with st.expander(help_ladder.RESULT_CARD_TITLE + skill_name, icon=":material/menu_book:"):
            st.caption(help_ladder.RESULT_CARD_NOTE)
            draw_card_sections(card_view.make_card_sections(card_text, get_card_language(), skill_id))


# ---------- the result ----------

def draw_result():
    # In this order (DESIGN.md, section 6): the verdict, the sentence with the change, the why and the rule, the
    # status line, the reviewed card. No coloured box: the colour is only on the wrong and right forms.
    result = st.session_state.practice_result
    exercise = st.session_state.practice_exercise

    st.markdown(practice_view.make_verdict_line(result.state))
    st.markdown(practice_view.make_change_line(result, exercise.prompt_text))
    audio.listen_button(result.corrected_sentence, db.DEFAULT_DATABASE_PATH)

    card_language = get_card_language()
    earlier_results = []

    for earlier_result in get_earlier_results():
        earlier_results.append(practice_view.translate_trap_why(earlier_result, card_language))

    shown_result = practice_view.translate_trap_why(result, card_language)

    for explanation_line in practice_view.make_tries_explanation_lines(earlier_results, shown_result):
        st.markdown(explanation_line)

    # After several tries: all of them, in order.
    if len(st.session_state.practice_earlier_tries) > 0:
        all_answers = get_earlier_answers() + [result.your_answer]
        st.caption("Your tries: " + escape_markdown(" → ".join(all_answers)))

    # Honest about the help: the saved help_level is the highest step I used.
    help_level = st.session_state.practice_help_level

    if help_level > help_ladder.NO_HELP:
        st.caption("Help used: " + help_ladder.HELP_STEP_NAMES[help_level])

    draw_after_answer()
    draw_result_rule_cards(result, exercise.skill_id)


def get_earlier_results():
    # The results of the tries before the last one (an entry with no result, from an older session, is skipped).
    earlier_results = []

    for earlier_try in st.session_state.practice_earlier_tries:
        if "result" in earlier_try:
            earlier_results.append(earlier_try["result"])

    return earlier_results


def draw_after_answer():
    # Step 3: the status line ("Verb to be: needs work → learning"), the "seen" line (a bank answer that does not
    # count) and the "study it" box.
    after_answer = st.session_state.practice_after_answer

    if after_answer is None:
        return

    if after_answer.get("status_change", "") != "":
        st.markdown(after_answer["status_change"])

    if after_answer["seen_line"] != "":
        st.caption(after_answer["seen_line"])

    if after_answer["study_message"] == "":
        return

    with st.container(border=True):
        st.markdown(after_answer["study_message"])

        if st.button("Open the lesson", key="practice_study_now", icon=":material/menu_book:"):
            # Learn reads this key and opens the skill.
            st.session_state.learn_skill_id = st.session_state.practice_exercise.skill_id
            st.switch_page("pages/learn.py")


def choose_reported_tries(report_kind):
    # "The grade is wrong" covers EVERY try of the exercise (my decision, 2026-11-22): one report per try, so
    # mastery can leave out each one by its submission id. "The sentence is bad" is about the exercise: one report.
    result = st.session_state.practice_result
    last_try = {"submission_id": result.submission_id, "your_answer": result.your_answer}

    if report_kind != "wrong_grade":
        return [last_try]

    return st.session_state.practice_earlier_tries + [last_try]


def send_report(report_kind, comment):
    # A second click saves nothing new: the table has UNIQUE (submission_id, kind).
    # "The grade is wrong" on a trap answer also drops the trap (grading.send_problem_report).
    for reported_try in choose_reported_tries(report_kind):
        # Pydantic needs field names (the exception in CLAUDE.md).
        report = ProblemReport(exercise_id=st.session_state.practice_exercise_id,
                               submission_id=reported_try["submission_id"], kind=report_kind,
                               your_answer=reported_try["your_answer"], comment=comment.strip())
        grading.send_problem_report(report, st.session_state.practice_exercise, db.DEFAULT_DATABASE_PATH)

    if report_kind not in st.session_state.practice_reports_sent:
        st.session_state.practice_reports_sent.append(report_kind)


def draw_report_box():
    # At the bottom, small and closed. Before an answer: skip a bad sentence. After the result: report a problem.
    submission_id = st.session_state.practice_submission_id

    with st.expander("Report a problem", key="practice_report_area"):
        if st.session_state.practice_result is None:
            if st.button("Skip: this sentence is bad", key="practice_skip_bad_sentence"):
                skip_bad_sentence()

            return

        report_kind = st.radio("What is wrong?", list(REPORT_KIND_LABELS), format_func=REPORT_KIND_LABELS.get,
                               key="practice_report_kind_" + submission_id)
        comment = st.text_input("Comment (optional)", key="practice_report_comment_" + submission_id)

        if st.button("Send report", key="practice_send_report"):
            send_report(report_kind, comment)

        for sent_kind in st.session_state.practice_reports_sent:
            st.caption("Saved: " + REPORT_KIND_LABELS[sent_kind])


def draw_next_button():
    review_view.draw_moved_line(st.session_state.practice_review_id)

    if st.button("Next sentence", type="primary", key="practice_next"):
        if st.session_state.practice_review_id is not None:
            forget_current_exercise()
            review_view.go_to_the_next_review("practice_review_id")

        # After the 5th sentence of a lesson, "Next" goes back to normal practice.
        lesson = st.session_state.practice_lesson

        if lesson is not None and lessons.lesson_is_complete(lesson):
            st.session_state.practice_lesson = None

        forget_current_exercise()
        st.rerun()


def draw_lesson_summary():
    # After the 5th sentence: the skill's score and status now, and the way back to the lesson.
    lesson = st.session_state.practice_lesson

    if lesson is None or not lessons.lesson_is_complete(lesson):
        return

    with st.container(border=True):
        st.markdown("**End of the lesson.** " + lessons.make_lesson_summary(lesson, db.DEFAULT_DATABASE_PATH))

        if st.button("Back to Learn", key="practice_back_to_learn", icon=":material/menu_book:"):
            st.session_state.learn_skill_id = lesson["skill_id"]
            st.session_state.practice_lesson = None
            st.switch_page("pages/learn.py")


# ---------- the page ----------

bring_back_the_choices()
start_page_memory()

st.title("Practice")
draw_daily_bar()

if st.session_state.practice_review_id is not None:
    # Opened from Review: this exercise, and no choices. The skill name stays hidden, like with "any skill".
    chosen_skill_id = None

    if st.session_state.practice_exercise_id != st.session_state.practice_review_id:
        load_the_review(st.session_state.practice_review_id)

    review_view.draw_review_header("practice_review_id", forget_current_exercise)
else:
    chosen_skill_id, chosen_level, chosen_topic = draw_choices()
    # The exercise type is a filter too: switching to Fix the error loads a new sentence.
    chosen_filters = (st.session_state.practice_exercise_type, chosen_skill_id, chosen_level, chosen_topic)
    lesson_now = st.session_state.practice_lesson

    # Choosing another skill ends a lesson.
    if lesson_now is not None and chosen_skill_id != lesson_now["skill_id"]:
        st.session_state.practice_lesson = None

    # A review I left halfway is still in the memory: it must not become a normal sentence.
    exercise_now = st.session_state.practice_exercise
    review_is_left = exercise_now is not None and exercise_now.section == srs.REVIEW_SECTION

    # A new filter = a new exercise. The old one, if unanswered, stays in the stock: nothing is lost.
    if st.session_state.practice_filters != chosen_filters or review_is_left:
        st.session_state.practice_filters = chosen_filters
        forget_current_exercise()

    if st.session_state.practice_exercise is None and st.session_state.practice_load_error is None:
        load_next_exercise(chosen_level, chosen_skill_id, chosen_topic)

if st.session_state.practice_load_error is not None:
    draw_load_error()
    st.stop()

draw_exercise(chosen_skill_id)

if st.session_state.practice_result is not None:
    draw_result()

    if st.session_state.practice_review_id is None:
        draw_lesson_summary()

    draw_next_button()
    draw_report_box()
elif st.session_state.practice_already_saved:
    st.caption("This answer was already saved.")
    draw_next_button()
else:
    draw_answer_form()
    draw_help()
    draw_report_box()
