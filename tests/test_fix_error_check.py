"""Tests for tutor/fix_error_check.py: unconfirmed traps checked by a blind fixer, with a FAKE llm.ask()."""

import pytest

from tutor import db, fix_error, fix_error_check, llm
from tutor.schemas import Exercise, ProblemReport


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def make_gap_exercise(prompt_text="She ___ (go) to work by bus.", expected_answer="goes", trap="go",
                      skill_id="present_simple", accepted_answers=(), trap_confirmed=False):
    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2", prompt_text=prompt_text,
                    expected_answer=expected_answer, accepted_answers=list(accepted_answers), trap=trap,
                    trap_why="She needs -s: she goes.", trap_confirmed=trap_confirmed, model="gemini-test",
                    prompt_version="gap_batch@test")


class FakeFixer:
    """Answers each numbered sentence with the planned corrections (by number). Counts the requests."""

    def __init__(self, corrections_by_number, error=None):
        self.corrections_by_number = corrections_by_number
        self.error = error
        self.prompts = []

    def __call__(self, prompt_text, prompt_version, schema, task, budget=None):
        self.prompts.append(prompt_text)

        if self.error is not None:
            raise self.error

        answers = []

        for number in sorted(self.corrections_by_number):
            answers.append({"number": number, "natural_answers": self.corrections_by_number[number]})

        return schema.model_validate({"answers": answers}), "gemini-test"


def count_checked_copies(database_path):
    query = "SELECT COUNT(*) FROM exercises WHERE exercise_type = 'fix_error' AND model = ? AND trap_confirmed = 1"

    with db.connect(database_path) as connection:
        return connection.execute(query, (fix_error_check.CHECKED_MODEL,)).fetchone()[0]


def test_only_the_right_correction_keeps_the_sentence():
    exercise = make_gap_exercise()

    assert fix_error_check.judge_corrections(exercise, ["She goes to work by bus."]) == ""
    assert fix_error_check.judge_corrections(exercise, ["she goes to work by bus"]) == ""


def test_an_accepted_answer_is_also_a_right_correction():
    exercise = make_gap_exercise(prompt_text="I ___ (see) him yesterday.", expected_answer="saw", trap="have seen",
                                 accepted_answers=["did see"])

    assert fix_error_check.judge_corrections(exercise, ["I saw him yesterday.", "I did see him yesterday."]) == ""


def test_a_second_correction_drops_the_sentence():
    exercise = make_gap_exercise()
    reason = fix_error_check.judge_corrections(exercise, ["She goes to work by bus.", "She went to work by bus."])

    assert "another correction" in reason


def test_a_wrong_sentence_found_correct_is_dropped():
    exercise = make_gap_exercise()
    reason = fix_error_check.judge_corrections(exercise, ["She go to work by bus."])

    assert "correct" in reason


def test_the_fixer_sees_only_the_wrong_sentences(monkeypatch):
    fake_fixer = FakeFixer({1: ["She goes to work by bus."]})
    monkeypatch.setattr(llm, "ask", fake_fixer)

    fix_error_check.ask_fixer([make_gap_exercise()])

    assert "She go to work by bus." in fake_fixer.prompts[0]
    assert "goes" not in fake_fixer.prompts[0]
    assert "She needs" not in fake_fixer.prompts[0]


def test_kept_sentences_are_saved_with_a_confirmed_trap_and_dropped_ones_never_come_back(database_path, monkeypatch):
    good_exercise = make_gap_exercise()
    bad_exercise = make_gap_exercise(prompt_text="He ___ (like) tea.", expected_answer="likes", trap="like")
    db.save_exercise(good_exercise, database_path)
    db.save_exercise(bad_exercise, database_path)
    sources = fix_error_check.get_unchecked_sources(database_path)
    monkeypatch.setattr(llm, "ask", FakeFixer({1: ["She goes to work by bus."], 2: ["He liked tea."]}))

    kept_exercises, dropped_exercises = fix_error_check.check_one_batch(sources, database_path)

    assert len(kept_exercises) == 1
    assert len(dropped_exercises) == 1
    assert count_checked_copies(database_path) == 1
    assert fix_error_check.get_unchecked_sources(database_path) == []


def test_a_kept_copy_is_a_fix_error_exercise_for_practice(database_path, monkeypatch):
    db.save_exercise(make_gap_exercise(), database_path)
    sources = fix_error_check.get_unchecked_sources(database_path)
    monkeypatch.setattr(llm, "ask", FakeFixer({1: ["She goes to work by bus."]}))
    fix_error_check.check_one_batch(sources, database_path)

    exercise_id, exercise = fix_error.get_next_fix_error_exercise("A2", "present_simple", database_path)

    assert exercise.model == fix_error_check.CHECKED_MODEL
    assert fix_error.make_wrong_sentence(exercise) == "She go to work by bus."


def test_a_fixer_error_saves_nothing(database_path, monkeypatch):
    db.save_exercise(make_gap_exercise(), database_path)
    sources = fix_error_check.get_unchecked_sources(database_path)
    monkeypatch.setattr(llm, "ask", FakeFixer({}, error=llm.AIUnavailableError("busy")))

    with pytest.raises(llm.AIUnavailableError):
        fix_error_check.check_one_batch(sources, database_path)

    assert count_checked_copies(database_path) == 0
    assert len(fix_error_check.get_unchecked_sources(database_path)) == 1


def test_confirmed_reported_and_trapless_exercises_are_not_sources(database_path):
    db.save_exercise(make_gap_exercise(trap_confirmed=True), database_path)
    db.save_exercise(make_gap_exercise(prompt_text="He ___ (like) tea.", expected_answer="likes", trap=""),
                     database_path)
    reported_id = db.save_exercise(make_gap_exercise(prompt_text="It ___ (rain) a lot.", expected_answer="rains",
                                                     trap="rain"), database_path)
    db.save_problem_report(ProblemReport(exercise_id=reported_id, submission_id="reserved-1", kind="bad_sentence",
                                         your_answer=""), database_path)

    assert fix_error_check.get_unchecked_sources(database_path) == []


def test_the_dropped_file_lives_next_to_the_database(tmp_path):
    dropped_file_path = fix_error_check.get_dropped_file_path(tmp_path / "experiment.db")

    assert dropped_file_path == tmp_path / "experiment.fix_error_dropped.jsonl"


def test_apply_saves_only_kept_sentences_labelled_good(database_path, tmp_path):
    from scripts import fix_error_check_experiment

    db.save_exercise(make_gap_exercise(), database_path)
    db.save_exercise(make_gap_exercise(prompt_text="He ___ (like) tea.", expected_answer="likes", trap="like"),
                     database_path)
    db.save_exercise(make_gap_exercise(prompt_text="It ___ (rain) a lot.", expected_answer="rains", trap="rain"),
                     database_path)
    results_path = tmp_path / "results.csv"
    results_path.write_text("arm,skill_id,sentence,hand_verdict,hand_reason\n"
                            "kept,present_simple,She go to work by bus.,good,ok\n"
                            "kept,present_simple,He like tea.,bad,two fixes\n"
                            "dropped,present_simple,It rain a lot.,good,ok\n", encoding="utf-8")

    saved_count, dropped_count = fix_error_check_experiment.apply_labels(results_path, database_path)

    assert (saved_count, dropped_count) == (1, 2)
    assert count_checked_copies(database_path) == 1
    assert fix_error_check.get_unchecked_sources(database_path) == []
