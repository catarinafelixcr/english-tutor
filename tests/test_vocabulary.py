"""Tests for "Explain a word" (Step 6, the second direction): tutor/vocabulary.py, Review and the page. No real AI."""

from datetime import datetime, timedelta, timezone

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from tutor import daily, db, lessons, llm, mastery, srs, vocabulary
from tutor.schemas import Exercise, VocabularyRawItem

PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "translate.py")
EXPRESSIONS = ["put off", "handy", "luggage", "by heart", "lend", "meanwhile"]


# ---------- helpers ----------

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


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)

    return test_database_path


def make_item(expression="put off", **changes):
    item_fields = {"expression": expression, "sentence": "We really use " + expression + " in this sentence.",
                   "meaning": "adiar", "other_meanings": ["deixar para depois"]}
    item_fields.update(changes)

    return item_fields


def make_batch():
    items = []

    for expression in EXPRESSIONS:
        items.append(make_item(expression))

    return {"items": items}


def make_review(**changes_of_the_first_item):
    reviews = []

    for number in range(1, len(EXPRESSIONS) + 1):
        reviews.append({"number": number, "sentence_problem": "", "meaning_problem": "", "wrong_other_meanings": []})

    reviews[0].update(changes_of_the_first_item)

    return {"reviews": reviews}


def make_grade(comparison, difference=""):
    return {"explanation_in_english": "something", "comparison": comparison, "difference": difference}


def save_one_exercise(database_path):
    exercise = Exercise(section="translate", skill_id="word_choice", level="A2", topic="travel", sub_topic="a trip",
                        prompt_text=vocabulary.make_prompt_text("They put off the meeting.", "put off"),
                        expected_answer="adiaram", accepted_answers=["passaram para amanhã"], model="fake",
                        prompt_version=vocabulary.PROMPT_NAME + "@1")

    return db.save_exercise(exercise, database_path), exercise


# ---------- the code checks ----------

def test_a_good_item_has_no_problem():
    assert vocabulary.find_item_problem(VocabularyRawItem(**make_item()), "A2", set()) is None


@pytest.mark.parametrize("changes, reason", [
    ({"expression": ""}, "words"),
    ({"sentence": "They put the meeting off until next Friday."}, "does not contain"),
    ({"expression": "off", "sentence": "We went to the office this morning."}, "whole words"),
    ({"sentence": "We put off this and put off that again."}, "once"),
    ({"sentence": "They put off."}, "the sentence has"),
    ({"meaning": ""}, "the meaning is empty"),
    ({"other_meanings": ["no ônibus"]}, "Brazilian"),
    ({"meaning": "Put off."}, "expression itself"),
])
def test_bad_items_are_dropped(changes, reason):
    problem = vocabulary.find_item_problem(VocabularyRawItem(**make_item(**changes)), "A2", set())

    assert reason in problem


def test_a_used_expression_is_dropped():
    raw_item = VocabularyRawItem(**make_item("Put off", sentence="We will put off the trip."))

    assert "already used" in vocabulary.find_item_problem(raw_item, "A2", {"put off"})


# ---------- a new batch ----------

def test_a_batch_is_reviewed_before_it_is_saved(database_path, monkeypatch):
    review = make_review(meaning_problem="another meaning")
    review["reviews"][1]["wrong_other_meanings"] = ["deixar para depois"]
    fake_ask = install_fake_ask(monkeypatch, [make_batch(), review])
    saved_exercises, rejected_items = vocabulary.create_vocabulary_exercises("A2", "travel", database_path)

    assert len(fake_ask.prompt_texts) == 2
    assert len(saved_exercises) == 5
    assert rejected_items[0]["reason"] == "review: another meaning"
    assert saved_exercises[0][1].accepted_answers == []
    assert saved_exercises[1][1].accepted_answers == ["deixar para depois"]
    assert vocabulary.get_used_expressions(database_path) == EXPRESSIONS[1:]


def test_an_item_with_no_review_is_not_saved(database_path, monkeypatch):
    review = make_review()
    review["reviews"] = review["reviews"][:2]
    install_fake_ask(monkeypatch, [make_batch(), review])

    assert len(vocabulary.create_vocabulary_exercises("A2", "travel", database_path)[0]) == 2


def test_from_b1_one_item_is_a_false_friend():
    assert 'the word "' in vocabulary.choose_kinds("B1", set())[-1]
    assert sorted(vocabulary.choose_kinds("A2", set())) == sorted(vocabulary.KINDS)


def test_the_stock_is_used_before_the_ai(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_batch(), make_review()])
    first_id, exercise = vocabulary.get_next_exercise("A2", "travel", database_path)

    # No planned answer is left: a second request would fail.
    assert vocabulary.get_next_exercise("A2", "travel", database_path)[0] == first_id


# ---------- checking my explanation ----------

