"""Writing (Step 4): check a free text, mark every mistake and save one row per mistake.

Who does what:
- the AI only LISTS the mistakes, each with the exact wrong words and the sentence they are in;
- the code finds those words in my text, builds the corrected text and decides if the text is correct. So the
  corrected text, the marks and the explanations can never disagree.

A mistake the code cannot find in my text is asked again once, then dropped and logged: it cannot be shown, and it may
be invented. If nothing is left after dropping, nothing is saved: a text is never called correct by accident.

The rows (docs/PLAN.md, Step 4), all with one submission_id:
- one row per mistake: verdict wrong, source detected, with its skill. Detected rows never change a mastery score;
- a text with no mistake: one correct, targeted row of the skill writing_general;
- a natural tip: verdict correct, source detected, error type naturalness.
"""

import re

from pydantic import BaseModel

from tutor import db, llm, prompts, style
from tutor.grading import write_grading_problem
from tutor.schemas import SPELLING_SKILL_IDS, Attempt, Exercise, NaturalTip, WritingMistake, make_writing_check_schema

MINIMUM_WORDS = 3
MAXIMUM_WORDS = 150
MAXIMUM_TIPS = 3

# Try 1 and two rewrites of the same text, like the tries of Practice (attempts.try_number is 1 to 3).
MAXIMUM_TRIES = 3

WRITING_SKILL_ID = "writing_general"

# A change in these characters only is not a mistake in this section (the prompt says so too).
PUNCTUATION_TO_IGNORE = ".,;:!?\"“”()"


# A reason with one of these phrases is about style, not about a rule.
STYLE_PHRASES = ["more natural", "sounds better", "more direct", "more common"]


class WritingTextError(Exception):
    """The text cannot be checked (empty, too short or too long). The message is for the screen."""


class PlacedMistake(BaseModel):
    """A mistake and its place in my text: text[start:end] are the wrong words."""

    start: int
    end: int
    mistake: WritingMistake


class WritingResult(BaseModel):
    """What the Writing page shows after one check. The page only draws it (CLAUDE.md, rule 7)."""

    submission_id: str
    exercise_id: int
    text: str
    corrected_text: str
    natural_text: str
    good_point: str
    placed_mistakes: list[PlacedMistake]
    natural_tips: list[NaturalTip]


# ---------- the text ----------

def count_words(text):
    return len(text.split())


def check_text_length(text):
    word_count = count_words(text)

    if word_count < MINIMUM_WORDS:
        raise WritingTextError("Write at least " + str(MINIMUM_WORDS) + " words first.")

    if word_count > MAXIMUM_WORDS:
        raise WritingTextError("Your text has " + str(word_count) + " words. The limit is " + str(MAXIMUM_WORDS)
                               + ": make it shorter, or check it in two parts.")


# ---------- finding the AI's quotes in my text ----------

def make_quote_pattern(quote):
    # The quote as whole words. Any spaces or line breaks between the words, and both apostrophe styles (' and ’).
    word_patterns = []

    for word in quote.split():
        word_patterns.append(re.escape(word).replace("’", "'").replace("'", "['’]"))

    return r"(?<!\w)" + r"\s+".join(word_patterns) + r"(?!\w)"


def find_spans(text, quote, search_start, search_end):
    # Every place of the quote in text[search_start:search_end], as (start, end) in the whole text.
    # First with the same capital letters: in "I think i know", the quote "i" must find the second one.
    if quote.strip() == "":
        return []

    pattern = make_quote_pattern(quote)

    for flags in [0, re.IGNORECASE]:
        spans = []

        for match in re.compile(pattern, flags).finditer(text, search_start, search_end):
            spans.append((match.start(), match.end()))

        if len(spans) > 0:
            return spans

    return []


def spans_overlap(first_span, second_span):
    return first_span[0] < second_span[1] and second_span[0] < first_span[1]


def find_free_span(spans, used_spans):
    # The first place that no other mistake uses yet, or None.
    for span in spans:
        span_is_free = True

        for used_span in used_spans:
            if spans_overlap(span, used_span):
                span_is_free = False

        if span_is_free:
            return span

    return None


def find_mistake_spans(text, mistake):
    # The wrong words, looked for inside their own sentence first: "go" can be right in one sentence and wrong in
    # the next one. When the sentence is not found (copied badly), the whole text is searched.
    for sentence_start, sentence_end in find_spans(text, mistake.sentence, 0, len(text)):
        spans = find_spans(text, mistake.mistake_text, sentence_start, sentence_end)

        if len(spans) > 0:
            return spans

    return find_spans(text, mistake.mistake_text, 0, len(text))


