"""Tests for the fixed bank (tutor/fixed_bank.py, my decision of 2026-12-04)."""

from datetime import datetime, timezone

import pytest

from tutor import db, exercises, fix_error, fixed_bank, grading, lessons, llm, mastery, skills
from tutor.answers import answers_match
from tutor.schemas import Attempt, ProblemReport, contains_whole_words

POSSESSIVE_WORDS = ["my", "your", "his", "her", "its", "our", "their"]


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "tutor.db"
    db.init_db(path)

    return path


def every_bank_exercise():
    bank_exercises = []

    for skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        bank_exercises.extend(fixed_bank.get_bank_exercises(skill_id))

    return bank_exercises


def save_first_try(database_path, exercise_id, skill_id, verdict, created_at, help_level=1):
    submission_id = db.new_submission_id()
    error_type = None

    if verdict != "correct":
        error_type = "word_order"

    attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="practice", skill_id=skill_id,
                      source="targeted", your_answer="an answer", verdict=verdict, error_type=error_type,
                      help_level=help_level,
                      try_number=1, first_submission_id=submission_id, graded_by="code", created_at=created_at)
    db.save_attempt(attempt, database_path)


def make_date(day, hour):
    return datetime(2026, 12, day, hour, 0, 0, tzinfo=timezone.utc)


# ---------- the bank itself ----------

# The size of each bank (my decisions: 30 for the first two, 40 for questions_negatives, 2026-12-04).
BANK_SIZES = {"possessive_pronouns": 30, "adjective_position": 30, "questions_negatives": 40, "subject_pronouns": 30,
              "uncountable_nouns": 30, "future_forms": 30,
              "past_perfect": 30, "spelling": 30, "modals_obligation": 30, "have_something_done": 24,
              "used_to": 30, "passive_reporting": 24, "to_be": 30,
              "phrasal_verbs_common": 30, "false_friends": 30, "irregular_verbs": 30, "dependent_prepositions": 30,
              "comparatives_superlatives": 30, "present_perfect_for_since": 30,
              "conditional_second": 30, "common_collocations": 30, "prepositions_time": 30, "make_do": 30,
              "articles_a_an": 30, "relative_pronouns": 30, "present_continuous": 30,
              "articles_no_article": 30, "prepositions_place": 30, "present_perfect": 30,
              "phrasal_verbs_separable": 30, "wish": 30, "conditional_first": 30, "too_enough": 30,
              "present_simple": 30, "indirect_questions": 30,
              "adverb_position": 30, "inversion": 30,
              "mixed_conditionals": 30, "modals_deduction": 30,
              "past_continuous": 30, "conditional_third": 30}


def test_each_skill_has_its_number_of_different_sentences():
    assert sorted(BANK_SIZES) == sorted(fixed_bank.FIXED_BANK_SKILL_IDS)

    for skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        sentences = []

        for exercise in fixed_bank.get_bank_exercises(skill_id):
            sentences.append(exercise.prompt_text)

        assert len(sentences) == BANK_SIZES[skill_id]
        assert len(set(sentences)) == BANK_SIZES[skill_id]


def test_every_bank_exercise_is_a_good_gap_exercise():
    for exercise in every_bank_exercise():
        assert exercise.prompt_text.count("___") == 1, exercise.prompt_text

        # A question can start with the gap ("___ (you / drink) coffee...?"): only questions_negatives does.
        if exercise.skill_id != "questions_negatives":
            assert not exercise.prompt_text.startswith("___"), exercise.prompt_text
        assert exercise.level == skills.get_skill(exercise.skill_id)["level"]
        assert exercise.model == fixed_bank.BANK_MODEL

        # subject_pronouns has no trap (my decision of 2026-12-04): the AI grades every wrong answer.
        if exercise.skill_id in skills.NO_TRAP_SKILL_IDS:
            assert exercise.trap is None
            assert exercise.trap_confirmed is False
            continue

        assert exercise.trap_confirmed is True
        assert not answers_match(exercise.trap, exercise.expected_answer), exercise.prompt_text
        assert exercise.expected_answer in exercise.trap_why, exercise.prompt_text


def test_no_hint_gives_the_answer_away():
    for exercise in every_bank_exercise():
        # questions_negatives and have_something_done: some words are in the clue already ("the shop / open", "have /
        # it / repair"); the hint must not give the OTHER words of the answer (do / does / did, a form of the verb).
        words_the_learner_sees = []

        if exercise.skill_id in ["questions_negatives", "have_something_done"]:
            words_the_learner_sees = exercise.prompt_text.lower().replace("(", " ").replace(")", " ").split()

        for answer_word in exercise.expected_answer.split(" "):
            if answer_word.lower() in words_the_learner_sees:
                continue

            assert not contains_whole_words(exercise.hint, answer_word), exercise.prompt_text


def test_no_possessive_sentence_shows_another_possessive_word():
    # "My brother fell off his bike and broke ___ arm" would give the answer away.
    for exercise in fixed_bank.get_bank_exercises("possessive_pronouns"):
        sentence_without_the_owner = exercise.prompt_text.split("___")[1]

        for possessive_word in POSSESSIVE_WORDS:
            assert not contains_whole_words(sentence_without_the_owner, possessive_word), exercise.prompt_text

        assert exercise.trap == "the"


