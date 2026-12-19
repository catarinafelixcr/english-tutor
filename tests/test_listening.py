"""Tests for Listening (Step 5): tutor/listening.py, the listening_results table and the page. No real AI request."""

import pytest
from streamlit.testing.v1 import AppTest

from tutor import audio, daily, db, dictation, listening, llm, mastery
from tutor.schemas import ListeningFact, ListeningTextRawItem

PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "listening.py")

GOOD_SENTENCES = ["Can you buy some milk and eggs?", "We are cooking fish for dinner tonight.",
                  "My tooth hurts when I drink cold water.", "They want to visit the beach on Sunday.",
                  "He goes to the gym after work.", "Our neighbour has a very quiet dog."]

# Also fine: "may" with a small letter, and an apostrophe.
OTHER_GOOD_SENTENCES = ["You may leave today's meeting early."]

GOOD_TEXT = {"text": "My train was late this morning. I waited for an hour and drank two coffees. "
                     "My manager was not angry.",
             "question": "How long did the person wait?", "expected_answer": "an hour",
             "proof_sentence": "I waited for an hour and drank two coffees."}

WRONG_GRADE = {"facts": [{"fact": "an hour", "learner": "different"}],
               "reason": "The person waited for an hour."}

NO_PLAYS = {"normal": 0, "slow": 0}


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


def make_text_item(**changes):
    item_fields = dict(GOOD_TEXT)
    item_fields.update(changes)

    return ListeningTextRawItem(**item_fields)


# ---------- the code checks ----------

@pytest.mark.parametrize("sentence", GOOD_SENTENCES + OTHER_GOOD_SENTENCES)
def test_good_dictation_sentences_are_kept(sentence):
    assert listening.find_sentence_problem(sentence, "A2", set()) is None


@pytest.mark.parametrize("sentence, reason", [
    ("We met Marta at the station today.", "it contains a name: Marta"),
    ("She wrote the SQL query this morning.", "it contains an abbreviation: SQL"),
    ("The train leaves at 5 in the morning.", "it contains a digit"),
    ("It is a well-known place for lunch.", "it contains -"),
    ("I am tired. We can go home.", "it is not one sentence"),
    ("We are cooking fish for dinner", "it is not one sentence"),
    ("I am tired.", "it has 3 words"),
    ("Will your report be ready by friday?", "it needs a capital letter: friday"),
])
def test_a_sentence_nobody_can_type_from_the_sound_is_dropped(sentence, reason):
    assert listening.find_sentence_problem(sentence, "A2", set()) == reason


def test_a_used_sentence_is_dropped():
    used_keys = {dictation.make_text_key("can you buy some milk and eggs")}

    assert listening.find_sentence_problem(GOOD_SENTENCES[0], "A2", used_keys) == "it was already used"


@pytest.mark.parametrize("changes, reason", [
    ({}, None),
    ({"text": "My train was late this morning. I waited for an hour and drank two coffees."},
     "the text does not have exactly 3 sentences"),
    ({"proof_sentence": "I waited for a long time."}, "the proof sentence is not in the text"),
    ({"question": "Did the person wait for an hour?"}, "the question gives the answer away"),
    ({"expected_answer": "Yes."}, "the answer is only yes or no"),
    ({"question": "Tell me how long the person waited."}, "the question has no question mark"),
])
def test_the_checks_of_a_short_text(changes, reason):
    assert listening.find_text_problem(make_text_item(**changes), "A2", set()) == reason


# ---------- new batches and the stock ----------

def test_a_batch_saves_the_good_sentences_for_listening_only(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [{"sentences": GOOD_SENTENCES[:5] + ["We met Marta today at work."]}])

    saved_exercises, rejected_items = listening.create_dictation_exercises("A2", "daily life", database_path)
    exercise = db.get_exercise(saved_exercises[0][0], database_path)

    assert len(saved_exercises) == 5
    assert rejected_items[0]["reason"] == "it contains a name: Marta"
    assert exercise.section == "listening"
    assert exercise.skill_id == "listening"
    assert exercise.expected_answer == GOOD_SENTENCES[0]
    assert "5 to 9 words" in fake_ask.prompt_texts[0]


def test_the_stock_is_used_before_a_new_request(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [{"sentences": GOOD_SENTENCES}])
    first_id, first_exercise = listening.get_next_exercise("dictation", "A2", "travel", database_path)
    second_id, second_exercise = listening.get_next_exercise("dictation", "A2", None, database_path)

    assert first_id == second_id
    assert len(fake_ask.prompt_texts) == 1


def test_a_busy_ai_matters_only_when_the_stock_is_empty(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [{"sentences": GOOD_SENTENCES[:1]}, llm.AIUnavailableError("busy"),
                                   llm.AIUnavailableError("busy")])
    first_id, first_exercise = listening.get_next_exercise("dictation", "A2", None, database_path)

    # One sentence left, and the AI is busy: the same sentence, no error.
    assert listening.get_next_exercise("dictation", "A2", None, database_path)[0] == first_id

    with pytest.raises(llm.AIUnavailableError):
        listening.get_next_exercise("dictation", "B1", None, database_path)


