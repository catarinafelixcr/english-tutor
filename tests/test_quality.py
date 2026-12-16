"""Tests for tutor/quality.py (strategy d): a skill with too many bad sentences stops creating new ones."""

import pandas as pd
import pytest

from tutor import db, exercises, prompts, quality
from tutor.schemas import Exercise, ProblemReport

CURRENT_VERSION = prompts.get_gap_exercise_batch_prompt_version()


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "tutor.db"
    db.init_db(path)

    return path


def save_exercises(database_path, skill_id, count, bad_count, prompt_version=CURRENT_VERSION):
    # count exercises of one skill; the first bad_count are reported as bad sentences. Returns their ids.
    exercise_ids = []

    for number in range(count):
        exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2",
                            topic="travel", prompt_text=skill_id + " sentence " + str(number) + " ___.",
                            expected_answer="is", hint="a hint", prompt_version=prompt_version)
        exercise_id = db.save_exercise(exercise, database_path)
        exercise_ids.append(exercise_id)

        if number < bad_count:
            report = ProblemReport(exercise_id=exercise_id, submission_id=db.new_submission_id(),
                                   kind="bad_sentence")
            db.save_problem_report(report, database_path)

    return exercise_ids


# ---------- the rule: at least 3 bad AND above 30%, no minimum number of exercises ----------

@pytest.mark.parametrize("exercise_count, bad_count, paused", [
    (5, 5, True),      # today's possessive_pronouns and adjective_position: 100%
    (4, 4, True),      # today's subject_pronouns
    (3, 3, True),      # the smallest pause: 3 of 3
    (8, 3, True),      # 37.5%
    (5, 2, False),     # 40%, but only 2 bad: can be bad luck (irregular_verbs, much_many today)
    (10, 3, False),    # exactly 30%: not ABOVE 30%
    (9, 3, True),      # 33%
    (20, 5, False),    # 25%
])
def test_pause_rule(exercise_count, bad_count, paused):
    assert quality.is_paused(exercise_count, bad_count) is paused


def same_version(prompt_version):
    # A version_for_skill function that gives the same version to every skill.
    def version_for_skill(skill_id):
        return prompt_version

    return version_for_skill


def make_quality_table(rows):
    return pd.DataFrame(rows, columns=["id", "skill_id", "prompt_version", "created_at", "is_bad"])


def test_only_the_current_prompt_version_counts():
    rows = []

    for number in range(3):
        rows.append([number, "there_is_are", "old@111111", "2026-12-03T10:00:00+00:00", 1])

    rows.append([100, "there_is_are", "new@222222", "2026-12-04T10:00:00+00:00", 0])

    skill_table = quality.compute_skill_quality(make_quality_table(rows), same_version("new@222222"), {})

    assert list(skill_table["skill_id"]) == ["there_is_are"]
    assert skill_table.loc[0, "exercises"] == 1
    assert bool(skill_table.loc[0, "paused"]) is False


def test_a_checked_date_starts_the_skill_from_zero():
    rows = []

    for number in range(8):
        rows.append([number, "there_is_are", "v@1", "2026-12-03T10:00:00+00:00", 1])

    paused_before = quality.compute_skill_quality(make_quality_table(rows), same_version("v@1"), {})
    paused_after = quality.compute_skill_quality(make_quality_table(rows), same_version("v@1"),
                                                {"there_is_are": "2026-12-04"})

    assert bool(paused_before.loc[0, "paused"]) is True
    assert len(paused_after) == 0


def test_worst_skill_first():
    rows = [[1, "there_is_are", "v@1", "2026-12-03", 0], [2, "much_many", "v@1", "2026-12-03", 1]]

    skill_table = quality.compute_skill_quality(make_quality_table(rows), same_version("v@1"), {})

    assert list(skill_table["skill_id"]) == ["much_many", "there_is_are"]


def test_a_framed_skill_counts_only_its_own_new_version():
    # 2026-12-03: frames give a skill a new version. Its 5 old bad exercises stop counting (a fresh start for the
    # new prompt), while there_is_are keeps the common version. (much_many since 2026-12-07: the other framed skills use
    # the fixed bank now.)
    rows = []

    for number in range(5):
        rows.append([number, "much_many", prompts.get_gap_exercise_batch_prompt_version(), "2026-12-03", 1])

    rows.append([10, "there_is_are", prompts.get_gap_exercise_batch_prompt_version(), "2026-12-03", 0])

    skill_table = quality.compute_skill_quality(make_quality_table(rows), prompts.get_gap_exercise_batch_prompt_version,
                                                {})

    assert list(skill_table["skill_id"]) == ["there_is_are"]


# ---------- with a real (temporary) database ----------

def test_a_skill_with_3_bad_of_8_is_paused(database_path, monkeypatch):
    monkeypatch.setattr(quality, "MANUALLY_PAUSED_SKILLS", {})
    save_exercises(database_path, "there_is_are", 8, 3)
    save_exercises(database_path, "much_many", 8, 2)

    assert quality.find_paused_skill_ids(database_path) == ["there_is_are"]


