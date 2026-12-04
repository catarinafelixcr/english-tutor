"""The arm experiment loop and the time-word rule (scripts/arm_experiment.py, scripts/time_words_experiment.py).
No AI request."""

from scripts import arm_experiment, time_words_experiment
from tutor import prompts, skills


def test_the_time_words_arm_adds_only_its_block_and_its_own_version():
    skill = skills.get_skill("questions_negatives")
    builder = arm_experiment.make_inserting_builder(time_words_experiment.make_time_words_block,
                                                    time_words_experiment.INSERT_BEFORE,
                                                    time_words_experiment.VERSION_SUFFIX)
    plain_text, plain_version = prompts.build_gap_exercise_batch_prompt("A2", "travel", ["a", "b"], skill, [], [])
    rule_text, rule_version = builder("A2", "travel", ["a", "b"], skill, [], [])

    assert rule_version == plain_version + "+time_words_a"
    assert time_words_experiment.TIME_WORDS_RULE not in plain_text
    assert rule_text.replace(time_words_experiment.TIME_WORDS_RULE, "", 1) == plain_text


def test_the_real_prompt_builder_is_untouched():
    assert prompts.build_gap_exercise_batch_prompt is arm_experiment.real_build_prompt


def test_the_csv_columns_have_the_arm_first():
    assert arm_experiment.RESULT_COLUMNS[0] == "arm"
    assert "hand_verdict" in arm_experiment.RESULT_COLUMNS
