"""Tests for tutor/lessons.py and the Learn page (Step 3, Part 3)."""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from tutor import card_view, db, lessons, mastery, practice_view, rule_cards, skills
from tutor.schemas import Attempt, Exercise, ProblemReport

LEARN_PAGE_PATH = str(Path(__file__).parent.parent / "pages" / "learn.py")
NOW = datetime.now(timezone.utc)


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", temporary_database_path)

    return temporary_database_path


def save_answer(database_path, skill_id, verdict, minutes_ago, your_answer="is", mistake_text=None, correction=None,
                source="targeted", error_type=None, submission_id=None):
    exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2",
                        prompt_text="Sentence " + str(minutes_ago) + " ___ here.", expected_answer="am")
    exercise_id = db.save_exercise(exercise, database_path)

    if submission_id is None:
        submission_id = db.new_submission_id()

    if error_type is None and verdict != "correct":
        error_type = "grammar"

    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id=skill_id,
                      source=source, your_answer=your_answer, verdict=verdict, error_type=error_type,
                      mistake_text=mistake_text, correction=correction, try_number=1,
                      first_submission_id=submission_id, graded_by="code",
                      created_at=NOW - timedelta(minutes=minutes_ago))
    db.save_attempt(attempt, database_path)

    return exercise_id, submission_id


def make_stats(stats_rows):
    return pd.DataFrame(stats_rows, columns=mastery.STATS_COLUMNS)


# ---------- the skill list ----------

def test_the_overview_has_every_learning_skill_in_the_category_order():
    overview = lessons.build_skill_overview(make_stats([]))
    skill_ids = []
    categories = []

    for category, category_entries in overview:
        categories.append(category)

        for entry in category_entries:
            skill_ids.append(entry["skill_id"])
            assert entry["status"] == "new"
            assert entry["answers"] == 0

    learning_skill_ids = []

    for skill in skills.get_learning_skills():
        learning_skill_ids.append(skill["id"])

    assert sorted(skill_ids) == sorted(learning_skill_ids)
    assert "general" not in categories
    categories_in_the_skills_order = []

    for category in skills.CATEGORIES:
        if category in categories:
            categories_in_the_skills_order.append(category)

    assert categories == categories_in_the_skills_order


def test_weak_skills_come_first_in_their_category():
    stats = make_stats([
        {"skill_id": "present_simple", "answers": 10, "score": 0.9, "status": "strong", "last_answer": NOW,
         "warning": False},
        {"skill_id": "past_simple", "answers": 10, "score": 0.3, "status": "weak", "last_answer": NOW,
         "warning": False},
    ])
    overview = dict(lessons.build_skill_overview(stats))
    verb_entries = overview["verbs"]

    assert verb_entries[0]["skill_id"] == "past_simple"
    assert verb_entries[-1]["skill_id"] == "present_simple"


@pytest.mark.parametrize("status, score, answers, text", [
    ("new", None, 0, "not practised yet"),
    ("new", 1.0, 1, "1 answer so far"),
    ("new", 1.0, 3, "3 answers so far"),
    ("weak", 0.4, 10, "needs work · 4 of 10 right"),
    ("learning", 0.75, 6, "learning · 4.5 of 6 right"),
    ("strong", 0.95, 14, "strong · 9.5 of 10 right"),
])
def test_describe_status(status, score, answers, text):
    assert lessons.describe_status(status, score, answers) == text


def test_describe_status_long():
    assert lessons.describe_status_long("weak", 0.4, 10) == "needs work · 4 of your last 10 answers were right"
    assert lessons.describe_status_long("new", 1.0, 3) == "3 answers so far"


# ---------- my last mistakes ----------

def test_the_last_mistakes_newest_first_at_most_5(database_path):
    for minutes_ago in [70, 60, 50, 40, 30, 20]:
        save_answer(database_path, "to_be", "wrong", minutes_ago, mistake_text="I is " + str(minutes_ago),
                    correction="I am")

    save_answer(database_path, "to_be", "correct", 5, your_answer="am")
    recent_mistakes = lessons.get_recent_mistakes("to_be", database_path)

    assert len(recent_mistakes) == 5
    assert recent_mistakes[0]["mistake_text"] == "I is 20"
    assert recent_mistakes[0]["correction"] == "I am"
    assert recent_mistakes[0]["sentence"] == "Sentence 20 ___ here."


