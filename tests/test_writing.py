"""Tests for Writing (Step 4): tutor/writing.py, tutor/writing_prompts.py, tutor/writing_eval.py and the page."""

import json

import pytest
from streamlit.testing.v1 import AppTest

from tutor import (
    app_settings,
    daily,
    db,
    exercises,
    grading,
    lessons,
    llm,
    mastery,
    prompts,
    skills,
    writing,
    writing_eval,
    writing_prompts,
)
from tutor.schemas import WritingMistake, make_writing_check_schema

TEXT = "I have 32 years. My sister work in a bank. On monday we go out."

PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "writing.py")


# ---------- helpers ----------

def make_mistake(sentence, mistake_text, correction, skill_id="to_be", error_type="grammar"):
    return {"sentence": sentence, "mistake_text": mistake_text, "correction": correction, "why_wrong": "A reason.",
            "rule": "A rule.", "skill_id": skill_id, "error_type": error_type}


THREE_MISTAKES = [make_mistake("I have 32 years.", "have 32 years", "am 32 years old"),
                  make_mistake("My sister work in a bank.", "work", "works", "present_simple"),
                  make_mistake("On monday we go out.", "monday", "Monday", "spelling", "spelling")]


def make_check(mistakes=(), natural_tips=(), good_words="in a bank"):
    return {"mistakes": list(mistakes), "natural_tips": list(natural_tips), "natural_text": "A natural text.",
            "good_words": good_words, "good_point": "You used the right form."}


class FakeAsk:
    """Replaces llm.ask() with planned answers (a dict or an exception), in order."""

    def __init__(self, planned_results):
        self.planned_results = list(planned_results)
        self.prompt_texts = []

    def ask(self, prompt_text, prompt_version, schema, task, budget=None, settings=None):
        self.prompt_texts.append(prompt_text)
        planned_result = self.planned_results.pop(0)

        if isinstance(planned_result, Exception):
            raise planned_result

        return schema(**planned_result), "fake-test-model"


def install_fake_ask(monkeypatch, planned_results):
    fake_ask = FakeAsk(planned_results)
    monkeypatch.setattr(llm, "ask", fake_ask.ask)

    return fake_ask


@pytest.fixture(autouse=True)
def problems_go_to_a_temporary_log(tmp_path, monkeypatch):
    monkeypatch.setattr(grading, "GRADING_PROBLEMS_LOG_PATH", tmp_path / "grading_problems.jsonl")


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", temporary_database_path)

    return temporary_database_path


def check_text(database_path, text=TEXT, **other_arguments):
    return writing.check_writing(text, "", "A2", "daily life", db.new_submission_id(), 30, database_path,
                                 **other_arguments)


def place(text, *mistakes):
    mistake_models = []

    for mistake in mistakes:
        mistake_models.append(WritingMistake(**mistake))

    return writing.place_mistakes(text, mistake_models)


# ---------- the text ----------

@pytest.mark.parametrize("text", ["", "Hello there", "word " * 151])
def test_an_empty_short_or_long_text_is_refused_with_no_request(database_path, monkeypatch, text):
    fake_ask = install_fake_ask(monkeypatch, [])

    with pytest.raises(writing.WritingTextError):
        check_text(database_path, text)

    assert fake_ask.prompt_texts == []


# ---------- finding the mistakes in my text ----------

def test_a_repeated_word_is_marked_in_its_own_sentence():
    text = "We go out on Fridays. Yesterday we go out too."
    placed_mistakes, not_found, dropped = place(text, make_mistake("Yesterday we go out too.", "go", "went"))

    assert writing.build_corrected_text(text, placed_mistakes) == "We go out on Fridays. Yesterday we went out too."


def test_the_same_capital_letters_are_looked_for_first():
    text = "I think i know."
    placed_mistakes, not_found, dropped = place(text, make_mistake("I think i know.", "i", "I"))

    assert writing.build_corrected_text(text, placed_mistakes) == "I think I know."