def test_accents_and_capitals_never_matter(database_path):
    exercise_id, exercise = save_one_exercise(database_path)
    result = vocabulary.check_explanation(exercise_id, exercise, "Passaram para amanha.", "s1", 4.0, database_path)
    attempt = db.get_attempts(None, database_path).iloc[0]

    assert result.verdict == "correct"
    assert attempt["graded_by"] == "code"
    assert attempt["source"] == "study"


def test_the_expression_again_is_wrong_with_no_ai(database_path):
    exercise_id, exercise = save_one_exercise(database_path)

    assert vocabulary.check_explanation(exercise_id, exercise, "Put off", "s1", 4.0, database_path).verdict == "wrong"


@pytest.mark.parametrize("comparison, verdict", [("same", "correct"), ("part", "partial"), ("different", "wrong")])
def test_the_ai_compares_and_the_code_decides(database_path, monkeypatch, comparison, verdict):
    install_fake_ask(monkeypatch, [make_grade(comparison, "Your words mean cancel.")])
    exercise_id, exercise = save_one_exercise(database_path)
    result = vocabulary.check_explanation(exercise_id, exercise, "cancelaram", "s1", 4.0, database_path)
    attempt = db.get_attempts(None, database_path).iloc[0]

    assert result.verdict == attempt["verdict"] == verdict
    assert (result.difference == "") == (verdict == "correct")


def test_nothing_is_saved_for_an_empty_answer_or_a_busy_ai(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [llm.AIUnavailableError("busy")])
    exercise_id, exercise = save_one_exercise(database_path)

    with pytest.raises(vocabulary.VocabularyAnswerError):
        vocabulary.check_explanation(exercise_id, exercise, " . ", "s1", 4.0, database_path)

    with pytest.raises(llm.AIUnavailableError):
        vocabulary.check_explanation(exercise_id, exercise, "cancelaram", "s1", 4.0, database_path)

    assert len(db.get_attempts(None, database_path)) == 0


# ---------- mastery, the daily goal, Learn, Review ----------

def test_a_wrong_word_changes_no_score_but_counts_for_the_goal_and_comes_back(database_path):
    exercise_id, exercise = save_one_exercise(database_path)
    vocabulary.check_explanation(exercise_id, exercise, "put off", "s1", 4.0, database_path)
    attempts = db.get_attempts(None, database_path)
    stats = mastery.load_skill_stats(database_path)

    assert "word_choice" not in list(stats["skill_id"])
    assert sum(daily.count_answers_by_day(attempts).values()) == 1
    assert lessons.get_recent_mistakes("word_choice", database_path) == []

    srs.refresh_reviews(database_path)
    assert db.get_review(exercise_id, database_path)[0] == 1

    review_exercise = srs.make_review_exercise(exercise_id, database_path)
    vocabulary.check_explanation(exercise_id, review_exercise, "adiaram", "s2", 4.0, database_path)
    srs.refresh_reviews(database_path)

    assert db.get_review(exercise_id, database_path)[0] == 2
    assert sum(daily.count_answers_by_day(db.get_attempts(None, database_path)).values()) == 2


# ---------- the page ----------

def test_the_page_shows_the_word_and_the_result(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_batch(), make_review(), make_grade("different", "Your words mean cancel.")])
    page = AppTest.from_file(PAGE_PATH, default_timeout=30)
    page.session_state["translate_chosen_mode"] = "explain_a_word"
    page.run()
    assert not page.exception
    assert "What does **put off** mean in this sentence?" in [markdown.value for markdown in page.markdown]

    page.text_input[0].set_value("cancelar")
    page.button(key="translate_check").click().run()
    assert not page.exception
    page_text = " ".join(markdown.value for markdown in page.markdown)

    assert ":green[**adiar**]" in page_text
    assert "Your words mean cancel." in page_text


def test_a_word_comes_back_on_the_translate_page(database_path, monkeypatch):
    opened_pages = []

    def remember_the_page(page_path):
        opened_pages.append(page_path)
        st.stop()

    monkeypatch.setattr(st, "switch_page", remember_the_page)
    exercise_id, exercise = save_one_exercise(database_path)
    vocabulary.check_explanation(exercise_id, exercise, "put off", "s1", 4.0, database_path)

    with db.connect(database_path) as connection:
        two_days_ago = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat(timespec="seconds")
        connection.execute("UPDATE attempts SET created_at = ?", (two_days_ago,))

    page = AppTest.from_file(str(db.PROJECT_FOLDER / "pages" / "review.py"), default_timeout=30)
    page.session_state["review_continue"] = True
    page.run()
    assert opened_pages == ["pages/translate.py"]
    assert page.session_state["translate_review_id"] == exercise_id

    page = AppTest.from_file(PAGE_PATH, default_timeout=30)
    page.session_state["translate_review_id"] = exercise_id
    page.run()
    page.text_input[0].set_value("adiaram")
    page.button(key="translate_check").click().run()

    assert not page.exception
    assert "It comes back in 3 days." in [caption.value for caption in page.caption]
