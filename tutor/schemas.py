"""Pydantic models: the exact shape of every AI answer, and of every database record (Exercise, Attempt).

Pydantic fields need type annotations: this is the one exception to the "no type hints" rule in CLAUDE.md.
Creating a model needs field names (Attempt(verdict="wrong", ...)): Pydantic does not accept positional values.
"""

import re
from datetime import datetime, timezone
from typing import ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from tutor import skills

# ---------- shared checks ----------

def check_skill_id_exists(skill_id):
    if not skills.is_valid_skill_id(skill_id):
        raise ValueError("unknown skill id: " + skill_id)

    return skill_id


def convert_to_utc(moment):
    # Every date is stored in UTC. A date without a time zone is refused, because we cannot know its real time.
    if moment is None:
        return None

    if moment.tzinfo is None:
        raise ValueError("a date needs a time zone, for example datetime.now(timezone.utc)")

    return moment.astimezone(timezone.utc)


def normalize_answer(answer_text):
    # For comparing answers: small letters, no spaces at the ends, one space between words.
    small_letters_text = answer_text.strip().lower()
    normalized_text = " ".join(small_letters_text.split())

    return normalized_text


def contains_whole_words(text, words):
    # True if "words" appears in "text" as whole words, ignoring capital letters.
    # "am" is found in "I am here" but not in "the same verb".
    pattern = r"\b" + re.escape(normalize_answer(words)) + r"\b"

    return re.search(pattern, normalize_answer(text)) is not None


# ---------- database records ----------

class Exercise(BaseModel):
    """One row of the "exercises" table."""

    # Unknown fields are refused, so a typo in a field name cannot pass silently.
    # validate_assignment: a field changed later (exercise.level = "B1") is checked too.
    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    section: Literal["practice", "learn", "writing", "listening", "translate", "review", "speaking"]
    exercise_type: Literal["gap", "fix_error", "word_order"] | None = None
    skill_id: str
    level: Literal["A2", "B1", "B2", "C1"]
    topic: str | None = None
    sub_topic: str | None = None
    prompt_text: str = Field(min_length=1)
    expected_answer: str | None = None
    accepted_answers: list[str] = Field(default_factory=list)
    hint: str | None = None
    # The likely wrong answer and why it is wrong (database version 3). Empty for older exercises.
    trap: str | None = None
    trap_why: str | None = None
    # True only when the code may grade the trap by itself, with no AI (database version 4). A trap from a reviewed
    # pair list starts confirmed; any other trap is confirmed after the AI grader also says it is wrong.
    trap_confirmed: bool = False
    model: str | None = None
    prompt_version: str | None = None
    created_at: datetime | None = None

    @field_validator("skill_id")
    @classmethod
    def skill_id_must_exist(cls, skill_id):
        return check_skill_id_exists(skill_id)

    @field_validator("created_at")
    @classmethod
    def created_at_must_be_utc(cls, created_at):
        return convert_to_utc(created_at)

    @model_validator(mode="after")
    def a_confirmed_trap_needs_a_trap(self):
        if self.trap_confirmed and (not self.trap or not self.trap_why):
            raise ValueError("trap_confirmed needs a trap and a trap_why")

        return self

    @model_validator(mode="after")
    def practice_needs_an_exercise_type(self):
        # Without it, get_unanswered_exercises() could never find the exercise again.
        if self.section == "practice" and self.exercise_type is None:
            raise ValueError("a practice exercise needs an exercise_type (gap, fix_error or word_order)")

        return self