def test_dictations_and_short_texts_have_their_own_stock(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [{"sentences": GOOD_SENTENCES}, {"items": [GOOD_TEXT]}])
    listening.create_dictation_exercises("A2", "daily life", database_path)
    listening.create_text_exercises("A2", "daily life", database_path)

    assert len(listening.get_stock("dictation", "A2", None, database_path)) == 6
    assert len(listening.get_stock("text_question", "A2", None, database_path)) == 1
    assert listening.get_stock("dictation", "A2", "travel", database_path) == []


# ---------- my answer ----------

def save_one_dictation(database_path, sentence="Our neighbour has a very quiet dog."):
    exercise = listening.make_exercise(listening.DICTATION_TASK, sentence, "A2", "daily life", "a dog", "fake",
                                       "dictation_batch@123456")

    return db.save_exercise(exercise, database_path), exercise


def save_one_text(database_path):
    exercise = listening.make_exercise(GOOD_TEXT["text"] + "\n\n" + GOOD_TEXT["question"],
                                       GOOD_TEXT["expected_answer"], "A2", "travel", "a train", "fake",
                                       "listening_text_batch@123456")

    return db.save_exercise(exercise, database_path), exercise


def test_a_dictation_saves_the_answer_the_plays_and_the_missed_words(database_path):
    exercise_id, exercise = save_one_dictation(database_path)
    result = listening.check_dictation(exercise_id, exercise, "our neighbor has a very quite dog",
                                       {"normal": 2, "slow": 1}, "s1", 12.5, database_path)
    attempt = db.get_attempts(None, database_path).iloc[0]
    listening_row = db.get_listening_results(database_path).iloc[0]

    # "neighbor" is the same sound; "quite" is not "quiet": 6 of 7 words = 86% = partial.
    assert result.verdict == "partial"
    assert result.missed_words == ["quiet"]
    assert listening.make_score_text(result) == "6 of 7 words right. Missed: quiet."
    assert (attempt["skill_id"], attempt["section"], attempt["graded_by"]) == ("listening", "listening", "code")
    assert attempt["explanation"] == "Missed: quiet."
    assert (listening_row["normal_plays"], listening_row["slow_plays"]) == (2, 1)
    assert listening_row["missed_words"] == ["quiet"]


def test_a_perfect_dictation_is_correct_and_leaves_the_stock(database_path):
    exercise_id, exercise = save_one_dictation(database_path)
    result = listening.check_dictation(exercise_id, exercise, "Our neighbour has a very quiet dog", NO_PLAYS, "s1",
                                       5.0, database_path)

    assert result.verdict == "correct"
    assert listening.make_score_text(result) == "7 of 7 words right."
    assert listening.get_stock("dictation", "A2", None, database_path) == []
    # One finished exercise of the daily goal, and a general skill is never recommended.
    assert daily.get_today_numbers(database_path)["answers_today"] == 1
    assert mastery.recommend(mastery.load_skill_stats(database_path), "C1") == []


def test_an_empty_or_a_second_answer_saves_nothing(database_path):
    exercise_id, exercise = save_one_dictation(database_path)

    with pytest.raises(listening.NoListeningAnswerError):
        listening.check_dictation(exercise_id, exercise, " . ", NO_PLAYS, "s1", 5.0, database_path)

    listening.check_dictation(exercise_id, exercise, "our dog", NO_PLAYS, "s1", 5.0, database_path)

    with pytest.raises(db.AnswerAlreadySavedError):
        listening.check_dictation(exercise_id, exercise, "our dog", NO_PLAYS, "s1", 5.0, database_path)

    assert len(db.get_attempts(None, database_path)) == 1


def test_the_model_answer_needs_no_request(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])
    exercise_id, exercise = save_one_text(database_path)
    result = listening.check_question_answer(exercise_id, exercise, "An hour.", NO_PLAYS, "s1", 5.0, database_path)

    assert result.verdict == "correct"
    assert result.heard_text == GOOD_TEXT["text"]
    assert fake_ask.prompt_texts == []
    assert db.get_attempts(None, database_path).iloc[0]["graded_by"] == "code"


def test_another_answer_is_graded_by_the_ai(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [WRONG_GRADE])
    exercise_id, exercise = save_one_text(database_path)
    result = listening.check_question_answer(exercise_id, exercise, "ten minutes", NO_PLAYS, "s1", 5.0,
                                             database_path)
    attempt = db.get_attempts(None, database_path).iloc[0]

    assert result.verdict == "wrong"
    assert result.reason == "The person waited for an hour."
    assert "The learner's answer: ten minutes" in fake_ask.prompt_texts[0]
    assert (attempt["graded_by"], attempt["model"]) == ("ai", "fake-test-model")


