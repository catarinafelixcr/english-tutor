"""Tests for tutor/frames.py (strategy c): code-built frames for possessive_pronouns, adjective_position and
subject_pronouns."""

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


def make_possessive_frame(owner_text, kind, thing):
    for thing_entry in frames.FEMININE_THINGS + frames.MASCULINE_THINGS:
        if thing_entry["thing"] == thing:
            return frames.make_possessive_frame({"owner": owner_text, "kind": kind}, thing_entry)

    raise AssertionError("no thing called " + thing)


def list_things(thing_entries):
    thing_names = []

    for thing_entry in thing_entries:
        thing_names.append(thing_entry["thing"])

    return thing_names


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


def test_a_man_gets_a_feminine_portuguese_thing_and_the_trap_her():
    # "my brother and her bag": in Portuguese "a mala dele" is feminine, so "her" feels right.
    for attempt_number in range(50):
        frame = frames.choose_possessive_frame({"owner": "my brother", "kind": "man"})

        assert frame["answer"] == "his"
        assert frame["trap"] == "her"
        assert frame["thing"] in list_things(frames.FEMININE_THINGS)


def test_a_woman_and_people_get_a_masculine_thing_and_the_trap_his():
    for owner in [{"owner": "my sister", "kind": "woman"}, {"owner": "my parents", "kind": "people"}]:
        frame = frames.choose_possessive_frame(owner)

        assert frame["trap"] == "his"
        assert frame["thing"] in list_things(frames.MASCULINE_THINGS)

    assert frames.choose_possessive_frame({"owner": "my parents", "kind": "people"})["answer"] == "their"


def test_the_possessive_why_names_the_owner_the_thing_and_the_portuguese_word():
    frame = make_possessive_frame("my brother", "man", "bag")

    assert "my brother → his bag" in frame["trap_why"]
    assert "a mala" in frame["trap_why"]
    assert "her is for one woman" in frame["trap_why"]


def test_subject_frames_have_the_3_it_cases_and_2_people():
    chosen_frames = frames.choose_frames("subject_pronouns", 5)
    answers = []

    for frame in chosen_frames:
        answers.append(frame["answer"])

    assert answers.count("it") == 3
    assert answers.count("he") + answers.count("she") + answers.count("they") == 2


def test_subject_pronouns_has_no_brackets_now():
    assert skills.get_gap_clue("subject_pronouns") == "none"


# ---------- possessive_pronouns: checks ----------

def test_a_good_possessive_sentence_gets_the_code_trap_and_why():
    frame = make_possessive_frame("my brother", "man", "bag")
    draft = make_draft("My brother cannot find ___ bag at the airport.", "his", None, "the", "Gemini's why.", ["hiss"])

    changed_draft, problem = frames.apply_frame(draft, frame)

    assert problem == ""
    assert changed_draft.trap == "her"
    assert changed_draft.trap_why == frame["trap_why"]
    assert changed_draft.accepted_answers == []


def test_an_adjective_between_the_gap_and_the_thing_is_fine():
    frame = make_possessive_frame("my sister", "woman", "car")
    draft = make_draft("My sister is washing ___ old car today.", "her")

    assert frames.apply_frame(draft, frame)[1] == ""


# The signal is given: in "___ bag is ...", the first word is the gap, and a draft refuses the gap as its signal.
@pytest.mark.parametrize("sentence, expected_answer, signal, reason", [
    ("My brother cannot find ___ bag.", "her", "cannot find", "not the owner's possessive"),
    ("The manager needs ___ bag before Friday.", "his", "needs", "owner is not in the sentence"),
    ("___ bag is in the car of my brother.", "his", "car", "owner is not in the sentence before the gap"),
    ("My brother cannot find ___ keys and his bag.", "his", "cannot find", "thing is not right after the gap"),
])
def test_a_possessive_sentence_that_breaks_the_frame_is_dropped(sentence, expected_answer, signal, reason):
    frame = make_possessive_frame("my brother", "man", "bag")
    draft = make_draft(sentence, expected_answer, signal)

    changed_draft, problem = frames.apply_frame(draft, frame)

    assert changed_draft is None
    assert reason in problem


