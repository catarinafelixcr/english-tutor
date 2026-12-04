"""The shared text styles of the app (Step 3b, part a, 2026-12-04). The rules are in docs/DESIGN.md.

Every page builds its styled texts with these helpers, so a rule (red = only the wrong form, Portuguese = grey
italic, one colour per level) is written in ONE place and cannot drift from page to page. Each helper returns a
Streamlit Markdown text; the colours themselves are softened in .streamlit/config.toml.
"""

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