def test_the_brackets_follow_the_clue_type_of_the_skill():
    assert skills.get_gap_clue("possessive_pronouns") == "none"
    assert skills.get_gap_clue("adjective_position") == "words"

    for exercise in fixed_bank.get_bank_exercises("possessive_pronouns"):
        assert "(" not in exercise.prompt_text

    for exercise in fixed_bank.get_bank_exercises("adjective_position"):
        adjective, noun = exercise.expected_answer.split(" ")
        # The Portuguese order in the brackets, which is also the trap.
        assert "___ (" + noun + " / " + adjective + ")" in exercise.prompt_text
        assert exercise.trap == noun + " " + adjective


def test_the_why_of_a_possessive_names_the_owner_and_the_portuguese():
    first_exercise = fixed_bank.get_bank_exercises("possessive_pronouns")[0]

    assert first_exercise.trap_why == ("In English, body parts take a possessive: my brother → his arm. Portuguese "
                                       "uses the article (partiu o braço), so \"the\" feels right, but English says "
                                       "his arm.")


def test_a_changed_item_gets_a_new_version_and_the_others_keep_theirs(monkeypatch):
    versions_before = fixed_bank.get_current_versions("adjective_position")
    changed_bank = list(fixed_bank.ADJECTIVE_BANK)
    changed_bank[0] = dict(changed_bank[0], hint="Another hint")
    monkeypatch.setattr(fixed_bank, "ADJECTIVE_BANK", changed_bank)
    versions_after = fixed_bank.get_current_versions("adjective_position")

    assert versions_before[0].startswith("fixed_bank@")
    assert versions_after[0] != versions_before[0]
    assert versions_after[1:] == versions_before[1:]


# ---------- my review (2026-12-04) ----------

def find_bank_exercise(skill_id, sentence_start):
    for exercise in fixed_bank.get_bank_exercises(skill_id):
        if exercise.prompt_text.startswith(sentence_start):
            return exercise

    raise AssertionError("no bank sentence starts with " + sentence_start)


@pytest.mark.parametrize("sentence_start, article", [
    ("My brother broke", "an"), ("Ana slipped", "a"), ("My father cut", "a"), ("Pedro twisted", "an"),
    ("Tiago broke", "a"),
])
def test_a_or_an_is_also_accepted_where_it_is_natural(sentence_start, article):
    # "broke a leg skiing", "twisted an ankle": natural English, never graded wrong.
    exercise = find_bank_exercise("possessive_pronouns", sentence_start)

    assert exercise.accepted_answers == [article]


def test_voice_and_breath_have_their_own_why():
    voice_exercise = find_bank_exercise("possessive_pronouns", "Maria lost")
    breath_exercise = find_bank_exercise("possessive_pronouns", "The swimmers held")

    assert voice_exercise.trap_why.startswith("In English, your body and things like your voice or breath take a "
                                              "possessive: Maria → her voice.")
    assert "(sustiveram a respiração)" in breath_exercise.trap_why
    assert breath_exercise.prompt_text == "The swimmers held ___ breath underwater."


def test_do_your_best_says_dar_o_seu_melhor():
    assert "dar o (seu) melhor" in find_bank_exercise("possessive_pronouns", "João always").trap_why
    assert "dar o (seu) melhor" in find_bank_exercise("possessive_pronouns", "Rita did").trap_why


def test_the_changed_adjective_items():
    transport_exercise = find_bank_exercise("adjective_position", "In Lisbon")
    emails_exercise = find_bank_exercise("adjective_position", "I never answer")

    assert transport_exercise.prompt_text == "In Lisbon you can use ___ (transport / public) to get around."
    assert find_bank_exercise("adjective_position", "For long walks").hint == "Walking for hours"
    assert emails_exercise.prompt_text == "I never answer ___ (emails / important) on my phone."
    assert emails_exercise.hint == "Work messages that need care"


# ---------- saving the bank ----------

def test_saving_the_bank_twice_gives_no_duplicates(database_path):
    fixed_bank.save_missing_bank_exercises("possessive_pronouns", database_path)
    fixed_bank.save_missing_bank_exercises("possessive_pronouns", database_path)

    assert len(db.get_exercises_by_model("possessive_pronouns", fixed_bank.BANK_MODEL, database_path)) == 30
    assert db.get_exercises_by_model("adjective_position", fixed_bank.BANK_MODEL, database_path) == []


# ---------- the order (my rule, 2026-12-04) ----------

def make_try(verdict, day, help_level=1):
    return {"verdict": verdict, "help_level": help_level, "created_at": make_date(day, 10).isoformat()}


def test_never_answered_exercises_come_first_in_the_bank_order():
    last_first_tries = {2: make_try("wrong", 1)}

    assert fixed_bank.order_bank_exercises([1, 2, 3], last_first_tries) == [1, 3, 2]


def test_when_all_were_answered_the_wrong_ones_come_first_then_the_oldest():
    last_first_tries = {1: make_try("correct", 1), 2: make_try("wrong", 3), 3: make_try("correct", 2),
                        4: make_try("partial", 2), 5: make_try("correct", 6)}

    # Wrong or partial (oldest first): 4, 2. Then right (oldest first): 1, 3. The last answered (5) goes last.
    assert fixed_bank.order_bank_exercises([1, 2, 3, 4, 5], last_first_tries) == [4, 2, 1, 3, 5]