class Attempt(BaseModel):
    """One row of the "attempts" table: one answer (or one part of an answer) about one skill."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    submission_id: str = Field(min_length=1)
    exercise_id: int
    section: Literal["practice", "learn", "writing", "listening", "translate", "review", "speaking"]
    skill_id: str
    # "study" (2026-12-07, my decision (b)): Sort the sentences on Learn, saved but never scored (tutor/sorting.py).
    source: Literal["targeted", "detected", "study"]
    your_answer: str
    verdict: Literal["correct", "partial", "wrong"]
    error_type: Literal["grammar", "vocabulary", "spelling", "word_order", "naturalness"] | None = None
    explanation: str = ""
    mistake_text: str | None = None
    correction: str | None = None
    hint_used: bool = False
    # The highest step of the help ladder I used, 1 to 4 (database version 4, tutor/help_ladder.py). Empty in the
    # rows saved before 2026-11-22. (1 to 5 for a few hours on 2026-11-22, with an options step that was removed.)
    help_level: int | None = Field(default=None, ge=1, le=4)
    # "Try again" mode (database version 5): which try of the exercise this answer is (1 to 3), and the
    # submission_id of try 1, which links the tries. Only try 1 counts for mastery. first_submission_id None = this
    # answer is its own first try (db.save_attempts() writes its own submission_id).
    try_number: int = Field(default=1, ge=1, le=3)
    first_submission_id: str | None = None
    seconds_taken: float | None = Field(default=None, ge=0)
    graded_by: Literal["code", "ai"]
    model: str | None = None
    prompt_version: str | None = None
    created_at: datetime | None = None

    @field_validator("skill_id")
    @classmethod
    def skill_id_must_exist(cls, skill_id):
        return check_skill_id_exists(skill_id)

    @field_validator("created_at")
    @classmethod
    def created_at_must_be_utc(cls, created_at):
        return convert_to_utc(created_at)

    @model_validator(mode="after")
    def a_later_try_must_point_to_its_first_try(self):
        # Try 2 or 3 is a NEW submission, linked to the submission of try 1.
        if self.try_number == 1:
            if self.first_submission_id not in [None, self.submission_id]:
                raise ValueError("try 1 is its own first try: first_submission_id must be its submission_id")

            return self

        if not self.first_submission_id:
            raise ValueError("try " + str(self.try_number) + " needs the first_submission_id of try 1")

        if self.first_submission_id == self.submission_id:
            raise ValueError("try " + str(self.try_number) + " needs its own submission_id, not the one of try 1")

        return self

    @model_validator(mode="after")
    def error_type_must_match_verdict(self):
        if self.verdict == "correct" and self.error_type not in [None, "naturalness"]:
            raise ValueError("a correct answer can only have the error type naturalness, or none")

        if self.verdict != "correct" and self.error_type is None:
            raise ValueError("a wrong or partial answer needs an error type")

        if self.verdict != "correct" and self.error_type == "naturalness":
            raise ValueError("naturalness is only for correct sentences")

        if self.error_type == "naturalness" and self.source != "detected":
            raise ValueError("a naturalness row is always detected, never targeted")

        return self

    @model_validator(mode="after")
    def model_must_match_grader(self):
        if self.graded_by == "code" and (self.model is not None or self.prompt_version is not None):
            raise ValueError("graded by code: model and prompt_version must stay empty")

        if self.graded_by == "ai" and (self.model is None or self.prompt_version is None):
            raise ValueError("graded by ai: model and prompt_version are required")

        return self


class ProblemReport(BaseModel):
    """One row of the "problem_reports" table: I tell the app that a sentence or a grade was bad (Step 2, Part 3).

    bad_sentence: the exercise itself is wrong (two answers fit, no clear signal...). It never comes back.
    wrong_grade: the sentence is fine, but the verdict or the explanation was wrong. Useful for the gold file.
    """

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    exercise_id: int
    submission_id: str = Field(min_length=1)
    kind: Literal["bad_sentence", "wrong_grade"]
    your_answer: str = ""
    comment: str = ""
    created_at: datetime | None = None

    @field_validator("created_at")
    @classmethod
    def created_at_must_be_utc(cls, created_at):
        return convert_to_utc(created_at)


# ---------- AI answers ----------

class GapExerciseDraft(BaseModel):
    """One fill-the-gap exercise, exactly as the AI must return it.

    The AI does NOT return skill_id or level: the code chose them before asking (PLAN.md, Step 2).
    """

    # Unknown fields are refused: if the AI adds skill_id or misspells a field, the answer is invalid
    # and llm.py retries.
    model_config = ConfigDict(extra="forbid")

    # Sentences already saved for this skill. A ClassVar is not a field: the AI never sees it, and Pydantic needs
    # the ClassVar annotation to know that. Empty here; make_gap_exercise_draft_schema() fills it.
    used_sentences: ClassVar[tuple] = ()

    # The clue type of the skill (skills.GAP_CLUES): "base_word", "words", "portuguese" or "none".
    # Empty = no clue check (the Step 1 prompt, kept as a record). make_gap_exercise_draft_schema() fills it.
    gap_clue: ClassVar[str] = ""

    # The field order is the order the AI writes them: it names the signal right after the sentence,
    # before the answer. signal = the exact words of the sentence that make the tested form the only natural one.
    sentence: str
    signal: str
    expected_answer: str
    accepted_answers: list[str] = Field(default_factory=list)
    # The wrong answer a Portuguese speaker would most likely write, and why it is wrong (Step 2, Part 3b).
    # If my answer is the trap, the code grades it with trap_why: no AI request.
    trap: str
    trap_why: str
    hint: str

    @field_validator("trap", "trap_why")
    @classmethod
    def trap_fields_must_not_be_empty(cls, text, validation_info):
        if text.strip() == "":
            raise ValueError("the " + validation_info.field_name + " is empty")

        return text.strip()

    @field_validator("sentence")
    @classmethod
    def sentence_must_have_exactly_one_gap(cls, sentence):
        # Exactly three underscores in the whole sentence, together: "___". So "____" or "a_b ___" are refused.
        if sentence.count("_") != 3 or "___" not in sentence:
            raise ValueError("the sentence needs exactly one gap written as ___ : " + sentence)

        return sentence

    @field_validator("expected_answer")
    @classmethod
    def expected_answer_must_not_be_empty(cls, expected_answer):
        if expected_answer.strip() == "":
            raise ValueError("the expected answer is empty")

        return expected_answer.strip()

    @field_validator("hint")
    @classmethod
    def hint_must_not_be_empty(cls, hint):
        if hint.strip() == "":
            raise ValueError("the hint is empty")

        return hint.strip()

    @field_validator("signal")
    @classmethod
    def signal_must_not_be_empty(cls, signal):
        # Spaces and a final full stop or comma are removed: "every morning." → "every morning".
        clean_signal = signal.strip().strip(".,;:!?").strip()

        if clean_signal == "":
            raise ValueError("the signal is empty")

        return clean_signal

    @model_validator(mode="after")
    def signal_must_be_real_words_of_the_sentence(self):
        # The signal must be words the learner can SEE: not the gap, not the verb in brackets.
        if "_" in self.signal:
            raise ValueError("the signal is the gap: " + self.signal)

        if self.signal_is_the_add_words_clue():
            return self

        if "(" in self.signal or ")" in self.signal:
            raise ValueError("the signal contains the verb in brackets: " + self.signal)

        for bracket_text in re.findall(r"\(([^)]*)\)", self.sentence):
            if normalize_answer(self.signal) == normalize_answer(bracket_text):
                raise ValueError("the signal is the verb in brackets: " + self.signal)

        if not contains_whole_words(self.sentence, self.signal):
            raise ValueError("the signal is not in the sentence: " + self.signal)

        return self

    def find_gap_clue(self):
        # The clue type of the draft schema. GapExercise (below) finds it from its skill_id instead.
        return self.gap_clue

    def signal_is_the_add_words_clue(self):
        # add_words only (decision 5, 2026-11-19): the words in brackets decide the answer ("in" before
        # "the evening", "on" before "Monday", nothing before "last week"), so they may be the signal.
        # Found in the demo: 4 of 5 signals were the words in brackets, and the whole batch was refused.
        if self.find_gap_clue() != "add_words":
            return False

        signal_without_brackets = self.signal.strip("()").strip()

        for bracket_text in re.findall(r"\(([^)]*)\)", self.sentence):
            if normalize_answer(signal_without_brackets) == normalize_answer(bracket_text):
                return True

        return False

    @model_validator(mode="after")
    def accepted_answers_must_be_clean(self):
        seen_answers = [normalize_answer(self.expected_answer)]

        for accepted_answer in self.accepted_answers:
            normalized_accepted_answer = normalize_answer(accepted_answer)

            if normalized_accepted_answer == "":
                raise ValueError("accepted_answers has an empty item")

            if normalized_accepted_answer == normalize_answer(self.expected_answer):
                raise ValueError("accepted_answers repeats the expected answer: " + accepted_answer)

            if normalized_accepted_answer in seen_answers:
                raise ValueError("accepted_answers has a duplicate: " + accepted_answer)

            seen_answers.append(normalized_accepted_answer)

        return self

    @model_validator(mode="after")
    def trap_must_be_a_wrong_answer(self):
        # The trap is graded as wrong in code, so it can never be a correct answer.
        correct_answers = [self.expected_answer] + self.accepted_answers

        for correct_answer in correct_answers:
            if normalize_answer(self.trap) == normalize_answer(correct_answer):
                raise ValueError("the trap is a correct answer: " + self.trap)

        return self

    @model_validator(mode="after")
    def hint_must_not_give_the_answer(self):
        if contains_whole_words(self.hint, self.expected_answer):
            raise ValueError("the hint gives the expected answer: " + self.hint)

        for accepted_answer in self.accepted_answers:
            if contains_whole_words(self.hint, accepted_answer):
                raise ValueError("the hint gives an accepted answer: " + self.hint)

        return self

    @model_validator(mode="after")
    def clue_must_match_the_skill(self):
        # The brackets must be the clue type of the skill (Step 2, Part 3b). Round brackets only: the grader
        # removes the clue "___ (...)" before checking quotes, and does not know square brackets.
        if self.gap_clue == "":
            return self

        if "[" in self.sentence or "]" in self.sentence:
            raise ValueError("the sentence has square brackets; the clue needs round brackets: " + self.sentence)

        bracket_texts = re.findall(r"\(([^)]*)\)", self.sentence)

        if self.gap_clue == "none":
            if len(bracket_texts) > 0:
                raise ValueError("this skill has no clue, but the sentence has brackets: " + self.sentence)

            return self

        if len(bracket_texts) != 1 or re.search(r"___ ?\([^)]*\S[^)]*\)", self.sentence) is None:
            raise ValueError("the sentence needs one clue in round brackets right after the gap: " + self.sentence)

        if self.gap_clue == "portuguese":
            self.check_the_portuguese_clue_has_no_answer(bracket_texts[0])

        if self.gap_clue == "add_words":
            self.check_the_answers_end_with_the_clue(bracket_texts[0])

        return self

    def check_the_answers_end_with_the_clue(self, bracket_text):
        # (last week) → "last week"; (life) → "Life"; (engineer) → "an engineer". Capital letters do not matter.
        clue_words = normalize_answer(bracket_text)

        for answer in [self.expected_answer] + self.accepted_answers:
            answer_words = normalize_answer(answer)

            if answer_words != clue_words and not answer_words.endswith(" " + clue_words):
                raise ValueError("the answer does not end with the words in brackets: " + answer + " / ("
                                 + bracket_text + ")")

    def check_the_portuguese_clue_has_no_answer(self, bracket_text):
        # (fazer) is a clue; (make) would give the answer away.
        for answer in [self.expected_answer] + self.accepted_answers:
            if contains_whole_words(bracket_text, answer):
                raise ValueError("the Portuguese clue contains the English answer: (" + bracket_text + ")")

    @model_validator(mode="after")
    def sentence_must_be_new(self):
        # Same sentence after normalizing (capital letters, spaces) = already used = an invalid answer.
        for used_sentence in self.used_sentences:
            if normalize_answer(used_sentence) == normalize_answer(self.sentence):
                raise ValueError("this sentence was already used for this skill: " + self.sentence)

        return self


def make_gap_exercise_draft_schema(sentences_already_saved, gap_clue_of_the_skill=""):
    # A copy of GapExerciseDraft that also refuses the sentences already saved for this skill, and checks the
    # clue type of the skill ("" = no clue check). The JSON schema sent to the AI is the same: ClassVars are
    # not fields. The arguments have other names on purpose: inside a class body, Python cannot read a function
    # argument with the same name as the class attribute being defined (NameError).
    class NewGapExerciseDraft(GapExerciseDraft):
        used_sentences: ClassVar[tuple] = tuple(sentences_already_saved)
        gap_clue: ClassVar[str] = gap_clue_of_the_skill

    return NewGapExerciseDraft


# ---------- AI answers: a batch of exercises (one request, 5 exercises) ----------

class GapExerciseItem(BaseModel):
    """One exercise of a batch, as the AI sends it: the same fields as GapExerciseDraft, but NO checks yet.

    Why: if the list used GapExerciseDraft, one bad item would make the whole batch invalid and we would lose
    the 4 good ones. So the batch accepts any item of the right shape, and split_gap_exercise_items() checks
    each item alone.
    """

    model_config = ConfigDict(extra="forbid")

    sentence: str
    signal: str
    expected_answer: str
    accepted_answers: list[str] = Field(default_factory=list)
    trap: str
    trap_why: str
    hint: str


def describe_validation_error(error):
    # A short reason for the log: "the hint gives the expected answer: ...; the expected answer is empty"
    error_messages = []

    for error_details in error.errors():
        error_messages.append(error_details["msg"].removeprefix("Value error, "))

    return "; ".join(error_messages)


def split_gap_exercise_items(items, draft_schema):
    # Checks each item ALONE with the strict draft schema.
    # Returns (valid_items, rejected_items):
    #   valid_items:    a list of (position in the batch, validated draft)
    #   rejected_items: a list of {"position", "reason", "item"}, for the log
    # The position is kept so the code knows which sub-topic each exercise was written for.
    valid_items = []
    rejected_items = []
    sentences_in_this_batch = []

    for position, item in enumerate(items):
        try:
            draft = draft_schema(**item.model_dump())
        except ValidationError as error:
            rejected_items.append({"position": position, "reason": describe_validation_error(error),
                                   "item": item.model_dump()})
            continue

        normalized_sentence = normalize_answer(draft.sentence)

        if normalized_sentence in sentences_in_this_batch:
            rejected_items.append({"position": position, "reason": "the same sentence twice in one batch",
                                   "item": item.model_dump()})
            continue

        sentences_in_this_batch.append(normalized_sentence)
        valid_items.append((position, draft))

    return valid_items, rejected_items


class GapExerciseBatch(BaseModel):
    """The AI's answer to the batch prompt: a list of fill-the-gap exercises on ONE skill."""

    model_config = ConfigDict(extra="forbid")

    # The strict schema each item must pass. make_gap_exercise_batch_schema() puts in one that also knows
    # the sentences already saved. A ClassVar: the AI never sees it.
    strict_draft_schema: ClassVar[type] = GapExerciseDraft

    exercises: list[GapExerciseItem]

    @model_validator(mode="after")
    def at_least_one_exercise_must_be_valid(self):
        # Some bad items are fine (they are dropped later). ZERO good items = an invalid answer,
        # so llm.ask() retries once, like any bad answer.
        valid_items, rejected_items = split_gap_exercise_items(self.exercises, self.strict_draft_schema)

        if len(valid_items) == 0:
            reasons = []

            for rejected_item in rejected_items:
                reasons.append(rejected_item["reason"])

            raise ValueError("no valid exercise in the batch: " + " | ".join(reasons))

        return self


