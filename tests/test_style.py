"""Tests for tutor/style.py and the app-wide text rules of docs/DESIGN.md (Step 3b, part a)."""

import ast
import re

import pytest

from tutor import db, skills, style

PROJECT_FOLDER = db.PROJECT_FOLDER

# Every Python file whose texts can reach the screen (or Gemini, which writes texts for the screen).
APP_FILES = [PROJECT_FOLDER / "app.py"] + sorted((PROJECT_FOLDER / "pages").glob("*.py")) \
    + sorted((PROJECT_FOLDER / "tutor").glob("*.py"))

# Emojis and the common pictographs (the Unicode blocks of emoji, symbols and dingbats).
EMOJI_PATTERN = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️]")

# A letter right before "!": "Correct!". Not "!=" (code), not a "!" alone in a regular expression or a list of
# punctuation.
EXCLAMATION_PATTERN = re.compile(r"[A-Za-z]!(?!=)")

# English EXAMPLES that need a "!" to be right English (an order), sent to Gemini, never a message of the app.
ALLOWED_EXCLAMATIONS = ["Listen to me!"]


def find_texts(path):
    # Every text (string constant) in a Python file, with its line number.
    tree = ast.parse(path.read_text(encoding="utf-8"))
    texts = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            texts.append((node.lineno, node.value))

    return texts


def remove_allowed_examples(text):
    for allowed_example in ALLOWED_EXCLAMATIONS:
        text = text.replace(allowed_example, "")

    return text


# ---------- the rules for every text of the app ----------

def test_no_emoji_in_the_app():
    found = []

    for path in APP_FILES:
        for line_number, text in find_texts(path):
            if EMOJI_PATTERN.search(text):
                found.append(path.name + ":" + str(line_number))

    assert found == []


def test_no_exclamation_mark_in_the_app():
    found = []

    for path in APP_FILES:
        for line_number, text in find_texts(path):
            if EXCLAMATION_PATTERN.search(remove_allowed_examples(text)):
                found.append(path.name + ":" + str(line_number) + " " + text[:60])

    assert found == []


def test_the_scan_finds_what_it_must_find():
    # The patterns themselves: a test that always passes would protect nothing.
    assert EXCLAMATION_PATTERN.search("Correct!")
    assert EXCLAMATION_PATTERN.search("Great job! Next")
    assert not EXCLAMATION_PATTERN.search("if answer != expected")
    assert not EXCLAMATION_PATTERN.search("[.?!]")
    assert EMOJI_PATTERN.search("Well done \U0001F389")
    assert EMOJI_PATTERN.search("✅ Correct")
    assert not EMOJI_PATTERN.search("Verb to be: weak → learning")


# ---------- the helpers ----------

def test_wrong_and_right_forms():
    assert style.wrong_form("have") == ":red[~~have~~]"
    assert style.right_form("has") == ":green[**has**]"
    assert style.key_word("has") == "**has**"


def test_portuguese_is_grey_italic():
    assert style.portuguese("perder") == ":gray[*perder*]"


def test_data_is_escaped_inside_a_style():
    # A "]" or "*" in my answer must not close the colour or start bold.
    assert style.wrong_form("a]b*") == r":red[~~a\]b\*~~]"
    assert style.attention("(test_tutor.db)") == r":orange[(test\_tutor.db)]"


@pytest.mark.parametrize("level, badge", [("A2", ":blue-badge[A2]"), ("B1", ":violet-badge[B1]"),
                                          ("B2", ":yellow-badge[B2]"), ("C1", ":primary-badge[C1]"),
                                          ("A1", ":gray-badge[A1]"), ("X9", ":gray-badge[X9]")])
def test_level_badges(level, badge):
    assert style.level_badge(level) == badge


def test_every_level_of_the_app_has_its_own_colour():
    level_colors = []

    for level in skills.VALID_LEVELS:
        level_colors.append(style.LEVEL_BADGE_COLORS[level])

    assert len(set(level_colors)) == len(skills.VALID_LEVELS)

    # Red, green, grey and orange already have a meaning (DESIGN.md, section 4).
    for level_color in level_colors:
        assert level_color not in ["red", "green", "gray", "orange"]


def test_status_words():
    assert style.status_words("weak") == "needs work"
    assert style.status_words("new") == "not practised yet"


def test_the_theme_file_names_every_colour_the_app_uses():
    theme_text = (PROJECT_FOLDER / ".streamlit" / "config.toml").read_text(encoding="utf-8")

    for color_name in ["red", "green", "gray", "orange", "blue", "violet", "yellow"]:
        assert color_name + "Color = " in theme_text

    assert "primaryColor = " in theme_text
    # The font stays off until Catarina tries it (DESIGN.md Q4).
    assert "\n# font = \"Georgia, serif\"" in theme_text
