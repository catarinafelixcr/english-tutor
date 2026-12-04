"""Bold key words in the rule cards (DESIGN.md Q7, Catarina's OK on 2026-12-04: "only bold, no word changes").

The reviewed card text in tutor/rule_cards.py is NEVER edited. This file only lists, per skill, the key English forms
to show in bold. tutor/card_view.py finds them (whole words) in three sections of a card, WHAT IT IS, WHEN and
EXAMPLES, and wraps them in ** when it draws the card. PORTUGUESE and TYPICAL MISTAKE are not bolded: the mistake
already has the red and green marks. A test proves that the card without the ** is the same text as before.

Catarina's rules after her review (2026-12-04):
1. A form is bold only the FIRST time it appears in a section, and a section has at most MAXIMUM_BOLD_PER_SECTION
   bold forms (the first ones in reading order).
2. Bold the part that IS the rule: a form can mark it with brackets. "depend [on]" matches "depend on" and bolds
   only "on"; "[take] a photo" bolds only "take".
3. Fewer forms (no adverbs for present_simple, no "OWNER", no "by"...).
4. In a Portuguese card, a short form that is also a Portuguese word (a, do, as, no) is bold only when it stands next
   to another English form of the card ("do, does ou did"), never alone ("para a idade").

The exact list of the words that really get bold, card by card, is in docs/review/card_bold_words.md (made by
python -m scripts.list_card_bold), for Catarina's check.
"""

import re

from tutor import style

MAXIMUM_BOLD_PER_SECTION = 4

BOLD_PARTS = ["what", "when", "examples"]

# Short English forms that are also Portuguese words: in a Portuguese card, bold only next to another English
# form of the card (rule 4).
PORTUGUESE_LOOKALIKES = ["a", "do", "as", "no", "e", "o"]

# The key forms of each skill. Matched as whole words, capital letters ignored, the longest form first.
# [brackets] = the only part to bold (rule 2).
KEY_FORMS = {
    "to_be": ["am", "is", "are"],
    "there_is_are": ["there is", "there are", "there was", "there were"],
    "present_simple": ["-s", "-es", "works", "goes", "finishes", "checks"],
    "present_continuous": ["am / is / are + verb-ing", "now", "at the moment", "am meeting", "am working",
                           "are testing"],
    "past_simple": ["-ed", "did", "went", "worked", "finished", "yesterday", "last week", "last Friday"],
    "articles_a_an": ["A and an", "A e an", "consonant sound", "vowel sound", "an engineer", "a question", "an hour",
                      "a university", "a new laptop"],
    "prepositions_time": ["at", "on", "in"],
    "subject_pronouns": ["it"],
    "much_many": ["much", "many", "a lot of", "How many", "How much"],
    "questions_negatives": ["do / does / did", "do", "does", "did", "don't", "doesn't", "didn't"],
    "irregular_verbs": ["past form", "past participle", "went", "gone", "wrote", "written"],
    "modals_base_verb": ["base verb", "no to", "can speak", "should rest", "must go"],
    "uncountable_nouns": ["no plural", "no a / an", "information", "advice", "news", "a piece of"],
    "prepositions_place": ["at", "on", "in"],
    "possessive_pronouns": ["his", "her", "its", "their"],
    "comparatives_superlatives": ["-er / the -est", "more / the most", "than", "easier", "the most important",
                                  "better", "the best", "worse", "the worst"],
    "adjective_position": ["before the noun", "red car", "new laptop"],
    "adverb_position": ["before the main verb", "after be"],
    "spelling": ["-ed", "-ing", "-ies", "finished", "writing", "studies", "stopped", "running", "beginning",
                 "Wednesday", "which"],
    "capitalization": ["I", "Monday", "May", "English", "Portuguese"],
    "past_continuous": ["was / were + verb-ing", "while", "was writing", "were still waiting", "was cooking",
                        "was driving"],
    "present_perfect": ["have / has + past participle", "already", "yet", "just", "ever", "have already sent",
                        "Have you ever been"],
    "present_perfect_for_since": ["for three years", "for two hours", "for two months", "since 2020", "since Monday",
                                  "How long", "have lived", "have been working"],
    "future_forms": ["will", "going to", "Present continuous", "Present simple", "We're having"],
    "used_to": ["used to", "be used to", "get used to", "didn't use to", "use to"],
    "gerund_infinitive": ["-ing", "to + base verb", "to + verb", "reading", "to change"],
    "modals_obligation": ["must", "have to", "mustn't", "don't have to", "had to"],
    "conditional_first": ["Zero conditional", "First conditional", "if + present", "will + verb", "stops",
                          "will start"],
    "conditional_second": ["if + past simple", "would + base verb", "were", "had more time", "would learn",
                           "would talk"],
    "passive_voice": ["be + past participle", "is updated", "was written"],
    "articles_no_article": ["no article", "Life", "my brother"],
    "dependent_prepositions": ["depends [on]", "depend [on]", "listen [to]", "wait [for]", "look [for]",
                               "agree [with]", "think [about]", "pay [for]", "interested [in]", "good [at]",
                               "afraid [of]", "married [to]", "different [from]"],
    "relative_pronouns": ["who", "which", "that", "whose"],
    "too_enough": ["too", "enough", "as ... as", "not as ... as", "too slow", "big enough"],
    "phrasal_verbs_common": ["fill in", "found out", "find out", "give up", "look after", "turn on", "turn off",
                             "carry on", "set up"],
    "make_do": ["make", "do", "made a mistake", "do homework", "do the dishes", "do the shopping", "do exercise",
                "do your best", "do someone a favour", "do research", "do me a favour"],
    "word_choice": ["miss", "missed", "lose", "remember", "remind", "lend", "borrow", "meet", "know"],
    "false_friends": ["actually", "pretend", "assist", "push", "currently", "attend", "attended"],
    "past_perfect": ["had + past participle", "had already started", "had already finished", "had never used"],
    "reported_speech": ["tell", "told", "say", "said", "one step back"],
    "modals_deduction": ["must be", "might / may / could be", "can't be", "must have gone", "might be",
                         "must have forgotten", "might have missed", "can't have been", "can't"],
    "conditional_third": ["if + past perfect", "would have + past participle", "had known", "would have come",
                          "had tested", "would have found"],
    "wish": ["wish + past simple", "wish + past perfect", "wish + would", "if only", "could speak", "had started"],
    "have_something_done": ["have + object + past participle", "had my hair cut", "have the laptop repaired",
                            "get something done"],
    "indirect_questions": ["where the station is", "what time it starts", "if she is coming",
                           "if the meeting has started", "whether"],
    "phrasal_verbs_separable": ["turn it down", "filled it in", "turn it off", "pick her up", "fill it in",
                                "throw them away", "put it on", "give it back", "in the middle"],
    "common_collocations": ["[ask] a question", "[take] a photo", "[take] a break", "[take] a short break",
                            "[pay] attention", "[have] a shower", "[catch] a cold", "[heavy] traffic",
                            "[strong] coffee", "a [high] price", "[heavy] rain"],
    "mixed_conditionals": ["if + past perfect, would + base verb", "if + past simple, would have + past participle",
                           "had studied", "would be", "were", "wouldn't have made"],
    "passive_reporting": ["It is said that", "It is expected that", "is said to be", "is believed to"],
    "inversion": ["Never have I", "Rarely do we", "Not only did she"],
}