def make_gap_exercise_batch_schema(sentences_already_saved, gap_clue_of_the_skill):
    # A copy of GapExerciseBatch whose items must also be new sentences for this skill, with the skill's clue.
    # Different local name on purpose (see make_gap_exercise_draft_schema): no NameError in the class body.
    new_draft_schema = make_gap_exercise_draft_schema(sentences_already_saved, gap_clue_of_the_skill)

    class NewGapExerciseBatch(GapExerciseBatch):
        strict_draft_schema: ClassVar[type] = new_draft_schema

    return NewGapExerciseBatch


class GapExercise(GapExerciseDraft):
    """A draft from the AI + the skill and level chosen by the code. Every draft check still applies."""

    skill_id: str
    level: Literal["A2", "B1", "B2", "C1"]

    @field_validator("skill_id")
    @classmethod
    def skill_id_must_be_a_fill_the_gap_skill(cls, skill_id):
        # Only active learning skills, never general skills, never capitalization (PLAN.md, Step 2).
        if skill_id not in skills.get_fill_the_gap_skill_ids():
            raise ValueError("this skill id cannot be used in fill the gap: " + skill_id)

        return skill_id

    def find_gap_clue(self):
        # Bug found on 2026-12-03: GapExercise has the empty gap_clue of GapExerciseDraft, so an add_words draft
        # whose signal is the words in brackets passed the draft check and then FAILED here, which crashed the
        # whole batch (articles_a_an: "the signal is the verb in brackets: new manager"). The skill knows its clue.
        # Only the signal check uses this: the clue check itself already ran on the draft.
        if self.gap_clue != "":
            return self.gap_clue

        return skills.get_gap_clue(self.skill_id)


