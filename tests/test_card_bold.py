"""Bold key words in the cards (tutor/card_bold.py, Q7): only bold, never a changed word, and Catarina's 5 rules."""

from tutor import card_bold, rule_cards, style


def get_card_sections():
    # (skill id, language, section name, [texts]) for every section that gets bold.
    card_sections = []

    for skill_id, card in rule_cards.RULE_CARDS.items():
        for language_key in ["en", "pt"]:
            for part in card_bold.BOLD_PARTS:
                section_texts = card[language_key][part]

                if part != "examples":
                    section_texts = [section_texts]

                card_sections.append((skill_id, language_key, part, section_texts))

    return card_sections


def test_without_the_bold_every_card_text_is_the_reviewed_text():
    for skill_id, language_key, part, section_texts in get_card_sections():
        section_lines = card_bold.make_section_markdown(section_texts, skill_id, language_key, part)

        for text, line in zip(section_texts, section_lines):
            assert line.replace("**", "") == style.escape_markdown(text), (skill_id, language_key, part)


def test_every_skill_with_a_card_has_key_forms():
    assert sorted(card_bold.KEY_FORMS) == sorted(rule_cards.RULE_CARDS)


def test_every_key_form_matches_somewhere_in_its_cards():
    # A form that never matches is a typo in the list. (Matching is enough: rule 1 may keep it plain.)
    for skill_id, key_forms in card_bold.KEY_FORMS.items():
        matched_forms = set()

        for section_skill_id, language_key, part, section_texts in get_card_sections():
            if section_skill_id != skill_id:
                continue

            for text in section_texts:
                for match in card_bold.find_matches(text, skill_id, language_key, part):
                    matched_forms.add(match["form"])

        for key_form in key_forms + card_bold.EXAMPLE_ONLY_FORMS.get(skill_id, []):
            assert card_bold.parse_key_form(key_form)[0].lower() in matched_forms, (skill_id, key_form)


def test_rule_1_a_form_is_bold_only_the_first_time_in_a_section():
    section_lines = card_bold.make_section_markdown(["I am here. I am there."], "to_be", "en", "what")

    assert section_lines == ["I **am** here. I am there."]


def test_rule_1_at_most_four_bold_forms_per_section():
    for skill_id, language_key, part, section_texts in get_card_sections():
        bold_words = card_bold.list_section_bold_words(section_texts, skill_id, language_key, part)

        assert len(bold_words) <= card_bold.MAXIMUM_BOLD_PER_SECTION, (skill_id, language_key, part, bold_words)


def test_rule_1_counts_across_the_examples_of_a_section():
    section_lines = card_bold.make_section_markdown(["I am 32.", "I am tired."], "to_be", "en", "examples")

    assert section_lines == ["I **am** 32.", "I am tired."]


def test_rule_2_only_the_part_in_brackets_is_bold():
    assert card_bold.make_section_markdown(["It depends on the data."], "dependent_prepositions", "en", "what") == \
        ["It depends **on** the data."]
    assert card_bold.make_section_markdown(["Can I ask a question?"], "common_collocations", "en", "what") == \
        ["Can I **ask** a question?"]


def test_rule_3_removed_forms_are_plain():
    assert card_bold.list_section_bold_words(["I always go to the gym."], "adverb_position", "en", "what") == []
    assert card_bold.list_section_bold_words(["The report was written by Ana."], "passive_voice", "en", "what") == \
        ["was written"]


def test_rule_4_a_portuguese_lookalike_is_bold_next_to_an_english_form():
    text = rule_cards.RULE_CARDS["questions_negatives"]["pt"]["what"]

    assert card_bold.list_section_bold_words([text], "questions_negatives", "pt", "what")[-3:] == ["do", "does", "did"]


def test_rule_4_a_portuguese_lookalike_alone_stays_plain():
    portuguese_text = "Com be e com os modais não há do."

    assert card_bold.list_section_bold_words([portuguese_text], "questions_negatives", "pt", "what") == []
    assert card_bold.list_section_bold_words(["Para a idade, I am 32."], "articles_a_an", "pt", "what") == []


def test_rule_5_make_and_do_in_what_it_is():
    for language_key in ["en", "pt"]:
        text = rule_cards.RULE_CARDS["make_do"][language_key]["what"]

        assert card_bold.list_section_bold_words([text], "make_do", language_key, "what") == ["make", "do"]


def test_a_form_never_matches_inside_another_word_or_a_short_form():
    bold_words = card_bold.list_section_bold_words(["I can't come. I can speak."], "modals_base_verb", "en", "what")

    assert bold_words == ["can speak"]
    assert card_bold.list_section_bold_words(["Informations is wrong."], "uncountable_nouns", "en", "what") == []


def test_the_longest_form_wins():
    assert card_bold.list_section_bold_words(["How many people came?"], "much_many", "en", "what") == ["How many"]


def test_the_same_bold_word_shows_once_in_a_section():
    text = "Common ones: depend on, listen to, wait for, look for, agree with."

    assert card_bold.list_section_bold_words([text], "dependent_prepositions", "en", "when") == \
        ["on", "to", "for", "with"]


def test_rule_4_do_is_bold_inside_the_english_sentence_of_a_portuguese_example():
    examples = rule_cards.RULE_CARDS["questions_negatives"]["pt"]["examples"]

    assert card_bold.list_section_bold_words(examples, "questions_negatives", "pt", "examples") == ["don't", "do"]


def test_adverb_position_bolds_the_adverb_only_in_the_examples():
    for language_key in ["en", "pt"]:
        examples = rule_cards.RULE_CARDS["adverb_position"][language_key]["examples"]
        bold_words = card_bold.list_section_bold_words(examples, "adverb_position", language_key, "examples")

        assert bold_words == ["always", "often"]

    english_what = rule_cards.RULE_CARDS["adverb_position"]["en"]["what"]
    bold_words = card_bold.list_section_bold_words([english_what], "adverb_position", "en", "what")

    assert bold_words == ["before the main verb", "after be"]
