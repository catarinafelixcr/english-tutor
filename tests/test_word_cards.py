"""Tests for the word cards (Step 7): tutor/word_cards.py, their schedule and the page. No real AI request."""

from datetime import datetime, timedelta, timezone

import pytest
from streamlit.testing.v1 import AppTest

from tutor import db, lessons, listening, llm, srs, word_cards
from tutor.schemas import Exercise, ProblemReport

NO_PLAYS = {"normal": 1, "slow": 0}


# ---------- helpers ----------

@pytest.fixture
def database_path(tmp_path, monkeypatch):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)

    return test_database_path


def install_fake_check(monkeypatch, mistakes=()):
    def fake_ask(prompt_text, prompt_version, schema, task, budget=None, settings=None):
        return schema(good_words="", good_point="", mistakes=list(mistakes), natural_text="My luggage is heavy.",
                      natural_tips=[]), "fake-test-model"

    monkeypatch.setattr(llm, "ask", fake_ask)


def make_mistake(mistake_text, correction, skill_id):
    return {"sentence": "We had many luggage and luggages in Monday.", "mistake_text": mistake_text,
            "correction": correction, "why_wrong": "A reason.", "rule": "A rule.", "skill_id": skill_id,
            "error_type": "grammar"}


def save_dictation(database_path, sentence="Our luggage was really heavy."):
    exercise = Exercise(section="listening", skill_id="listening", level="A2", topic="travel", sub_topic="a trip",
                        prompt_text=sentence, expected_answer=sentence, model="fake",
                        prompt_version=listening.PROMPT_NAMES[listening.DICTATION] + "@1")

    return db.save_exercise(exercise, database_path), exercise


def miss_the_luggage(database_path, submission_id="d1", days_ago=2):
    exercise_id, exercise = save_dictation(database_path)
    listening.check_dictation(exercise_id, exercise, "Our was really heavy", NO_PLAYS, submission_id, 5.0,
                              database_path)
    answered_at = (datetime.now(timezone.utc) - timedelta(days=days_ago)).isoformat(timespec="seconds")

    with db.connect(database_path) as connection:
        connection.execute("UPDATE attempts SET created_at = ? WHERE submission_id = ?", (answered_at, submission_id))

    srs.refresh_reviews(database_path)

    return word_cards.get_cards(database_path)["luggage"]


# ---------- the cards ----------

def test_only_words_worth_learning_get_a_card():
    assert word_cards.choose_card_words(["the", "luggage", "it's", "Friday", "heavy", "delayed"]) == ["luggage",
                                                                                                    "heavy"]


def test_a_missed_word_gets_one_card_and_goes_back_to_box_one_when_missed_again(database_path):
    card_id = miss_the_luggage(database_path)
    card = db.get_exercise(card_id, database_path)

    assert (card.expected_answer, card.prompt_text) == ("luggage", "Our luggage was really heavy.")
    assert db.get_review(card_id, database_path)[0] == 1
    assert word_cards.is_a_card(card)

    assert miss_the_luggage(database_path, "d2", 0) == card_id
    assert len(word_cards.get_cards(database_path)) == 1


def test_a_reported_card_never_comes_back(database_path):
    card_id = miss_the_luggage(database_path)
    db.save_problem_report(ProblemReport(exercise_id=card_id, submission_id="r1", kind="bad_sentence"), database_path)
    srs.refresh_reviews(database_path)

    assert db.get_review(card_id, database_path) is None


def test_a_word_card_is_never_given_as_a_dictation(database_path):
    miss_the_luggage(database_path)

    for mode in listening.MODE_NAMES:
        assert listening.get_stock(mode, "A2", None, database_path) == []


# ---------- checking my sentence ----------

@pytest.mark.parametrize("my_sentence, message", [
    ("My luggage.", "whole sentence"), ("My bag is very heavy.", "luggage"),
    ("our luggage was really heavy", "your own sentence"),
])
def test_the_code_stops_a_sentence_that_cannot_be_checked(database_path, my_sentence, message):
    card_id = miss_the_luggage(database_path)

    with pytest.raises(word_cards.WordCardAnswerError, match=message):
        word_cards.check_word_sentence(card_id, db.get_exercise(card_id, database_path), my_sentence, "s1", 5.0,
                                       database_path)


def test_a_right_sentence_moves_the_card_up(database_path, monkeypatch):
    install_fake_check(monkeypatch)
    card_id = miss_the_luggage(database_path)
    result = word_cards.check_word_sentence(card_id, srs.make_review_exercise(card_id, database_path),
                                            "My luggage is too heavy.", "s1", 5.0, database_path)
    srs.refresh_reviews(database_path)

    assert result.verdict == "correct"
    assert db.get_review(card_id, database_path)[0] == 2


@pytest.mark.parametrize("mistake, verdict", [
    (make_mistake("luggages", "luggage", "uncountable_nouns"), "partial"),
    (make_mistake("many luggage", "a lot of luggage", "much_many"), "wrong"),
    (make_mistake("in Monday", "on Monday", "prepositions_time"), "partial"),
])
def test_the_code_decides_from_the_mistakes(database_path, monkeypatch, mistake, verdict):
    install_fake_check(monkeypatch, [mistake])
    card_id = miss_the_luggage(database_path)
    result = word_cards.check_word_sentence(card_id, srs.make_review_exercise(card_id, database_path),
                                            "We had many luggage and luggages in Monday.", "s1", 5.0, database_path)
    attempts = db.get_attempts(None, database_path)
    srs.refresh_reviews(database_path)

    assert result.verdict == verdict
    assert list(attempts["source"])[-2:] == ["study", "detected"]
    assert db.get_review(card_id, database_path)[0] == 1
    # Learn shows my own sentence, not the sentence of the dictation.
    assert lessons.get_recent_mistakes(mistake["skill_id"], database_path)[0]["sentence"] == "___"


# ---------- the page ----------

def test_the_card_on_the_listening_page(database_path, monkeypatch):
    install_fake_check(monkeypatch)
    card_id = miss_the_luggage(database_path)
    page = AppTest.from_file(str(db.PROJECT_FOLDER / "pages" / "listening.py"), default_timeout=30)
    page.session_state["listening_review_id"] = card_id
    page.run()
    assert not page.exception
    assert "### luggage" in [markdown.value for markdown in page.markdown]

    page.text_input[0].set_value("My luggage is too heavy.")
    page.button(key="listening_check").click().run()

    assert not page.exception
    assert "It comes back in 3 days." in [caption.value for caption in page.caption]