def test_the_same_mistake_twice_in_one_sentence_is_marked_twice():
    mistake = make_mistake("I know i can.", "i", "I")
    text = "i know i can."
    placed_mistakes, not_found, dropped = place(text, mistake, mistake)

    assert writing.build_corrected_text(text, placed_mistakes) == "I know I can."


def test_curly_apostrophes_and_line_breaks_do_not_hide_a_quote():
    text = "She don’t\nlike it here."
    placed_mistakes, not_found, dropped = place(text, make_mistake("She don't like it here.", "don't like",
                                                                   "doesn't like"))

    assert len(placed_mistakes) == 1


def test_a_word_inside_another_word_is_not_the_quote():
    assert writing.find_spans("I am going home", "go", 0, 15) == []


def test_mistakes_on_the_same_words_or_with_no_change_are_dropped():
    text = "She have went home. It is late"
    placed_mistakes, not_found, dropped = place(
        text, make_mistake("She have went home.", "have went", "has gone"),
        make_mistake("She have went home.", "went", "gone"), make_mistake("It is late", "late", "late."))

    assert len(placed_mistakes) == 1
    assert len(dropped) == 2
    assert not_found == []


def test_the_marked_text_escapes_my_characters():
    text = "I *like* it and she like it."
    placed_mistakes, not_found, dropped = place(text, make_mistake(text, "she like", "she likes"))

    assert writing.make_marked_text(text, placed_mistakes) == (
        "I \\*like\\* it and :red[~~she like~~] :green[**she likes**] it.")


def test_the_sentence_around_a_mistake():
    assert writing.find_sentence_around(TEXT, "work") == "My sister work in a bank."
    assert writing.find_sentence_around(TEXT, "have") == "I have 32 years."
    assert writing.find_sentence_around(TEXT, "monday") == "On monday we go out."
    assert writing.find_sentence_around(TEXT, "nothing") == "nothing"


# ---------- the rows (the "Done when" of Step 4) ----------

def test_three_mistakes_save_three_detected_rows_with_their_skills(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES)])
    result = check_text(database_path)
    attempts = db.get_attempts(None, database_path)

    # monday → Monday is capitalization, even when the AI says spelling.
    assert list(attempts["skill_id"]) == ["to_be", "present_simple", "capitalization"]
    assert set(attempts["verdict"]) == {"wrong"}
    assert set(attempts["source"]) == {"detected"}
    assert attempts["submission_id"].nunique() == 1
    assert result.corrected_text == "I am 32 years old. My sister works in a bank. On Monday we go out."
    assert db.get_exercise(result.exercise_id, database_path).section == "writing"


def test_a_perfect_text_saves_one_correct_row(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check()])
    check_text(database_path, "My sister works in a bank.")
    attempts = db.get_attempts(None, database_path)

    assert list(attempts["skill_id"]) == ["writing_general"]
    assert list(attempts["verdict"]) == ["correct"]
    assert list(attempts["source"]) == ["targeted"]


def test_a_natural_tip_is_a_correct_row_and_never_about_a_wrong_sentence(database_path, monkeypatch):
    tips = [{"sentence": "On monday we go out.", "natural_version": "We go out on Mondays.", "reason": "Word order.",
             "skill_id": "word_choice"},
            {"sentence": "I have 32 years.", "natural_version": "I'm 32.", "reason": "Shorter.",
             "skill_id": "word_choice"}]
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES[:2], tips)])
    result = check_text(database_path)
    tip_rows = db.get_attempts("word_choice", database_path)

    assert len(result.natural_tips) == 1
    assert list(tip_rows["error_type"]) == ["naturalness"]
    assert list(tip_rows["verdict"]) == ["correct"]


@pytest.mark.parametrize("good_words, good_point", [("in a bank", "You used the right form."),
                                                    ("words that are not there", ""), ("My sister work", ""), ("", "")])
