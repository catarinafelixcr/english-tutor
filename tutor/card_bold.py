"""Bold key words in the rule cards (DESIGN.md Q7, Catarina's OK on 2026-12-04: "only bold, no word changes").

The reviewed card text in tutor/rule_cards.py is NEVER edited. This file only lists, per skill, the key English forms
to show in bold. tutor/card_view.py finds them (whole words) in three parts of a card, WHAT IT IS, WHEN and EXAMPLES,
and wraps them in ** when it draws the card. PORTUGUESE and TYPICAL MISTAKE are not bolded: the mistake already has
the red and green marks. A test proves that the card without the ** is the same text as before.

The exact list of the words that really get bold, card by card, is in docs/review/card_bold_words.md (made by
python -m scripts.list_card_bold), for Catarina's check.
"""

import re

from tutor import style

BOLD_PARTS = ["what", "when", "examples"]

# Short English forms that are also Portuguese words: never bolded in a Portuguese card ("para a idade").
PORTUGUESE_LOOKALIKES = ["a", "do", "as", "no", "e", "o"]

# The key forms of each skill. Matched as whole words, capital letters ignored, the longest form first.
KEY_FORMS = {
    "to_be": ["am", "is", "are"],
    "there_is_are": ["there is", "there are", "there was", "there were"],
    "present_simple": ["-s", "-es", "works", "goes", "finishes", "checks", "always", "usually", "often", "every day"],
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
    "possessive_pronouns": ["OWNER", "his", "her", "its", "their"],
    "comparatives_superlatives": ["-er / the -est", "more / the most", "than", "easier", "the most important",
                                  "better", "the best", "worse", "the worst"],
    "adjective_position": ["before the noun", "red car", "new laptop"],
    "adverb_position": ["before the main verb", "after be", "always", "usually", "often", "sometimes", "never"],
    "spelling": ["-ed", "-ing", "-ies", "finished", "writing", "studies", "stopped", "running", "beginning", "know",
                 "Wednesday", "which"],
    "capitalization": ["I", "Monday", "May", "English", "Portuguese"],
    "past_continuous": ["was / were + verb-ing", "while", "was writing", "were still waiting", "was cooking",
                        "was driving"],
    "present_perfect": ["have / has + past participle", "already", "yet", "just", "ever", "have already sent",
                        "Have you ever been"],
    "present_perfect_for_since": ["for three years", "for two hours", "for two months", "since 2020", "since Monday",
                                  "How long", "have lived", "have been working"],
    "future_forms": ["will", "going to", "Present continuous", "Present simple", "having dinner"],
    "used_to": ["used to", "be used to", "get used to", "didn't use to", "use to"],
    "gerund_infinitive": ["-ing", "to + base verb", "to + verb", "reading", "to change"],
    "modals_obligation": ["must", "have to", "mustn't", "don't have to", "had to"],
    "conditional_first": ["Zero conditional", "First conditional", "if + present", "will + verb", "never will",
                          "stops", "will start"],
    "conditional_second": ["if + past simple", "would + base verb", "were", "had more time", "would learn",
                           "would talk"],
    "passive_voice": ["be + past participle", "by", "is updated", "was written"],
    "articles_no_article": ["no article", "Life", "my brother"],
    "dependent_prepositions": ["depends on", "depend on", "listen to", "wait for", "look for", "agree with",
                               "think about", "pay for", "interested in", "good at", "afraid of", "married to",
                               "different from"],
    "relative_pronouns": ["who", "which", "that", "whose"],
    "too_enough": ["too", "enough", "as ... as", "not as ... as", "too slow", "big enough"],
    "phrasal_verbs_common": ["fill in", "found out", "find out", "give up", "look after", "turn on", "turn off",
                             "carry on", "set up"],
    "make_do": ["make", "made a mistake", "do homework", "do the dishes", "do the shopping", "do exercise",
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
    "common_collocations": ["ask a question", "take a photo", "take a break", "take a short break", "pay attention",
                            "have a shower", "catch a cold", "heavy traffic", "strong coffee", "a high price",
                            "heavy rain"],
    "mixed_conditionals": ["if + past perfect, would + base verb", "if + past simple, would have + past participle",
                           "had studied", "would be", "were", "wouldn't have made"],
    "passive_reporting": ["It is said that", "It is expected that", "is said to be", "is believed to"],
    "inversion": ["Never have I", "Rarely do we", "Not only did she"],
}

# A word character, or an apostrophe: "can" must not match inside "can't".
WORD_CHARACTERS = r"[\w'’]"


def get_key_forms(skill_id, language_key):
    # The forms to look for in this card, longest first (so "How many" wins over "many").
    key_forms = []

    for key_form in KEY_FORMS.get(skill_id, []):
        if language_key == "pt" and key_form.lower() in PORTUGUESE_LOOKALIKES:
            continue

        key_forms.append(key_form)

    return sorted(key_forms, key=len, reverse=True)


def find_bold_spans(text, key_forms):
    # [(start, end)] of the whole-word matches, with no overlap, in text order.
    taken = [False] * len(text)
    spans = []

    for key_form in key_forms:
        pattern = re.compile("(?<!" + WORD_CHARACTERS + ")" + re.escape(key_form) + "(?!" + WORD_CHARACTERS + ")",
                             re.IGNORECASE)

        for match in pattern.finditer(text):
            if any(taken[match.start():match.end()]):
                continue

            for position in range(match.start(), match.end()):
                taken[position] = True

            spans.append((match.start(), match.end()))

    return sorted(spans)


def make_bold_markdown(text, skill_id, language_key):
    # The escaped text, with ** around each key form. Without the **, it is exactly style.escape_markdown(text).
    spans = find_bold_spans(text, get_key_forms(skill_id, language_key))
    pieces = []
    position = 0

    for start, end in spans:
        pieces.append(style.escape_markdown(text[position:start]))
        pieces.append("**" + style.escape_markdown(text[start:end]) + "**")
        position = end

    pieces.append(style.escape_markdown(text[position:]))

    return "".join(pieces)


def list_bold_words(text, skill_id, language_key):
    # The words that get bold in this text, in order (for the review file).
    bold_words = []

    for start, end in find_bold_spans(text, get_key_forms(skill_id, language_key)):
        bold_words.append(text[start:end])

    return bold_words