# ---------- AI answers: grading a fill-the-gap answer (Step 2, Part 2) ----------

# The skills whose mistakes are written with the error type "spelling" (and the only ones that may use it).
SPELLING_SKILL_IDS = ["spelling", "capitalization"]


def strip_text(text):
    # The AI sometimes adds spaces at the ends. An empty text stays empty.
    return text.strip()


class DetectedMistake(BaseModel):
    """A slip in my answer that belongs to ANOTHER skill than the tested one: "writed" → irregular_verbs.

    One per answer at most. It becomes a "detected" row in the attempts table, with verdict wrong.
    """

    model_config = ConfigDict(extra="forbid")

    # make_gap_grade_schema() replaces this str with an enum of the allowed skill ids, for the AI.
    skill_id: str
    error_type: Literal["grammar", "vocabulary", "spelling", "word_order"]
    mistake_text: str = Field(min_length=1)
    correction: str = Field(min_length=1)

    @field_validator("mistake_text", "correction")
    @classmethod
    def remove_spaces_at_the_ends(cls, text):
        return strip_text(text)

    @field_validator("skill_id")
    @classmethod
    def skill_id_must_be_a_learning_skill(cls, skill_id):
        # The enum already limits the AI, but the code checks in all cases (CLAUDE.md, rule 2).
        learning_skill_ids = []

        for skill in skills.get_learning_skills():
            learning_skill_ids.append(skill["id"])

        if skill_id not in learning_skill_ids:
            raise ValueError("detected_mistake.skill_id is not an active learning skill: " + skill_id)

        return skill_id

    @model_validator(mode="after")
    def spelling_error_type_only_for_spelling_skills(self):
        # "finised" → spelling + error type spelling. "writed" → irregular_verbs + grammar, never spelling.
        if self.skill_id in SPELLING_SKILL_IDS and self.error_type != "spelling":
            raise ValueError("the skill " + self.skill_id + " needs the error type spelling")

        if self.skill_id not in SPELLING_SKILL_IDS and self.error_type == "spelling":
            raise ValueError("the error type spelling is only for the skills spelling and capitalization")

        return self