def test_what_works_is_shown_only_for_my_own_right_words(database_path, monkeypatch, good_words, good_point):
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES, [], good_words)])

    assert check_text(database_path).good_point == good_point


def test_a_mistake_about_style_becomes_a_tip(database_path, monkeypatch):
    text = "The meeting had a duration of two hours."
    style_mistake = make_mistake(text, "had a duration of", "lasted", "word_choice", "vocabulary")
    style_mistake["why_wrong"] = "It is more natural to use last."
    install_fake_ask(monkeypatch, [make_check([style_mistake])])
    result = check_text(database_path, text)

    assert result.placed_mistakes == []
    assert result.natural_tips[0].natural_version == "The meeting lasted two hours."
    assert "writing_general" in list(db.get_attempts(None, database_path)["skill_id"])


def test_writing_never_changes_a_mastery_score(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES)])
    check_text(database_path)
    stats = mastery.load_skill_stats(database_path)

    assert mastery.get_skill_status(stats, "to_be") == "new"


def test_a_spelling_type_on_a_grammar_skill_is_fixed(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check([make_mistake("My sister work in a bank.", "work", "works",
                                                            "present_simple", "spelling")])])
    check_text(database_path)

    assert list(db.get_attempts(None, database_path)["error_type"]) == ["grammar"]


# ---------- the retry and the errors ----------

def test_a_quote_that_is_not_mine_is_asked_again_once(database_path, monkeypatch):
    invented = make_mistake("He go home.", "he go", "he goes")
    fake_ask = install_fake_ask(monkeypatch, [make_check([invented]), make_check(THREE_MISTAKES)])
    result = check_text(database_path)

    assert len(result.placed_mistakes) == 3
    assert "\"he go\"" in fake_ask.prompt_texts[1]


def test_only_invented_quotes_twice_saves_nothing(database_path, monkeypatch):
    # The text is never called correct because the code dropped everything.
    invented = make_mistake("He go home.", "he go", "he goes")
    install_fake_ask(monkeypatch, [make_check([invented]), make_check([invented])])

    with pytest.raises(llm.AIInvalidAnswerError):
        check_text(database_path)

    assert len(db.get_attempts(None, database_path)) == 0


def test_a_busy_retry_keeps_the_mistakes_already_found(database_path, monkeypatch):
    invented = make_mistake("He go home.", "he go", "he goes")
    install_fake_ask(monkeypatch, [make_check([invented] + THREE_MISTAKES), llm.AIUnavailableError("busy")])

    assert len(check_text(database_path).placed_mistakes) == 3


def test_the_same_submission_is_never_saved_twice(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [make_check()])
    writing.check_writing("I am at home.", "", "A2", None, "one-id", 5, database_path)

    with pytest.raises(db.AnswerAlreadySavedError):
        writing.check_writing("I am at home.", "", "A2", None, "one-id", 5, database_path)

    assert len(fake_ask.prompt_texts) == 1


# ---------- the other sections ----------

def test_a_text_is_one_answer_of_the_daily_goal_and_a_rewrite_is_not(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES), make_check(THREE_MISTAKES[:1])])
    first_result = check_text(database_path)
    check_text(database_path, exercise_id=first_result.exercise_id, try_number=2,
               first_submission_id=first_result.submission_id)

    assert daily.get_today_numbers(database_path)["answers_today"] == 1


def test_the_same_slip_in_a_rewrite_is_one_mistake_for_the_warning(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES[:1])] * 3)
    first_result = check_text(database_path)

    for try_number in [2, 3]:
        check_text(database_path, exercise_id=first_result.exercise_id, try_number=try_number,
                   first_submission_id=first_result.submission_id)

    attempts = db.get_attempts(None, database_path)

    assert mastery.count_recent_detected_mistakes(attempts, db.utc_now()) == {"to_be": 1}


