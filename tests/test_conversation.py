"""Tests for the conversations (Step 9): tutor/conversation.py and the Speaking page. No real AI request."""

import pytest
from streamlit.testing.v1 import AppTest

from tutor import conversation, daily, db, llm, schemas, srs, stats
from tutor.schemas import Exercise

MISTAKE = {"sentence": "I need go to Lisbon.", "mistake_text": "need go", "correction": "need to go",
           "why_wrong": "A reason.", "rule": "need + to + verb.", "skill_id": "gerund_infinitive",
           "error_type": "grammar"}
EXPRESSIONS = [{"expression": "as soon as possible", "example": "I need a flight as soon as possible.",
                "meaning": "o mais depressa possível"},
               {"expression": "not in the example", "example": "Something else.", "meaning": "nada"}]


# ---------- helpers ----------

@pytest.fixture
def database_path(tmp_path, monkeypatch):
    test_database_path = tmp_path / "tutor.db"
    db.init_db(test_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", test_database_path)

    return test_database_path


def install_fake_ai(monkeypatch, mistakes=(), failing_schemas=()):
    # Answers by schema. failing_schemas: these requests find the AI busy. Returns the list of prompts.
    prompt_texts = []

    def fake_ask(prompt_text, prompt_version, schema, task, budget=None, settings=None):
        prompt_texts.append(prompt_text)

        if schema in failing_schemas:
            raise llm.AIUnavailableError("busy")

        if schema is schemas.ConversationReply:
            return schema(reaction="I see.", question="Where do you want to go?"), "fake"

        if schema is schemas.UsefulExpressions:
            return schema(expressions=EXPRESSIONS), "fake"

        return schema(natural_text="Fine.", mistakes=list(mistakes), natural_tips=[], good_words="",
                      good_point=""), "fake"

    monkeypatch.setattr(llm, "ask", fake_ask)

    return prompt_texts


def make_talk(turn_texts):
    messages = conversation.start_conversation("airport")

    for turn_text in turn_texts:
        messages = conversation.add_the_reply(conversation.add_my_turn(messages, turn_text), "airport", "A2")

    return messages


# ---------- the talk ----------

def test_the_talk_starts_with_no_request_and_takes_turns(monkeypatch):
    prompt_texts = install_fake_ai(monkeypatch)
    messages = conversation.start_conversation("airport")
    assert prompt_texts == []

    messages = make_talk(["My flight was cancelled."])

    assert messages[-1]["text"] == "I see. Where do you want to go?"
    assert "Learner: My flight was cancelled." in prompt_texts[0]
    assert "has 9 turns left" in prompt_texts[0]


@pytest.mark.parametrize("my_text", ["", " . ", "word " * 61])
def test_an_empty_or_too_long_turn_is_not_sent(my_text):
    with pytest.raises(conversation.ConversationTurnError):
        conversation.add_my_turn(conversation.start_conversation("airport"), my_text)


def test_finish_needs_three_turns_and_the_talk_ends_at_ten(monkeypatch):
    install_fake_ai(monkeypatch)

    assert not conversation.can_finish(make_talk(["One.", "Two."]))
    assert conversation.can_finish(make_talk(["One.", "Two.", "Three."]))
    assert not conversation.is_complete(make_talk(["A turn."] * 9))
    assert conversation.is_complete(make_talk(["A turn."] * 10))


# ---------- after the talk ----------

def test_the_mistakes_are_saved_and_come_back_as_new_sentences(database_path, monkeypatch):
    install_fake_ai(monkeypatch, [MISTAKE])
    gap = Exercise(section="practice", exercise_type="gap", skill_id="gerund_infinitive", level="B1", topic="travel",
                   prompt_text="I want ___ (leave) now.", expected_answer="to leave", model="fake",
                   prompt_version="gap_batch@1")
    gap_id = db.save_exercise(gap, database_path)
    messages = make_talk(["Hello.", "I need go to Lisbon.", "Thank you."])
    result = conversation.finish_conversation("airport", "A2", messages, "s1", 60.0, database_path)
    attempts = db.get_attempts(None, database_path)

    assert list(attempts["source"]) == ["detected"]
    assert list(attempts["section"]) == ["speaking"]
    assert "I need to go to Lisbon." in result.corrected_text
    assert [expression.expression for expression in result.expressions] == ["as soon as possible"]
    assert sum(daily.count_answers_by_day(attempts).values()) == 1

    srs.refresh_reviews(database_path)
    assert list(db.get_review_replacements(database_path)) == [("s1", "gerund_infinitive")]
    assert db.get_review(gap_id, database_path)[0] == 1


def test_a_talk_with_no_mistakes_is_one_correct_speaking_row(database_path, monkeypatch):
    install_fake_ai(monkeypatch)
    conversation.finish_conversation("airport", "A2", make_talk(["Hello there."] * 3), "s1", 60.0, database_path)
    attempts = db.get_attempts(None, database_path)

    assert list(attempts["skill_id"]) == ["speaking"]
    assert list(attempts["verdict"]) == ["correct"]
    # Such a row would make the accuracy too high, because a talk with mistakes has no such row.
    assert len(stats.load_answers(database_path)) == 0


def test_the_corrections_do_not_need_the_expressions(database_path, monkeypatch):
    install_fake_ai(monkeypatch, [MISTAKE], [schemas.UsefulExpressions])
    messages = make_talk(["Hello.", "I need go to Lisbon.", "Thank you."])
    result = conversation.finish_conversation("airport", "A2", messages, "s1", 60.0, database_path)

    assert len(result.placed_mistakes) == 1
    assert result.expressions == []


def test_the_same_talk_is_never_saved_twice(database_path, monkeypatch):
    install_fake_ai(monkeypatch)
    messages = make_talk(["Hello there."] * 3)
    conversation.finish_conversation("airport", "A2", messages, "s1", 60.0, database_path)

    with pytest.raises(db.AnswerAlreadySavedError):
        conversation.finish_conversation("airport", "A2", messages, "s1", 60.0, database_path)


# ---------- the page ----------

def open_page():
    # Read aloud is the first choice of the page (2026-12-20): these tests choose the conversation.
    page = AppTest.from_file(str(db.PROJECT_FOLDER / "pages" / "speaking.py"), default_timeout=30)
    page.session_state["speaking_mode"] = "Conversation"

    return page.run()


def test_a_whole_conversation_on_the_page(database_path, monkeypatch):
    install_fake_ai(monkeypatch, [MISTAKE])
    page = open_page()
    page.button(key="speaking_start").click().run()

    for my_text in ["Hello.", "I need go to Lisbon.", "Thank you."]:
        page.chat_input[0].set_value(my_text).run()
        assert not page.exception

    page.button(key="speaking_finish").click().run()

    assert not page.exception
    assert any(":red[~~need go~~]" in markdown.value for markdown in page.markdown)
    assert len(db.get_attempts(None, database_path)) == 1


def test_a_busy_ai_keeps_my_turn(database_path, monkeypatch):
    install_fake_ai(monkeypatch, (), [schemas.ConversationReply])
    page = open_page()
    page.button(key="speaking_start").click().run()
    page.chat_input[0].set_value("My flight was cancelled.").run()
    assert "My flight was cancelled." in [markdown.value for markdown in page.markdown]

    install_fake_ai(monkeypatch)
    page.button(key="speaking_try_again").click().run()

    assert not page.exception
    assert len(page.session_state["speaking_messages"]) == 3