class GapGrade(BaseModel):
    """The AI's grade of ONE fill-the-gap answer that the code could not check (no exact match).

    Rules (PLAN.md, Step 2, "Check answers"):
    - wrong or partial: error_type, mistake_text, correction, why_wrong and rule are all required.
    - correct: those five stay empty.
    - correct with no detected mistake: note is required. The AI is only called when my answer is NOT the expected
      or an accepted answer, so a correct verdict always means "also right", and note says why.
    """

    model_config = ConfigDict(extra="forbid")

    # The tested skill. A ClassVar, so the AI never sees it. make_gap_grade_schema() fills it.
    tested_skill_id: ClassVar[str] = ""

    verdict: Literal["correct", "partial", "wrong"]
    error_type: Literal["grammar", "vocabulary", "spelling", "word_order"] | None = None
    mistake_text: str = ""
    correction: str = ""
    why_wrong: str = ""
    rule: str = ""
    note: str = ""
    corrected_sentence: str = Field(min_length=1)
    other_good_answers: list[str] = Field(default_factory=list)
    memory_tip: str = ""
    detected_mistake: DetectedMistake | None = None

    @field_validator("mistake_text", "correction", "why_wrong", "rule", "note", "corrected_sentence", "memory_tip")
    @classmethod
    def remove_spaces_at_the_ends(cls, text):
        return strip_text(text)

    @field_validator("corrected_sentence")
    @classmethod
    def corrected_sentence_must_have_no_gap(cls, corrected_sentence):
        if corrected_sentence == "":
            raise ValueError("corrected_sentence is empty")

        if "___" in corrected_sentence:
            raise ValueError("corrected_sentence still has the gap: " + corrected_sentence)

        return corrected_sentence

    @field_validator("other_good_answers")
    @classmethod
    def other_good_answers_must_have_no_empty_item(cls, other_good_answers):
        for good_answer in other_good_answers:
            if good_answer.strip() == "":
                raise ValueError("other_good_answers has an empty item")

        return other_good_answers

    @model_validator(mode="after")
    def explanation_fields_must_match_the_verdict(self):
        explanation_fields = {"error_type": self.error_type or "", "mistake_text": self.mistake_text,
                              "correction": self.correction, "why_wrong": self.why_wrong, "rule": self.rule}

        if self.verdict == "correct":
            for field_name, field_value in explanation_fields.items():
                if field_value != "":
                    raise ValueError("the verdict is correct, so " + field_name + " must be empty")

            return self

        for field_name, field_value in explanation_fields.items():
            if field_value == "":
                raise ValueError("the verdict is " + self.verdict + ", so " + field_name + " is required")

        return self

    @model_validator(mode="after")
    def note_required_when_also_right(self):
        # With a detected slip ("finised", "have went") the answer is right WITH a slip: the reminder says it.
        if self.verdict == "correct" and self.detected_mistake is None and self.note == "":
            raise ValueError("the verdict is correct but the answer differs from the expected one: note is required")

        return self

    @model_validator(mode="after")
    def spelling_error_type_only_when_spelling_is_tested(self):
        # "writed" in a past simple exercise is a grammar mistake, never spelling (PLAN.md, Step 2).
        # So the MAIN mistake can be of the type spelling only when the exercise tests spelling or capitalization.
        # A typo in another exercise ("has finised") is a correct verdict + a detected spelling mistake.
        if self.error_type != "spelling":
            return self

        if self.tested_skill_id in SPELLING_SKILL_IDS:
            return self

        raise ValueError("the error type spelling is only for an exercise that tests spelling or capitalization."
                         + " A typo in another exercise is a detected mistake.")

    @model_validator(mode="after")
    def detected_mistake_must_be_another_skill(self):
        if self.detected_mistake is None:
            return self

        if self.detected_mistake.skill_id == self.tested_skill_id:
            raise ValueError("detected_mistake is the tested skill itself: " + self.tested_skill_id
                             + ". A mistake on the tested skill is the verdict, not a detected mistake.")

        return self


def get_detectable_skill_ids(tested_skill_id):
    # The skills a detected mistake can use: every active learning skill except the tested one.
    detectable_skill_ids = []

    for skill in skills.get_learning_skills():
        if skill["id"] != tested_skill_id:
            detectable_skill_ids.append(skill["id"])

    return detectable_skill_ids