def test_the_last_mistakes_show_one_line_per_sentence_the_first_try(database_path):
    # Browser test, 2026-12-19: three wrong tries on one sentence were three lines. Now one: the first try counts.
    exercise_id, first_submission = save_answer(database_path, "to_be", "wrong", 30, your_answer="is",
                                                mistake_text="I is", correction="I am")

    for try_number, your_answer in [(2, "are"), (3, "be")]:
        attempt = Attempt(submission_id=db.new_submission_id(), exercise_id=exercise_id, section="practice",
                          skill_id="to_be", source="targeted", your_answer=your_answer, verdict="wrong",
                          error_type="grammar", mistake_text="I " + your_answer, correction="I am",
                          try_number=try_number, first_submission_id=first_submission, graded_by="code",
                          created_at=NOW - timedelta(minutes=30 - try_number))
        db.save_attempt(attempt, database_path)

    save_answer(database_path, "to_be", "wrong", 10, mistake_text="they is", correction="they are")

    recent_mistakes = lessons.get_recent_mistakes("to_be", database_path)

    assert [mistake["mistake_text"] for mistake in recent_mistakes] == ["they is", "I is"]


def test_the_last_mistakes_leave_out_reported_answers_and_naturalness(database_path):
    bad_exercise_id, bad_submission = save_answer(database_path, "to_be", "wrong", 40)
    wrong_grade_exercise_id, wrong_grade_submission = save_answer(database_path, "to_be", "wrong", 30)
    save_answer(database_path, "to_be", "correct", 20, source="detected", error_type="naturalness")
    save_answer(database_path, "to_be", "partial", 10, your_answer="be", mistake_text=None)
    db.save_problem_report(ProblemReport(exercise_id=bad_exercise_id, submission_id="skip", kind="bad_sentence"),
                           database_path)
    db.save_problem_report(ProblemReport(exercise_id=wrong_grade_exercise_id, submission_id=wrong_grade_submission,
                                         kind="wrong_grade"), database_path)

    recent_mistakes = lessons.get_recent_mistakes("to_be", database_path)

    assert len(recent_mistakes) == 1
    # No mistake_text saved: my answer is shown instead; no correction: an empty text.
    assert recent_mistakes[0]["mistake_text"] == "be"
    assert recent_mistakes[0]["correction"] == ""


def test_a_detected_mistake_is_a_mistake_of_its_own_skill(database_path):
    save_answer(database_path, "spelling", "wrong", 10, source="detected", error_type="spelling",
                mistake_text="finised", correction="finished")

    assert lessons.get_recent_mistakes("spelling", database_path)[0]["mistake_text"] == "finised"
    assert lessons.get_recent_mistakes("to_be", database_path) == []


# ---------- the lesson mode ----------

def make_lesson_title(lesson):
    return practice_view.make_choices_title("gap", "A2", lesson["skill_id"], None, lesson)


def test_a_lesson_counts_5_sentences():
    lesson = lessons.start_lesson("to_be", "new")

    # The counter is in the page's title (practice_view.make_choices_title); lessons.make_progress_text() was a
    # second copy, removed on 2026-12-07 (code health D4 / E1).
    assert make_lesson_title(lesson).endswith("sentence 1 of 5")

    for sentence_number in range(4):
        lessons.count_finished_sentence(lesson)

    assert make_lesson_title(lesson).endswith("sentence 5 of 5")
    assert not lessons.lesson_is_complete(lesson)

    lessons.count_finished_sentence(lesson)

    assert lessons.lesson_is_complete(lesson)
    assert make_lesson_title(lesson).endswith("sentence 5 of 5")


@pytest.mark.parametrize("current_level, skill_id, level", [
    (None, "to_be", "A2"), ("B1", "to_be", "B1"), ("A2", "present_perfect", "B1"),
])
def test_the_practice_level_is_high_enough_for_the_skill(current_level, skill_id, level):
    assert lessons.choose_practice_level(current_level, skill_id) == level


def test_only_fill_the_gap_skills_can_be_practised():
    assert lessons.can_practise("to_be")
    assert not lessons.can_practise("capitalization")


def test_the_lesson_summary(database_path):
    lesson = lessons.start_lesson("to_be", "new")

    assert lessons.make_lesson_summary(lesson, database_path) == \
        "Verb to be: not practised yet."

    for minutes_ago in [50, 40, 30, 20, 10]:
        save_answer(database_path, "to_be", "wrong", minutes_ago)

    assert lessons.make_lesson_summary(lesson, database_path) == \
        "Verb to be: not practised yet → needs work · 0 of your last 5 answers were right."

    # No change during the lesson: the status alone.
    same_status_lesson = lessons.start_lesson("to_be", "weak")

    assert lessons.make_lesson_summary(same_status_lesson, database_path) == \
        "Verb to be: needs work · 0 of your last 5 answers were right."


