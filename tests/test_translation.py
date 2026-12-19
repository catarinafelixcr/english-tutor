"""Tests for Translate (Step 6): tutor/translation.py and the page. No real AI request."""

import pytest
from streamlit.testing.v1 import AppTest

from tutor import daily, db, lessons, llm, mastery, prompts, skills, translation
from tutor.schemas import Exercise, TranslationRawItem

PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "translate.py")

PORTUGUESE_SENTENCES = ["O meu irmão tem trinta anos.", "Está a chover outra vez.",
                        "Temos uma reunião na segunda-feira.", "Ela trabalha num banco.",
                        "Há muitas pessoas no parque."]
ENGLISH_SENTENCES = ["My brother is thirty years old.", "It is raining again.", "We have a meeting on Monday.",
                     "She works in a bank.", "There are many people in the park."]
BATCH_SKILL_IDS = ["to_be", "subject_pronouns", "prepositions_time", "present_simple", "there_is_are"]
TESTED_WORDS = ["is thirty years old", "It is raining", "on Monday", "works", "There are"]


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


def make_batch():
    items = []

    for portuguese, english, tested_words in zip(PORTUGUESE_SENTENCES, ENGLISH_SENTENCES, TESTED_WORDS, strict=True):
        items.append({"portuguese": portuguese, "english": english, "other_translations": [],
                      "tested_words": tested_words})

    return {"items": items}


def make_review(**changes_of_the_first_item):
    reviews = []

    for number in range(1, 6):
        reviews.append({"number": number, "english_back_to_portuguese": "igual", "meaning_problem": "",
                        "english_problem": "", "portuguese_problem": "", "wrong_other_translations": []})

    reviews[0].update(changes_of_the_first_item)

    return {"reviews": reviews}


def make_raw_item(**changes):
    item_fields = make_batch()["items"][0]
    item_fields.update(changes)

    return TranslationRawItem(**item_fields)


def save_one_exercise(database_path):
    exercise = Exercise(section="translate", skill_id="to_be", level="A2", topic="daily life", sub_topic="family",
                        prompt_text="O meu irmão tem trinta anos.", expected_answer="My brother is thirty years old.",
                        accepted_answers=["My brother's thirty."], model="fake", prompt_version="translation_batch@1")

    return db.save_exercise(exercise, database_path), exercise


def make_mistake(mistake_text, correction, skill_id, sentence="My brother has thirty years."):
    return {"sentence": sentence, "mistake_text": mistake_text, "correction": correction,
            "why_wrong": "You wrote these words.", "rule": "Use be for age.", "skill_id": skill_id,
            "error_type": "grammar"}


def make_grade(mistakes=(), meaning_problem=""):
    return {"learner_meaning": "O meu irmão tem trinta anos.", "same_meaning": meaning_problem == "",
            "meaning_problem": meaning_problem,
            "natural_version": "My brother is thirty years old.", "mistakes": list(mistakes)}


def check_answer(database_path, my_answer, submission_id="s1"):
    exercise_id, exercise = save_one_exercise(database_path)

    return translation.check_translation(exercise_id, exercise, my_answer, submission_id, 5.0, database_path)


# ---------- the skills of a batch ----------

def test_every_translation_skill_exists():
    for skill_id in translation.TRANSLATION_SKILL_IDS:
        assert skills.is_valid_skill_id(skill_id)


def test_a_batch_has_five_different_skills_at_or_below_the_level(database_path):
    skill_ids = translation.choose_batch_skills("A2", database_path)

    assert len(set(skill_ids)) == 5

    for skill_id in skill_ids:
        assert skills.get_skill(skill_id)["level"] == "A2"


def test_my_weak_skills_come_first(database_path, monkeypatch):
    monkeypatch.setattr(mastery, "recommend", lambda stats, level: ["spelling", "to_be", "make_do", "much_many"])

    # spelling is not a translation skill, make_do is above A2.
    assert translation.choose_batch_skills("A2", database_path)[:2] == ["to_be", "much_many"]