# ---------- adjective_position: the code writes the brackets in the wrong order ----------

def test_the_code_reverses_the_words_in_brackets_and_sets_the_trap():
    # 2026-12-03 #91: the AI wrote "(heavy / weights)", already in the right order.
    draft = make_draft("I lift ___ (heavy / weights) every morning.", "heavy weights", "every morning")

    changed_draft, problem = frames.apply_frame(draft, {"skill_id": "adjective_position"})

    assert problem == ""
    assert changed_draft.sentence == "I lift ___ (weights / heavy) every morning."
    assert changed_draft.trap == "weights heavy"
    assert "heavy weights, not weights heavy" in changed_draft.trap_why


def test_brackets_in_the_wrong_order_stay_wrong():
    draft = make_draft("She has ___ (car / red).", "red car", "She has")

    changed_draft, problem = frames.apply_frame(draft, {"skill_id": "adjective_position"})

    assert changed_draft.sentence == "She has ___ (car / red)."


@pytest.mark.parametrize("sentence, expected_answer, reason", [
    ("She has ___ (car / red).", "a red car", "not one adjective + one noun"),
    ("She has ___ (car / blue).", "red car", "not the words of the answer"),
])
def test_an_adjective_sentence_that_breaks_the_frame_is_dropped(sentence, expected_answer, reason):
    changed_draft, problem = frames.apply_frame(make_draft(sentence, expected_answer, "She has"),
                                                {"skill_id": "adjective_position"})

    assert changed_draft is None
    assert reason in problem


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
    chosen_frames = frames.choose_frames("possessive_pronouns", 2)

    situations_text = prompts.make_situations_text(["at the airport", "at home"], [], chosen_frames)

    assert situations_text.startswith("1. at the airport | frame: the owner is ")
    assert "2. at home | frame: the owner is " in situations_text


def test_framed_skills_get_their_own_prompt_version():
    common_version = prompts.get_gap_exercise_batch_prompt_version("to_be")

    assert prompts.get_gap_exercise_batch_prompt_version() == common_version

    for skill_id in frames.FRAMED_SKILL_IDS:
        assert prompts.get_gap_exercise_batch_prompt_version(skill_id) != common_version


# ---------- a whole batch with a fake AI ----------

def test_a_framed_batch_saves_the_good_items_with_the_code_trap(tmp_path, monkeypatch):
    from tutor import db

    database_path = tmp_path / "tutor.db"
    db.init_db(database_path)
    monkeypatch.setattr(exercises, "DROPPED_EXERCISES_LOG_PATH", tmp_path / "dropped.jsonl")

    chosen_frames = []
    items = []

    for owner_text, kind, thing in [("my brother", "man", "bag"), ("my sister", "woman", "car"),
                                    ("my father", "man", "bike"), ("my mother", "woman", "phone"),
                                    ("my uncle", "man", "keys")]:
        frame = make_possessive_frame(owner_text, kind, thing)
        chosen_frames.append(frame)
        sentence = owner_text.capitalize() + " forgot ___ " + thing + " at the station."
        items.append({"sentence": sentence, "signal": "forgot", "expected_answer": frame["answer"],
                      "accepted_answers": [], "trap": "the", "trap_why": "Gemini's why.", "hint": "a lost thing"})

    items[4]["sentence"] = "Somebody forgot ___ keys at the station."
    monkeypatch.setattr(frames, "choose_frames", lambda skill_id, batch_size: chosen_frames)
    fake_ask = FakeAsk({"exercises": items})
    monkeypatch.setattr(llm, "ask", fake_ask.ask)

    saved_exercises = exercises.create_gap_exercises("possessive_pronouns", "A2", "travel", database_path)

    assert len(saved_exercises) == 4
    assert "frame: the owner is my brother" in fake_ask.prompts_received[0]

    first_exercise = saved_exercises[0][0]
    assert first_exercise.trap == "her"
    assert first_exercise.trap_why == chosen_frames[0]["trap_why"]
    assert first_exercise.trap_confirmed is False
    assert first_exercise.prompt_version == prompts.get_gap_exercise_batch_prompt_version("possessive_pronouns")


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