def test_an_answer_i_saw_comes_back_like_a_wrong_one():
    last_first_tries = {1: make_try("correct", 1), 2: make_try("correct", 2, 4), 3: make_try("correct", 5)}

    assert fixed_bank.order_bank_exercises([1, 2, 3], last_first_tries) == [2, 1, 3]


def test_the_last_answered_exercise_never_comes_straight_back():
    # Only one wrong exercise, answered last: it waits for one other exercise first.
    last_first_tries = {1: make_try("correct", 1), 2: make_try("wrong", 5)}

    assert fixed_bank.order_bank_exercises([1, 2], last_first_tries) == [1, 2]


def test_a_bank_of_one_exercise_still_gives_it():
    assert fixed_bank.order_bank_exercises([7], {7: make_try("wrong", 1)}) == [7]


# ---------- the bank in the database ----------

def test_the_first_exercise_is_the_first_of_the_bank(database_path):
    exercise_id, exercise = fixed_bank.choose_next_bank_exercise("adjective_position", database_path)

    assert exercise.prompt_text == fixed_bank.ADJECTIVE_BANK[0]["sentence"]


# Code check 1 of my review: a changed item never shows its old text again.
@pytest.mark.parametrize("changed_field, new_value", [("sentence", "I always eat ___ (peppers / red) at lunch."),
                                                      ("hint", "A new hint")])
def test_the_old_saved_exercise_of_a_changed_item_is_never_shown_again(database_path, monkeypatch, changed_field,
                                                                       new_value):
    old_order = fixed_bank.get_bank_order("adjective_position", database_path)
    old_first_id, old_first_exercise = old_order[0]
    changed_bank = list(fixed_bank.ADJECTIVE_BANK)
    changed_bank[0] = dict(changed_bank[0])
    changed_bank[0][changed_field] = new_value
    monkeypatch.setattr(fixed_bank, "ADJECTIVE_BANK", changed_bank)

    new_order = fixed_bank.get_bank_order("adjective_position", database_path)
    new_ids = []

    for exercise_id, exercise in new_order:
        new_ids.append(exercise_id)
        assert not (exercise.prompt_text == old_first_exercise.prompt_text
                    and exercise.hint == old_first_exercise.hint)

    assert old_first_id not in new_ids
    assert len(new_order) == 30
    # The 29 unchanged items keep their rows.
    for exercise_id, exercise in old_order[1:]:
        assert exercise_id in new_ids


# Code check 2 of my review: all 30 answered → the wrong ones first, then the ones answered longest ago.
def test_the_whole_order_when_all_30_were_answered(database_path):
    bank_exercises = fixed_bank.get_current_bank_exercises("possessive_pronouns", database_path)
    answer_days = {}

    # One answer per day, from 1 to 30 December, in a mixed order; positions 6 and 20 were wrong.
    mixed_positions = list(range(15, 30)) + list(range(0, 15))

    for day_number in range(30):
        position = mixed_positions[day_number]
        exercise_id = bank_exercises[position][0]
        verdict = "correct"

        if position == 6 or position == 20:
            verdict = "wrong"

        save_first_try(database_path, exercise_id, "possessive_pronouns", verdict, make_date(day_number + 1, 10))
        answer_days[exercise_id] = day_number + 1

    ordered_ids = []

    for exercise_id, exercise in fixed_bank.get_bank_order("possessive_pronouns", database_path):
        ordered_ids.append(exercise_id)

    # Position 20 was answered on day 6, position 6 on day 22: the older wrong one first.
    assert ordered_ids[:2] == [bank_exercises[20][0], bank_exercises[6][0]]

    right_days = []

    for exercise_id in ordered_ids[2:]:
        right_days.append(answer_days[exercise_id])

    assert right_days == sorted(right_days)
    assert len(ordered_ids) == 30


def test_a_wrong_first_try_comes_back_before_the_right_ones(database_path):
    fixed_bank.save_missing_bank_exercises("adjective_position", database_path)
    bank_exercises = db.get_exercises_by_model("adjective_position", fixed_bank.BANK_MODEL, database_path)
    # One answer per day, from 1 to 30 December; only the 5th one was wrong.
    for position in range(len(bank_exercises)):
        exercise_id = bank_exercises[position][0]
        verdict = "correct"

        if position == 4:
            verdict = "wrong"

        save_first_try(database_path, exercise_id, "adjective_position", verdict, make_date(position + 1, 10))

    next_exercise_id, next_exercise = fixed_bank.choose_next_bank_exercise("adjective_position", database_path)

    assert next_exercise_id == bank_exercises[4][0]


def test_a_sentence_reported_as_bad_never_comes_back(database_path):
    first_exercise_id, first_exercise = fixed_bank.choose_next_bank_exercise("possessive_pronouns", database_path)
    report = ProblemReport(exercise_id=first_exercise_id, submission_id=db.new_submission_id(), kind="bad_sentence")
    db.save_problem_report(report, database_path)

    next_exercise_id, next_exercise = fixed_bank.choose_next_bank_exercise("possessive_pronouns", database_path)

    assert next_exercise_id != first_exercise_id
    assert next_exercise.prompt_text == fixed_bank.POSSESSIVE_BANK[1]["sentence"]