def remove_punctuation(text):
    for character in PUNCTUATION_TO_IGNORE:
        text = text.replace(character, " ")

    return " ".join(text.replace("’", "'").split())


def changes_nothing(wrong_words, correction):
    # The same words, or only other punctuation. Capital letters DO count ("i" → "I").
    return remove_punctuation(wrong_words) == remove_punctuation(correction)


def place_mistakes(text, mistakes):
    # (placed mistakes in the order of the text, mistakes not found in the text, mistakes dropped).
    # Dropped: the correction changes nothing, or the words already belong to another mistake (one slip, one skill).
    placed_mistakes = []
    not_found = []
    dropped = []
    used_spans = []

    for mistake in mistakes:
        spans = find_mistake_spans(text, mistake)

        if len(spans) == 0:
            not_found.append(mistake)
            continue

        free_span = find_free_span(spans, used_spans)

        if free_span is None or changes_nothing(text[free_span[0]:free_span[1]], mistake.correction):
            dropped.append(mistake)
            continue

        used_spans.append(free_span)
        placed_mistakes.append(PlacedMistake(start=free_span[0], end=free_span[1], mistake=mistake))

    placed_mistakes.sort(key=lambda placed_mistake: placed_mistake.start)

    return placed_mistakes, not_found, dropped


def split_style_from_mistakes(mistakes):
    # (real mistakes, tips). A "mistake" whose own reason is style ("more natural") is a tip: the words are correct.
    real_mistakes = []
    style_tips = []

    for mistake in mistakes:
        reason = (mistake.why_wrong + " " + mistake.rule).lower()
        reason_is_style = False

        for style_phrase in STYLE_PHRASES:
            if style_phrase in reason:
                reason_is_style = True

        if not reason_is_style:
            real_mistakes.append(mistake)
            continue

        natural_version = mistake.sentence.replace(mistake.mistake_text, mistake.correction, 1)
        style_tips.append(NaturalTip(sentence=mistake.sentence, natural_version=natural_version,
                                     reason=mistake.why_wrong, skill_id=mistake.skill_id))

    return real_mistakes, style_tips


def keep_good_tips(text, natural_tips, placed_mistakes):
    # A tip is only about a sentence of mine with no mistake, and it must change something.
    good_tips = []

    for natural_tip in natural_tips:
        spans = find_spans(text, natural_tip.sentence, 0, len(text))

        if len(spans) == 0 or changes_nothing(natural_tip.sentence, natural_tip.natural_version):
            continue

        has_a_mistake = False

        for placed_mistake in placed_mistakes:
            if spans_overlap(spans[0], (placed_mistake.start, placed_mistake.end)):
                has_a_mistake = True

        if not has_a_mistake:
            good_tips.append(natural_tip)

    return good_tips[:MAXIMUM_TIPS]


def choose_good_point(text, check, placed_mistakes):
    # The line "What works", or "" when its words are not in my text or touch a mistake. (First test, 2026-12-16: the
    # AI praised "Not only are we late", but the text said "Not only we are late".)
    spans = find_spans(text, check.good_words, 0, len(text))

    if len(spans) == 0:
        return ""

    for placed_mistake in placed_mistakes:
        if spans_overlap(spans[0], (placed_mistake.start, placed_mistake.end)):
            return ""

    return check.good_point.strip()


# ---------- the corrected text and the marks ----------

def build_corrected_text(text, placed_mistakes):
    corrected_parts = []
    position = 0

    for placed_mistake in placed_mistakes:
        corrected_parts.append(text[position:placed_mistake.start])
        corrected_parts.append(placed_mistake.mistake.correction)
        position = placed_mistake.end

    corrected_parts.append(text[position:])

    return "".join(corrected_parts)


def make_text_markdown(text):
    # Markdown joins two lines unless the first one ends with two spaces.
    return style.escape_markdown(text).replace("\n", "  \n")


def make_marked_text(text, placed_mistakes):
    # My text: each wrong part red and struck through, then its correction, green and bold.
    marked_parts = []
    position = 0

    for placed_mistake in placed_mistakes:
        wrong_words = " ".join(text[placed_mistake.start:placed_mistake.end].split())
        marked_parts.append(make_text_markdown(text[position:placed_mistake.start]))
        marked_parts.append(style.wrong_form(wrong_words) + " " + style.right_form(placed_mistake.mistake.correction))
        position = placed_mistake.end

    marked_parts.append(make_text_markdown(text[position:]))

    return "".join(marked_parts)