# Forms bold ONLY in EXAMPLES (Catarina, 2026-12-04): in an example the bold adverb shows its position, which is
# the rule; in WHAT IT IS and WHEN the rule is "before the main verb" / "after be".
EXAMPLE_ONLY_FORMS = {
    "adverb_position": ["always", "often"],
}

# A word character, or an apostrophe: "can" must not match inside "can't".
WORD_CHARACTERS = r"[\w'’]"

# What may stand between a Portuguese look-alike and another English form: "do, does", "do / does", "make ou do".
ENGLISH_LIST_SEPARATOR = re.compile(r"\s*(,|/|\bou\b|\bor\b|\be\b|\band\b)\s*")


def parse_key_form(key_form):
    # "depend [on]" → ("depend on", [(7, 9)]): the text to match, and the parts to bold (the whole form if no [ ]).
    match_text = ""
    bold_ranges = []
    bold_start = None

    for character in key_form:
        if character == "[":
            bold_start = len(match_text)
            continue

        if character == "]":
            bold_ranges.append((bold_start, len(match_text)))
            bold_start = None
            continue

        match_text = match_text + character

    if len(bold_ranges) == 0:
        bold_ranges.append((0, len(match_text)))

    return match_text, bold_ranges


def is_portuguese_lookalike(key_form):
    return parse_key_form(key_form)[0].lower() in PORTUGUESE_LOOKALIKES


def get_key_forms(skill_id, part):
    # The forms to look for in this part, longest first (so "How many" wins over "many").
    key_forms = list(KEY_FORMS.get(skill_id, []))

    if part == "examples":
        key_forms.extend(EXAMPLE_ONLY_FORMS.get(skill_id, []))

    return sorted(key_forms, key=lambda key_form: len(parse_key_form(key_form)[0]), reverse=True)


def find_english_end(text, part):
    # Where the English part of a text ends. A Portuguese card's example is an English sentence followed by its
    # translation in brackets: "Where do you work? (Onde trabalhas?)". Other texts: no sure English part.
    if part != "examples":
        return 0

    translation_start = text.find(" (")

    if translation_start == -1:
        return len(text)

    return translation_start