# Bug found on 2026-12-05: the reported item was saved again as a new row (with no report) and came back at the end.
def test_a_reported_bank_item_is_never_saved_again(database_path):
    first_exercise_id, first_exercise = fixed_bank.choose_next_bank_exercise("possessive_pronouns", database_path)
    report = ProblemReport(exercise_id=first_exercise_id, submission_id=db.new_submission_id(), kind="bad_sentence")
    db.save_problem_report(report, database_path)

    for call_number in range(3):
        fixed_bank.choose_next_bank_exercise("possessive_pronouns", database_path)

    sentences_in_the_order = []

    for exercise_id, exercise in fixed_bank.get_bank_order("possessive_pronouns", database_path):
        sentences_in_the_order.append(exercise.prompt_text)

    with db.connect(database_path) as connection:
        saved_copies = connection.execute("SELECT COUNT(*) FROM exercises WHERE prompt_text = ?",
                                          (first_exercise.prompt_text,)).fetchone()[0]

    assert first_exercise.prompt_text not in sentences_in_the_order
    assert len(sentences_in_the_order) == len(fixed_bank.POSSESSIVE_BANK) - 1
    assert saved_copies == 1


# ---------- Practice ----------

def fail_if_the_ai_is_called(*arguments, **keyword_arguments):
    raise AssertionError("a fixed-bank skill never asks the AI")


def test_practice_takes_a_bank_skill_from_the_bank_with_no_ai(database_path, monkeypatch):
    monkeypatch.setattr(llm, "ask", fail_if_the_ai_is_called)

    # The level and topic I chose do not matter: a bank has its own level and no topic.
    exercise_id, exercise, notice = exercises.get_next_gap_exercise("B1", "possessive_pronouns", "travel",
                                                                    database_path)

    assert exercise.model == fixed_bank.BANK_MODEL
    assert notice == ""


# Code check 3 of my review: a bank skill is never paused.
def test_a_bank_skill_is_never_paused_even_by_hand(database_path, monkeypatch):
    from tutor import quality

    paused_skills = {"possessive_pronouns": "old reason", "there_is_are": "reason"}
    monkeypatch.setattr(quality, "MANUALLY_PAUSED_SKILLS", paused_skills)

    assert quality.find_paused_skill_ids(database_path) == ["there_is_are"]


def test_old_gemini_sentences_of_a_bank_skill_leave_the_stock(database_path):
    old_exercise = fixed_bank.get_bank_exercises("possessive_pronouns")[0].model_copy(
        update={"prompt_text": "My mother washes ___ car.", "model": "gemini-test", "topic": "daily life"})
    db.save_exercise(old_exercise, database_path)

    assert exercises.get_usable_stock("A2", None, None, database_path) == []


# ---------- questions_negatives (in the code 2026-12-07) ----------

def test_the_questions_negatives_bank_has_the_40_reviewed_items():
    bank_exercises = fixed_bank.get_bank_exercises("questions_negatives")
    kinds = []

    for item in fixed_bank.QUESTIONS_NEGATIVES_BANK:
        kinds.append(item["kind"])

    assert len(bank_exercises) == 40
    assert kinds.count("question_present") == 12
    assert kinds.count("question_past") == 10
    assert kinds.count("negative_present") == 6
    assert kinds.count("negative_past") == 6
    assert kinds.count("no_do") == 6


def test_every_negative_also_accepts_the_full_form():
    # My rule (2026-12-04): "does not drink" and "did not see" are right too.
    for item in fixed_bank.QUESTIONS_NEGATIVES_BANK:
        if item["kind"] == "negative_present":
            assert item["accepted"] == ["does not " + item["answer"].removeprefix("doesn't ")]

        if item["kind"] == "negative_past":
            assert item["accepted"] == ["did not " + item["answer"].removeprefix("didn't ")]


def test_the_questions_negatives_trap_is_graded_by_code_with_its_why():
    exercise = fixed_bank.get_bank_exercises("questions_negatives")[12]

    assert exercise.prompt_text == "Where ___ (you / go) on holiday last summer?"
    assert exercise.trap == "you went"
    assert exercise.trap_confirmed is True
    assert "a past question needs did before the subject" in exercise.trap_why
    assert exercise.trap_why.endswith("did you go.")
    assert exercise.model == fixed_bank.BANK_MODEL


def test_no_hint_gives_the_answer_or_do_does_did():
    for item in fixed_bank.QUESTIONS_NEGATIVES_BANK:
        hint_words = item["hint"].lower().split()

        for helper_word in ["do", "does", "did"]:
            assert helper_word not in hint_words


# ---------- modals_obligation and have_something_done (tutor/fixed_bank_more.py, 2026-12-15) ----------

def test_a_trap_of_the_new_banks_is_never_also_accepted():
    for skill_id in ["modals_obligation", "have_something_done", "used_to", "passive_reporting", "to_be",
                     "phrasal_verbs_common", "false_friends", "irregular_verbs", "dependent_prepositions",
                     "comparatives_superlatives", "present_perfect_for_since", "conditional_second",
                     "common_collocations", "prepositions_time", "make_do", "articles_a_an",
                     "relative_pronouns", "present_continuous", "articles_no_article",
                     "prepositions_place", "present_perfect", "phrasal_verbs_separable", "wish",
                     "conditional_first", "too_enough", "present_simple", "indirect_questions",
                     "adverb_position", "inversion",
                     "mixed_conditionals", "modals_deduction",
                     "past_continuous", "conditional_third"]:
        for exercise in fixed_bank.get_bank_exercises(skill_id):
            for accepted_answer in exercise.accepted_answers:
                assert not answers_match(accepted_answer, exercise.trap), exercise.prompt_text