def make_gap_grade_schema(tested_skill_id):
    # A copy of GapGrade for ONE tested skill:
    # - detected_mistake.skill_id becomes an enum of the allowed ids, so the AI cannot invent one;
    # - the code knows the tested skill (a detected mistake must be another skill).
    # Different local names on purpose (see make_gap_exercise_draft_schema): no NameError in the class body.
    # Literal[("a", "b")] is the same as Literal["a", "b"]: this is how a Literal is built from a list.
    allowed_skill_ids = Literal[tuple(get_detectable_skill_ids(tested_skill_id))]
    skill_id_for_this_grade = tested_skill_id

    class NewDetectedMistake(DetectedMistake):
        skill_id: allowed_skill_ids

    class NewGapGrade(GapGrade):
        tested_skill_id: ClassVar[str] = skill_id_for_this_grade
        detected_mistake: NewDetectedMistake | None = None

    return NewGapGrade


# ---------- the judges of the gold file (Part 4, 2026-12-05) ----------

# "No slip of another skill" in a judge's answer.
NO_DETECTED_SKILL = "none"


class JudgeGapVerdict(BaseModel):
    """A judge's verdict on ONE gold row: the verdict, the skill of a slip of another skill (or "none"), a reason."""

    model_config = ConfigDict(extra="forbid")

    # The tested skill of the row. make_judge_gap_verdict_schema() fills it; the AI never sees it.
    tested_skill_id: ClassVar[str] = ""

    verdict: Literal["correct", "partial", "wrong"]
    # make_judge_gap_verdict_schema() replaces this str with an enum of the allowed ids, for the AI.
    detected_skill_id: str
    reason: str = Field(min_length=1)

    @field_validator("detected_skill_id")
    @classmethod
    def detected_skill_must_be_a_learning_skill_or_none(cls, skill_id):
        # The enum already limits the AI, but the code checks in all cases (CLAUDE.md, rule 2).
        if skill_id == NO_DETECTED_SKILL:
            return skill_id

        learning_skill_ids = []

        for skill in skills.get_learning_skills():
            learning_skill_ids.append(skill["id"])

        if skill_id not in learning_skill_ids:
            raise ValueError("detected_skill_id is not an active learning skill: " + skill_id)

        return skill_id

    @model_validator(mode="after")
    def detected_skill_must_be_another_skill(self):
        if self.detected_skill_id == self.tested_skill_id:
            raise ValueError("detected_skill_id is the tested skill itself: " + self.tested_skill_id)

        return self


def make_judge_gap_verdict_schema(tested_skill_id):
    # A copy of JudgeGapVerdict for ONE row: detected_skill_id becomes an enum (every other learning skill, or none).
    # Different local names on purpose (see make_gap_exercise_draft_schema): no NameError in the class body.
    allowed_skill_ids = Literal[tuple(get_detectable_skill_ids(tested_skill_id) + [NO_DETECTED_SKILL])]
    skill_id_for_this_row = tested_skill_id

    class NewJudgeGapVerdict(JudgeGapVerdict):
        tested_skill_id: ClassVar[str] = skill_id_for_this_row
        detected_skill_id: allowed_skill_ids

    return NewJudgeGapVerdict


# ---------- the blind solver (strategy a, 2026-12-03) ----------

class BlindSolveAnswer(BaseModel):
    """The solver's answer to ONE numbered sentence: its best answer, and the other answers it finds natural."""

    model_config = ConfigDict(extra="forbid")

    number: int
    answer: str
    other_answers: list[str] = Field(default_factory=list)

    @field_validator("answer")
    @classmethod
    def answer_must_not_be_empty(cls, answer):
        if answer.strip() == "":
            raise ValueError("an answer is empty")

        return answer


class BlindSolveBatch(BaseModel):
    """The solver's answers to the numbered sentences of one batch."""

    model_config = ConfigDict(extra="forbid")

    # How many sentences were sent. make_blind_solve_schema() sets it; the AI never sees it.
    sentence_count: ClassVar[int] = 0

    answers: list[BlindSolveAnswer]

    @model_validator(mode="after")
    def one_answer_per_sentence(self):
        check_answer_numbers(self.answers, self.sentence_count)

        return self


def check_answer_numbers(answers, sentence_count):
    # Exactly the numbers 1 to n, each once. Anything else = an invalid answer: llm.ask() retries once.
    numbers = []

    for solved_answer in answers:
        numbers.append(solved_answer.number)

    if sorted(numbers) != list(range(1, sentence_count + 1)):
        raise ValueError("the answers must have the numbers 1 to " + str(sentence_count) + " once each, got "
                         + str(numbers))


def make_blind_solve_schema(sentence_count):
    # Different local name on purpose (see make_gap_exercise_batch_schema): no NameError in the class body.
    number_of_sentences = sentence_count

    class NumberedBlindSolveBatch(BlindSolveBatch):
        sentence_count: ClassVar[int] = number_of_sentences

    return NumberedBlindSolveBatch


# ---------- the blind solver, variant "every natural answer" (2026-12-04) ----------

class BlindSolveAllAnswer(BaseModel):
    """The solver's answer to ONE numbered sentence: EVERY answer that is natural in the gap, best first."""

    model_config = ConfigDict(extra="forbid")

    number: int
    natural_answers: list[str]

    @field_validator("natural_answers")
    @classmethod
    def answers_must_not_be_empty(cls, natural_answers):
        if len(natural_answers) == 0:
            raise ValueError("a sentence has no natural answer")

        for natural_answer in natural_answers:
            if natural_answer.strip() == "":
                raise ValueError("a natural answer is empty")

        return natural_answers


