"""Tests for the Practice page (pages/practice.py) with Streamlit's AppTest: the page runs with no browser.

A temporary database with 5 saved sentences (the stock, so no refill), and a FAKE llm.ask(): no internet, no quota.
AppTest runs the page in the same Python process, so the monkeypatch changes below reach the page too.
"""

from datetime import datetime, timedelta, timezone

import pytest
from streamlit.testing.v1 import AppTest

from tutor import (
    daily,
    db,
    exercises,
    fix_error,
    fixed_bank,
    grading,
    lessons,
    llm,
    quality,
    rule_cards,
    skills,
    word_order,
    word_order_ai,
)
from tutor.schemas import Attempt, Exercise

PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "practice.py")

STOCK_SENTENCES = ["I ___ (be) tired today.", "I ___ (be) at home now.", "I ___ (be) ready for the trip.",
                   "I ___ (be) hungry after work.", "I ___ (be) in Lisbon this week."]

WRONG_GRADE = {"verdict": "wrong", "error_type": "grammar", "mistake_text": "I is", "correction": "I am",
               "why_wrong": "With I, the verb be is am.", "rule": "I am, you are, he is.",
               "corrected_sentence": "I am tired today.", "memory_tip": "I am = eu sou / eu estou."}


# ---------- helpers ----------

class FakeAsk:
    """Replaces llm.ask(). Each planned result is a dict (validated with the schema it receives) or an exception.
    With no planned result left, the AI is "busy": an unplanned request never reaches the internet."""

    def __init__(self, planned_results):
        self.planned_results = list(planned_results)
        self.request_count = 0

    def ask(self, prompt_text, prompt_version, schema, task, budget=None, settings=None):
        self.request_count = self.request_count + 1

        if len(self.planned_results) == 0:
            raise llm.AIUnavailableError("The AI is busy. Try again in a minute.")

        planned_result = self.planned_results.pop(0)

        if isinstance(planned_result, Exception):
            raise planned_result

        return schema(**planned_result), "fake-test-model"


def install_fake_ask(monkeypatch, planned_results):
    fake_ask = FakeAsk(planned_results)
    monkeypatch.setattr(llm, "ask", fake_ask.ask)

    return fake_ask


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    # The page reads db.DEFAULT_DATABASE_PATH at call time, so it uses this temporary database.
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", temporary_database_path)
    monkeypatch.setattr(grading, "GRADING_PROBLEMS_LOG_PATH", tmp_path / "grading_problems.jsonl")

    for sentence in STOCK_SENTENCES:
        exercise = Exercise(section="practice", exercise_type="gap", skill_id="there_is_are", level="A2",
                            topic="travel", prompt_text=sentence, expected_answer="am", accepted_answers=["'m"],
                            hint="How do you feel?")
        db.save_exercise(exercise, temporary_database_path)

    return temporary_database_path


def open_page():
    page = AppTest.from_file(PAGE_PATH, default_timeout=15)
    page.run()

    return page


def open_page_with_one_try():
    # "Try again" mode off: one answer shows the full result at once, as before Part 3d.
    page = open_page()
    page.toggle(key="practice_try_again_mode").set_value(False).run()

    return page


def answer(page, answer_text):
    page.text_input[0].input(answer_text)
    page.button(key="practice_check").click()
    page.run()


def get_caption_text(page):
    caption_texts = []

    for caption in page.caption:
        caption_texts.append(caption.value)

    return " | ".join(caption_texts)


def get_page_text(page):
    # Every text line of the page (Markdown and captions): the result has no coloured box since Step 3b.
    page_texts = []

    for markdown_element in page.markdown:
        page_texts.append(markdown_element.value)

    for caption in page.caption:
        page_texts.append(caption.value)

    return " | ".join(page_texts)


def count_attempts(database_path):
    return len(db.get_attempts(database_path=database_path))


# ---------- opening the page ----------

def test_the_page_opens_with_a_sentence_from_the_stock_and_no_ai_call(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])

    page = open_page()

    assert len(page.exception) == 0
    assert page.session_state["practice_exercise"].prompt_text in STOCK_SENTENCES
    assert page.segmented_control(key="practice_level").value == "A2"
    assert page.segmented_control(key="practice_exercise_type").value == "gap"
    assert fake_ask.request_count == 0