def test_every_obligation_kind_has_its_own_trap_and_clue():
    clues = {"not_necessary": "(não ter de)", "past": "(ter de)", "necessary": "(ter de)",
             "not_allowed": "(não poder)"}

    for item in fixed_bank.OBLIGATION_BANK:
        assert "___ " + clues[item["kind"]] in item["sentence"], item["sentence"]


def test_have_something_done_gives_have_in_the_clue_and_its_why_names_the_trap():
    for exercise in fixed_bank.get_bank_exercises("have_something_done"):
        clue = exercise.prompt_text.split("(")[1].split(")")[0]

        assert "have" in clue.split(" / "), exercise.prompt_text
        assert exercise.trap in exercise.trap_why, exercise.prompt_text


def test_the_thief_item_has_its_own_why():
    exercise = find_bank_exercise("have_something_done", "He is upset")

    assert "he was the thief" in exercise.trap_why


# ---------- used_to and passive_reporting (2026-12-15) ----------

def test_the_used_to_clue_always_has_use_in_it():
    # With only "(live)", "lived" would be right too.
    assert skills.get_gap_clue("used_to") == "words"

    for exercise in fixed_bank.get_bank_exercises("used_to"):
        clue = exercise.prompt_text.split("(")[1].split(")")[0]

        assert "use" in clue.split(" / "), exercise.prompt_text


def test_didnt_used_to_is_never_a_trap():
    # Many native speakers write "didn't used to", so the code must not call it wrong.
    for exercise in fixed_bank.get_bank_exercises("used_to"):
        assert "didn't used to" not in exercise.trap
        assert not exercise.trap.startswith("did "), exercise.prompt_text


def test_it_is_never_the_subject_of_a_reporting_trap():
    # "It says that..." is right when "it" is a newspaper, so the trap has no subject at all.
    for exercise in fixed_bank.get_bank_exercises("passive_reporting"):
        assert not exercise.trap.startswith("it "), exercise.prompt_text


def test_the_whys_of_used_to_and_passive_reporting_name_the_trap():
    for skill_id in ["used_to", "passive_reporting"]:
        for exercise in fixed_bank.get_bank_exercises(skill_id):
            assert exercise.trap in exercise.trap_why, exercise.prompt_text


# ---------- to_be (2026-12-16) ----------

def test_every_to_be_item_has_a_portuguese_clue_that_fits_its_kind():
    assert skills.get_gap_clue("to_be") == "portuguese"

    clues = {"ter": ["ter", "não ter", "fazer"], "agreement": ["ser", "estar"], "born": ["nascer"]}

    for item in fixed_bank.TO_BE_BANK:
        clue = item["sentence"].split("(")[1].split(")")[0]

        assert clue in clues[item["kind"]], item["sentence"]


def test_every_to_be_answer_is_a_form_of_be_and_its_why_names_the_trap():
    forms_of_be = ["am", "is", "are", "was", "were", "be", "isn't"]

    for exercise in fixed_bank.get_bank_exercises("to_be"):
        assert exercise.expected_answer.split(" ")[0] in forms_of_be, exercise.prompt_text
        assert exercise.trap in exercise.trap_why, exercise.prompt_text


def test_six_wrong_to_be_answers_make_it_weak_and_new_sentences_are_left(database_path, monkeypatch):
    # The Step 3 "Done when", with no AI at all: every wrong answer is the trap.
    def fail_if_the_ai_is_called(*arguments, **named_arguments):
        raise AssertionError("the AI was called")

    monkeypatch.setattr(llm, "ask", fail_if_the_ai_is_called)
    seen_exercise_ids = []

    for answer_number in range(11):
        exercise_id, exercise, notice = exercises.get_next_gap_exercise("A2", "to_be", None, database_path)
        seen_exercise_ids.append(exercise_id)
        answer, expected_state = exercise.trap, "wrong"

        if answer_number >= 6:
            answer, expected_state = exercise.expected_answer, "correct"

        result = grading.grade_gap_answer(exercise_id, exercise, answer, 1, 10, database_path=database_path)
        assert result.state == expected_state, exercise.prompt_text

        if answer_number == 5:
            stats = mastery.load_skill_stats(database_path)
            assert mastery.get_skill_status(stats, "to_be") == "weak"
            assert mastery.recommend(stats, "A2") == ["to_be"]
            assert len(lessons.get_recent_mistakes("to_be", database_path)) == 5

    assert len(set(seen_exercise_ids)) == 11


# ---------- phrasal_verbs_common and false_friends (2026-12-16) ----------

def test_a_phrasal_verb_answer_is_the_trap_plus_a_small_word():
    assert skills.get_gap_clue("phrasal_verbs_common") == "base_word"

    for exercise in fixed_bank.get_bank_exercises("phrasal_verbs_common"):
        assert exercise.expected_answer.startswith(exercise.trap + " "), exercise.prompt_text


def test_every_false_friend_shows_the_portuguese_word_of_its_pair():
    for item in fixed_bank.FALSE_FRIENDS_BANK:
        assert "(" + item["pair"][0] + ")" in item["sentence"], item["sentence"]


