"""Tests for the Listen button helpers (Step 5, part 1). The voice itself runs in the browser, so only the HTML and
the setting are tested here."""

import json

import pytest

from tutor import audio, db


@pytest.fixture
def database_path(tmp_path):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)

    return temporary_database_path


# ---------- the voice setting ----------

def test_the_voice_is_british_until_i_choose_another(database_path):
    assert audio.get_voice(database_path) == "British"

    audio.save_voice("American", database_path)

    assert audio.get_voice(database_path) == "American"


def test_an_unknown_voice_is_refused_and_a_broken_saved_value_gives_the_default(database_path):
    with pytest.raises(ValueError):
        audio.save_voice("Australian", database_path)

    db.save_setting(audio.VOICE_SETTING_KEY, "Klingon", database_path)

    assert audio.get_voice(database_path) == "British"


# ---------- the HTML ----------

def test_the_html_reads_the_text_in_the_chosen_language_at_two_speeds():
    listen_html = audio.make_listen_html("I missed the bus.", "en-US")

    assert json.dumps("I missed the bus.") in listen_html
    assert '"en-US"' in listen_html
    assert "readAloud(1.0)" in listen_html
    assert "readAloud(0.7)" in listen_html
    assert ">Listen<" in listen_html and ">Slowly<" in listen_html


def test_a_text_with_quotes_or_a_closing_script_tag_cannot_break_the_script():
    tricky_text = 'He said "hi" </script><script>alert(1)</script> and left.'
    listen_html = audio.make_listen_html(tricky_text, "en-GB")

    assert listen_html.count("</script>") == 1
    assert listen_html.count("<script>") == 1
    assert json.loads(audio.make_script_value(tricky_text)) == tricky_text


def test_portuguese_letters_reach_the_script_unchanged():
    script_value = audio.make_script_value("Perdi o comboio às sete.")

    assert json.loads(script_value) == "Perdi o comboio às sete."


# ---------- card examples ----------

def test_only_the_english_part_of_a_card_example_is_read():
    example = "I missed the train this morning. (Perdi o comboio hoje de manhã.)"

    assert audio.get_english_part(example) == "I missed the train this morning."
    assert audio.get_english_part("She plays the piano.") == "She plays the piano."
    assert audio.get_english_part("I (really) like it.") == "I (really) like it."


def test_an_empty_text_draws_no_button(monkeypatch):
    drawn_blocks = []
    monkeypatch.setattr(audio.components, "html", lambda html_text, height: drawn_blocks.append(html_text))

    audio.listen_button("   ")

    assert drawn_blocks == []
