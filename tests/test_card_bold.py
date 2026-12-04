"""Bold key words in the cards (tutor/card_bold.py, Q7): only bold, never a changed word."""

import pytest

from tutor import card_bold, rule_cards, style


def get_card_texts():
    # (skill id, language, part, text) for every part that gets bold.
    card_texts = []

    for skill_id, card in rule_cards.RULE_CARDS.items():
        for language_key in ["en", "pt"]:
            for part in card_bold.BOLD_PARTS:
                if part == "examples":
                    for example in card[language_key]["examples"]:
                        card_texts.append((skill_id, language_key, part, example))
                    continue

                card_texts.append((skill_id, language_key, part, card[language_key][part]))

    return card_texts


def test_without_the_bold_every_card_text_is_the_reviewed_text():
    for skill_id, language_key, part, text in get_card_texts():
        bold_markdown = card_bold.make_bold_markdown(text, skill_id, language_key)

        assert bold_markdown.replace("**", "") == style.escape_markdown(text), (skill_id, language_key, part)


def test_every_skill_with_a_card_has_key_forms():
    assert sorted(card_bold.KEY_FORMS) == sorted(rule_cards.RULE_CARDS)


def test_every_key_form_is_bold_somewhere_in_its_english_card():
    # A form that never matches is a typo in the list.
    for skill_id, key_forms in card_bold.KEY_FORMS.items():
        english_texts = []

        for text_skill_id, language_key, part, text in get_card_texts():
            if text_skill_id == skill_id:
                english_texts.append(text)

        all_bold_words = []

        for text in english_texts:
            for bold_word in card_bold.list_bold_words(text, skill_id, "en"):
                all_bold_words.append(bold_word.lower())

        for key_form in key_forms:
            if key_form in ["A e an"]:
                continue

            assert key_form.lower() in all_bold_words, (skill_id, key_form)


def test_to_be_is_bold_in_its_card():
    assert card_bold.make_bold_markdown("I am 32 years old.", "to_be", "en") == "I **am** 32 years old."


def test_a_form_never_matches_inside_another_word_or_a_short_form():
    assert card_bold.list_bold_words("I can't come. I can speak.", "modals_base_verb", "en") == ["can speak"]
    assert card_bold.list_bold_words("Informations is wrong.", "uncountable_nouns", "en") == []


def test_the_longest_form_wins():
    assert card_bold.list_bold_words("How many people came?", "much_many", "en") == ["How many"]


@pytest.mark.parametrize("text", ["Para a idade (I am 32).", "Com be e com os modais não há do."])
def test_portuguese_lookalike_words_stay_normal_in_a_portuguese_card(text):
    bold_words = card_bold.list_bold_words(text, "questions_negatives", "pt") + \
        card_bold.list_bold_words(text, "articles_a_an", "pt")

    assert "a" not in bold_words
    assert "do" not in bold_words
