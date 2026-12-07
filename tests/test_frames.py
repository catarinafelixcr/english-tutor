"""Tests for tutor/frames.py (strategy c): code-built frames for subject_pronouns and much_many. The frames of
possessive_pronouns and adjective_position were removed on 2026-12-07 (dead code: these skills use the fixed bank)."""

import pytest
from test_exercises import FakeAsk

from tutor import exercises, frames, llm, prompts, skills
from tutor.schemas import GapExerciseDraft


def make_draft(sentence, expected_answer, signal=None, trap="x", trap_why="Gemini's why.", accepted_answers=None):
    if accepted_answers is None:
        accepted_answers = []

    if signal is None:
        signal = sentence.split()[0]

    return GapExerciseDraft(sentence=sentence, signal=signal, expected_answer=expected_answer,
                            accepted_answers=accepted_answers, trap=trap, trap_why=trap_why, hint="a meaning hint")


# ---------- choosing frames ----------

@pytest.mark.parametrize("skill_id", frames.FRAMED_SKILL_IDS)
def test_a_framed_skill_gets_5_frames(skill_id):
    chosen_frames = frames.choose_frames(skill_id, 5)

    assert len(chosen_frames) == 5

    for frame in chosen_frames:
        assert frame["skill_id"] == skill_id
        assert frame["prompt_line"].startswith("frame: ")


def test_other_skills_get_no_frames():
    assert frames.choose_frames("to_be", 5) == []


def test_subject_frames_have_the_3_it_cases_and_2_people():
    chosen_frames = frames.choose_frames("subject_pronouns", 5)
    answers = []

    for frame in chosen_frames:
        answers.append(frame["answer"])

    assert answers.count("it") == 3
    assert answers.count("he") + answers.count("she") + answers.count("they") == 2


def test_subject_pronouns_has_no_brackets_now():
    assert skills.get_gap_clue("subject_pronouns") == "none"


# ---------- subject_pronouns ----------

def test_an_it_sentence_at_the_start_with_a_capital_is_kept():
    frame = {"skill_id": "subject_pronouns", "owner": "", "answer": "it"}
    draft = make_draft("___ is raining, so take an umbrella.", "It", "raining")

    assert frames.apply_frame(draft, frame)[1] == ""


def test_a_person_sentence_needs_the_person_before_the_gap():
    frame = {"skill_id": "subject_pronouns", "owner": "my sister", "answer": "she"}
    good_draft = make_draft("My sister stayed home because ___ was sick.", "she", "stayed home")
    bad_draft = make_draft("Maria stayed home because ___ was sick.", "she", "stayed home")

    assert frames.apply_frame(good_draft, frame)[1] == ""
    assert "person is not in the sentence" in frames.apply_frame(bad_draft, frame)[1]


def test_a_subject_sentence_with_another_pronoun_is_dropped():
    frame = {"skill_id": "subject_pronouns", "owner": "", "answer": "it"}
    draft = make_draft("Look at the graph: ___ is going up.", "this", "going up")

    assert "not the pronoun of the frame" in frames.apply_frame(draft, frame)[1]


# ---------- the prompt and its version ----------

def test_the_frame_line_goes_into_its_situation():
    chosen_frames = frames.choose_frames("subject_pronouns", 2)

    situations_text = prompts.make_situations_text(["at the airport", "at home"], [], chosen_frames)

    assert situations_text.startswith("1. at the airport | " + chosen_frames[0]["prompt_line"])
    assert "2. at home | " + chosen_frames[1]["prompt_line"] in situations_text


def test_framed_skills_get_their_own_prompt_version():
    common_version = prompts.get_gap_exercise_batch_prompt_version("to_be")

    assert prompts.get_gap_exercise_batch_prompt_version() == common_version

    for skill_id in frames.FRAMED_SKILL_IDS:
        assert prompts.get_gap_exercise_batch_prompt_version(skill_id) != common_version


# ---------- a whole batch with a fake AI ----------

