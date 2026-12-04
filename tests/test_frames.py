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


def find_action(thing):
    for action in frames.POSSESSIVE_ACTIONS:
        if action["thing"] == thing:
            return action

    raise AssertionError("no action with the thing " + thing)


def make_possessive_frame(owner_text, kind, thing):
    return frames.make_possessive_frame({"owner": owner_text, "kind": kind}, find_action(thing))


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


def test_a_possessive_batch_has_5_different_actions_and_the_trap_the():
    # 2026-12-04: body parts and things you wear; the trap is the Portuguese article.
    for attempt_number in range(50):
        chosen_frames = frames.choose_frames("possessive_pronouns", 5)
        things = []

        for frame in chosen_frames:
            things.append(frame["thing"])
            assert frame["trap"] == "the"
            assert frame["answer"] in ["his", "her", "their"]

        assert len(set(things)) == 5


def test_two_or_more_owners_never_get_one_arm_or_one_finger():
    # "my neighbours cut their finger": one finger for two people.
    for attempt_number in range(200):
        for frame in frames.choose_frames("possessive_pronouns", 5):
            if frame["answer"] == "their":
                assert frame["thing"] in frames.THINGS_FOR_PEOPLE


def test_no_wife_husband_car_or_keys_any_more():
    things = []

    for action in frames.POSSESSIVE_ACTIONS:
        things.append(action["thing"])

    for removed_thing in ["wife", "husband", "car", "keys", "phone", "bag"]:
        assert removed_thing not in things


def test_the_possessive_answer_follows_the_owner():
    assert make_possessive_frame("my brother", "man", "arm")["answer"] == "his"
    assert make_possessive_frame("my sister", "woman", "arm")["answer"] == "her"
    assert make_possessive_frame("my parents", "people", "arm")["answer"] == "their"


def test_the_possessive_why_names_the_owner_the_thing_and_the_portuguese():
    frame = make_possessive_frame("my sister", "woman", "arm")

    assert "my sister → her arm" in frame["trap_why"]
    assert "(partiu o braço)" in frame["trap_why"]
    assert "the feels right" in frame["trap_why"]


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
    frame = make_possessive_frame("my brother", "man", "arm")
    draft = make_draft("My brother broke ___ arm while skiing.", "his", "skiing", "her", "Gemini's why.", ["hiss"])

    changed_draft, problem = frames.apply_frame(draft, frame)

    assert problem == ""
    assert changed_draft.trap == "the"
    assert changed_draft.trap_why == frame["trap_why"]
    assert changed_draft.accepted_answers == []


def test_an_adjective_between_the_gap_and_the_thing_is_fine():
    frame = make_possessive_frame("my sister", "woman", "leg")
    draft = make_draft("My sister hurt ___ left leg at the gym.", "her", "gym")

    assert frames.apply_frame(draft, frame)[1] == ""


def test_a_two_word_action_is_found_before_the_gap():
    frame = make_possessive_frame("my father", "man", "glasses")
    draft = make_draft("My father took off ___ glasses to read the menu.", "his", "menu")

    assert frames.apply_frame(draft, frame)[1] == ""


# The signal is given: in "___ bag is ...", the first word is the gap, and a draft refuses the gap as its signal.
@pytest.mark.parametrize("sentence, expected_answer, signal, reason", [
    ("My brother broke ___ arm.", "her", "broke", "not the owner's possessive"),
    ("The manager broke ___ arm before Friday.", "his", "Friday", "owner is not in the sentence"),
    ("___ arm was broken by my brother.", "his", "broken", "owner is not in the sentence before the gap"),
    ("My brother broke ___ leg and his arm.", "his", "leg", "thing is not right after the gap"),
    ("My brother looked at ___ arm.", "his", "looked", "action is not before the gap"),
])
def test_a_possessive_sentence_that_breaks_the_frame_is_dropped(sentence, expected_answer, signal, reason):
    frame = make_possessive_frame("my brother", "man", "arm")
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
    draft = make_draft("She has ___ (cars / red).", "red cars", "She has")

    changed_draft, problem = frames.apply_frame(draft, {"skill_id": "adjective_position"})

    assert changed_draft.sentence == "She has ___ (cars / red)."


@pytest.mark.parametrize("sentence, expected_answer, reason", [
    ("She has ___ (car / red).", "a red car", "not one adjective + one noun"),
    ("She has ___ (cars / blue).", "red cars", "not the words of the answer"),
    # 2026-12-04: "I want to buy new bag" (#135): a singular noun needs an article the AI left out.
    ("She has ___ (car / red).", "red car", "not plural or uncountable"),
    ("She has ___ (glass / big).", "big glass", "not plural or uncountable"),
    ("She has a ___ (cars / red).", "red cars", "a / an before the gap"),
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

    assert situations_text.startswith("1. at the airport | frame: the subject is my ")
    assert "2. at home | frame: the subject is my " in situations_text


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

    for owner_text, kind, thing in [("my brother", "man", "arm"), ("my sister", "woman", "coat"),
                                    ("my father", "man", "hands"), ("my mother", "woman", "glasses"),
                                    ("my uncle", "man", "teeth")]:
        frame = make_possessive_frame(owner_text, kind, thing)
        chosen_frames.append(frame)
        sentence = owner_text.capitalize() + " will " + frame["verb_forms"][0] + " ___ " + thing + " at the station."
        items.append({"sentence": sentence, "signal": "station", "expected_answer": frame["answer"],
                      "accepted_answers": [], "trap": "a", "trap_why": "Gemini's why.", "hint": "a trip"})

    # No owner before the gap: dropped by the frame check.
    items[4]["sentence"] = "Somebody will brush ___ teeth at the station."
    monkeypatch.setattr(frames, "choose_frames", lambda skill_id, batch_size: chosen_frames)
    fake_ask = FakeAsk({"exercises": items})
    monkeypatch.setattr(llm, "ask", fake_ask.ask)

    saved_exercises = exercises.create_gap_exercises("possessive_pronouns", "A2", "travel", database_path)

    assert len(saved_exercises) == 4
    assert "frame: the subject is my brother (one man), who does the action: break" in fake_ask.prompts_received[0]

    first_exercise = saved_exercises[0][0]
    assert first_exercise.trap == "the"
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


@pytest.mark.parametrize("noun", ["peppers", "books", "water", "luggage", "people", "children", "Advice", "software"])
def test_plural_and_uncountable_nouns_pass(noun):
    assert frames.is_plural_or_uncountable(noun) is True


@pytest.mark.parametrize("noun", ["bag", "glass", "bus", "analysis", "house"])
def test_singular_countable_nouns_do_not_pass(noun):
    assert frames.is_plural_or_uncountable(noun) is False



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
