"""Tests for "Explain it another way" (tutor/other_explanation.py and the Learn page), with a fake AI."""

import json

import pytest
from pydantic import ValidationError
from streamlit.testing.v1 import AppTest

from tests.test_lessons import get_all_markdown, save_answer
from tutor import db, llm, other_explanation, schemas

LEARN_PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "learn.py")


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", temporary_database_path)

    return temporary_database_path


def make_explanation(about_my_mistakes="", first_sentence="I have just eaten."):
    examples = [{"sentence": first_sentence, "note": "Step 1 decides it."},
                {"sentence": "She has lost her keys.", "note": "Step 2 decides it."},
                {"sentence": "We met in 2020.", "note": "Step 1 decides it."}]

    return schemas.OtherExplanation(picture="A photo of today.", steps=["Is the time finished?", "Does it matter now?"],
                                    examples=examples, about_my_mistakes=about_my_mistakes)


class FakeAI:
    def __init__(self, explanations):
        self.explanations = list(explanations)
        self.prompts = []

    def ask(self, prompt_text, prompt_version, schema, task, budget=None, settings=None):
        self.prompts.append(prompt_text)

        return self.explanations.pop(0), "fake-model"


def test_no_exclamation_marks():
    with pytest.raises(ValidationError):
        schemas.OtherExplanation(picture="Easy!", steps=["One", "Two"], about_my_mistakes="",
                                 examples=make_explanation().model_dump()["examples"])


def test_a_new_explanation_is_saved_and_read_again(database_path, monkeypatch):
    fake_ai = FakeAI([make_explanation()])
    monkeypatch.setattr(llm, "ask", fake_ai.ask)

    other_explanation.create_explanation("present_perfect", "English", database_path)
    saved_explanation = other_explanation.get_saved_explanation("present_perfect", "English", database_path)

    assert saved_explanation["picture"] == "A photo of today."
    assert saved_explanation["model"] == "fake-model"
    assert other_explanation.get_saved_explanation("present_perfect", "Portuguese", database_path) is None
    assert other_explanation.get_saved_explanation("past_simple", "English", database_path) is None
    assert "(none yet)" in fake_ai.prompts[0]
    assert "I have seen him yesterday." in fake_ai.prompts[0]


def test_the_part_about_my_mistakes_must_quote_my_words(database_path, monkeypatch):
    save_answer(database_path, "present_perfect", "wrong", 5, "have went", "have went", "have gone")
    vague_explanation = make_explanation("You made a small mistake.")
    good_explanation = make_explanation('You wrote "have went": the third form is gone.')
    fake_ai = FakeAI([vague_explanation, good_explanation])
    monkeypatch.setattr(llm, "ask", fake_ai.ask)

    saved_explanation = other_explanation.create_explanation("present_perfect", "English", database_path)

    assert len(fake_ai.prompts) == 2
    assert '"have went" → "have gone"' in fake_ai.prompts[0]
    assert "have went" in saved_explanation["about_my_mistakes"]


def test_a_card_example_or_two_bad_texts_are_refused(database_path, monkeypatch):
    copied_example = make_explanation(first_sentence="I have already sent the file.")
    fake_ai = FakeAI([copied_example, copied_example])
    monkeypatch.setattr(llm, "ask", fake_ai.ask)

    with pytest.raises(llm.AIInvalidAnswerError):
        other_explanation.create_explanation("present_perfect", "English", database_path)

    assert db.get_lesson_texts("present_perfect", database_path) == []


def test_with_no_mistakes_the_part_about_them_is_empty():
    _, card_text = other_explanation.help_ladder.describe_rule("present_perfect", "English")

    assert other_explanation.find_problem(make_explanation("Your mistake."), card_text, []) != ""
    assert other_explanation.find_problem(make_explanation(""), card_text, []) == ""


def test_a_damaged_saved_text_is_skipped(database_path):
    db.save_lesson("present_perfect", "not json", database_path)

    assert other_explanation.get_saved_explanation("present_perfect", "English", database_path) is None


def test_the_learn_page_writes_it_once_then_shows_it(database_path, monkeypatch):
    fake_ai = FakeAI([make_explanation(), make_explanation()])
    monkeypatch.setattr(llm, "ask", fake_ai.ask)
    page = AppTest.from_file(LEARN_PAGE_PATH, default_timeout=15)
    page.session_state["learn_skill_id"] = "present_perfect"
    page.run()
    page.button(key="learn_other_explanation").click().run()

    assert len(page.exception) == 0
    assert "A photo of today." in get_all_markdown(page)
    assert len(fake_ai.prompts) == 1

    # A second visit costs no request; a different one sends the old picture to avoid.
    page.run()
    assert len(fake_ai.prompts) == 1
    page.button(key="learn_other_explanation_again").click().run()
    assert "A photo of today." in fake_ai.prompts[1]
    assert len(db.get_lesson_texts("present_perfect", database_path)) == 2
    assert json.loads(db.get_lesson_texts("present_perfect", database_path)[0])["language"] == "English"


def test_a_portuguese_explanation_in_english_is_refused():
    _, card_text = other_explanation.help_ladder.describe_rule("present_perfect", "English")
    english_explanation = make_explanation()
    portuguese_explanation = schemas.OtherExplanation(
        picture="Pensa numa fotografia de hoje.", steps=["O tempo já acabou?", "Isso importa para o presente?"],
        examples=make_explanation().model_dump()["examples"], about_my_mistakes="")

    assert other_explanation.find_problem(english_explanation, card_text, [], "Portuguese") != ""
    assert other_explanation.find_problem(portuguese_explanation, card_text, [], "Portuguese") == ""