# ---------- the code checks ----------

@pytest.mark.parametrize("changes, reason", [
    ({}, None),
    ({"portuguese": "Você tem trinta anos."}, "a Brazilian word: você"),
    ({"portuguese": "O meu irmão tem trinta anos"}, "the Portuguese sentence has no end"),
    ({"portuguese": "Tens trinta anos (tu)."}, "it contains ("),
    ({"english": "He is thirty.", "tested_words": "has thirty"}, "the tested words are not in the translation"),
    ({"english": "Thirty.", "tested_words": "Thirty"}, "the translation has 1 words"),
])
def test_the_checks_of_a_new_sentence(changes, reason):
    assert translation.find_item_problem(make_raw_item(**changes), "A2", set()) == reason


def test_the_code_leaves_the_subject_pronoun_out():
    assert translation.remove_subject_pronoun("Tu concordas com a regra?") == "Concordas com a regra?"
    assert translation.remove_subject_pronoun("Eu nunca chego atrasado.") == "Nunca chego atrasado."
    assert translation.remove_subject_pronoun("Ela trabalha num banco.") == "Ela trabalha num banco."


def test_the_other_translations_have_no_repeats():
    raw_item = make_raw_item(other_translations=["My brother's thirty.", "my brother is thirty years old", "",
                                                 "My brother's thirty."])

    assert translation.make_accepted_answers(raw_item) == ["My brother's thirty."]


def test_a_batch_saves_each_sentence_with_its_own_skill(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [make_batch(), make_review()])
    monkeypatch.setattr(translation, "choose_batch_skills", lambda *arguments: BATCH_SKILL_IDS)
    saved_exercises, rejected_items = translation.create_translation_exercises("A2", "daily life", database_path)
    exercise = db.get_exercise(saved_exercises[2][0], database_path)

    assert rejected_items == []
    assert (exercise.skill_id, exercise.section) == ("prepositions_time", "translate")
    assert exercise.prompt_text == PORTUGUESE_SENTENCES[2]
    assert "skill: Prepositions of time" in fake_ask.prompt_texts[0]


def test_the_stock_is_used_first_and_a_busy_ai_matters_only_when_it_is_empty(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_batch(), make_review(), llm.AIUnavailableError("busy")])
    first_id, first_exercise = translation.get_next_exercise("A2", None, database_path)

    assert translation.get_next_exercise("A2", None, database_path)[0] == first_id

    with pytest.raises(llm.AIUnavailableError):
        translation.get_next_exercise("B1", None, database_path)


# ---------- my answer ----------

def test_a_saved_translation_needs_no_request(database_path, monkeypatch):
    fake_ask = install_fake_ask(monkeypatch, [])
    result = check_answer(database_path, "my brother’s thirty")
    attempt = db.get_attempts(None, database_path).iloc[0]

    assert result.state == "correct"
    assert fake_ask.prompt_texts == []
    assert (attempt["skill_id"], attempt["source"], attempt["graded_by"]) == ("to_be", "targeted", "code")


def test_other_words_with_the_same_meaning_are_correct(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_grade()])
    result = check_answer(database_path, "My brother is 30.")
    attempts = db.get_attempts(None, database_path)

    assert result.state == "correct"
    assert list(attempts["verdict"]) == ["correct"]
    assert list(attempts["graded_by"]) == ["ai"]


def test_a_mistake_in_the_tested_skill_is_wrong_and_counts(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_grade([make_mistake("has thirty years", "is thirty years old", "to_be")])])
    result = check_answer(database_path, "My brother has thirty years.")
    attempts = db.get_attempts(None, database_path)

    assert result.state == "wrong"
    assert result.corrected_answer == "My brother is thirty years old."
    assert list(zip(attempts["skill_id"], attempts["source"], attempts["verdict"], strict=True)) == [
        ("to_be", "targeted", "wrong")]
    assert lessons.get_recent_mistakes("to_be", database_path)[0]["your_answer"] == "My brother has thirty years."


