"""Dictation (Step 5, part 2, 2026-12-18): compare what I typed with the sentence I heard, word by word. No AI.

Capital letters and punctuation are ignored ("Hello, John." = "hello john"); apostrophes stay part of the word
("don't" is one word, and ’ counts as '). The comparison uses difflib, like style.mark_changes.

Score = right words / the longer of the two word lists, so extra words I typed also lower it. 100% = correct, 80% or
more = partial, less = wrong (PLAN.md, Step 5).

Colours (DESIGN.md: red only for what I wrote wrong, green only for the right form): a word I got right is normal
text; a word I typed wrong is red and struck through, followed by the right word in green; a word I missed is green;
a word I added is red and struck through.
"""

import difflib
import re

from tutor import style

CORRECT_SCORE = 100
PARTIAL_MINIMUM_SCORE = 80
WORD_PATTERN = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)*", re.IGNORECASE)


def split_original_words(text):
    # The words of a text as written, without punctuation. "It’s 5 o'clock, John!" → ["It's", "5", "o'clock", "John"].
    clean_text = text.replace("’", "'").replace("‘", "'")

    return WORD_PATTERN.findall(clean_text)


def split_words(text):
    # The same words in small letters, for comparing.
    small_words = []

    for word in split_original_words(text):
        small_words.append(word.lower())

    return small_words


def compare_words(heard_text, typed_text):
    # A list of steps in the order of the sentence: {"kind": right | wrong | missing | extra, "heard": word or "",
    # "typed": word or ""}. "wrong" = I typed another word in its place. The words keep their written form (the
    # page shows "John", not "john"); only the comparison uses small letters.
    heard_words = split_original_words(heard_text)
    typed_words = split_original_words(typed_text)
    matcher = difflib.SequenceMatcher(a=split_words(heard_text), b=split_words(typed_text), autojunk=False)
    comparison = []

    for operation, heard_start, heard_end, typed_start, typed_end in matcher.get_opcodes():
        heard_part = heard_words[heard_start:heard_end]
        typed_part = typed_words[typed_start:typed_end]

        if operation == "equal":
            for word in heard_part:
                comparison.append({"kind": "right", "heard": word, "typed": word})
            continue

        if operation == "delete":
            for word in heard_part:
                comparison.append({"kind": "missing", "heard": word, "typed": ""})
            continue

        if operation == "insert":
            for word in typed_part:
                comparison.append({"kind": "extra", "heard": "", "typed": word})
            continue

        # "replace": pair the words one by one; what is left over is missing (heard) or extra (typed).
        paired_count = min(len(heard_part), len(typed_part))

        for position in range(paired_count):
            comparison.append({"kind": "wrong", "heard": heard_part[position], "typed": typed_part[position]})

        for word in heard_part[paired_count:]:
            comparison.append({"kind": "missing", "heard": word, "typed": ""})

        for word in typed_part[paired_count:]:
            comparison.append({"kind": "extra", "heard": "", "typed": word})

    return comparison


def compute_score(heard_text, typed_text):
    # A whole number from 0 to 100.
    heard_count = len(split_words(heard_text))
    typed_count = len(split_words(typed_text))
    longer_count = max(heard_count, typed_count)

    if longer_count == 0:
        return 0

    right_count = 0

    for step in compare_words(heard_text, typed_text):
        if step["kind"] == "right":
            right_count += 1

    return round(100 * right_count / longer_count)


def choose_verdict(score):
    if score >= CORRECT_SCORE:
        return "correct"

    if score >= PARTIAL_MINIMUM_SCORE:
        return "partial"

    return "wrong"


def get_missed_words(heard_text, typed_text):
    # The words of the sentence I did not get (wrong or missing), once each, in order: vocabulary for Review later.
    missed_words = []

    for step in compare_words(heard_text, typed_text):
        missed_word = step["heard"].lower()

        if step["kind"] in ["wrong", "missing"] and missed_word not in missed_words:
            missed_words.append(missed_word)

    return missed_words


def make_comparison_markdown(heard_text, typed_text):
    marked_words = []

    for step in compare_words(heard_text, typed_text):
        if step["kind"] == "right":
            marked_words.append(style.escape_markdown(step["heard"]))
            continue

        if step["kind"] == "wrong":
            marked_words.append(style.wrong_form(step["typed"]) + " " + style.right_form(step["heard"]))
            continue

        if step["kind"] == "missing":
            marked_words.append(style.right_form(step["heard"]))
            continue

        marked_words.append(style.wrong_form(step["typed"]))

    return " ".join(marked_words)