def test_a_gap_only_sentence_never_goes_to_fix_the_error():
    # "She is actually working as a nurse" is right English: without the clue, nothing shows the mistake.
    gap_only_sentences = fixed_bank.get_gap_only_sentences()
    source_sentences = []

    for exercise in fix_error.get_bank_sources():
        source_sentences.append(exercise.prompt_text)

    assert len(gap_only_sentences) == 108

    for gap_only_sentence in gap_only_sentences:
        assert gap_only_sentence not in source_sentences

    assert "She works in a ___ (fábrica) that makes shoes." in source_sentences


# ---------- irregular_verbs and dependent_prepositions (2026-12-16) ----------

def test_every_irregular_verb_item_fits_its_three_forms():
    for item in fixed_bank.IRREGULAR_BANK:
        base_form, second_form, third_form = item["forms"].split(", ")

        assert "___ (" + base_form + ")" in item["sentence"], item["sentence"]

        if item["kind"] == "ed":
            assert item["answer"] == second_form
            assert item["trap"].endswith("ed")
            assert item["trap"] not in [second_form, third_form]
            continue

        assert item["kind"] == "third_form"
        assert item["answer"] == third_form
        assert item["trap"] == second_form


def test_every_preposition_item_has_no_clue_and_its_why_shows_the_english_pair():
    for item in fixed_bank.PREPOSITION_BANK:
        assert "(" not in item["sentence"], item["sentence"]
        assert contains_whole_words(item["english"], item["answer"]), item["sentence"]


# ---------- comparatives_superlatives and present_perfect_for_since (2026-12-16) ----------

def test_every_comparative_item_fits_its_kind():
    for item in fixed_bank.COMPARATIVE_BANK:
        adjective = item["sentence"].split("(")[1].split(")")[0]
        is_comparative = " than " in item["sentence"]

        assert item["trap"] in ["more " + adjective, "most " + adjective], item["sentence"]

        if item["kind"] == "er":
            assert is_comparative and item["answer"].endswith("er"), item["sentence"]

        if item["kind"] == "est":
            assert not is_comparative and item["answer"].endswith("est"), item["sentence"]

        if item["kind"] == "most":
            assert not is_comparative and item["answer"] == "most " + adjective, item["sentence"]

        if item["kind"] == "irregular":
            assert contains_whole_words(item["forms"], item["answer"]), item["sentence"]


def test_every_for_since_item_has_one_signal_and_a_have_or_has_answer():
    for item in fixed_bank.FOR_SINCE_BANK:
        has_since = " since " in item["sentence"]
        has_for_now = " for " in item["sentence"] and item["sentence"].endswith((" now.", " still works."))

        assert has_since or has_for_now, item["sentence"]
        assert item["answer"].split(" ")[0] in ["have", "has"], item["sentence"]


# ---------- conditional_second and common_collocations (2026-12-16) ----------

def test_would_is_in_the_trap_of_the_if_part_and_in_the_answer_of_the_main_part():
    kinds = []

    for item in fixed_bank.CONDITIONAL_BANK:
        kinds.append(item["kind"])

        if item["kind"] == "if":
            assert item["trap"].startswith("would "), item["sentence"]
            assert "would" not in item["answer"], item["sentence"]
            continue

        assert item["answer"].startswith("would "), item["sentence"]
        assert "would" not in item["trap"], item["sentence"]
        assert item["portuguese"], item["sentence"]

    assert kinds.count("if") == 15
    assert kinds.count("main") == 15


def test_every_collocation_shows_a_portuguese_clue():
    for item in fixed_bank.COLLOCATION_BANK:
        assert "___ (" in item["sentence"], item["sentence"]


# ---------- prepositions_time and make_do (2026-12-16) ----------

def test_every_time_answer_and_trap_end_with_the_words_in_the_brackets():
    expected_prepositions = {"day": "on ", "day_part": "on ", "clock": "at ", "long": "in ", "part": "in ",
                             "fixed": "at ", "none": ""}

    for item in fixed_bank.TIME_BANK:
        time_words = item["sentence"].split("(")[1].split(")")[0]

        assert item["answer"] == expected_prepositions[item["kind"]] + time_words, item["sentence"]
        assert item["trap"].endswith(" " + time_words), item["sentence"]


def test_every_make_do_item_names_the_word_that_decides():
    make_forms = ["make", "makes", "made", "making"]
    do_forms = ["do", "does", "did", "doing"]

    for item in fixed_bank.MAKE_DO_BANK:
        assert "___ (fazer)" in item["sentence"], item["sentence"]
        assert contains_whole_words(item["sentence"], item["thing"]), item["sentence"]

        # The same form of the other verb: made / did, never made / do.
        if item["answer"] in make_forms:
            assert item["trap"] == do_forms[make_forms.index(item["answer"])], item["sentence"]
        else:
            assert item["trap"] == make_forms[do_forms.index(item["answer"])], item["sentence"]


# ---------- articles_a_an and relative_pronouns (2026-12-16) ----------

def test_every_article_item_fits_its_kind():
    for item in fixed_bank.ARTICLE_BANK:
        clue_words = item["sentence"].split("(")[1].split(")")[0]

        assert item["answer"] in ["a " + clue_words, "an " + clue_words], item["sentence"]

        if item["kind"] == "missing":
            assert item["trap"] == clue_words, item["sentence"]

        if item["kind"] == "an_sound":
            assert item["answer"].startswith("an ") and item["trap"] == "a " + clue_words, item["sentence"]

        if item["kind"] == "a_sound":
            assert item["answer"].startswith("a ") and item["trap"] == "an " + clue_words, item["sentence"]


