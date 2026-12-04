"""Tests for the blind solver (strategy a): the schema, the prompt, the judgement and the classifier numbers."""

import pandas as pd
import pytest
from pydantic import ValidationError

from tutor import blind_solve, llm, prompts, schemas
from tutor.schemas import BlindSolveAnswer, Exercise


def make_exercise(sentence, expected_answer, accepted_answers=None, trap=None, skill_id="past_simple"):
    if accepted_answers is None:
        accepted_answers = []

    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level="A2", prompt_text=sentence,
                    expected_answer=expected_answer, accepted_answers=accepted_answers, hint="a secret hint",
                    trap=trap, trap_why="a reason" if trap else None)


# ---------- the schema ----------

def test_the_schema_accepts_one_answer_per_number():
    schema = schemas.make_blind_solve_schema(2)

    batch = schema(answers=[{"number": 2, "answer": "went"}, {"number": 1, "answer": "is", "other_answers": ["'s"]}])

    assert len(batch.answers) == 2


@pytest.mark.parametrize("answers", [
    [{"number": 1, "answer": "went"}],                                        # one missing
    [{"number": 1, "answer": "went"}, {"number": 1, "answer": "go"}],         # number 1 twice
    [{"number": 1, "answer": "went"}, {"number": 3, "answer": "go"}],         # a wrong number
    [{"number": 1, "answer": "went"}, {"number": 2, "answer": "  "}],         # an empty answer
])
def test_the_schema_refuses_a_wrong_answer_list(answers):
    schema = schemas.make_blind_solve_schema(2)

    with pytest.raises(ValidationError):
        schema(answers=answers)


def test_two_schemas_keep_their_own_count():
    schema_for_two = schemas.make_blind_solve_schema(2)
    schema_for_one = schemas.make_blind_solve_schema(1)

    assert schema_for_two.sentence_count == 2
    assert schema_for_one.sentence_count == 1


# ---------- the prompt never shows the answers ----------

def test_the_prompt_has_the_sentences_and_instructions_but_no_answer():
    exercise = make_exercise("Yesterday I ___ (go) to the bank.", "went", ["walked"], "goed")

    prompt_text, prompt_version = prompts.build_blind_solve_prompt(blind_solve.make_solver_input([exercise]))

    assert "1. Yesterday I ___ (go) to the bank." in prompt_text
    assert "Instruction: Write the word in brackets in the correct form" in prompt_text

    for secret in ["went", "walked", "goed", "a secret hint"]:
        assert secret not in prompt_text

    assert prompt_version.startswith("blind_solve@")


def test_the_prompt_version_does_not_depend_on_the_sentences():
    first_version = prompts.build_blind_solve_prompt([("A ___.", "Write the missing word or words.")])[1]
    second_version = prompts.build_blind_solve_prompt([("B ___.", "x"), ("C ___.", "y")])[1]

    assert first_version == second_version


# ---------- ask_solver gives the answers in the order of the exercises ----------

def test_ask_solver_puts_the_answers_back_in_order(monkeypatch):
    exercise_list = [make_exercise("I ___ (be) late.", "was"), make_exercise("We ___ (go) home.", "went")]
    tasks_received = []

    def fake_ask(prompt_text, prompt_version, schema, task, budget=None):
        tasks_received.append(task)
        answers = [{"number": 2, "answer": "went"}, {"number": 1, "answer": "was"}]
        return schema(answers=answers), "gemini-test"

    monkeypatch.setattr(llm, "ask", fake_ask)

    solved_answers, model_returned, prompt_version = blind_solve.ask_solver(exercise_list)

    assert [solved_answers[0].answer, solved_answers[1].answer] == ["was", "went"]
    assert model_returned == "gemini-test"
    assert tasks_received == ["solve"]


# ---------- the judgement of one answer ----------