# ---------- lesson events ----------

def test_a_lesson_event_needs_a_real_skill(database_path):
    db.save_lesson_event("to_be", database_path)

    assert db.count_lesson_events("to_be", database_path) == 1

    with pytest.raises(ValueError):
        db.save_lesson_event("not_a_skill", database_path)


# ---------- the Learn page ----------

def open_learn_page(skill_id=None, language=None):
    page = AppTest.from_file(LEARN_PAGE_PATH, default_timeout=15)

    if skill_id is not None:
        page.session_state["learn_skill_id"] = skill_id

    if language is not None:
        page.session_state["chosen_explanation_language"] = language

    page.run()

    return page


def get_all_markdown(page):
    markdown_texts = []

    for markdown_element in page.markdown:
        markdown_texts.append(markdown_element.value)

    return " ".join(markdown_texts)


def test_the_learn_page_lists_the_skills_by_category(database_path):
    page = open_learn_page()

    assert len(page.exception) == 0
    assert page.subheader[0].value == "Study first"
    assert len(page.expander) == len(lessons.build_skill_overview(make_stats([])))
    assert page.expander[0].label == "Verbs · not practised yet"


def test_a_lesson_shows_the_card_my_mistakes_and_saves_one_event(database_path):
    save_answer(database_path, "to_be", "wrong", 10, mistake_text="I is", correction="I am")
    page = open_learn_page("to_be")
    page.run()

    markdown_text = get_all_markdown(page)

    assert len(page.exception) == 0
    assert page.header[0].value == "Verb to be"
    assert ":blue-badge[A2] needs work" not in markdown_text
    assert rule_cards.RULE_CARDS["to_be"]["en"]["what"][:30] in markdown_text.replace("\\", "").replace("**", "")
    # The sentence of this fake mistake does not contain "I is": the wrong part → the right part.
    assert ":red[~~I is~~] → :green[**I am**]" in markdown_text
    assert page.button(key="learn_practise").label == "Practise 5 sentences"
    # Two runs of the same lesson: one event.
    assert db.count_lesson_events("to_be", database_path) == 1


def test_the_card_follows_the_chosen_language(database_path):
    page = open_learn_page("to_be", "Portuguese")

    page_text = get_all_markdown(page).replace("\\", "").replace("**", "")

    assert rule_cards.RULE_CARDS["to_be"]["pt"]["what"][:30] in page_text


def test_capitalization_has_no_practise_button(database_path):
    page = open_learn_page("capitalization")

    assert len(page.exception) == 0
    button_keys = []

    for button in page.button:
        button_keys.append(button.key)

    assert "learn_practise" not in button_keys


def test_the_language_is_a_choice_of_two(database_path):
    page = open_learn_page("to_be")

    assert page.segmented_control(key="learn_explanation_language").options == ["English", "Portuguese"]
    assert page.segmented_control(key="learn_explanation_language").value == "English"


# ---------- Step 3b part c: the words and marks of Learn ----------

def make_entries(statuses):
    entries = []

    for status in statuses:
        entries.append({"status": status})

    return entries


@pytest.mark.parametrize("statuses, summary", [
    (["new", "new"], "not practised yet"),
    (["weak", "new"], "1 needs work"),
    (["weak", "weak", "learning", "strong"], "2 need work · 1 learning · 1 strong"),
    (["strong", "new"], "1 strong"),
])
def test_the_category_summary(statuses, summary):
    assert lessons.make_category_summary(make_entries(statuses)) == summary


def test_a_category_with_a_started_skill_is_not_called_not_practised():
    # Browser test, 2026-12-19: "not practised yet" on the category, "1 answer so far" on a skill inside.
    entries = [{"status": "new", "answers": 1}, {"status": "new", "answers": 0}]

    assert lessons.make_category_summary(entries) == "1 started"

    entries.append({"status": "weak", "answers": 6})
    entries.append({"status": "new", "answers": 3})

    assert lessons.make_category_summary(entries) == "1 needs work · 2 started"


def test_a_mistake_is_shown_in_the_result_marks():
    mistake = {"sentence": "I ___ (be) tired.", "your_answer": "is", "mistake_text": "is", "correction": "am"}

    assert lessons.make_mistake_markdown(mistake) == "I :red[~~is~~] :green[**am**] tired."