def test_bad_sentences_of_an_old_prompt_do_not_pause(database_path, monkeypatch):
    monkeypatch.setattr(quality, "MANUALLY_PAUSED_SKILLS", {})
    save_exercises(database_path, "there_is_are", 8, 8, "gap_exercise_batch@oldold")

    assert quality.find_paused_skill_ids(database_path) == []


def test_the_pause_message_has_the_numbers(database_path):
    save_exercises(database_path, "there_is_are", 8, 3)

    message = quality.describe_pause("there_is_are", database_path)

    assert "there_is_are" in message
    assert "3 of its 8" in message


# ---------- skills paused by hand (2026-12-04) ----------

def test_no_skill_is_paused_by_hand_now():
    # 2026-12-04: the two framed skills still bad left the list; they use the fixed bank, not Gemini.
    assert quality.MANUALLY_PAUSED_SKILLS == {}


def test_a_skill_paused_by_hand_stays_paused_with_no_exercise_at_all(database_path, monkeypatch):
    # The new prompt version of a framed skill counts no exercise yet: without the list it would be un-paused.
    monkeypatch.setattr(quality, "MANUALLY_PAUSED_SKILLS", {"there_is_are": "a reason"})

    assert "there_is_are" in quality.find_paused_skill_ids(database_path)


def test_a_skill_paused_by_hand_is_listed_once_and_shows_its_reason(database_path, monkeypatch):
    monkeypatch.setattr(quality, "MANUALLY_PAUSED_SKILLS", {"there_is_are": "a reason"})
    save_exercises(database_path, "there_is_are", 8, 3)

    assert quality.find_paused_skill_ids(database_path) == ["there_is_are"]
    pause_text = "New sentences for there_is_are are paused: a reason. Choose another skill."
    assert quality.describe_pause("there_is_are", database_path) == pause_text


def test_refill_of_a_skill_paused_by_hand_spends_no_request(database_path, monkeypatch):
    monkeypatch.setattr(exercises, "create_gap_exercises", fail_if_called)
    monkeypatch.setattr(quality, "MANUALLY_PAUSED_SKILLS", {"there_is_are": "its sentences are bad"})

    with pytest.raises(quality.SkillPausedError, match="its sentences are bad"):
        exercises.refill_stock("there_is_are", "A2", "travel", True, database_path)


def test_refill_of_a_fixed_bank_skill_spends_no_request(database_path, monkeypatch):
    monkeypatch.setattr(exercises, "create_gap_exercises", fail_if_called)

    with pytest.raises(quality.SkillPausedError, match="fixed bank"):
        exercises.refill_stock("possessive_pronouns", "A2", "travel", True, database_path)


# ---------- the stock never asks the AI for a paused skill ----------

def fail_if_called(*arguments):
    raise AssertionError("no batch may be created for a paused skill")


def test_refill_of_a_paused_skill_raises_and_spends_no_request(database_path, monkeypatch):
    monkeypatch.setattr(exercises, "create_gap_exercises", fail_if_called)
    save_exercises(database_path, "there_is_are", 8, 3)

    with pytest.raises(quality.SkillPausedError, match="paused"):
        exercises.refill_stock("there_is_are", "A2", "travel", True, database_path)


def test_a_paused_skill_with_saved_sentences_still_gives_one_with_a_notice(database_path, monkeypatch):
    monkeypatch.setattr(exercises, "create_gap_exercises", fail_if_called)
    exercise_ids = save_exercises(database_path, "there_is_are", 9, 3)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", "there_is_are", None, database_path)

    # The 3 reported ones left the stock. 6 saved sentences remain (3 or more), so no refill is even tried.
    assert exercise_id in exercise_ids[3:]
    assert notice == ""


def test_a_paused_skill_with_a_small_stock_shows_the_pause_as_a_notice(database_path, monkeypatch):
    monkeypatch.setattr(exercises, "create_gap_exercises", fail_if_called)
    exercise_ids = save_exercises(database_path, "there_is_are", 8, 7)

    exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", "there_is_are", None, database_path)

    assert exercise_id == exercise_ids[7]
    assert "paused" in notice


def test_a_paused_skill_with_an_empty_stock_raises(database_path, monkeypatch):
    monkeypatch.setattr(exercises, "create_gap_exercises", fail_if_called)
    save_exercises(database_path, "there_is_are", 8, 8)

    with pytest.raises(quality.SkillPausedError):
        exercises.get_next_gap_exercise("A2", "there_is_are", None, database_path)


def test_any_skill_never_chooses_a_paused_one():
    for attempt_number in range(200):
        chosen_skill = exercises.choose_random_skill("A2", ["there_is_are", "much_many"])

        assert chosen_skill["id"] not in ["there_is_are", "much_many"]


def test_every_skill_paused_raises():
    every_a2_skill_id = []

    for skill in exercises.skills.get_fill_the_gap_skills_up_to_level("A2"):
        every_a2_skill_id.append(skill["id"])

    with pytest.raises(quality.SkillPausedError):
        exercises.choose_random_skill("A2", every_a2_skill_id)