def make_verdict_line(mistake_count):
    if mistake_count == 0:
        return "**No mistakes found.**"

    if mistake_count == 1:
        return "**1 mistake**"

    return "**" + str(mistake_count) + " mistakes**"


def find_sentence_around(text, words):
    # The sentence of my text with these words, for the list "my mistakes" on Learn. The words alone if not found.
    spans = find_spans(text, words, 0, len(text))

    if len(spans) == 0:
        return words

    sentence_start = 0

    for sentence_end_match in re.finditer(r"[.!?]\s+|\n+", text):
        if sentence_end_match.start() >= spans[0][1]:
            return text[sentence_start:sentence_end_match.start() + 1].strip()

        if sentence_end_match.end() <= spans[0][0]:
            sentence_start = sentence_end_match.end()

    return text[sentence_start:].strip()


# ---------- the AI check ----------

def get_quotes(mistakes):
    quotes = []

    for mistake in mistakes:
        quotes.append(mistake.mistake_text)

    return quotes


def ask_ai_for_check(text, assignment, level, explanation_language):
    # Returns (check, placed mistakes, model returned, prompt version). One retry when a quote is not in my text.
    # All the requests share one budget (about 4 requests and 20 seconds), like the gap grading.
    prompt_text, prompt_version = prompts.build_writing_check_prompt(text, assignment, level, explanation_language)
    check_schema = make_writing_check_schema()
    shared_budget = llm.make_normal_budget()
    check, model_returned = llm.ask(prompt_text, prompt_version, check_schema, "grade", shared_budget)
    check = move_style_to_tips(check)
    placed_mistakes, not_found, dropped = place_mistakes(text, check.mistakes)

    if len(not_found) > 0:
        log_problem("writing_bad_quotes", text, assignment, level, check, get_quotes(not_found))
        retry_prompt_text = prompts.add_writing_retry_note(prompt_text, get_quotes(not_found))

        try:
            check, model_returned = llm.ask(retry_prompt_text, prompt_version, check_schema, "grade", shared_budget)
            check = move_style_to_tips(check)
            placed_mistakes, not_found, dropped = place_mistakes(text, check.mistakes)
        except llm.AIError as error:
            # The mistakes found in the first answer are still good enough to show.
            log_problem("writing_retry_failed", text, assignment, level, check, str(error))

    if len(not_found) > 0 or len(dropped) > 0:
        log_problem("writing_mistakes_dropped", text, assignment, level, check, get_quotes(not_found + dropped))

    if len(placed_mistakes) == 0 and len(not_found) > 0:
        raise llm.AIInvalidAnswerError("The check was not usable. Nothing was saved. Try again.")

    return check, placed_mistakes, model_returned, prompt_version


def move_style_to_tips(check):
    real_mistakes, style_tips = split_style_from_mistakes(check.mistakes)

    return check.model_copy(update={"mistakes": real_mistakes, "natural_tips": style_tips + check.natural_tips})


def log_problem(problem_name, text, assignment, level, check, details):
    write_grading_problem(problem_name, None, make_exercise(text, assignment, level, None), text, check, details)


# ---------- the rows ----------

def make_exercise(text, assignment, level, topic):
    # Every attempt needs an exercise: the writing prompt, or my own text when I chose the subject.
    return Exercise(section="writing", skill_id=WRITING_SKILL_ID, level=level, topic=topic,
                    prompt_text=assignment or text)


def choose_error_type(mistake):
    # The skill decides between spelling and the rest, so a wrong pair from the AI never reaches the database.
    if mistake.skill_id in SPELLING_SKILL_IDS:
        return "spelling"

    if mistake.error_type == "spelling":
        return "grammar"

    return mistake.error_type


def choose_mistake_skill_id(wrong_words, mistake):
    # Only the capital letters change ("monday" → "Monday"): always capitalization, whatever the AI says.
    if wrong_words != mistake.correction and wrong_words.lower() == mistake.correction.lower():
        return "capitalization"

    return mistake.skill_id


