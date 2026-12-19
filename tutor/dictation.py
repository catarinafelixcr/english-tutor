"""Dictation (Step 5, part 2, 2026-12-18): compare what I typed with the sentence I heard, word by word. No AI.

Capital letters and punctuation are ignored ("Hello, John." = "hello john"); apostrophes stay part of the word
("don't" is one word, and ’ counts as '). The comparison uses difflib, like style.mark_changes.

Not a listening mistake, so it counts as right (2026-12-19): British or American spelling ("colour" = "color"), a
number typed in digits ("5" = "five"), and a missing apostrophe when no other word is possible ("dont" = "don't", but
"were" is not "we're").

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
# Letters with accents too: Translate uses it for Portuguese ("você", "não").
WORD_PATTERN = re.compile(r"[^\W_]+(?:'[^\W_]+)*")


# American spelling → British spelling. The voice says the same word, so both are right.
SPELLING_VARIANTS = {
    "color": "colour", "colors": "colours", "favorite": "favourite", "favorites": "favourites", "favor": "favour",
    "neighbor": "neighbour", "neighbors": "neighbours", "behavior": "behaviour", "humor": "humour",
    "flavor": "flavour", "flavors": "flavours", "labor": "labour", "center": "centre", "centers": "centres",
    "theater": "theatre", "meter": "metre", "meters": "metres", "liter": "litre", "liters": "litres",
    "traveling": "travelling", "traveled": "travelled", "traveler": "traveller", "travelers": "travellers",
    "canceled": "cancelled", "canceling": "cancelling", "modeling": "modelling", "organize": "organise",
    "organized": "organised", "organizing": "organising", "realize": "realise", "realized": "realised",
    "recognize": "recognise", "recognized": "recognised", "apologize": "apologise", "apologized": "apologised",
    "summarize": "summarise", "summarized": "summarised", "prioritize": "prioritise", "analyze": "analyse",
    "analyzed": "analysed", "analyzing": "analysing", "gray": "grey", "program": "programme",
    "programs": "programmes", "catalog": "catalogue", "dialog": "dialogue", "jewelry": "jewellery",
    "practicing": "practising", "license": "licence",
    "pajamas": "pyjamas", "ok": "okay",
}

NUMBER_WORDS = {
    "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
    "8": "eight", "9": "nine", "10": "ten", "11": "eleven", "12": "twelve", "13": "thirteen", "14": "fourteen",
    "15": "fifteen", "16": "sixteen", "17": "seventeen", "18": "eighteen", "19": "nineteen", "20": "twenty",
    "30": "thirty", "40": "forty", "50": "fifty", "60": "sixty", "70": "seventy", "80": "eighty", "90": "ninety",
}

# Only forms that are not another English word: not "were" (we're), "well" (we'll), "ill" (I'll) or "its" (it's).
MISSING_APOSTROPHES = {
    "dont": "don't", "doesnt": "doesn't", "didnt": "didn't", "isnt": "isn't", "arent": "aren't", "wasnt": "wasn't",
    "werent": "weren't", "havent": "haven't", "hasnt": "hasn't", "hadnt": "hadn't", "wouldnt": "wouldn't",
    "couldnt": "couldn't", "shouldnt": "shouldn't", "im": "i'm", "ive": "i've", "youre": "you're", "youve": "you've",
    "youll": "you'll", "theyre": "they're", "theyve": "they've", "theyll": "they'll", "weve": "we've",
    "thats": "that's", "whats": "what's", "theres": "there's", "heres": "here's",
}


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


def make_text_key(text):
    # The same sentence with other capital letters or punctuation has the same key.
    return " ".join(split_words(text))


def make_comparable_words(text):
    # The words as they SOUND: small letters, and one written form for each spoken word.
    comparable_words = []

    for word in split_words(text):
        comparable_word = NUMBER_WORDS.get(word, word)
        comparable_word = MISSING_APOSTROPHES.get(comparable_word, comparable_word)
        comparable_words.append(SPELLING_VARIANTS.get(comparable_word, comparable_word))

    return comparable_words


def compare_words(heard_text, typed_text):
    # A list of steps in the order of the sentence: {"kind": right | wrong | missing | extra, "heard": word or "",
    # "typed": word or ""}. "wrong" = I typed another word in its place. The words keep their written form (the
    # page shows "John", not "john"); only the comparison uses small letters.
    heard_words = split_original_words(heard_text)
    typed_words = split_original_words(typed_text)
    matcher = difflib.SequenceMatcher(a=make_comparable_words(heard_text), b=make_comparable_words(typed_text),
                                      autojunk=False)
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

    return round(100 * count_right_words(heard_text, typed_text) / longer_count)


def count_right_words(heard_text, typed_text):
    right_count = 0

    for step in compare_words(heard_text, typed_text):
        if step["kind"] == "right":
            right_count += 1

    return right_count


def choose_verdict(score):
    if score >= CORRECT_SCORE:
        return "correct"

    if score >= PARTIAL_MINIMUM_SCORE:
        return "partial"

    return "wrong"


def get_missed_words(heard_text, typed_text):
    # The words of the sentence I did not get (wrong or missing), once each, in order: vocabulary for Review later.
    # As written in the sentence ("I", "Friday"), but the first word loses its capital letter.
    missed_words = []
    heard_count = 0

    for step in compare_words(heard_text, typed_text):
        missed_word = step["heard"]

        if missed_word != "":
            heard_count += 1

        if heard_count == 1 and missed_word.split("'")[0] != "I":
            missed_word = missed_word.lower()

        if step["kind"] in ["wrong", "missing"] and missed_word not in missed_words:
            missed_words.append(missed_word)

    return missed_words


def make_comparison_markdown(heard_text, typed_text):
    # Right words in normal ink. Mistakes side by side make ONE mark: all my words in red, then all the right ones in
    # green (word by word, "Can My you tooth" was impossible to read).
    marked_parts = []
    wrong_words = []
    right_words = []

    def close_the_mark():
        if len(wrong_words) > 0:
            marked_parts.append(style.wrong_form(" ".join(wrong_words)))

        if len(right_words) > 0:
            marked_parts.append(style.right_form(" ".join(right_words)))

        wrong_words.clear()
        right_words.clear()

    for step in compare_words(heard_text, typed_text):
        if step["kind"] == "right":
            close_the_mark()
            marked_parts.append(style.escape_markdown(step["heard"]))
            continue

        if step["typed"] != "":
            wrong_words.append(step["typed"])

        if step["heard"] != "":
            right_words.append(step["heard"])

    close_the_mark()

    return " ".join(marked_parts)
