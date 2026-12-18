"""Tests for the texts of the Practice page (tutor/practice_view.py) and the sentence helpers of tutor/style.py
(Step 3b, part b)."""

import pytest

from tutor import daily, grading, lessons, mastery, practice_view, style
from tutor.schemas import Exercise


def make_result(state, your_answer, corrected_sentence, **other_fields):
    # Pydantic needs field names (the exception in CLAUDE.md).
    return grading.GapResult(submission_id="s1", state=state, graded_by="ai", your_answer=your_answer,
                             corrected_sentence=corrected_sentence, **other_fields)


# ---------- the sentence helpers ----------

@pytest.mark.parametrize("prompt_text, parts", [
    ("She ___ (finish) the report.", ("She ", "(finish)", " the report.")),
    ("I don't have ___ (muito) time.", ("I don't have ", "(muito)", " time.")),
    ("My brother broke ___ arm.", ("My brother broke ", "", " arm.")),
    ("No gap here.", ("No gap here.", "", "")),
])
def test_split_gap_sentence(prompt_text, parts):
    assert style.split_gap_sentence(prompt_text) == parts


def test_a_portuguese_clue_is_grey_italic_and_an_english_clue_is_not():
    assert style.make_sentence_markdown("I don't have ___ (muito) time.", True) == \
        "I don't have \\_\\_\\_ :gray[*(muito)*] time."
    assert style.make_sentence_markdown("She ___ (finish) it.", False) == "She \\_\\_\\_ (finish) it."


def test_fill_the_gap_drops_the_clue():
    assert style.fill_the_gap("She ___ (finish) the report.", "has finished") == "She has finished the report."



def test_an_old_square_bracket_clue_leaves_the_result_sentence():
    # Code health P2 (2026-12-05): old exercises have a clue in square brackets. The grader removes it
    # (grading.build_sentence_with_answer); before the fix, the page showed "She sent [send] it yesterday."
    assert style.fill_the_gap("She ___ [send] it yesterday.", "sent") == "She sent it yesterday."
    page_sentence = style.fill_the_gap("She ___ [send] it yesterday.", "sent")
    grader_sentence = grading.build_sentence_with_answer("She ___ [send] it yesterday.", "sent")

    assert page_sentence == grader_sentence


def test_mark_changes_marks_only_the_changed_word():
    assert style.mark_changes("She have finished the report.", "She has finished the report.") == \
        "She :red[~~have~~] :green[**has**] finished the report."


def test_mark_changes_with_a_missing_word():
    assert style.mark_changes("I going home.", "I am going home.") == "I :green[**am**] going home."


def test_no_change_or_too_much_change_gives_none():
    assert style.mark_changes("I am here.", "I am here.") is None
    assert style.mark_changes("I am here today.", "We were never there at all, sadly.") is None


def test_mark_answer_colours_only_my_words():
    assert style.mark_answer("She ___ (finish) the report.", "has finished") == \
        "She :green[**has finished**] the report."


# ---------- the result texts ----------

def test_verdict_lines_are_calm():
    assert practice_view.make_verdict_line("correct") == ":material/check: **Correct.**"
    assert practice_view.make_verdict_line("wrong") == ":material/close: **Not quite.**"
    assert practice_view.make_verdict_line("partial") == "**Partly right.**"
    assert practice_view.make_verdict_line("almost") == "**Almost.**"


def test_a_right_answer_shows_my_words_in_green():
    result = make_result("correct", "am", "I am tired today.")

    assert practice_view.make_change_line(result, "I ___ (be) tired today.") == "I :green[**am**] tired today."


def test_a_wrong_answer_shows_the_change_inside_the_sentence():
    result = make_result("wrong", "is", "I am tired today.", mistake_text="I is", why_wrong="With I, use am.")

    assert practice_view.make_change_line(result, "I ___ (be) tired today.") == \
        "I :red[~~is~~] :green[**am**] tired today."


def test_a_spelling_slip_in_a_right_answer_shows_the_change():
    result = make_result("correct", "finised", "She has finished.", detected_skill_id="spelling",
                         detected_mistake_text="finised", detected_correction="finished")

    assert practice_view.make_change_line(result, "She has ___ (finish).") == \
        "She has :red[~~finised.~~] :green[**finished.**]"


def test_a_rewritten_sentence_is_shown_plainly():
    result = make_result("wrong", "is", "Tomorrow we will all be very tired after the long trip.")

    assert practice_view.make_change_line(result, "I ___ (be) tired.") == \
        "Right sentence: Tomorrow we will all be very tired after the long trip."


def test_the_explanation_quotes_me_then_gives_the_rule():
    result = make_result("wrong", "is", "I am tired.", mistake_text="I is", why_wrong="With I, use am.",
                         rule="I am, you are.", memory_tip="Think of I am.")

    assert practice_view.make_explanation_lines(result) == ['You wrote "I is". With I, use am.', "Rule: I am, you are.",
                                                            "Memory tip: Think of I am."]