def test_a_mistake_with_no_correction_is_only_red():
    mistake = {"sentence": "I ___ (be) tired.", "your_answer": "is", "mistake_text": "is", "correction": ""}

    assert lessons.make_mistake_markdown(mistake) == ":red[~~is~~]"


@pytest.mark.parametrize("answered_at, text", [
    (datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc), "today"),
    (datetime(2026, 12, 3, 22, 0, tzinfo=timezone.utc), "yesterday"),
    (datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc), "5 days ago"),
])
def test_days_ago(answered_at, text):
    assert lessons.make_days_ago_text(answered_at, datetime(2026, 12, 4, 18, 0, tzinfo=timezone.utc)) == text


# ---------- the card layout (tutor/card_view.py) ----------

def test_a_card_mistake_uses_the_result_marks():
    assert card_view.make_mistake_lines("I have 25 years. → I am 25 years old.") == \
        ["I :red[~~have~~] :green[**am**] 25 :red[~~years.~~] :green[**years old.**]"]


def test_a_card_with_two_mistakes_gives_two_lines():
    mistake_lines = card_view.make_mistake_lines("Turn off it. → Turn it off. · I go. → I went.")

    assert len(mistake_lines) == 2
    assert mistake_lines[1] == "I :red[~~go.~~] :green[**went.**]"


def test_a_mistake_that_changes_too_much_is_wrong_then_right():
    assert card_view.make_mistake_line("on monday i speak english. → On Monday I speak English.") == \
        ":red[~~on monday i speak english.~~] → :green[**On Monday I speak English.**]"


def test_every_real_card_has_five_sections_in_order():
    for skill_id, card in rule_cards.RULE_CARDS.items():
        english_sections = card_view.make_card_sections(card["en"], "English", skill_id)
        portuguese_sections = card_view.make_card_sections(card["pt"], "Portuguese", skill_id)

        english_headings = []

        for heading, section_lines in english_sections:
            english_headings.append(heading)
            assert len(section_lines) > 0

        assert english_headings == ["WHAT IT IS", "WHEN", "EXAMPLES", "PORTUGUESE", "TYPICAL MISTAKE"]
        assert portuguese_sections[0][0] == "O QUE É"


def test_a_twin_skill_lesson_sorts_8_sentences_and_saves_study_rows(database_path):
    # Sort the sentences (my decision (b) of 2026-12-07): saved as "study" rows, never scored.
    page = open_learn_page("much_many")
    sorting_expanders = []

    for expander in page.expander:
        if expander.label.startswith("Sort the sentences"):
            sorting_expanders.append(expander)

    assert len(page.exception) == 0
    assert sorting_expanders[0].label == "Sort the sentences: much or many"
    assert len(page.radio) == 8

    for radio in page.radio:
        radio.set_value("much")

    for button in page.button:
        if button.label == "Check":
            button.click()

    page.run()

    attempts = db.get_attempts(None, database_path)

    assert len(page.exception) == 0
    assert len(attempts) == 8
    assert set(attempts["source"]) == {"study"}
    assert "of 8 right." in get_all_markdown(page)


def test_a_skill_with_no_twin_has_no_sort_box(database_path):
    page = open_learn_page("to_be")

    for expander in page.expander:
        assert not expander.label.startswith("Sort the sentences")


def test_a_modals_lesson_matches_10_sentences_to_rules_and_saves_study_rows(database_path):
    # Match each sentence to its rule (PLAN.md Step 3): saved as "study" rows, never scored.
    page = open_learn_page("modals_obligation")
    matching_labels = []

    for expander in page.expander:
        if expander.label.startswith("Match each sentence"):
            matching_labels.append(expander.label)

    matching_selectboxes = []

    for selectbox in page.selectbox:
        if selectbox.key is not None and selectbox.key.startswith("matching_"):
            matching_selectboxes.append(selectbox)

    assert len(page.exception) == 0
    assert matching_labels == ["Match each sentence to its rule: must, have to and can't"]
    assert len(matching_selectboxes) == 10

    for selectbox in matching_selectboxes:
        selectbox.set_value("necessary")

    for button in page.button:
        if button.label == "Check":
            button.click()

    page.run()

    attempts = db.get_attempts(None, database_path)

    assert len(page.exception) == 0
    assert len(attempts) == 10
    assert set(attempts["source"]) == {"study"}
    assert (attempts["verdict"] == "correct").sum() == 2