def test_learn_shows_only_the_sentence_with_the_mistake(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES)])
    check_text(database_path)
    mistake = lessons.get_recent_mistakes("present_simple", database_path)[0]

    assert lessons.make_mistake_markdown(mistake) == "My sister :red[~~work~~] :green[**works**] in a bank."


# ---------- the prompt and the writing prompts ----------

def test_the_prompt_has_the_text_the_skills_and_a_stable_version():
    prompt_text, first_version = prompts.build_writing_check_prompt("My {odd} text", "", "A2")
    other_text, second_version = prompts.build_writing_check_prompt("Another text", "Write an email.", "C1")

    assert "My {odd} text" in prompt_text
    assert "present_perfect |" in prompt_text
    assert "Write an email." in other_text
    assert first_version == second_version
    assert first_version.startswith("writing_check@")


def test_the_ai_can_only_use_the_learning_skills():
    with pytest.raises(ValueError):
        make_writing_check_schema()(**make_check([make_mistake("a", "a", "b", "writing_general")]))


def test_every_topic_and_level_has_three_writing_prompts():
    assert list(writing_prompts.WRITING_PROMPTS) == list(exercises.TOPICS)

    for prompts_by_level in writing_prompts.WRITING_PROMPTS.values():
        assert list(prompts_by_level) == skills.VALID_LEVELS

        for prompt_list in prompts_by_level.values():
            assert len(set(prompt_list)) == 3


def test_a_new_writing_prompt_is_never_the_one_on_screen():
    current_prompt = writing_prompts.WRITING_PROMPTS["travel"]["A2"][0]

    for repetition in range(20):
        assert writing_prompts.choose_writing_prompt("travel", "A2", current_prompt) != current_prompt


# ---------- the gold texts ----------

def read_gold_rows():
    return json.loads((db.PROJECT_FOLDER / "eval" / "gold_writing.json").read_text(encoding="utf-8"))


def test_the_gold_file_has_20_texts_and_7_perfect_ones():
    gold_rows = read_gold_rows()
    learning_skill_ids = [skill["id"] for skill in skills.get_learning_skills()]
    perfect_count = 0

    for gold_row in gold_rows:
        writing.check_text_length(gold_row["text"])

        if len(gold_row["mistakes"]) == 0:
            perfect_count = perfect_count + 1

        for planned_mistake in gold_row["mistakes"]:
            writing_eval.find_planned_span(gold_row["text"], planned_mistake)

            for skill_id in planned_mistake["skills"]:
                assert skill_id in learning_skill_ids

    assert len(gold_rows) == 20
    assert perfect_count == 7


def test_the_score_counts_found_missed_and_invented():
    gold_row = {"text": TEXT, "mistakes": [{"words": "have 32 years", "skills": ["to_be"]},
                                           {"words": "work", "skills": ["present_simple"]}]}
    placed_mistakes, not_found, dropped = place(TEXT, make_mistake("I have 32 years.", "have", "am", "present_simple"),
                                                make_mistake("On monday we go out.", "go out", "leave"))
    score = writing_eval.score_text(gold_row, placed_mistakes)

    assert score["found"] == 1
    assert score["right_skill"] == 0
    assert score["missed"] == ["work"]
    assert score["invented"] == ["go out → leave"]
    assert writing_eval.summarize_scores([score])["right_texts"] == 0


# ---------- the page ----------

def open_page():
    page = AppTest.from_file(PAGE_PATH, default_timeout=30).run()
    assert not page.exception

    return page


def get_page_text(page):
    page_texts = []

    for element in list(page.markdown) + list(page.caption):
        page_texts.append(element.value)

    return "\n".join(page_texts)


def write_and_check(page, text):
    page.text_area[0].set_value(text)
    page.button(key="writing_check").click().run()
    assert not page.exception