def test_almost_names_the_skill_of_the_slip():
    result = make_result("almost", "writed", "I wrote.", detected_skill_id="irregular_verbs",
                         detected_mistake_text="writed", detected_correction="wrote")

    assert practice_view.make_explanation_lines(result) == ["The tested grammar is right. The slip is about "
                                                            "Irregular verb forms."]


def test_a_portuguese_clue_skill_gets_the_grey_clue():
    exercise = Exercise(section="practice", exercise_type="gap", skill_id="much_many", level="A2",
                        prompt_text="I don't have ___ (muito) time.", expected_answer="much")

    assert ":gray[*(muito)*]" in practice_view.make_sentence_markdown(exercise)


# ---------- the choices box and the daily bar ----------

def test_the_choices_title_says_what_is_chosen():
    assert practice_view.make_choices_title("gap", "A2", None, None, None) == \
        "Fill the gap · A2 · Any skill · Any topic"
    assert practice_view.make_choices_title("gap", "B1", "to_be", "travel", None) == \
        "Fill the gap · B1 · Verb to be · Travel"


def test_a_lesson_shows_its_counter_in_the_title():
    lesson = lessons.start_lesson("to_be", "weak")
    lessons.count_finished_sentence(lesson)

    assert practice_view.make_choices_title("gap", "A2", "to_be", None, lesson) == \
        "Lesson: Verb to be · sentence 2 of 5"


def test_the_daily_text_and_bar():
    halfway = {"answers_today": 6, "goal": 12, "streak": 0, "goal_reached": False}
    reached = {"answers_today": 16, "goal": 15, "streak": 1, "goal_reached": True}

    assert daily.make_daily_text(halfway) == "Today 6 / 12"
    assert daily.get_daily_fraction(halfway) == 0.5
    assert daily.make_daily_text(reached) == "Today 16 / 15 · Today's goal: done."
    assert daily.get_daily_fraction(reached) == 1.0


# ---------- the score words and the status change (mastery.py) ----------

@pytest.mark.parametrize("score, answers, text", [(0.4, 10, "4 of your last 10 answers were right"),
                                                  (0.45, 10, "4.5 of your last 10 answers were right"),
                                                  (0.8, 14, "8 of your last 10 answers were right"),
                                                  (0.0, 5, "0 of your last 5 answers were right")])
def test_the_score_in_words(score, answers, text):
    assert mastery.make_score_line(score, answers) == text


def test_the_status_change_line():
    assert mastery.make_status_change_line("to_be", "weak", "learning") == "Verb to be: needs work → learning"
    assert mastery.make_status_change_line("to_be", "new", "weak") == "Verb to be: not practised yet → needs work"
    assert mastery.make_status_change_line("to_be", "learning", "learning") == ""


def test_the_quote_is_not_repeated_when_gemini_already_wrote_it():
    result = make_result("wrong", "is", "I am tired.", mistake_text="I is",
                         why_wrong="You wrote \"I is\", but with I the verb be is am.")

    assert practice_view.make_explanation_lines(result) == ['You wrote "I is", but with I the verb be is am.']


# ---------- the explanation after several tries (browser test, 2026-12-19) ----------

def test_a_trap_on_the_first_try_shows_its_reviewed_why_after_a_right_second_try():
    trap_why = "In a question, the order is do + subject + verb: \"do you start\", not \"you start\"."
    first_try = make_result("wrong", "you start", "What time do you start work?", mistake_text="you start",
                            why_wrong=trap_why)
    final_try = make_result("correct", "do you start", "What time do you start work?")

    lines = practice_view.make_tries_explanation_lines([first_try], final_try)

    assert lines[0] == "**Your first try, the one that counts:** \"you start\""
    assert "In a question, the order is do + subject + verb" in lines[1]


def test_the_first_try_is_explained_and_a_different_later_mistake_gets_one_short_line():
    first_try = make_result("wrong", "many", "I don't have a lot of time.", mistake_text="many",
                            why_wrong="You wrote many, but time is uncountable.",
                            rule="Use much with uncountable nouns.")
    second_try = make_result("partial", "a lot of", "I don't have a lot of time.", mistake_text="a lot of",
                             why_wrong="You wrote a lot of, but the clue asks for one word.",
                             rule="One word: much.")
    final_try = make_result("wrong", "lots", "I don't have much time.", mistake_text="lots",
                            why_wrong="You wrote lots, but lots needs of.", rule="One word: much.")

    lines = practice_view.make_tries_explanation_lines([first_try, second_try], final_try)
    text = "\n".join(lines)

    assert "time is uncountable" in text
    assert "Rule: Use much with uncountable nouns." in text
    assert "Try 2" in text and "the clue asks for one word" in text
    assert "Try 3" not in text


def test_with_one_try_the_lines_are_the_usual_explanation():
    result = make_result("wrong", "many", "I don't have much time.", mistake_text="many",
                         why_wrong="You wrote many, but time is uncountable.", rule="Use much.")

    assert practice_view.make_tries_explanation_lines([], result) == practice_view.make_explanation_lines(result)