def test_any_skill_hides_the_skill_name_until_i_answer(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    skill_name = skills.get_skill("there_is_are")["name"]
    page = open_page()

    assert skill_name not in get_caption_text(page)

    answer(page, "am")

    assert skill_name in get_caption_text(page)


# ---------- level before skill (Step 2, Part 3b) ----------

def test_the_level_selector_comes_first_and_a2_shows_only_a2_skills(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    selectbox_keys = []

    for selectbox in page.selectbox:
        selectbox_keys.append(selectbox.key)

    skill_labels = page.selectbox(key="practice_skill_id").options

    # The order (DESIGN.md): the exercise type, the level (two button rows), then the skill and the topic.
    assert selectbox_keys == ["practice_skill_id", "practice_topic"]
    assert page.segmented_control(key="practice_level").options == ["A2", "B1", "B2", "C1"]
    assert skill_labels[0] == "Any skill"
    # A2 skills, all of the chosen level: no "(A2)" in any label, and no B1 skill.
    assert "Verbs · " + skills.get_skill("there_is_are")["name"] in skill_labels
    assert len(skill_labels) == 1 + len(skills.get_fill_the_gap_skills_for_level("A2"))

    for skill_label in skill_labels:
        assert "(A2)" not in skill_label


def test_at_b1_the_b1_skills_come_first_and_the_a2_skills_show_their_level(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    page.segmented_control(key="practice_level").set_value("B1").run()
    skill_labels = page.selectbox(key="practice_skill_id").options
    present_perfect_label = "Verbs · " + skills.get_skill("present_perfect")["name"]
    there_is_are_label = "Verbs · " + skills.get_skill("there_is_are")["name"] + " (A2)"

    assert present_perfect_label in skill_labels
    assert there_is_are_label in skill_labels
    assert skill_labels.index(present_perfect_label) < skill_labels.index(there_is_are_label)


def test_a_skill_above_the_new_level_goes_back_to_any_skill(database_path, monkeypatch):
    # No B1 sentence in the stock and a busy AI: the page shows the error with "Try again", never a crash.
    # passive_voice: a B1 skill that still uses Gemini (present_perfect has a fixed bank since 2026-12-16).
    install_fake_ask(monkeypatch, [])
    page = open_page()

    page.segmented_control(key="practice_level").set_value("B1").run()
    page.selectbox(key="practice_skill_id").set_value("passive_voice").run()

    assert len(page.exception) == 0
    assert "busy" in get_page_text(page)
    assert page.button(key="practice_try_again_load") is not None

    page.segmented_control(key="practice_level").set_value("A2").run()

    assert page.selectbox(key="practice_skill_id").value is None
    assert len(page.exception) == 0
    assert page.session_state["practice_exercise"].prompt_text in STOCK_SENTENCES


def test_an_a2_skill_stays_chosen_when_the_level_goes_up(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    page.selectbox(key="practice_skill_id").set_value("there_is_are").run()
    page.segmented_control(key="practice_level").set_value("B1").run()

    assert page.selectbox(key="practice_skill_id").value == "there_is_are"
    assert len(page.exception) == 0


# ---------- the instruction line (Step 2, Part 3b) ----------

def get_markdown_text(page):
    markdown_texts = []

    for markdown in page.markdown:
        markdown_texts.append(markdown.value)

    return " | ".join(markdown_texts)


def test_the_instruction_line_is_above_the_answer_box(database_path, monkeypatch):
    # The stock sentences are there_is_are with "(be)": an old shape, so the general bracket instruction.
    install_fake_ask(monkeypatch, [])
    page = open_page()

    assert exercises.GENERAL_BRACKET_INSTRUCTION in get_page_text(page)


def test_the_instruction_line_is_gone_after_the_answer(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    answer(page, "am")

    assert exercises.GENERAL_BRACKET_INSTRUCTION not in get_page_text(page)


# ---------- answering ----------

def test_an_exact_answer_is_green_and_saved_once(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])
    page = open_page()

    answer(page, "am")
    page.run()

    saved_attempts = db.get_attempts(database_path=database_path)

    assert ":material/check: **Correct.**" in get_page_text(page)
    assert fake_ask.request_count == 0
    assert len(saved_attempts) == 1
    assert saved_attempts.loc[0, "skill_id"] == "there_is_are"
    assert saved_attempts.loc[0, "submission_id"] == page.session_state["practice_submission_id"]
    assert not saved_attempts.loc[0, "hint_used"]
    assert saved_attempts.loc[0, "seconds_taken"] >= 0
    assert daily.get_today_numbers(database_path)["answers_today"] == 1


def test_the_hint_is_shown_and_saved_with_the_answer(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    page.button(key="practice_more_help").click().run()

    assert "How do you feel?" in get_page_text(page)

    answer(page, "am")
    saved_attempt = db.get_attempts(database_path=database_path).loc[0]

    assert saved_attempt["hint_used"]
    assert saved_attempt["help_level"] == 2


# ---------- the help ladder (Step 2, Part 3c) ----------

FAKE_CARD = {
    "en": {"what": "Be links the subject to a description.", "when": "For age and feelings: I am 32.",
           "examples": ["I am 32 years old.", "We are tired."], "portuguese": "Portuguese uses ter for age.",
           "mistake": "I have 25 years. → I am 25 years old."},
    "pt": {"what": "Be liga o sujeito a uma descrição.", "when": "Para a idade: I am 32.",
           "examples": ["I am 32 years old.", "We are tired."], "portuguese": "Em português usamos ter.",
           "mistake": "I have 25 years. → I am 25 years old."},
}


def confirm_a_trap_on_every_exercise(database_path):
    # The stock exercises (there_is_are, expected "am") get the confirmed trap "is": graded by code, with no AI.
    with db.connect(database_path) as connection:
        connection.execute("UPDATE exercises SET trap = 'is', trap_why = 'With I, be is am.', trap_confirmed = 1")


def click_more_help(page):
    page.button(key="practice_more_help").click().run()


def test_the_help_button_names_the_next_step(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    assert page.button(key="practice_more_help").label == "More help: the hint"

    click_more_help(page)

    assert page.button(key="practice_more_help").label == "More help: what rule is this?"


def test_a_skill_with_no_card_shows_its_name_and_not_written_yet(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    # there_is_are has a real card since 2026-11-22: take it out for this test.
    monkeypatch.delitem(rule_cards.RULE_CARDS, "there_is_are")
    page = open_page()

    click_more_help(page)
    click_more_help(page)

    assert "**There is / there are**" in get_markdown_text(page)
    assert "The rule card for this skill is not written yet." in get_caption_text(page)
    # The hint stays on the screen at step 3.
    assert "How do you feel?" in get_page_text(page)


def test_a_reviewed_card_shows_its_start_at_step_3(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    monkeypatch.setitem(rule_cards.RULE_CARDS, "there_is_are", FAKE_CARD)
    page = open_page()

    click_more_help(page)
    click_more_help(page)
    markdown_text = get_markdown_text(page).replace("**", "")

    assert "Be links the subject to a description." in markdown_text
    assert "For age and feelings: I am 32." in markdown_text
    assert "not written yet" not in get_caption_text(page)


def test_the_real_card_shows_at_step_3(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    click_more_help(page)
    click_more_help(page)

    # The card has bold key words (Q7): the text without the ** is the reviewed one.
    assert "There is / there are says that something exists" in get_markdown_text(page).replace("**", "")
    assert "not written yet" not in get_caption_text(page)


def test_after_the_rule_comes_the_answer_even_with_a_confirmed_trap(database_path, monkeypatch):
    # The 2 options gave the answer away, so they were removed (2026-11-22): a confirmed trap adds no step.
    confirm_a_trap_on_every_exercise(database_path)
    install_fake_ask(monkeypatch, [])
    page = open_page()

    click_more_help(page)
    click_more_help(page)

    assert page.button(key="practice_more_help").label == "More help: show the answer"


def test_a_typed_confirmed_trap_is_still_graded_by_code(database_path, monkeypatch):
    confirm_a_trap_on_every_exercise(database_path)
    fake_ask = install_fake_ask(monkeypatch, [])
    page = open_page_with_one_try()

    answer(page, "is")

    assert ":material/close: **Not quite.**" in get_page_text(page)
    assert "With I, be is am." in get_page_text(page)
    assert fake_ask.request_count == 0


def test_step_4_shows_the_answer_and_i_type_it(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])
    page = open_page()

    click_more_help(page)
    click_more_help(page)
    click_more_help(page)

    assert "The answer is **am**. Type it to finish." in get_page_text(page)

    answer(page, "am")
    saved_attempt = db.get_attempts(database_path=database_path).loc[0]

    assert "**Correct.**" in get_page_text(page)
    assert "Help used: show the answer" in get_caption_text(page)
    assert saved_attempt["help_level"] == 4
    assert fake_ask.request_count == 0


def test_there_is_no_help_button_after_the_answer_is_shown(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    click_more_help(page)
    click_more_help(page)
    click_more_help(page)

    help_button_keys = []

    for button in page.button:
        help_button_keys.append(button.key)

    assert "practice_more_help" not in help_button_keys


def test_the_next_sentence_starts_with_no_help(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    click_more_help(page)
    answer(page, "am")
    page.button(key="practice_next").click().run()

    assert page.session_state["practice_help_level"] == 1
    assert page.button(key="practice_more_help").label == "More help: the hint"


def test_an_empty_answer_is_not_checked(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    answer(page, "   ")

    assert "Type an answer first." in get_caption_text(page)
    assert count_attempts(database_path) == 0


def test_a_wrong_answer_graded_by_the_ai_shows_the_three_parts(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page_with_one_try()

    answer(page, "is")

    result_text = get_page_text(page)
    saved_attempts = db.get_attempts(database_path=database_path)

    assert "**Not quite.**" in result_text
    assert "You wrote \"I is\". With I, the verb be is am." in result_text
    assert "Rule: I am, you are, he is." in result_text
    # No coloured box: red is only for the wrong form (DESIGN.md, section 4).
    assert len(page.error) == 0
    assert len(saved_attempts) == 1
    assert saved_attempts.loc[0, "verdict"] == "wrong"
    assert saved_attempts.loc[0, "graded_by"] == "ai"


def test_an_ai_error_while_grading_saves_nothing_and_check_works_again(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [llm.AIUnavailableError("The AI is busy."), WRONG_GRADE])
    page = open_page_with_one_try()

    answer(page, "is")

    assert "not saved" in get_page_text(page)
    assert "The checker is busy." in get_page_text(page)
    assert count_attempts(database_path) == 0

    answer(page, "is")

    assert "**Not quite.**" in get_page_text(page)
    assert count_attempts(database_path) == 1
    assert fake_ask.request_count == 2


def test_next_shows_another_sentence(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()
    first_exercise_id = page.session_state["practice_exercise_id"]

    answer(page, "am")
    page.button(key="practice_next").click().run()

    assert page.session_state["practice_exercise_id"] != first_exercise_id
    assert page.session_state["practice_result"] is None
    assert count_attempts(database_path) == 1


# ---------- reporting a problem ----------

def test_skip_a_bad_sentence_saves_a_report_and_takes_it_out_of_the_stock(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()
    bad_exercise_id = page.session_state["practice_exercise_id"]

    page.button(key="practice_skip_bad_sentence").click().run()

    saved_reports = db.get_problem_reports(database_path)
    stock_exercise_ids = []

    for exercise_id, exercise in db.get_unanswered_exercises("gap", "A2", None, None, database_path):
        stock_exercise_ids.append(exercise_id)

    assert len(page.exception) == 0
    assert len(saved_reports) == 1
    assert saved_reports.loc[0, "exercise_id"] == bad_exercise_id
    assert saved_reports.loc[0, "kind"] == "bad_sentence"
    assert saved_reports.loc[0, "your_answer"] == ""
    assert bad_exercise_id not in stock_exercise_ids
    assert page.session_state["practice_exercise_id"] != bad_exercise_id
    assert count_attempts(database_path) == 0
    assert "will not come back" in get_caption_text(page)


def test_a_bad_sentence_report_is_saved_once_with_my_answer(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()
    exercise_id = page.session_state["practice_exercise_id"]
    submission_id = page.session_state["practice_submission_id"]

    answer(page, "am")
    page.radio(key="practice_report_kind_" + submission_id).set_value("bad_sentence")
    page.text_input(key="practice_report_comment_" + submission_id).input("two answers fit")
    page.button(key="practice_send_report").click().run()
    page.button(key="practice_send_report").click().run()

    saved_reports = db.get_problem_reports(database_path)

    assert len(saved_reports) == 1
    assert saved_reports.loc[0, "exercise_id"] == exercise_id
    assert saved_reports.loc[0, "kind"] == "bad_sentence"
    assert saved_reports.loc[0, "your_answer"] == "am"
    assert saved_reports.loc[0, "comment"] == "two answers fit"
    assert "Saved: " in get_caption_text(page)


# ---------- "try again" mode (Step 2, Part 3d) ----------

PARTIAL_GRADE = {"verdict": "partial", "error_type": "grammar", "mistake_text": "I being", "correction": "I am",
                 "why_wrong": "Being is not a finished verb here.", "rule": "I am + adjective.",
                 "corrected_sentence": "I am tired today.", "memory_tip": ""}


def test_the_try_again_switch_is_on_by_default(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page()

    assert page.toggle(key="practice_try_again_mode").value is True


def test_a_wrong_first_try_shows_only_try_again(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page()

    answer(page, "is")

    page_text = get_markdown_text(page) + " | " + get_caption_text(page)

    assert "**Not quite. Try again.**" in get_markdown_text(page)
    assert "Try 2 of 3 · Before: :red[~~is~~]" in get_caption_text(page)
    # No explanation, no rule, no answer.
    assert "With I, the verb be is am." not in page_text
    assert "I am, you are" not in page_text
    assert "Right sentence" not in page_text
    assert ":green[" not in page_text
    # The box is empty again, and the try is saved.
    assert page.text_input[0].value == ""
    assert count_attempts(database_path) == 1


def test_a_partial_try_says_partly_right(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [PARTIAL_GRADE])
    page = open_page()

    answer(page, "being")

    assert "**Partly right. Try again.**" in get_markdown_text(page)


def test_a_right_second_try_shows_the_result_and_both_tries_are_saved(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page()

    answer(page, "is")
    answer(page, "am")

    saved_attempts = db.get_attempts(database_path=database_path)

    assert "**Correct.**" in get_page_text(page)
    assert "Your tries: is → am" in get_caption_text(page)
    assert list(saved_attempts["try_number"]) == [1, 2]
    assert saved_attempts.loc[1, "first_submission_id"] == saved_attempts.loc[0, "submission_id"]
    assert saved_attempts.loc[0, "submission_id"] != saved_attempts.loc[1, "submission_id"]
    # The right try is an exact match: only the first try needed the AI.
    assert fake_ask.request_count == 1
    # One exercise finished today, whatever the number of tries.
    assert daily.get_today_numbers(database_path)["answers_today"] == 1


def make_wrong_grade(your_answer):
    # The quote must be in the sentence with MY answer, or the grader asks again (one more request).
    wrong_grade = dict(WRONG_GRADE)
    wrong_grade["mistake_text"] = "I " + your_answer

    return wrong_grade


def test_after_three_wrong_tries_the_first_try_is_explained(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [make_wrong_grade("is"), make_wrong_grade("are"),
                                              make_wrong_grade("be")])
    page = open_page()

    answer(page, "is")
    answer(page, "are")
    answer(page, "be")

    result_text = get_page_text(page)

    # The first try counts, so it is the one explained (browser test, 2026-12-19). Tries 2 and 3 have the same
    # mistake (the same rule), so they get no extra line.
    assert "**Not quite.**" in result_text
    assert "Your first try, the one that counts:" in result_text
    assert "You wrote \"I is\". With I, the verb be is am." in result_text
    assert "Try 2" not in result_text and "Try 3" not in result_text
    assert "Your tries: is → are → be" in get_caption_text(page)
    assert count_attempts(database_path) == 3
    # One request per wrong try: 2 more than with the mode off.
    assert fake_ask.request_count == 3


def test_the_same_answer_twice_is_not_sent_again(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page()

    answer(page, "is")
    answer(page, "Is.")

    assert "You already tried this answer." in get_caption_text(page)
    assert count_attempts(database_path) == 1
    assert fake_ask.request_count == 1
    assert page.session_state["practice_try_number"] == 2


def test_the_help_ladder_works_between_tries_and_each_try_saves_its_help_level(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page()

    answer(page, "is")
    click_more_help(page)
    answer(page, "am")

    saved_attempts = db.get_attempts(database_path=database_path)

    assert list(saved_attempts["help_level"]) == [1, 2]


def test_showing_the_answer_ends_the_tries(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_wrong_grade("is"), make_wrong_grade("are")])
    page = open_page()

    answer(page, "is")
    click_more_help(page)
    click_more_help(page)
    click_more_help(page)
    # I saw the answer, but typed a wrong one: the exercise is finished anyway, with the full explanation.
    answer(page, "are")

    assert "**Not quite.**" in get_page_text(page)
    assert page.button(key="practice_next") is not None
    assert count_attempts(database_path) == 2


def test_the_grade_is_wrong_covers_every_try(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page()

    answer(page, "is")
    answer(page, "am")
    submission_id = page.session_state["practice_submission_id"]
    page.radio(key="practice_report_kind_" + submission_id).set_value("wrong_grade")
    page.button(key="practice_send_report").click().run()

    saved_reports = db.get_problem_reports(database_path)
    saved_attempts = db.get_attempts(database_path=database_path)

    assert sorted(saved_reports["submission_id"]) == sorted(saved_attempts["submission_id"])
    assert sorted(saved_reports["your_answer"]) == ["am", "is"]


def test_a_bad_sentence_report_after_two_tries_is_saved_once(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page()

    answer(page, "is")
    answer(page, "am")
    submission_id = page.session_state["practice_submission_id"]
    page.radio(key="practice_report_kind_" + submission_id).set_value("bad_sentence")
    page.button(key="practice_send_report").click().run()

    assert len(db.get_problem_reports(database_path)) == 1


def test_the_next_sentence_starts_again_at_try_1(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page()

    answer(page, "is")
    answer(page, "am")
    page.button(key="practice_next").click().run()

    assert page.session_state["practice_try_number"] == 1
    assert page.session_state["practice_earlier_tries"] == []
    assert "Try again." not in get_page_text(page)


# ---------- the fixed bank (2026-12-04) ----------

def test_a_bank_skill_shows_a_bank_sentence_and_never_the_pause_message(database_path, monkeypatch):
    # Even with the skill in the pause list (by mistake), the page takes it from the bank, with no AI request.
    fake_ask = install_fake_ask(monkeypatch, [])
    monkeypatch.setattr(quality, "MANUALLY_PAUSED_SKILLS", {"possessive_pronouns": "an old reason"})
    page = open_page()

    page.selectbox(key="practice_skill_id").set_value("possessive_pronouns").run()

    assert len(page.exception) == 0
    assert page.session_state["practice_exercise"].prompt_text == fixed_bank.POSSESSIVE_BANK[0]["sentence"]

    assert "paused" not in get_page_text(page)

    assert fake_ask.request_count == 0


# ---------- the reviewed card under the result (A1, 2026-12-04) ----------

def find_card_expanders(page):
    card_expanders = []

    for expander in page.expander:
        if expander.label.startswith("The rule (reviewed): "):
            card_expanders.append(expander)

    return card_expanders


def test_a_wrong_answer_shows_the_reviewed_card_of_the_tested_skill(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page_with_one_try()

    answer(page, "is")

    card_expanders = find_card_expanders(page)
    caption_text = get_caption_text(page)

    assert len(card_expanders) == 1
    assert card_expanders[0].label == "The rule (reviewed): " + skills.get_skill("there_is_are")["name"]
    assert "If the explanation above disagrees with it, the card is right." in caption_text
    assert "The grade is wrong" in caption_text


def test_a_correct_answer_with_no_slip_shows_no_card(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_page_with_one_try()

    answer(page, "am")

    assert find_card_expanders(page) == []


# ---------- Step 3, Part 2: the study box and the "seen" line ----------

def save_first_answer(database_path, exercise_id, skill_id, verdict, answered_at):
    submission_id = db.new_submission_id()
    error_type = None

    if verdict != "correct":
        error_type = "grammar"

    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id=skill_id,
                      source="targeted", your_answer="an answer", verdict=verdict, error_type=error_type,
                      try_number=1, first_submission_id=submission_id, graded_by="code", created_at=answered_at)
    db.save_attempt(attempt, database_path)


def test_the_fifth_wrong_answer_shows_the_study_box(database_path, monkeypatch):
    # 4 wrong answers saved before (there_is_are is still "new"), then a 5th wrong one on the page: new → weak.
    earlier = datetime.now(timezone.utc) - timedelta(hours=3)

    for answer_number in range(4):
        old_exercise = Exercise(section="practice", exercise_type="gap", skill_id="there_is_are", level="A2",
                                prompt_text="Old sentence " + str(answer_number) + " ___ (be).", expected_answer="am")
        old_exercise_id = db.save_exercise(old_exercise, database_path)
        answered_at = earlier + timedelta(minutes=answer_number)
        save_first_answer(database_path, old_exercise_id, "there_is_are", "wrong", answered_at)

    install_fake_ask(monkeypatch, [WRONG_GRADE])
    page = open_page_with_one_try()

    answer(page, "is")

    page_text = get_page_text(page)

    assert "**There is / there are** needs work: 0 of your last 5 answers were right." in page_text
    # The plain line of the status change (DESIGN.md, section 8).
    assert "There is / there are: not practised yet → needs work" in page_text
    assert page.button(key="practice_study_now").label == "Open the lesson"


def test_a_bank_item_seen_2_days_ago_shows_the_seen_line(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    two_days_ago = datetime.now(timezone.utc) - timedelta(days=2, hours=1)
    bank_exercises = fixed_bank.get_current_bank_exercises("adjective_position", database_path)

    for position in range(len(bank_exercises)):
        save_first_answer(database_path, bank_exercises[position][0], "adjective_position", "correct",
                          two_days_ago + timedelta(minutes=position))

    page = open_page_with_one_try()
    page.selectbox(key="practice_skill_id").set_value("adjective_position").run()

    answer(page, page.session_state["practice_exercise"].expected_answer)

    assert "Seen 2 days ago: this answer does not count for your score." in get_caption_text(page)


# ---------- Step 3, Part 3: the lesson mode ----------

def test_a_lesson_gives_5_sentences_of_its_skill_then_the_summary(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = AppTest.from_file(PAGE_PATH, default_timeout=15)
    page.session_state["practice_lesson"] = lessons.start_lesson("there_is_are", "new")
    page.run()

    assert page.selectbox(key="practice_skill_id").value == "there_is_are"
    assert page.expander(key="practice_choices").label == "Lesson: There is / there are · sentence 1 of 5"

    for sentence_number in range(5):
        answer(page, "am")

        if sentence_number < 4:
            page.button(key="practice_next").click()
            page.run()

    page_text = get_page_text(page)

    assert "**End of the lesson.** There is / there are: not practised yet → learning" in page_text
    assert "learning · 5 of your last 5 answers were right." in page_text
    assert page.button(key="practice_back_to_learn").label == "Back to Learn"

    # "Next" after the 5th sentence ends the lesson mode.
    page.button(key="practice_next").click()
    page.run()

    assert page.session_state["practice_lesson"] is None


def test_choosing_another_skill_ends_the_lesson(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = AppTest.from_file(PAGE_PATH, default_timeout=15)
    page.session_state["practice_lesson"] = lessons.start_lesson("there_is_are", "new")
    page.run()

    page.selectbox(key="practice_skill_id").set_value(None).run()

    assert page.session_state["practice_lesson"] is None


# ---------- fix the error (part 1, 2026-12-11) ----------

def open_fix_error_page(skill_id):
    # One try, one skill: the copies come from the reviewed bank of that skill (no AI).
    page = open_page_with_one_try()
    page.segmented_control(key="practice_exercise_type").set_value("fix_error").run()
    page.selectbox(key="practice_skill_id").set_value(skill_id).run()

    return page


def test_fix_error_shows_the_wrong_sentence_in_the_box(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])
    page = open_fix_error_page("possessive_pronouns")
    exercise = page.session_state["practice_exercise"]
    wrong_sentence = fix_error.make_wrong_sentence(exercise)

    assert len(page.exception) == 0
    assert exercise.exercise_type == "fix_error"
    assert page.text_input[0].value == wrong_sentence
    assert "### " + wrong_sentence in [markdown_element.value for markdown_element in page.markdown]
    assert fake_ask.request_count == 0


def test_fix_error_the_right_sentence_is_correct_and_saved(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_fix_error_page("possessive_pronouns")
    exercise = page.session_state["practice_exercise"]

    answer(page, fix_error.make_right_sentence(exercise))

    assert ":material/check: **Correct.**" in get_page_text(page)
    assert count_attempts(database_path) == 1


def test_fix_error_of_a_bank_sentence_seen_in_fill_the_gap_shows_the_seen_line(database_path, monkeypatch):
    # The 7-day rule works across exercise types (my rule, 2026-12-19).
    install_fake_ask(monkeypatch, [])
    two_days_ago = datetime.now(timezone.utc) - timedelta(days=2, hours=1)

    for exercise_id, exercise in fixed_bank.get_current_bank_exercises("possessive_pronouns", database_path):
        save_first_answer(database_path, exercise_id, "possessive_pronouns", "correct", two_days_ago)

    page = open_fix_error_page("possessive_pronouns")

    answer(page, fix_error.make_right_sentence(page.session_state["practice_exercise"]))

    assert ":material/check: **Correct.**" in get_page_text(page)
    assert "Seen 2 days ago: this answer does not count for your score." in get_caption_text(page)


def test_fix_error_the_unchanged_sentence_is_wrong_by_code(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])
    page = open_fix_error_page("possessive_pronouns")
    exercise = page.session_state["practice_exercise"]

    answer(page, fix_error.make_wrong_sentence(exercise))
    saved_attempts = db.get_attempts(database_path=database_path)

    assert fake_ask.request_count == 0
    assert saved_attempts.loc[0, "verdict"] == "wrong"
    assert saved_attempts.loc[0, "graded_by"] == "code"


def test_fix_error_a_change_outside_the_mistake_saves_nothing(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_fix_error_page("possessive_pronouns")
    exercise = page.session_state["practice_exercise"]

    answer(page, "Someone wrote " + fix_error.make_right_sentence(exercise))

    assert fix_error.OUTSIDE_CHANGE_MESSAGE in get_caption_text(page)
    assert count_attempts(database_path) == 0


def raise_no_fix_error_sentences(level, skill_id, database_path):
    raise fix_error.NoFixErrorSentencesError(fix_error.NO_SENTENCES_MESSAGE)


def test_fix_error_with_no_sentences_left_shows_a_message(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    monkeypatch.setattr(fix_error, "get_next_fix_error_exercise", raise_no_fix_error_sentences)
    page = open_fix_error_page("possessive_pronouns")

    assert len(page.exception) == 0
    assert fix_error.NO_SENTENCES_MESSAGE in get_page_text(page)

# ---------- word order (part 3, 2026-12-13) ----------

def open_word_order_page(skill_id, monkeypatch):
    # One try, one skill: the sentences written for word order (no AI skill: no request). Never a gap-bank sentence
    # (browser test, 2026-12-19), so the level of the skill is chosen first (too_enough is B1).
    monkeypatch.setattr(word_order_ai, "GEMINI_WORD_ORDER_SKILL_IDS", [])
    page = open_page_with_one_try()
    page.segmented_control(key="practice_exercise_type").set_value("word_order").run()
    page.segmented_control(key="practice_level").set_value(skills.get_skill(skill_id)["level"]).run()
    page.selectbox(key="practice_skill_id").set_value(skill_id).run()

    return page


def test_word_order_shows_the_mixed_words_and_an_empty_box(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])
    page = open_word_order_page("too_enough", monkeypatch)
    exercise = page.session_state["practice_exercise"]
    words_text = word_order.make_words_text(exercise)

    assert len(page.exception) == 0
    assert exercise.exercise_type == "word_order"
    assert page.text_input[0].value == ""
    assert "### " + words_text in [markdown_element.value for markdown_element in page.markdown]
    assert fake_ask.request_count == 0


def test_word_order_the_right_sentence_is_correct_and_saved(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_word_order_page("too_enough", monkeypatch)
    exercise = page.session_state["practice_exercise"]

    answer(page, exercise.expected_answer)

    assert ":material/check: **Correct.**" in get_page_text(page)
    assert count_attempts(database_path) == 1


def test_word_order_the_mixed_words_are_wrong_by_code(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])
    page = open_word_order_page("too_enough", monkeypatch)
    exercise = page.session_state["practice_exercise"]

    answer(page, exercise.prompt_text.replace(word_order.WORD_SEPARATOR, " "))
    saved_attempts = db.get_attempts(database_path=database_path)

    assert fake_ask.request_count == 0
    assert saved_attempts.loc[0, "verdict"] == "wrong"
    assert saved_attempts.loc[0, "graded_by"] == "code"


def test_word_order_other_words_save_nothing(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_word_order_page("too_enough", monkeypatch)
    exercise = page.session_state["practice_exercise"]

    answer(page, "Really " + exercise.expected_answer)

    assert word_order.NOT_THE_SAME_WORDS_MESSAGE in get_caption_text(page)
    assert count_attempts(database_path) == 0


def raise_no_word_order_sentences(level, skill_id, database_path):
    raise word_order.NoWordOrderSentencesError(word_order.NO_SENTENCES_MESSAGE)


def test_word_order_with_no_sentences_left_shows_a_message(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    monkeypatch.setattr(word_order_ai, "get_next_word_order_exercise", raise_no_word_order_sentences)
    page = open_word_order_page("too_enough", monkeypatch)

    assert len(page.exception) == 0
    assert word_order.NO_SENTENCES_MESSAGE in get_page_text(page)


# ---------- the skills offered for each exercise type (2026-12-15) ----------

def test_word_order_offers_only_skills_with_sentences(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    monkeypatch.setattr(word_order_ai, "GEMINI_WORD_ORDER_SKILL_IDS", [])
    page = open_page()
    gap_option_count = len(page.selectbox(key="practice_skill_id").options)

    page.segmented_control(key="practice_exercise_type").set_value("word_order").run()
    page.segmented_control(key="practice_level").set_value("B2").run()

    # B2: "Any skill" and the two skills with sentences written for word order. Fill the gap offers many more.
    assert gap_option_count > 3
    assert len(page.selectbox(key="practice_skill_id").options) == 3


def test_a_skill_with_no_sentences_of_the_new_type_goes_back_to_any_skill(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    monkeypatch.setattr(word_order_ai, "GEMINI_WORD_ORDER_SKILL_IDS", [])
    page = open_page()
    # B1: too_enough has word-order sentences (A2 has none since 2026-12-19, without the AI skills).
    page.segmented_control(key="practice_level").set_value("B1").run()
    page.selectbox(key="practice_skill_id").set_value("there_is_are").run()

    page.segmented_control(key="practice_exercise_type").set_value("word_order").run()

    assert len(page.exception) == 0
    assert page.selectbox(key="practice_skill_id").value is None
    assert page.session_state["practice_exercise"].exercise_type == "word_order"


def test_a_lesson_is_always_fill_the_gap(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = AppTest.from_file(PAGE_PATH, default_timeout=15)
    page.session_state["practice_exercise_type"] = "word_order"
    page.session_state["practice_lesson"] = lessons.start_lesson("there_is_are", "new")
    page.run()

    assert page.session_state["practice_lesson"] is not None
    assert page.selectbox(key="practice_skill_id").value == "there_is_are"
    assert page.session_state["practice_exercise"].exercise_type == "gap"


def test_fix_error_offers_capital_letters_and_fill_the_gap_does_not(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [])
    page = open_fix_error_page("capitalization")
    exercise = page.session_state["practice_exercise"]

    assert len(page.exception) == 0
    assert exercise.skill_id == "capitalization"
    assert any("Capital letters" in option_label for option_label in page.selectbox(key="practice_skill_id").options)

    page.segmented_control(key="practice_exercise_type").set_value("gap").run()

    for option_label in page.selectbox(key="practice_skill_id").options:
        assert "Capital letters" not in option_label
