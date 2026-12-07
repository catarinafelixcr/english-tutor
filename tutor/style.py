"""The shared text styles of the app (Step 3b, part a, 2026-12-04). The rules are in docs/DESIGN.md.

Every page builds its styled texts with these helpers, so a rule (red = only the wrong form, Portuguese = grey
italic, one colour per level) is written in ONE place and cannot drift from page to page. Each helper returns a
Streamlit Markdown text; the colours themselves are softened in .streamlit/config.toml.
"""

import difflib
import re

# Characters that Markdown reads as formatting. Escaped in every text that comes from data (my answer, a sentence,
# a card), so "*" or "[" in a sentence is shown as it is and never breaks a colour.
MARKDOWN_SPECIAL_CHARACTERS = ["\\", "`", "*", "_", "$", "#", "|", "~", "[", "]", "<", ">"]

# One colour per level (DESIGN.md Q3). Red, green, grey and orange already have a meaning, so these are the four
# named colours left. A1 has no skills today; its badge would be grey.
LEVEL_BADGE_COLORS = {"A1": "gray", "A2": "blue", "B1": "violet", "B2": "yellow", "C1": "primary"}

# The status words on the screen (DESIGN.md Q6). The database, the code and the tests keep weak / learning / strong /
# new; only what I read changes.
STATUS_WORDS = {"weak": "needs work", "learning": "learning", "strong": "strong", "new": "not practised yet"}


def escape_markdown(text):
    escaped_text = text

    for special_character in MARKDOWN_SPECIAL_CHARACTERS:
        escaped_text = escaped_text.replace(special_character, "\\" + special_character)

    return escaped_text


def wrong_form(text):
    # The wrong form I wrote: red, with a line through it.
    return ":red[~~" + escape_markdown(text) + "~~]"


def right_form(text):
    # The right form: green and bold.
    return ":green[**" + escape_markdown(text) + "**]"


def key_word(text):
    # The key word of a rule: bold, normal colour.
    return "**" + escape_markdown(text) + "**"


def portuguese(text):
    # Portuguese, always the same style: grey italic.
    return ":gray[*" + escape_markdown(text) + "*]"


def attention(text):
    # Something about the app itself (TEST DATABASE, backup, AI counter): orange. Never about my English.
    return ":orange[" + escape_markdown(text) + "]"


def level_badge(level):
    # A small badge in the level's colour: :blue-badge[A2]. An unknown level gets a grey badge, never an error.
    badge_color = LEVEL_BADGE_COLORS.get(level, "gray")

    return ":" + badge_color + "-badge[" + escape_markdown(level) + "]"


def status_words(status):
    return STATUS_WORDS[status]


# ---------- a fill-the-gap sentence (Step 3b, part b) ----------

# The gap and the clue in brackets right after it: "___ (work)", "___ (muito)". The clue is optional.
# The clue is in round brackets; very old exercises have square brackets ([send]), like grading.py accepts
# (code health P2, 2026-12-05).
GAP_AND_CLUE_PATTERN = re.compile(r"___(\s*(?:\([^)]*\)|\[[^\]]*\]))?")

# More changed words than this: the corrected sentence is too different from mine to mark word by word (the AI
# rewrote it). The page then shows it plainly.
MAXIMUM_CHANGED_WORDS = 6


def split_gap_sentence(prompt_text):
    # (text before the gap, the clue with its brackets or "", text after the clue). No gap: (prompt_text, "", "").
    match = GAP_AND_CLUE_PATTERN.search(prompt_text)

    if match is None:
        return prompt_text, "", ""

    clue = ""

    if match.group(1) is not None:
        clue = match.group(1).strip()

    return prompt_text[:match.start()], clue, prompt_text[match.end():]


def make_sentence_markdown(prompt_text, clue_is_portuguese):
    # The sentence of the exercise. A Portuguese clue is grey italic, like all Portuguese.
    before, clue, after = split_gap_sentence(prompt_text)

    if clue == "":
        return escape_markdown(prompt_text)

    styled_clue = escape_markdown(clue)

    if clue_is_portuguese:
        styled_clue = portuguese(clue)

    return escape_markdown(before) + escape_markdown("___") + " " + styled_clue + escape_markdown(after)


def fill_the_gap(prompt_text, answer):
    # The plain sentence with my answer in the gap; the clue goes away (the answer contains what it asked for).
    before, clue, after = split_gap_sentence(prompt_text)

    return before + answer + after


def mark_answer(prompt_text, answer):
    # A right answer: only the words I typed are green; the rest of the sentence is normal.
    before, clue, after = split_gap_sentence(prompt_text)

    return escape_markdown(before) + right_form(answer) + escape_markdown(after)


def mark_changes(my_sentence, corrected_sentence):
    # Word by word: the words I must change are red and struck through, the right words green and bold, the rest
    # normal. None when nothing changed or too much changed (then the page shows the corrected sentence plainly).
    my_words = my_sentence.split()
    corrected_words = corrected_sentence.split()
    matcher = difflib.SequenceMatcher(a=my_words, b=corrected_words, autojunk=False)
    marked_parts = []
    changed_word_count = 0

    for operation, my_start, my_end, corrected_start, corrected_end in matcher.get_opcodes():
        if operation == "equal":
            marked_parts.append(escape_markdown(" ".join(my_words[my_start:my_end])))
            continue

        if my_end > my_start:
            marked_parts.append(wrong_form(" ".join(my_words[my_start:my_end])))
            changed_word_count = changed_word_count + my_end - my_start

        if corrected_end > corrected_start:
            marked_parts.append(right_form(" ".join(corrected_words[corrected_start:corrected_end])))
            changed_word_count = changed_word_count + corrected_end - corrected_start

    if changed_word_count == 0 or changed_word_count > MAXIMUM_CHANGED_WORDS:
        return None

    return " ".join(marked_parts)