class BlindSolveAllBatch(BaseModel):
    """The solver's natural answers to the numbered sentences of one batch."""

    model_config = ConfigDict(extra="forbid")

    sentence_count: ClassVar[int] = 0

    answers: list[BlindSolveAllAnswer]

    @model_validator(mode="after")
    def one_answer_per_sentence(self):
        check_answer_numbers(self.answers, self.sentence_count)

        return self


def make_blind_solve_all_schema(sentence_count):
    # Different local name on purpose (see make_gap_exercise_batch_schema): no NameError in the class body.
    number_of_sentences = sentence_count

    class NumberedBlindSolveAllBatch(BlindSolveAllBatch):
        sentence_count: ClassVar[int] = number_of_sentences

    return NumberedBlindSolveAllBatch

# ---------- word order made by the AI (2026-12-14) ----------

class WordOrderRawItem(BaseModel):
    """One sentence for a word-order exercise, as the AI wrote it. No checks here: the code checks each item alone
    (tutor/word_order_ai.py), so one bad item never fails the whole batch."""

    model_config = ConfigDict(extra="forbid")

    sentence: str
    other_orders: list[str] = Field(default_factory=list)


class WordOrderBatch(BaseModel):
    """The sentences of one word-order batch."""

    model_config = ConfigDict(extra="forbid")

    sentences: list[WordOrderRawItem]

    @model_validator(mode="after")
    def at_least_one_sentence(self):
        # No sentence at all = an invalid answer: llm.ask() retries once.
        if len(self.sentences) == 0:
            raise ValueError("the batch has no sentence")

        return self


# ---------- AI answers: Listening (Step 5, 2026-12-19) ----------

class DictationBatch(BaseModel):
    """The sentences of one dictation batch. The code checks each sentence alone (tutor/listening.py)."""

    model_config = ConfigDict(extra="forbid")

    sentences: list[str] = Field(min_length=1)


class ListeningTextRawItem(BaseModel):
    """A short text to hear and one question about it, as the AI wrote it. The code checks each item alone."""

    model_config = ConfigDict(extra="forbid")

    text: str
    question: str
    expected_answer: str
    # The sentence of the text that gives the answer, word for word. The code checks it is really in the text.
    proof_sentence: str


class ListeningTextBatch(BaseModel):
    """The short texts of one batch."""

    model_config = ConfigDict(extra="forbid")

    items: list[ListeningTextRawItem] = Field(min_length=1)


class ListeningFact(BaseModel):
    """One fact of the model answer, and what my answer says about it."""

    model_config = ConfigDict(extra="forbid")

    fact: str = Field(min_length=1)
    learner: Literal["said", "less_exact", "missing", "different"]


class ListeningGrade(BaseModel):
    """My answer to a question about a text I heard, fact by fact. The CODE makes the verdict from the facts
    (listening.choose_question_verdict): asked for a verdict, the AI called half an answer correct."""

    model_config = ConfigDict(extra="forbid")

    facts: list[ListeningFact] = Field(min_length=1)
    reason: str = Field(min_length=1)


# ---------- AI answers: checking a free text (Step 4, Writing, 2026-12-16) ----------

class WritingMistake(BaseModel):
    """One mistake in my text. The code finds sentence and mistake_text in the text (tutor/writing.py)."""

    model_config = ConfigDict(extra="forbid")

    sentence: str = Field(min_length=1)
    mistake_text: str = Field(min_length=1)
    correction: str = Field(min_length=1)
    why_wrong: str = Field(min_length=1)
    rule: str = Field(min_length=1)
    # make_writing_check_schema() replaces this str with an enum of the learning skills, for the AI.
    skill_id: str
    error_type: Literal["grammar", "vocabulary", "spelling", "word_order"]

    @field_validator("sentence", "mistake_text", "correction", "why_wrong", "rule")
    @classmethod
    def remove_spaces_at_the_ends(cls, text):
        return strip_text(text)


class NaturalTip(BaseModel):
    """A correct sentence that a native speaker would say differently. Never a mistake, never in the score."""

    model_config = ConfigDict(extra="forbid")

    sentence: str = Field(min_length=1)
    natural_version: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    skill_id: str

    @field_validator("sentence", "natural_version", "reason")
    @classmethod
    def remove_spaces_at_the_ends(cls, text):
        return strip_text(text)


class WritingCheck(BaseModel):
    """The AI's check of one text. No verdict and no corrected text: the code makes both from the mistakes, so they
    can never disagree with the list I see."""

    model_config = ConfigDict(extra="forbid")

    # First on purpose: the AI writes the fields in this order, so it compares my text with its own good version and
    # then lists every difference. With natural_text last, it fixed mistakes there and never listed them (2026-12-16).
    natural_text: str = Field(min_length=1)
    mistakes: list[WritingMistake]
    natural_tips: list[NaturalTip]
    # The code checks that good_words are in my text and have no mistake (tutor/writing.py).
    good_words: str
    good_point: str


def make_writing_check_schema():
    # The skill ids become an enum of the active learning skills, so the AI cannot invent one (CLAUDE.md, rule 2).
    learning_skill_ids = []

    for skill in skills.get_learning_skills():
        learning_skill_ids.append(skill["id"])

    allowed_skill_ids = Literal[tuple(learning_skill_ids)]

    class NewWritingMistake(WritingMistake):
        skill_id: allowed_skill_ids

    class NewNaturalTip(NaturalTip):
        skill_id: allowed_skill_ids

    class NewWritingCheck(WritingCheck):
        mistakes: list[NewWritingMistake]
        natural_tips: list[NewNaturalTip]

    return NewWritingCheck