@pytest.mark.parametrize("learner_labels, verdict", [
    (["said"], "correct"), (["said", "said"], "correct"), (["said", "missing"], "partial"),
    (["less_exact"], "partial"), (["different"], "wrong"), (["missing", "different"], "wrong"),
])
def test_the_code_makes_the_verdict_from_the_facts(learner_labels, verdict):
    facts = []

    for learner_label in learner_labels:
        facts.append(ListeningFact(fact="a fact", learner=learner_label))

    assert listening.choose_question_verdict(facts) == verdict


def test_an_ai_error_saves_nothing(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [llm.AIUnavailableError("busy")])
    exercise_id, exercise = save_one_text(database_path)

    with pytest.raises(llm.AIUnavailableError):
        listening.check_question_answer(exercise_id, exercise, "ten minutes", NO_PLAYS, "s1", 5.0, database_path)

    assert len(db.get_attempts(None, database_path)) == 0
    assert len(db.get_listening_results(database_path)) == 0


@pytest.mark.parametrize("play_counts, plays_text", [
    ({"normal": 0, "slow": 0}, ""), ({"normal": 1, "slow": 0}, "Played once."),
    ({"normal": 0, "slow": 2}, "Played 2 times, slowly."),
    ({"normal": 2, "slow": 1}, "Played 3 times, 1 of them slowly."),
])
def test_the_plays_text(play_counts, plays_text):
    assert listening.make_plays_text(play_counts) == plays_text


# ---------- the same sound, another spelling (tutor/dictation.py) ----------

@pytest.mark.parametrize("heard, typed, score", [
    ("My favourite colour is grey.", "my favorite color is gray", 100),
    ("We have five meetings.", "We have 5 meetings", 100),
    ("I don't know.", "i dont know", 100),
    ("We're at home.", "were at home", 67),
    ("It's cold.", "its cold", 50),
])
def test_only_a_listening_mistake_lowers_the_score(heard, typed, score):
    assert dictation.compute_score(heard, typed) == score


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


def write_and_check(page, my_answer):
    page.text_input[0].set_value(my_answer)
    page.button(key="listening_check").click().run()
    assert not page.exception


def test_the_player_is_drawn_and_counts_zero_plays_at_first(database_path):
    assert audio.read_play_counts({}) == NO_PLAYS
    assert audio.read_play_counts({"plays": {"normal": 2, "slow": 1}}) == {"normal": 2, "slow": 1}


def test_the_page_hides_the_sentence_until_the_check(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [{"sentences": GOOD_SENTENCES}])
    monkeypatch.setattr(audio, "play_button", lambda *arguments: {"normal": 2, "slow": 0})
    page = open_page()

    assert "milk" not in get_page_text(page)

    write_and_check(page, "Can you buy some silk and eggs")
    page_text = get_page_text(page)

    assert "**Partly right.**" in page_text
    assert ":red[~~silk~~] :green[**milk**]" in page_text
    assert "6 of 7 words right. Missed: milk." in page_text
    assert "Played 2 times." in page_text
    assert db.get_listening_results(database_path).iloc[0]["normal_plays"] == 2

    page.button(key="listening_next").click().run()

    assert page.text_input[0].value == ""
    assert page.session_state["listening_exercise"].expected_answer == GOOD_SENTENCES[1]


def test_the_page_of_a_short_text_shows_the_question_then_the_text(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [{"sentences": GOOD_SENTENCES}, {"items": [GOOD_TEXT]},
                                   WRONG_GRADE])
    page = open_page()
    page.segmented_control(key="listening_mode").set_value("text_question").run()

    assert "### How long did the person wait?" in get_page_text(page)
    assert "coffees" not in get_page_text(page)

    write_and_check(page, "ten minutes")
    page_text = get_page_text(page)

    assert "The person waited for an hour." in page_text
    assert "Answer: :green[**an hour**]" in page_text
    assert GOOD_TEXT["text"] in page_text

    page.button(key="listening_report_grade").click().run()

    assert list(db.get_problem_reports(database_path)["kind"]) == ["wrong_grade"]


def test_a_skipped_sentence_never_comes_back(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [{"sentences": GOOD_SENTENCES}])
    page = open_page()
    page.button(key="listening_skip").click().run()

    assert page.session_state["listening_exercise"].expected_answer == GOOD_SENTENCES[1]
    assert len(listening.get_stock("dictation", "A2", None, database_path)) == 5
    assert len(db.get_attempts(None, database_path)) == 0


def test_a_busy_ai_with_no_stock_shows_a_message_and_try_again(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [llm.AIUnavailableError("busy"), {"sentences": GOOD_SENTENCES}])
    page = open_page()

    assert "The AI is busy" in get_page_text(page)

    page.button(key="listening_try_again").click().run()

    assert page.session_state["listening_exercise"] is not None