def test_the_page_marks_the_mistakes_and_a_rewrite_is_try_2(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES), make_check()])
    page = open_page()
    page.selectbox(key="writing_level").set_value("B1").run()
    write_and_check(page, TEXT)

    assert "**3 mistakes**" in get_page_text(page)
    assert ":red[~~work~~] :green[**works**]" in get_page_text(page)

    page.button(key="writing_try_again").click().run()

    assert page.text_area[0].value == TEXT
    assert ":green" not in get_page_text(page)

    write_and_check(page, TEXT)
    assert "This is the same text as before" in get_page_text(page)

    write_and_check(page, "I am 32 years old. My sister works in a bank. On Monday we go out.")
    attempts = db.get_attempts(None, database_path)

    assert "**No mistakes found.**" in get_page_text(page)
    assert list(attempts["try_number"]) == [1, 1, 1, 2]
    assert attempts["first_submission_id"].nunique() == 1
    assert attempts["exercise_id"].nunique() == 1


def test_a_busy_checker_keeps_my_text(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [llm.AIUnavailableError("busy")])
    page = open_page()
    write_and_check(page, TEXT)

    assert page.text_area[0].value == TEXT
    assert "Your text is still here" in get_page_text(page)
    assert len(db.get_attempts(None, database_path)) == 0


def test_the_writing_prompt_button_the_new_text_and_the_report(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_check()])
    page = open_page()
    page.button(key="writing_new_prompt").click().run()
    assignment = page.session_state["writing_assignment"]

    assert assignment in writing_prompts.WRITING_PROMPTS["daily life"]["A2"]
    assert "###" in get_page_text(page)

    write_and_check(page, "My sister works in a bank.")
    exercise_id = int(db.get_attempts(None, database_path).loc[0, "exercise_id"])
    assert db.get_exercise(exercise_id, database_path).prompt_text == assignment

    page.button(key="writing_send_report").click().run()
    assert list(db.get_problem_reports(database_path)["kind"]) == ["wrong_grade"]

    page.button(key="writing_new_text").click().run()
    assert page.text_area[0].value == ""
    # A new text starts with a new prompt of the list (browser test, 2026-12-19).
    assert page.session_state["writing_assignment"] in writing_prompts.WRITING_PROMPTS["daily life"]["A2"]


def test_the_page_opens_with_one_prompt_of_the_fixed_list(database_path):
    # Browser test, 2026-12-19: one prompt is shown at once, not an empty box with the ideas hidden.
    page = open_page()
    assignment = page.session_state["writing_assignment"]

    assert assignment in writing_prompts.WRITING_PROMPTS["daily life"]["A2"]
    assert "### " + assignment in get_page_text(page)

    page.button(key="writing_free_text").click().run()

    assert page.session_state["writing_assignment"] == ""


def test_a_new_level_gives_a_prompt_of_that_level(database_path):
    page = open_page()

    page.selectbox(key="writing_level").set_value("C1").run()

    assert page.session_state["writing_assignment"] in writing_prompts.WRITING_PROMPTS["daily life"]["C1"]


# ---------- the switches on Settings (2026-12-20) ----------

def test_a_switched_off_slip_is_shown_but_not_saved(database_path, monkeypatch):
    app_settings.save_check("capitalization", False, database_path)
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES)])
    result = check_text(database_path)
    attempts = db.get_attempts(None, database_path)

    assert list(attempts["skill_id"]) == ["to_be", "present_simple"]
    assert result.corrected_text == "I am 32 years old. My sister works in a bank. On Monday we go out."


def test_a_text_with_only_a_switched_off_slip_saves_one_correct_row(database_path, monkeypatch):
    app_settings.save_check("capitalization", False, database_path)
    install_fake_ask(monkeypatch, [make_check(THREE_MISTAKES[2:])])
    check_text(database_path, "On monday we go out.")
    attempts = db.get_attempts(None, database_path)

    assert list(attempts["skill_id"]) == ["writing_general"]
    assert list(attempts["verdict"]) == ["correct"]