def test_every_relative_item_has_the_answer_and_trap_of_its_kind():
    answers_and_traps = {"person": ("who", "which"), "thing": ("that", "what"), "all": ("that", "what"),
                         "whose": ("whose", "who"), "comment": ("which", "what")}

    for item in fixed_bank.RELATIVE_BANK:
        assert "(" not in item["sentence"], item["sentence"]

        # Between commas "that" is the trap, so it is never accepted there.
        if item["kind"] == "comma":
            assert item["answer"] in ["who", "which"] and item["trap"] == "that", item["sentence"]
            continue

        assert (item["answer"], item["trap"]) == answers_and_traps[item["kind"]], item["sentence"]


# ---------- present_continuous and articles_no_article (2026-12-16) ----------

def test_the_ing_form_is_the_answer_for_now_and_the_trap_for_a_state():
    for item in fixed_bank.CONTINUOUS_BANK:
        if item["kind"] == "now":
            assert item["answer"].endswith("ing") and not item["trap"].endswith("ing"), item["sentence"]
            continue

        assert item["kind"] == "state"
        assert item["trap"].endswith("ing") and not item["answer"].endswith("ing"), item["sentence"]


def test_the_is_the_trap_except_for_the_seven_items_that_need_it():
    items_with_the = []

    for item in fixed_bank.NO_ARTICLE_BANK:
        clue_words = item["sentence"].split("(")[1].split(")")[0]

        if item["kind"] in ["the_place", "the_one"]:
            items_with_the.append(item)
            assert item["answer"] == "the " + clue_words and item["trap"] == clue_words, item["sentence"]
            continue

        assert item["answer"] == clue_words and item["trap"] == "the " + clue_words, item["sentence"]

    assert len(items_with_the) == 7


# ---------- prepositions_place and present_perfect (2026-12-16) ----------

def test_every_place_answer_and_trap_end_with_the_words_in_the_brackets():
    expected_prepositions = {"on": "on ", "at": "at ", "in": "in ", "fixed_in": "in ", "none": ""}

    for item in fixed_bank.PLACE_BANK:
        place_words = item["sentence"].split("(")[1].split(")")[0]

        assert item["answer"] == expected_prepositions[item["kind"]] + place_words, item["sentence"]
        assert item["trap"].endswith(" " + place_words), item["sentence"]


def test_a_finished_time_takes_the_past_simple_and_first_time_the_present_perfect():
    for item in fixed_bank.PRESENT_PERFECT_BANK:
        if item["kind"] == "finished":
            assert item["trap"].split(" ")[0] in ["have", "has"], item["sentence"]
            assert " " not in item["answer"], item["sentence"]
            assert item["time"].lower() in item["sentence"].lower(), item["sentence"]
            continue

        assert " time " in item["sentence"], item["sentence"]
        assert item["answer"].split(" ")[0] in ["have", "has"], item["sentence"]
        assert item["portuguese"], item["sentence"]


# ---------- phrasal_verbs_separable and wish (2026-12-16) ----------

def test_the_pronoun_is_in_the_middle_only_when_the_verb_splits():
    for item in fixed_bank.SEPARABLE_BANK:
        clue = item["sentence"].split("(")[1].split(")")[0]
        phrasal_verb, pronoun = clue.split(" / ")
        answer_words = item["answer"].split(" ")
        trap_words = item["trap"].split(" ")

        # The same three words in another order.
        assert sorted(answer_words) == sorted(trap_words), item["sentence"]
        assert phrasal_verb.split(" ")[1] in answer_words, item["sentence"]

        if item["kind"] == "split":
            assert answer_words[1] == pronoun and trap_words[2] == pronoun, item["sentence"]
            continue

        assert item["kind"] == "together"
        assert answer_words[2] == pronoun and trap_words[1] == pronoun, item["sentence"]


def test_every_wish_item_fits_its_kind():
    for item in fixed_bank.WISH_BANK:
        assert " wish" in item["sentence"] or item["sentence"].startswith("If only "), item["sentence"]

        if item["kind"] == "past":
            assert item["answer"].startswith("had ") and item["trap"].split(" ")[0] in ["have", "has"], item["sentence"]

        if item["kind"] == "would":
            assert item["trap"] == item["answer"].replace("would ", "will "), item["sentence"]

        if item["kind"] == "now":
            assert " " not in item["answer"] and " " not in item["trap"], item["sentence"]


# ---------- conditional_first and too_enough (2026-12-16) ----------

def test_will_is_the_trap_after_if_and_would_is_the_trap_in_the_other_part():
    for item in fixed_bank.FIRST_CONDITIONAL_BANK:
        if item["kind"] == "if":
            assert item["trap"].startswith("will ") and "will" not in item["answer"], item["sentence"]
            continue

        assert item["kind"] == "main"
        assert item["answer"].startswith("will "), item["sentence"]
        assert item["trap"] == item["answer"].replace("will ", "would "), item["sentence"]