def test_a_subject_pronouns_batch_is_saved_with_no_trap(tmp_path, monkeypatch):
    # 2026-12-04: the AI must still write a trap (the schema), but the code saves none for this skill.
    from tutor import db

    database_path = tmp_path / "tutor.db"
    db.init_db(database_path)
    monkeypatch.setattr(exercises, "DROPPED_EXERCISES_LOG_PATH", tmp_path / "dropped.jsonl")

    chosen_frames = []
    items = []

    for number in range(5):
        chosen_frames.append({"skill_id": "subject_pronouns", "prompt_line": "frame: weather", "owner": "",
                              "answer": "it"})
        items.append({"sentence": "___ is raining in town number " + str(number) + ".", "signal": "raining",
                      "expected_answer": "It", "accepted_answers": [], "trap": "Is", "trap_why": "Gemini's why.",
                      "hint": "the weather"})

    monkeypatch.setattr(frames, "choose_frames", lambda skill_id, batch_size: chosen_frames)
    monkeypatch.setattr(llm, "ask", FakeAsk({"exercises": items}).ask)

    saved_exercises = exercises.create_gap_exercises("subject_pronouns", "A2", "travel", database_path)

    assert len(saved_exercises) == 5

    for exercise, exercise_id in saved_exercises:
        assert exercise.trap is None
        assert exercise.trap_why is None
        assert db.get_exercise(exercise_id, database_path).trap is None


# ---------- much_many: questions and negatives only (2026-12-04) ----------

def test_much_many_gets_3_questions_and_2_negatives():
    sentence_kinds = []

    for frame in frames.choose_frames("much_many", 5):
        sentence_kinds.append(frame["sentence_kind"])

    assert sorted(sentence_kinds) == ["negative", "negative", "question", "question", "question"]


@pytest.mark.parametrize("sentence, sentence_kind, kept", [
    ("How ___ (muito) people came to the meeting?", "question", True),
    ("Do you have ___ (muito) time today? ", "question", True),
    ("We have ___ (muito) work today.", "question", False),          # #53-#55: a positive sentence
    ("We don't have ___ (muito) time.", "negative", True),
    ("We don’t have ___ (muito) time.", "negative", True),           # a curly apostrophe
    ("There is not ___ (muito) milk left.", "negative", True),
    ("I never drink ___ (muito) coffee.", "negative", True),
    ("We have ___ (muito) work today.", "negative", False),
    ("Is there ___ (muito) traffic?", "negative", False),            # a question in a negative position
])
def test_a_much_many_sentence_must_be_the_kind_of_its_position(sentence, sentence_kind, kept):
    frame = {"skill_id": "much_many", "sentence_kind": sentence_kind}
    # The signal: the noun right after the brackets ("people", "time"), never the word in brackets.
    signal = sentence.split(")")[1].split()[0]
    draft = make_draft(sentence, "much", signal)

    changed_draft, problem = frames.apply_frame(draft, frame)

    assert (changed_draft is not None) is kept

    if kept:
        assert changed_draft == draft
    else:
        assert "questions and negatives only" in problem


# My rule (2026-12-04): the clue is always (muito); (muitos) / (muitas) would give "many" away.
@pytest.mark.parametrize("sentence, sentence_with_muito", [
    ("How ___ (muitos) friends are coming?", "How ___ (muito) friends are coming?"),
    ("How ___ (muitas) hours do you work?", "How ___ (muito) hours do you work?"),
    ("We do not have ___ (muita) butter left.", "We do not have ___ (muito) butter left."),
    ("How ___ (Muitos) friends are coming?", "How ___ (muito) friends are coming?"),
    ("How ___ (muito) salt do we need?", "How ___ (muito) salt do we need?"),
])
def test_the_much_many_clue_is_always_muito(sentence, sentence_with_muito):
    assert frames.make_clue_always_muito(sentence) == sentence_with_muito


def test_a_much_many_draft_gets_the_clue_muito():
    draft = make_draft("How ___ (muitos) friends are coming to the party?", "many", "friends")

    changed_draft, problem = frames.apply_frame(draft, {"skill_id": "much_many", "sentence_kind": "question"})

    assert problem == ""
    assert changed_draft.sentence == "How ___ (muito) friends are coming to the party?"


def test_the_much_many_prompt_asks_for_muito():
    for frame in frames.choose_frames("much_many", 5):
        assert "always (muito)" in frame["prompt_line"]