def test_a_mistake_in_another_skill_is_almost(database_path, monkeypatch):
    mistake = make_mistake("My brothers", "My brother", "present_simple", "My brothers is thirty years old.")
    install_fake_ask(monkeypatch, [make_grade([mistake])])
    result = check_answer(database_path, "My brothers is thirty years old.")
    attempts = db.get_attempts(None, database_path)

    assert result.state == "almost"
    assert set(zip(attempts["skill_id"], attempts["source"], attempts["verdict"], strict=True)) == {
        ("to_be", "targeted", "correct"), ("present_simple", "detected", "wrong")}


def test_a_comment_about_the_same_meaning_changes_nothing(database_path, monkeypatch):
    grade = make_grade(meaning_problem="You left out years old, but people understand.")
    grade["same_meaning"] = True
    install_fake_ask(monkeypatch, [grade])

    assert check_answer(database_path, "My brother is 30.").state == "correct"


def test_another_meaning_is_wrong_but_says_nothing_about_the_tested_skill(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_grade(meaning_problem="You wrote about a sister, not a brother.")])
    result = check_answer(database_path, "My sister is thirty years old.")
    attempts = db.get_attempts(None, database_path)

    assert result.state == "wrong"
    assert list(zip(attempts["skill_id"], attempts["source"], attempts["error_type"], strict=True)) == [
        ("word_choice", "detected", "vocabulary")]
    # It is still one finished answer of the daily goal.
    assert daily.get_today_numbers(database_path)["answers_today"] == 1


def test_a_second_mistake_of_the_tested_skill_is_only_detected(database_path, monkeypatch):
    mistakes = [make_mistake("has", "is", "to_be"), make_mistake("thirty years", "thirty years old", "to_be")]
    install_fake_ask(monkeypatch, [make_grade(mistakes)])
    check_answer(database_path, "My brother has thirty years.")

    assert sorted(db.get_attempts(None, database_path)["source"]) == ["detected", "targeted"]


def test_a_quote_that_is_not_in_my_answer_is_asked_again(database_path, monkeypatch):
    bad_grade = make_grade([make_mistake("had thirty", "is thirty", "to_be")])
    good_grade = make_grade([make_mistake("has thirty years", "is thirty years old", "to_be")])
    fake_ask = install_fake_ask(monkeypatch, [bad_grade, good_grade])

    assert check_answer(database_path, "My brother has thirty years.").state == "wrong"
    assert "had thirty" in fake_ask.prompt_texts[1]


def test_a_mistake_i_cannot_see_is_never_saved_as_correct(database_path, monkeypatch):
    bad_grade = make_grade([make_mistake("had thirty", "is thirty", "to_be")])
    install_fake_ask(monkeypatch, [bad_grade, bad_grade])

    with pytest.raises(llm.AIInvalidAnswerError):
        check_answer(database_path, "My brother has thirty years.")

    assert len(db.get_attempts(None, database_path)) == 0


@pytest.mark.parametrize("my_answer", ["", " . ", "word " * 100])
def test_an_empty_or_too_long_answer_saves_nothing(database_path, my_answer):
    with pytest.raises(translation.TranslationAnswerError):
        check_answer(database_path, my_answer)

    assert len(db.get_attempts(None, database_path)) == 0


def test_the_grade_prompt_has_the_sentence_and_the_tested_skill(database_path):
    exercise_id, exercise = save_one_exercise(database_path)
    prompt_text, prompt_version = prompts.build_translation_grade_prompt("My brother has 30.", exercise)

    assert "The Portuguese sentence: O meu irmão tem trinta anos." in prompt_text
    assert "The skill this sentence tests: to_be (Verb to be)" in prompt_text
    assert prompt_version.startswith("translation_grade@")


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
    page.button(key="translate_check").click().run()
    assert not page.exception