# ---------- AI answers: Translate (Step 6, 2026-12-19) ----------

class TranslationRawItem(BaseModel):
    """One Portuguese sentence and its English translations, as the AI wrote them. The code checks each item alone."""

    model_config = ConfigDict(extra="forbid")

    portuguese: str
    english: str
    other_translations: list[str]
    # The words of english that use the tested skill. The code checks they are really there.
    tested_words: str


class TranslationBatch(BaseModel):
    """The sentences of one batch, one skill each."""

    model_config = ConfigDict(extra="forbid")

    items: list[TranslationRawItem] = Field(min_length=1)


class ConversationReply(BaseModel):
    """The next turn of the person the AI plays (Step 9)."""

    model_config = ConfigDict(extra="forbid")

    # Two fields on purpose: with one, the AI forgot the question in 3 of 4 turns (tried on 2026-12-19).
    reaction: str = Field(min_length=1)
    question: str


class UsefulExpression(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expression: str = Field(min_length=1)
    example: str = Field(min_length=1)
    meaning: str = Field(min_length=1)


class UsefulExpressions(BaseModel):
    """Three expressions for the next time I have this conversation."""

    model_config = ConfigDict(extra="forbid")

    expressions: list[UsefulExpression]


class WeeklyReport(BaseModel):
    """Five lines about my week (Step 8): the AI gets only numbers and skill names, never my sentences."""

    model_config = ConfigDict(extra="forbid")

    improved: str = Field(min_length=1)
    still_weak: str = Field(min_length=1)
    plan: list[str] = Field(min_length=3, max_length=3)


class VocabularyRawItem(BaseModel):
    """One English sentence with an expression to explain, as the AI wrote it. The code checks each item alone."""

    model_config = ConfigDict(extra="forbid")

    expression: str
    sentence: str
    meaning: str
    other_meanings: list[str]


class VocabularyBatch(BaseModel):
    """The items of one batch, one kind of expression each."""

    model_config = ConfigDict(extra="forbid")

    items: list[VocabularyRawItem] = Field(min_length=1)


class VocabularyReviewItem(BaseModel):
    """What a second, separate request says about one new vocabulary item. Empty texts = no problem."""

    model_config = ConfigDict(extra="forbid")

    number: int
    sentence_problem: str
    meaning_problem: str
    wrong_other_meanings: list[str]


class VocabularyReview(BaseModel):
    """The review of one batch (vocabulary.keep_reviewed_items)."""

    model_config = ConfigDict(extra="forbid")

    reviews: list[VocabularyReviewItem]


class VocabularyGrade(BaseModel):
    """The AI compares my explanation with the meaning. The code turns it into a verdict (tutor/vocabulary.py)."""

    model_config = ConfigDict(extra="forbid")

    # Written first on purpose: what my words say, before they are compared.
    explanation_in_english: str
    comparison: Literal["same", "part", "different"]
    difference: str


class TranslationReviewItem(BaseModel):
    """What a second, separate request says about one new item. Empty texts = no problem."""

    model_config = ConfigDict(extra="forbid")

    number: int
    # Written first on purpose: what the English really says, before it is compared with the Portuguese.
    english_back_to_portuguese: str
    meaning_problem: str
    english_problem: str
    portuguese_problem: str
    wrong_other_translations: list[str]


class TranslationReview(BaseModel):
    """The review of one batch (translation.keep_reviewed_items)."""

    model_config = ConfigDict(extra="forbid")

    reviews: list[TranslationReviewItem]


class TranslationGrade(BaseModel):
    """The AI's check of my translation. No verdict: the code decides it (translation.choose_state), so the verdict,
    the marks and the explanations can never disagree."""

    model_config = ConfigDict(extra="forbid")

    # In this order on purpose: first what my words really mean, then the comparison, then the mistakes.
    learner_meaning: str = Field(min_length=1)
    same_meaning: bool
    # Used only when same_meaning is false: the AI sometimes wrote a comment here for a right answer.
    meaning_problem: str
    natural_version: str = Field(min_length=1)
    mistakes: list[WritingMistake]


def make_translation_grade_schema():
    # Like make_writing_check_schema(): the AI can only choose an active learning skill (CLAUDE.md, rule 2).
    learning_skill_ids = []

    for skill in skills.get_learning_skills():
        learning_skill_ids.append(skill["id"])

    allowed_skill_ids = Literal[tuple(learning_skill_ids)]

    class NewTranslationMistake(WritingMistake):
        skill_id: allowed_skill_ids

    class NewTranslationGrade(TranslationGrade):
        mistakes: list[NewTranslationMistake]

    return NewTranslationGrade


class OtherExample(BaseModel):
    """One English example of "Explain it another way", with a short note."""

    model_config = ConfigDict(extra="forbid")

    sentence: str = Field(min_length=1)
    note: str = Field(min_length=1)


class OtherExplanation(BaseModel):
    """"Explain it another way" (Step 3, Learn): the AI explains the reviewed card again, from another angle."""

    model_config = ConfigDict(extra="forbid")

    picture: str = Field(min_length=1)
    steps: list[str] = Field(min_length=2, max_length=4)
    examples: list[OtherExample] = Field(min_length=3, max_length=3)
    about_my_mistakes: str

    @model_validator(mode="after")
    def check_calm_tone(self):
        # The app has no exclamation marks (DESIGN.md).
        texts = [self.picture, self.about_my_mistakes] + self.steps

        for example in self.examples:
            texts.extend([example.sentence, example.note])

        for text in texts:
            if "!" in text:
                raise ValueError("no exclamation marks: " + text)

        return self
