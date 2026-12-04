"""Experiment B script (scripts/cards_experiment.py): the card prompt is built right, with no AI request."""

from scripts import cards_experiment
from tutor import prompts, rule_cards, skills


def test_the_card_arm_adds_the_card_and_its_own_version():
    skill = skills.get_skill("questions_negatives")
    plain_text, plain_version = prompts.build_gap_exercise_batch_prompt("A2", "travel", ["a", "b"], skill, [], [])
    card_text, card_version = cards_experiment.build_prompt_with_card("A2", "travel", ["a", "b"], skill, [], [])

    assert rule_cards.RULE_CARDS["questions_negatives"]["en"]["when"] in card_text
    assert rule_cards.RULE_CARDS["questions_negatives"]["en"]["when"] not in plain_text
    assert card_version == plain_version + "+card_b"
    # Only the card block was added.
    assert card_text.replace(cards_experiment.make_card_block("questions_negatives"), "") == plain_text


def test_the_real_prompt_is_not_changed_by_the_script():
    assert prompts.build_gap_exercise_batch_prompt is cards_experiment.real_build_prompt


def test_a_copied_card_example_is_found():
    card_sentences = cards_experiment.find_card_sentences("questions_negatives")

    assert cards_experiment.is_card_copy({"sentence": "Where ___ (you) live?", "expected_answer": "do you"},
                                         card_sentences) is False
    assert cards_experiment.is_card_copy({"sentence": "I ___ (like) coffee.", "expected_answer": "don't like"},
                                         card_sentences) is True
