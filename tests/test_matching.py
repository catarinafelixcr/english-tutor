"""Tests for tutor/matching.py: match each sentence to its rule (a study activity, never scored)."""

import random

import pytest

from tutor import db, mastery, matching, skills


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


def test_every_rule_has_a_real_skill_and_enough_sentences():
    for group_id, group in matching.MATCHING_GROUPS.items():
        labels = matching.get_rule_labels(group_id)

        assert len(labels) == len(set(labels)), group_id

        for rule in group["rules"]:
            assert skills.get_skill(rule["skill_id"]) is not None
            assert len(rule["sentences"]) >= matching.SENTENCES_PER_RULE
            assert rule["why"].strip() != ""


def test_no_sentence_is_in_two_rules():
    all_sentences = []

    for group in matching.MATCHING_GROUPS.values():
        for rule in group["rules"]:
            all_sentences.extend(rule["sentences"])

    assert len(all_sentences) == len(set(all_sentences))


def test_every_lesson_skill_points_to_a_group_that_has_its_rule():
    for skill_id, group_id in matching.GROUP_BY_LESSON_SKILL.items():
        group_skill_ids = []

        for rule in matching.MATCHING_GROUPS[group_id]["rules"]:
            group_skill_ids.append(rule["skill_id"])

        assert skill_id in group_skill_ids

    assert matching.find_group_for_skill("to_be") is None


def test_a_round_has_the_same_number_of_sentences_for_every_rule():
    items = matching.choose_items("tenses", random.Random(1))
    rule_count = len(matching.MATCHING_GROUPS["tenses"]["rules"])

    assert len(items) == rule_count * matching.SENTENCES_PER_RULE
    assert len(set(items)) == len(items)

    for rule_index in range(rule_count):
        sentences_of_rule = [item for item in items if item[0] == rule_index]
        assert len(sentences_of_rule) == matching.SENTENCES_PER_RULE


def test_check_matching_marks_right_and_wrong():
    items = [(2, 0), (0, 0)]
    results = matching.check_matching("tenses", items, ["finished past time", "happening now"])

    assert results[0]["is_right"]
    assert not results[1]["is_right"]
    assert results[1]["right_label"] == "habit or fact"


def test_answers_are_saved_as_study_rows_that_never_count(database_path):
    items = [(2, 0), (0, 0)]
    results = matching.check_matching("tenses", items, ["finished past time", "happening now"])

    matching.save_matching_answers("tenses", results, database_path)
    matching.save_matching_answers("tenses", results, database_path)

    attempts = db.get_attempts(None, database_path)
    assert len(attempts) == 4
    assert set(attempts["source"]) == {"study"}
    assert set(attempts["skill_id"]) == {"past_simple", "present_simple"}

    # The same sentence answered twice is ONE exercise.
    assert attempts["exercise_id"].nunique() == 2

    stats = mastery.load_skill_stats(database_path)
    assert stats["answers"].sum() == 0


def test_the_result_text_shows_the_why_only_when_wrong():
    right_result, wrong_result = matching.check_matching("tenses", [(2, 0), (0, 0)],
                                                         ["finished past time", "happening now"])

    assert "Present simple" not in matching.make_result_markdown(right_result)
    assert "Present simple" in matching.make_result_markdown(wrong_result)
    assert matching.make_score_text([right_result, wrong_result]).startswith("1 of 2 right.")