def find_matches(text, skill_id, language_key, part="what"):
    # Every whole-word match of a key form, with no overlap, in text order: dicts with start, end, the form's
    # match text (the same form = the same key) and the absolute ranges to bold.
    taken = [False] * len(text)
    matches = []

    for key_form in get_key_forms(skill_id, part):
        match_text, bold_ranges = parse_key_form(key_form)
        pattern = re.compile("(?<!" + WORD_CHARACTERS + ")" + re.escape(match_text) + "(?!" + WORD_CHARACTERS + ")",
                             re.IGNORECASE)

        for found in pattern.finditer(text):
            if any(taken[found.start():found.end()]):
                continue

            for position in range(found.start(), found.end()):
                taken[position] = True

            absolute_ranges = []

            for range_start, range_end in bold_ranges:
                absolute_ranges.append((found.start() + range_start, found.start() + range_end))

            matches.append({"start": found.start(), "end": found.end(), "form": match_text.lower(),
                            "bold_ranges": absolute_ranges, "lookalike": is_portuguese_lookalike(key_form)})

    matches = sorted(matches, key=lambda match: match["start"])

    if language_key == "pt":
        matches = keep_lookalikes_next_to_english(text, matches, find_english_end(text, part))

    return matches


def is_next_to(text, first_match, second_match):
    # True when only a list separator (", " "/" "ou"...) stands between the two matches.
    between = text[first_match["end"]:second_match["start"]]

    return ENGLISH_LIST_SEPARATOR.fullmatch(between) is not None


def keep_lookalikes_next_to_english(text, matches, english_end):
    # Rule 4: in a Portuguese card, "do" is English only in a list with another English form ("do, does ou did"),
    # or inside the English sentence of an example (before english_end).
    kept_matches = []

    for position, match in enumerate(matches):
        if not match["lookalike"] or match["end"] <= english_end:
            kept_matches.append(match)
            continue

        next_to_english = False

        if position > 0 and not matches[position - 1]["lookalike"] and is_next_to(text, matches[position - 1], match):
            next_to_english = True

        if position + 1 < len(matches) and not matches[position + 1]["lookalike"] and \
                is_next_to(text, match, matches[position + 1]):
            next_to_english = True

        if next_to_english:
            kept_matches.append(match)

    return kept_matches


def get_bold_text(text, match):
    bold_pieces = []

    for range_start, range_end in match["bold_ranges"]:
        bold_pieces.append(text[range_start:range_end].lower())

    return " ".join(bold_pieces)


def choose_bold_matches(section_texts, skill_id, language_key, part):
    # Rule 1, for one section (a list of texts: one for WHAT and WHEN, one per example): [[bold matches] per text].
    # A form is bold only at its first match, and the same bold word only once ("wait [for]", "look [for]": one
    # "for"); at most MAXIMUM_BOLD_PER_SECTION bold forms, in reading order.
    seen_forms = set()
    seen_bold_texts = set()
    bold_count = 0
    bold_matches_per_text = []

    for text in section_texts:
        bold_matches = []

        for match in find_matches(text, skill_id, language_key, part):
            bold_text = get_bold_text(text, match)

            if match["form"] in seen_forms or bold_text in seen_bold_texts:
                continue

            seen_forms.add(match["form"])
            seen_bold_texts.add(bold_text)

            if bold_count >= MAXIMUM_BOLD_PER_SECTION:
                continue

            bold_matches.append(match)
            bold_count = bold_count + 1

        bold_matches_per_text.append(bold_matches)

    return bold_matches_per_text


def make_bold_text(text, bold_matches):
    # The escaped text, with ** around the bold ranges. Without the **, it is exactly style.escape_markdown(text).
    bold_ranges = []

    for match in bold_matches:
        bold_ranges.extend(match["bold_ranges"])

    pieces = []
    position = 0

    for range_start, range_end in sorted(bold_ranges):
        pieces.append(style.escape_markdown(text[position:range_start]))
        pieces.append("**" + style.escape_markdown(text[range_start:range_end]) + "**")
        position = range_end

    pieces.append(style.escape_markdown(text[position:]))

    return "".join(pieces)


def make_section_markdown(section_texts, skill_id, language_key, part):
    # One Markdown line per text of the section (part: "what", "when" or "examples").
    section_lines = []
    bold_matches_per_text = choose_bold_matches(section_texts, skill_id, language_key, part)

    for text, bold_matches in zip(section_texts, bold_matches_per_text):
        section_lines.append(make_bold_text(text, bold_matches))

    return section_lines


def list_section_bold_words(section_texts, skill_id, language_key, part):
    # The words that get bold in this section, in order (for the review file).
    bold_words = []

    for text, bold_matches in zip(section_texts, choose_bold_matches(section_texts, skill_id, language_key, part)):
        for match in bold_matches:
            for range_start, range_end in match["bold_ranges"]:
                bold_words.append(text[range_start:range_end])

    return bold_words