def test_the_page_shows_mine_corrected_and_the_reason(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_batch(), make_review(),
                                   make_grade([make_mistake("has thirty years", "is thirty years old", "to_be")])])
    monkeypatch.setattr(translation, "choose_batch_skills", lambda *arguments: BATCH_SKILL_IDS)
    page = open_page()

    assert "### O meu irmão tem trinta anos." in get_page_text(page)

    write_and_check(page, "My brother has thirty years.")
    page_text = get_page_text(page)

    assert "**Not quite.**" in page_text
    assert "You wrote: My brother :red[~~has thirty years~~] :green[**is thirty years old**]." in page_text
    assert "Corrected: My brother is thirty years old." in page_text
    # The natural version is the same sentence: not shown twice.
    assert "Natural:" not in page_text
    assert "**Rule:** Use be for age." in page_text

    page.button(key="translate_report_grade").click().run()

    assert list(db.get_problem_reports(database_path)["kind"]) == ["wrong_grade"]

    page.button(key="translate_next").click().run()

    assert "### Está a chover outra vez." in get_page_text(page)


def test_the_natural_version_is_not_shown_when_only_a_capital_letter_differs(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_batch(), make_review()])
    page = open_page()
    write_and_check(page, "my brother is thirty years old")

    assert "**Correct.**" in get_page_text(page)
    assert "Natural:" not in get_page_text(page)


def test_the_page_shows_another_meaning(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_batch(), make_review(),
                                   make_grade(meaning_problem="You wrote about a sister.")])
    page = open_page()
    write_and_check(page, "My sister is thirty years old.")

    assert "**The meaning is different:** You wrote about a sister." in get_page_text(page)
    assert "Natural: My brother is thirty years old." in get_page_text(page)


def test_a_busy_ai_keeps_my_answer_and_a_skipped_sentence_never_comes_back(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_batch(), make_review(), llm.AIUnavailableError("busy")])
    page = open_page()
    write_and_check(page, "My brother has thirty years.")

    assert "The checker is busy" in get_page_text(page)
    assert page.text_input[0].value == "My brother has thirty years."

    page.button(key="translate_skip").click().run()

    assert "### Está a chover outra vez." in get_page_text(page)
    assert len(translation.get_stock("A2", None, database_path)) == 4


def test_a_word_skill_gets_one_reviewed_pair_and_the_others_their_typical_mistake():
    word_trap = skills.get_word_traps("word_choice")[0]

    assert 'Portuguese word: "perder"; right English: "miss"' in prompts.make_translation_task("a bus", "we",
                                                                                               "word_choice", word_trap)
    assert "typical mistake: I have 25 years." in prompts.make_translation_task("family", "we", "to_be", None)
    assert translation.choose_word_trap("to_be") is None
    assert translation.choose_word_trap("make_do") in skills.get_word_traps("make_do")


@pytest.mark.parametrize("field_name", ["meaning_problem", "english_problem", "portuguese_problem"])
def test_the_review_drops_a_bad_item(database_path, monkeypatch, field_name):
    install_fake_ask(monkeypatch, [make_batch(), make_review(**{field_name: "a problem"})])
    saved_exercises, rejected_items = translation.create_translation_exercises("A2", "daily life", database_path)

    assert len(saved_exercises) == 4
    assert rejected_items[0]["reason"] == "review: a problem"


def test_the_review_removes_only_a_wrong_other_translation(database_path, monkeypatch):
    batch = make_batch()
    batch["items"][0]["other_translations"] = ["My brother's thirty.", "My brother has thirty."]
    install_fake_ask(monkeypatch, [batch, make_review(wrong_other_translations=["My brother has thirty."])])
    saved_exercises, rejected_items = translation.create_translation_exercises("A2", "daily life", database_path)

    assert saved_exercises[0][1].accepted_answers == ["My brother's thirty."]


def test_nothing_is_saved_without_a_review(database_path, monkeypatch):
    install_fake_ask(monkeypatch, [make_batch(), llm.AIUnavailableError("busy")])

    with pytest.raises(llm.AIUnavailableError):
        translation.create_translation_exercises("A2", "daily life", database_path)

    assert translation.get_stock("A2", None, database_path) == []