def fix_the_tags(text, placed_mistakes):
    fixed_mistakes = []

    for placed_mistake in placed_mistakes:
        wrong_words = text[placed_mistake.start:placed_mistake.end]
        skill_id = choose_mistake_skill_id(wrong_words, placed_mistake.mistake)
        mistake = placed_mistake.mistake.model_copy(update={"skill_id": skill_id, "mistake_text": wrong_words})
        mistake = mistake.model_copy(update={"error_type": choose_error_type(mistake)})
        fixed_mistakes.append(PlacedMistake(start=placed_mistake.start, end=placed_mistake.end, mistake=mistake))

    return fixed_mistakes


def make_explanation(mistake):
    return "You wrote: " + mistake.mistake_text + "\nWhy: " + mistake.why_wrong + "\nRule: " + mistake.rule


def keep_saved_mistakes(placed_mistakes, switched_off_skill_ids):
    # The mistakes that are saved: not the slips of a check I switched off on Settings (they are still shown).
    saved_mistakes = []

    for placed_mistake in placed_mistakes:
        if placed_mistake.mistake.skill_id not in switched_off_skill_ids:
            saved_mistakes.append(placed_mistake)

    return saved_mistakes


def make_attempts(text, placed_mistakes, natural_tips, shared_fields, general_skill_id=WRITING_SKILL_ID,
                  switched_off_skill_ids=()):
    # general_skill_id: the skill of a text with no mistakes (Speaking has its own). A text whose only mistakes are
    # switched-off slips counts as a text with no mistakes (my rule, 2026-12-20).
    attempt_list = []
    placed_mistakes = keep_saved_mistakes(placed_mistakes, switched_off_skill_ids)

    for placed_mistake in placed_mistakes:
        mistake = placed_mistake.mistake
        attempt_list.append(Attempt(skill_id=mistake.skill_id, source="detected", verdict="wrong",
                                    error_type=mistake.error_type, explanation=make_explanation(mistake),
                                    mistake_text=mistake.mistake_text, correction=mistake.correction,
                                    your_answer=text, **shared_fields))

    if len(placed_mistakes) == 0:
        attempt_list.append(Attempt(skill_id=general_skill_id, source="targeted", verdict="correct",
                                    your_answer=text, **shared_fields))

    for natural_tip in natural_tips:
        attempt_list.append(Attempt(skill_id=natural_tip.skill_id, source="detected", verdict="correct",
                                    error_type="naturalness", explanation=natural_tip.reason,
                                    mistake_text=natural_tip.sentence, correction=natural_tip.natural_version,
                                    your_answer=text, **shared_fields))

    return attempt_list


# ---------- the function the page calls ----------

def check_writing(text, assignment, level, topic, submission_id, seconds_taken,
                  database_path=db.DEFAULT_DATABASE_PATH, exercise_id=None, try_number=1, first_submission_id=None,
                  explanation_language=prompts.DEFAULT_EXPLANATION_LANGUAGE):
    # Checks one text, saves every row (CLAUDE.md, rule 3) and returns a WritingResult. An AI error saves nothing.
    # exercise_id: None for a new text; the exercise of try 1 for a rewrite.
    text = text.strip()
    check_text_length(text)

    if db.is_answer_saved(submission_id, database_path):
        raise db.AnswerAlreadySavedError("this text is already saved (submission " + submission_id + ")")

    check, placed_mistakes, model_returned, prompt_version = ask_ai_for_check(text, assignment, level,
                                                                              explanation_language)
    placed_mistakes = fix_the_tags(text, placed_mistakes)
    natural_tips = keep_good_tips(text, check.natural_tips, placed_mistakes)

    if exercise_id is None:
        exercise_id = db.save_exercise(make_exercise(text, assignment, level, topic), database_path)

    shared_fields = {"submission_id": submission_id, "exercise_id": exercise_id, "section": "writing",
                     "seconds_taken": seconds_taken, "try_number": try_number,
                     "first_submission_id": first_submission_id, "graded_by": "ai", "model": model_returned,
                     "prompt_version": prompt_version}
    attempt_list = make_attempts(text, placed_mistakes, natural_tips, shared_fields, WRITING_SKILL_ID,
                                 db.get_switched_off_skill_ids(database_path))
    db.save_attempts(attempt_list, database_path)

    return WritingResult(submission_id=submission_id, exercise_id=exercise_id, text=text,
                         corrected_text=build_corrected_text(text, placed_mistakes), natural_text=check.natural_text,
                         good_point=choose_good_point(text, check, placed_mistakes), placed_mistakes=placed_mistakes,
                         natural_tips=natural_tips)