def test_every_too_enough_item_fits_its_kind():
    for item in fixed_bank.TOO_ENOUGH_BANK:
        clue_words = item["sentence"].split("(")[1].split(")")[0]
        small_word, adjective = clue_words.split(" / ")
        expected_forms = {"enough": (adjective + " enough", "enough " + adjective),
                          "too": ("too " + adjective, "too much " + adjective),
                          "as_as": ("as " + adjective + " as", "as " + adjective + " than")}

        assert small_word == item["kind"].split("_")[0], item["sentence"]
        assert (item["answer"], item["trap"]) == expected_forms[item["kind"]], item["sentence"]
        assert item.get("only_gap", False) == (item["kind"] == "as_as"), item["sentence"]


# ---------- present_simple and indirect_questions (2026-12-16) ----------

def test_the_s_is_in_the_answer_for_one_person_and_in_the_trap_for_many():
    for item in fixed_bank.PRESENT_SIMPLE_BANK:
        base_verb = item["sentence"].split("(")[1].split(")")[0]

        assert item["subject"].lower() in item["sentence"].lower(), item["sentence"]

        if item["kind"] == "one":
            assert item["trap"] == base_verb and item["answer"].endswith("s"), item["sentence"]
            continue

        assert item["kind"] == "many"
        assert item["answer"] == base_verb and item["trap"].endswith("s"), item["sentence"]


def test_an_indirect_question_starts_with_its_subject_and_the_trap_with_the_verb():
    for item in fixed_bank.INDIRECT_BANK:
        subject = item["sentence"].split("(")[1].split(" / ")[0]

        assert item["answer"].startswith(subject + " "), item["sentence"]
        assert subject in item["trap"] and not item["trap"].startswith(subject), item["sentence"]

        if item["kind"] == "do":
            assert item["trap"].split(" ")[0] in ["do", "does", "did"], item["sentence"]


# ---------- adverb_position and inversion (2026-12-18) ----------

def test_the_adverb_clue_gives_the_trap_order_and_the_answer_moves_the_adverb_first():
    for item in fixed_bank.ADVERB_BANK:
        verb, adverb = item["sentence"].split("(")[1].split(")")[0].split(" / ")

        assert item["answer"].startswith(adverb + " " + verb), item["sentence"]
        assert item["trap"].startswith(verb) and item["trap"].endswith(" " + adverb), item["sentence"]
        assert item.get("only_gap", False) == (item["kind"] == "flexible"), item["sentence"]


def test_every_inversion_is_only_for_fill_the_gap_and_the_trap_keeps_the_normal_order():
    for item in fixed_bank.INVERSION_BANK:
        clue_words = item["sentence"].split("(")[1].split(")")[0].split(" / ")

        assert item["only_gap"], item["sentence"]
        assert item["trap"] == " ".join(clue_words), item["sentence"]
        assert item["answer"] != item["trap"], item["sentence"]
        assert (item["kind"] == "after") == ("opener" in item), item["sentence"]


# ---------- mixed_conditionals and modals_deduction (2026-12-18) ----------

def test_a_mixed_conditional_has_had_or_would_have_in_the_answer_and_a_past_time_word():
    past_time_words = ["last", "ago", "yesterday", "this morning", "2015", "as a child", "after university",
                       "on Sunday", "at the start"]

    for item in fixed_bank.MIXED_BANK:
        assert any(word in item["sentence"] for word in past_time_words), item["sentence"]

        if item["kind"] == "if_past":
            assert item["answer"].startswith("had ") and " " not in item["trap"], item["sentence"]
            continue

        assert item["kind"] == "result_past"
        assert item["answer"].startswith("would have ") and item["trap"].startswith("would "), item["sentence"]


def test_a_past_deduction_is_the_modal_plus_have_and_the_trap_is_the_clue_words():
    for item in fixed_bank.DEDUCTION_BANK:
        modal, verb = item["sentence"].split("(")[1].split(")")[0].split(" / ")

        assert item["trap"] == modal + " " + verb, item["sentence"]
        assert item["only_gap"], item["sentence"]
        assert item["answer"].startswith(modal + " have "), item["sentence"]


# ---------- past_continuous (2026-12-18) ----------

def test_an_unfinished_action_is_was_ing_and_a_state_verb_never_takes_ing():
    for item in fixed_bank.PAST_CONTINUOUS_BANK:
        if item["kind"] == "unfinished":
            assert item["answer"].split(" ")[0] in ["was", "were"] and item["answer"].endswith("ing"), item["sentence"]
            assert item["only_gap"], item["sentence"]
            continue

        assert item["kind"] == "state"
        assert item["trap"].split(" ")[0] in ["was", "were"] and item["trap"].endswith("ing"), item["sentence"]
        assert not item.get("only_gap", False), item["sentence"]


# ---------- conditional_third (2026-12-18) ----------

def test_a_third_conditional_has_a_past_time_word_in_the_part_with_the_gap():
    past_time_words = ["last", "ago", "yesterday", "on Saturday", "on Monday", "on Sunday", "in January",
                       "yesterday's"]

    for item in fixed_bank.THIRD_CONDITIONAL_BANK:
        if_part, result_part = item["sentence"].split(", ", 1)
        part_with_gap = if_part if "___" in if_part else result_part

        assert any(word in part_with_gap for word in past_time_words), item["sentence"]

        if item["kind"] == "result":
            assert "___" in result_part, item["sentence"]
            assert item["answer"].startswith("would have ") and item["trap"].startswith("would "), item["sentence"]
            continue

        assert item["kind"] == "if" and "___" in if_part, item["sentence"]
        assert item["answer"].startswith("had ") and " " not in item["trap"], item["sentence"]