def test_the_expected_answer_is_solved():
    exercise = make_exercise("Yesterday I ___ (go) to the bank.", "went")

    judgement = blind_solve.judge_solved_answer(exercise, BlindSolveAnswer(number=1, answer="Went"))

    assert judgement["solved"] is True
    assert judgement["extra_answers"] == []


def test_an_accepted_answer_is_solved():
    exercise = make_exercise("I ___ (be) at home.", "am", ["'m"])

    judgement = blind_solve.judge_solved_answer(exercise, BlindSolveAnswer(number=1, answer="'m"))

    assert judgement["solved"] is True


def test_another_answer_is_not_solved():
    # "I don't know if ___ is right": the solver writes "this", the exercise expects "it".
    exercise = make_exercise("I don't know if ___ is right.", "it", None, None, "subject_pronouns")

    judgement = blind_solve.judge_solved_answer(exercise, BlindSolveAnswer(number=1, answer="this"))

    assert judgement["solved"] is False
    assert judgement["answer_is_trap"] is False


def test_the_trap_as_best_answer_is_marked():
    exercise = make_exercise("I ___ (perder) the bus.", "missed", None, "lost", "word_choice")

    judgement = blind_solve.judge_solved_answer(exercise, BlindSolveAnswer(number=1, answer="lost"))

    assert judgement["solved"] is False
    assert judgement["answer_is_trap"] is True


def test_other_answers_are_split_into_extras_and_the_trap():
    exercise = make_exercise("I ___ (perder) the bus.", "missed", ["just missed"], "lost", "word_choice")
    solved_answer = BlindSolveAnswer(number=1, answer="missed", other_answers=["just missed", "lost", "caught", " "])

    judgement = blind_solve.judge_solved_answer(exercise, solved_answer)

    assert judgement["solved"] is True
    assert judgement["extra_answers"] == ["caught"]
    assert judgement["trap_also_right"] is True


# ---------- the classifier numbers ----------

def make_result_table(rows):
    return pd.DataFrame(rows, columns=["my_label", "drop"])


def test_the_classifier_counts_and_shares():
    # 4 bad: 3 dropped, 1 kept. 6 good: 1 dropped, 5 kept.
    rows = [["bad", True]] * 3 + [["bad", False]] + [["good", True]] + [["good", False]] * 5

    summary = blind_solve.summarize_classifier(make_result_table(rows), "drop")

    assert (summary["bad_dropped"], summary["bad_kept"], summary["good_dropped"], summary["good_kept"]) == (3, 1, 1, 5)
    assert summary["caught"] == pytest.approx(0.75)
    assert summary["false_drops"] == pytest.approx(1 / 6)
    assert summary["precision"] == pytest.approx(0.75)
    assert summary["bad_rate_before"] == pytest.approx(0.4)
    assert summary["bad_rate_after"] == pytest.approx(1 / 6)


def test_the_classifier_gives_none_when_a_share_cannot_be_computed():
    summary = blind_solve.summarize_classifier(make_result_table([["good", False]]), "drop")

    assert summary["caught"] is None
    assert summary["precision"] is None
    assert summary["false_drops"] == 0


# ---------- variant "every natural answer" (2026-12-04) ----------

def test_the_all_schema_accepts_a_list_of_natural_answers_per_number():
    schema = schemas.make_blind_solve_all_schema(2)

    batch = schema(answers=[{"number": 2, "natural_answers": ["went", "walked"]},
                            {"number": 1, "natural_answers": ["is"]}])

    assert batch.answers[0].natural_answers == ["went", "walked"]


@pytest.mark.parametrize("answers", [
    [{"number": 1, "natural_answers": ["went"]}],                                              # one missing
    [{"number": 1, "natural_answers": ["went"]}, {"number": 2, "natural_answers": []}],        # no answer
    [{"number": 1, "natural_answers": ["went"]}, {"number": 2, "natural_answers": ["go", " "]}],   # an empty one
    [{"number": 1, "natural_answers": ["went"]}, {"number": 2, "answer": "go"}],               # the old format
])
def test_the_all_schema_refuses_a_wrong_answer_list(answers):
    schema = schemas.make_blind_solve_all_schema(2)

    with pytest.raises(ValidationError):
        schema(answers=answers)


def test_the_all_prompt_has_the_sentences_but_no_answer_and_its_own_version():
    exercise = make_exercise("Yesterday I ___ (go) to the bank.", "went", ["walked"], "goed")

    prompt_text, prompt_version = prompts.build_blind_solve_all_prompt(blind_solve.make_solver_input([exercise]))

    assert "1. Yesterday I ___ (go) to the bank." in prompt_text
    assert "EVERY answer" in prompt_text

    for secret in ["went", "walked", "goed", "a secret hint"]:
        assert secret not in prompt_text

    assert prompt_version.startswith("blind_solve_all@")


def test_ask_solver_all_puts_the_answers_back_in_order(monkeypatch):
    exercise_list = [make_exercise("I ___ (be) late.", "was"), make_exercise("We ___ (go) home.", "went")]

    def fake_ask(prompt_text, prompt_version, schema, task, budget=None):
        answers = [{"number": 2, "natural_answers": ["went"]}, {"number": 1, "natural_answers": ["was"]}]
        return schema(answers=answers), "gemini-test"

    monkeypatch.setattr(llm, "ask", fake_ask)

    solved_answers, model_returned, prompt_version = blind_solve.ask_solver_all(exercise_list)

    assert solved_answers[0].natural_answers == ["was"]
    assert solved_answers[1].natural_answers == ["went"]


def test_only_accepted_natural_answers_keep_the_exercise():
    exercise = make_exercise("I ___ (be) at home.", "am", ["'m"])

    judgement = blind_solve.judge_natural_answers(exercise, ["am", "'M"])

    assert judgement == {"unaccepted_answers": [], "trap_listed": False, "expected_listed": True}


def test_a_natural_answer_not_accepted_makes_the_exercise_ambiguous():
    # 2026-12-03 #88: "When ___ (we / finish) this project?" expects "do we finish"; "will we finish" also fits.
    exercise = make_exercise("When ___ (we / finish) this project?", "do we finish", None, None, "questions_negatives")

    judgement = blind_solve.judge_natural_answers(exercise, ["will we finish", "do we finish"])

    assert judgement["unaccepted_answers"] == ["will we finish"]
    assert judgement["expected_listed"] is True


def test_the_trap_as_a_natural_answer_is_unaccepted_and_marked():
    exercise = make_exercise("I ___ (perder) the bus.", "missed", None, "lost", "word_choice")

    judgement = blind_solve.judge_natural_answers(exercise, ["lost"])

    assert judgement == {"unaccepted_answers": ["lost"], "trap_listed": True, "expected_listed": False}


@pytest.mark.parametrize("natural_answer, expected_answer", [
    ("there's", "there is"),           # 2026-12-04 #7, #10, #11
    ("There is", "there's"),
    ("don't they update", "do not they update"),
    ("can't", "cannot"),
    ("I can not go", "I cannot go"),   # "can not" is two words: replaced before the words are split
    ("It’s", "it is"),                 # a curly apostrophe
])
def test_a_contraction_of_the_expected_answer_is_not_ambiguous(natural_answer, expected_answer):
    exercise = make_exercise("Look, ___ a problem.", expected_answer, None, None, "there_is_are")

    judgement = blind_solve.judge_natural_answers(exercise, [natural_answer])

    assert judgement["unaccepted_answers"] == []
    assert judgement["expected_listed"] is True


def test_he_s_is_never_expanded():
    # "he's" can be "he is" or "he has": not in the contraction table.
    exercise = make_exercise("___ finished the report.", "he has", None, None, "present_perfect")

    judgement = blind_solve.judge_natural_answers(exercise, ["he's"])

    assert judgement["unaccepted_answers"] == ["he's"]

