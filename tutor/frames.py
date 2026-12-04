"""Code-built frames (strategy c, 2026-12-03) for the 3 skills whose batches were 14 of 14 bad.

The CODE chooses the structure of each exercise; the AI only writes a sentence around it; the code then checks
the sentence keeps the frame, and sets what it knows better than the AI (the trap, its why, the clue order).

- possessive_pronouns (second version, 2026-12-04): the code chooses the owner and an ACTION on a body part or on
  a thing you wear (break + arm, take off + glasses). There English always needs the possessive and Portuguese
  uses the article ("partiu o braço" → "broke her arm"), so the trap is "the" and the code writes its why. The
  first version (the thing's Portuguese gender, wife / husband, car / keys) gave 5 bad + 3 ambiguous of 10.
- adjective_position: the AI writes the correct "adjective noun"; the code writes them in brackets in the WRONG
  order ("(weights / heavy)"). On 2026-12-03 the AI wrote them in the right order 5 times of 5: nothing to do.
  Since 2026-12-04 the noun must be plural or uncountable (red peppers, cold water): with a singular noun the AI
  left out the article ("I want to buy new bag", 7 bad of 9).
- subject_pronouns: no words in brackets (my decision, 2026-12-03); the gap is only the pronoun. The code chooses
  the case: the weather, the time, "it is + adjective + to", or a person named in the first part of the sentence.
- much_many (2026-12-04, my decision): only questions and negatives, where much / many are natural (as the rule card
  says). In a positive sentence "a lot of" is also right, so the exercise did not test the skill (#53-#55).
"""

import random
import re

from tutor.schemas import contains_whole_words, normalize_answer

FRAMED_SKILL_IDS = ["possessive_pronouns", "adjective_position", "subject_pronouns", "much_many"]

# ---------- possessive_pronouns ----------

# kind: "man", "woman" or "people". The possessive follows the OWNER in English.
POSSESSIVE_OWNERS = [
    {"owner": "my brother", "kind": "man"}, {"owner": "my father", "kind": "man"},
    {"owner": "my uncle", "kind": "man"}, {"owner": "my grandfather", "kind": "man"},
    {"owner": "my sister", "kind": "woman"}, {"owner": "my mother", "kind": "woman"},
    {"owner": "my aunt", "kind": "woman"}, {"owner": "my grandmother", "kind": "woman"},
    {"owner": "my parents", "kind": "people"}, {"owner": "my neighbours", "kind": "people"},
]

POSSESSIVE_ANSWERS = {"man": "his", "woman": "her", "people": "their"}

# My decision (2026-12-04): body parts, and the things you wear only with put on / take off / brush. English always
# says the possessive there; Portuguese says the article. No wife / husband (absurd sentences: "my father carries his
# wife"), no car / keys / phone ("the car" is also right English).
# verb_forms: every form the sentence may use; one of them must come before the gap.
POSSESSIVE_ACTIONS = [
    {"verb": "break", "verb_forms": ["break", "breaks", "broke", "broken", "breaking"], "thing": "arm",
     "portuguese": "partiu o braço"},
    {"verb": "hurt", "verb_forms": ["hurt", "hurts", "hurting"], "thing": "leg", "portuguese": "magoou a perna"},
    {"verb": "cut", "verb_forms": ["cut", "cuts", "cutting"], "thing": "finger", "portuguese": "cortou o dedo"},
    {"verb": "wash", "verb_forms": ["wash", "washes", "washed", "washing"], "thing": "hands",
     "portuguese": "lavou as mãos"},
    {"verb": "raise", "verb_forms": ["raise", "raises", "raised", "raising"], "thing": "hand",
     "portuguese": "levantou a mão"},
    {"verb": "brush", "verb_forms": ["brush", "brushes", "brushed", "brushing"], "thing": "teeth",
     "portuguese": "lavou os dentes"},
    {"verb": "brush", "verb_forms": ["brush", "brushes", "brushed", "brushing"], "thing": "hair",
     "portuguese": "penteou o cabelo"},
    {"verb": "put on", "verb_forms": ["put on", "puts on", "putting on"], "thing": "coat",
     "portuguese": "vestiu o casaco"},
    {"verb": "take off", "verb_forms": ["take off", "takes off", "took off", "taken off", "taking off"],
     "thing": "glasses", "portuguese": "tirou os óculos"},
    {"verb": "take off", "verb_forms": ["take off", "takes off", "took off", "taken off", "taking off"],
     "thing": "shoes", "portuguese": "tirou os sapatos"},
]

POSSESSIVE_TRAP = "the"

# The things that make sense for two or more owners: "my parents washed their hands". Not arm, leg, finger, hand or
# coat: "my neighbours cut their finger" is one finger for two people (the "their husband" mistake of 2026-12-04).
THINGS_FOR_PEOPLE = ["hands", "teeth", "hair", "glasses", "shoes"]

POSSESSIVE_FRAME_TEMPLATE = ("frame: the subject is {owner} ({kind_text}), who does the action: {verb} (any tense) + "
                             "the gap + {thing}; the gap is right before {thing} | expected_answer: {answer} | the "
                             "hint is about the situation, never about the owner")

POSSESSIVE_WHY_TEMPLATE = ("In English, body parts and the things you wear take a possessive: {owner} → {answer} "
                           "{thing}. Portuguese uses the article ({portuguese}), so the feels right, but English "
                           "says {answer} {thing}.")

KIND_TEXTS = {"man": "one man", "woman": "one woman", "people": "two or more people"}

# ---------- adjective_position ----------

ADJECTIVE_KINDS = ["a colour", "the size", "the age (new, old)", "an opinion (nice, boring)",
                   "the weather or a feeling"]

ADJECTIVE_FRAME_TEMPLATE = ("frame: expected_answer is ONE adjective about {adjective_kind} + ONE noun that is "
                            "PLURAL or UNCOUNTABLE (red peppers, cold water, old books), so it needs no article; "
                            "no a / an before the gap; the brackets have the same two words (the code will change "
                            "their order)")

# The noun of the answer must be plural or uncountable (2026-12-04): a plural ends in -s (not -ss, -us, -is), or is
# one of these irregular plurals, or the noun is in the uncountable list.
IRREGULAR_PLURALS = ["people", "children", "men", "women", "feet", "teeth", "mice"]

UNCOUNTABLE_NOUNS = [
    "water", "coffee", "tea", "milk", "juice", "wine", "bread", "rice", "pasta", "cheese", "meat", "fish", "fruit",
    "soup", "sugar", "chocolate", "food", "music", "information", "advice", "news", "weather", "traffic",
    "furniture", "luggage", "money", "work", "homework", "rain", "snow", "air", "light", "hair",
    # Added after the experiment of 2026-12-04, where the code dropped them by mistake:
    "data", "software", "feedback", "ink", "equipment", "art",
]

ARTICLES_BEFORE_A_SINGULAR_NOUN = ["a", "an"]

ADJECTIVE_WHY_TEMPLATE = ("In English the adjective comes before the noun: {answer}, not {trap}. In Portuguese it "
                          "usually comes after the noun (um carro vermelho), but not in English.")

# ---------- subject_pronouns ----------

SUBJECT_CASES = [
    {"case": "weather", "text": "a sentence about the weather now; the gap is its subject", "answer": "it"},
    {"case": "time", "text": "the time, the day or the date; the gap is the subject", "answer": "it"},
    {"case": "it_adjective_to", "text": "the gap + is + an adjective + to + a verb (an opinion about doing something)",
     "answer": "it"},
]

SUBJECT_PERSON_TEMPLATE = ("frame: two parts joined by because, when or but; {owner} is the subject of the first "
                           "part; the gap is the subject of the second part and means {owner}")

SUBJECT_IT_TEMPLATE = "frame: {case_text}"

SUBJECT_PRONOUNS = {"man": "he", "woman": "she", "people": "they"}

# Of the 5 positions of a batch, how many are about a person (the others: the 3 "it" cases).
SUBJECT_PERSON_COUNT = 2

# ---------- much_many ----------

MUCH_MANY_FRAME_TEMPLATE = ("frame: {sentence_kind_text} | the clue in brackets is always (muito), never (muitos), "
                            "(muitas) or (muita)")

# My rule (2026-12-04): the clue is always "(muito)". "(muitos)" or "(muitas)" says plural, which gives "many" away.
# The code writes "(muito)" itself if the AI wrote another form.
MUCH_MANY_CLUE = "(muito)"
OTHER_MUCH_MANY_CLUES_PATTERN = re.compile(r"\((muitos|muitas|muita)\)", re.IGNORECASE)

MUCH_MANY_SENTENCE_KINDS = {
    "question": "a QUESTION that ends with a question mark (How much...? Do you have many...?)",
    "negative": "a NEGATIVE sentence with not or n't (We don't have much time.)",
}

# The kind of each of the 5 positions, shuffled for each batch: 3 questions and 2 negatives.
MUCH_MANY_KINDS_OF_A_BATCH = ["question", "question", "question", "negative", "negative"]

NEGATIVE_WORDS = ["not", "never", "cannot"]


def make_frame_templates_text(skill_id):
    # For the prompt version: every template of the skill, so changing one word gives a new version.
    if skill_id == "possessive_pronouns":
        return POSSESSIVE_FRAME_TEMPLATE + POSSESSIVE_WHY_TEMPLATE

    if skill_id == "adjective_position":
        return ADJECTIVE_FRAME_TEMPLATE + ADJECTIVE_WHY_TEMPLATE

    if skill_id == "subject_pronouns":
        return SUBJECT_PERSON_TEMPLATE + SUBJECT_IT_TEMPLATE

    if skill_id == "much_many":
        return MUCH_MANY_FRAME_TEMPLATE + MUCH_MANY_SENTENCE_KINDS["question"] + MUCH_MANY_SENTENCE_KINDS["negative"]

    return ""


# ---------- choosing the frames of a batch ----------

def make_possessive_frame(owner, action):
    # The owner does the action on a body part or a thing they wear. The trap is always "the" (the Portuguese article).
    answer = POSSESSIVE_ANSWERS[owner["kind"]]
    prompt_line = POSSESSIVE_FRAME_TEMPLATE.format(owner=owner["owner"], kind_text=KIND_TEXTS[owner["kind"]],
                                                   verb=action["verb"], thing=action["thing"], answer=answer)
    trap_why = POSSESSIVE_WHY_TEMPLATE.format(owner=owner["owner"], answer=answer, thing=action["thing"],
                                              portuguese=action["portuguese"])

    return {"skill_id": "possessive_pronouns", "prompt_line": prompt_line, "owner": owner["owner"],
            "verb_forms": action["verb_forms"], "thing": action["thing"], "answer": answer, "trap": POSSESSIVE_TRAP,
            "trap_why": trap_why}


def action_fits_the_owner(action, owner):
    if owner["kind"] != "people":
        return True

    return action["thing"] in THINGS_FOR_PEOPLE


def choose_possessive_frames(batch_size):
    # Different owners and different actions. The "people" owners choose first, because fewer actions fit them.
    chosen_owners = random.sample(POSSESSIVE_OWNERS, batch_size)
    owners_people_first = []

    for owner in chosen_owners:
        if owner["kind"] == "people":
            owners_people_first.append(owner)

    for owner in chosen_owners:
        if owner["kind"] != "people":
            owners_people_first.append(owner)

    free_actions = random.sample(POSSESSIVE_ACTIONS, len(POSSESSIVE_ACTIONS))
    chosen_frames = []

    for owner in owners_people_first:
        for action in free_actions:
            if action_fits_the_owner(action, owner):
                chosen_frames.append(make_possessive_frame(owner, action))
                free_actions.remove(action)
                break

    random.shuffle(chosen_frames)

    return chosen_frames


def choose_subject_frames(batch_size):
    chosen_frames = []

    for subject_case in SUBJECT_CASES:
        chosen_frames.append({"skill_id": "subject_pronouns",
                              "prompt_line": SUBJECT_IT_TEMPLATE.format(case_text=subject_case["text"]),
                              "owner": "", "answer": subject_case["answer"]})

    for owner in random.sample(POSSESSIVE_OWNERS, SUBJECT_PERSON_COUNT):
        chosen_frames.append({"skill_id": "subject_pronouns",
                              "prompt_line": SUBJECT_PERSON_TEMPLATE.format(owner=owner["owner"]),
                              "owner": owner["owner"], "answer": SUBJECT_PRONOUNS[owner["kind"]]})

    random.shuffle(chosen_frames)

    return chosen_frames[:batch_size]


def choose_frames(skill_id, batch_size):
    # One frame per exercise of the batch, or an empty list for a skill with no frames.
    if skill_id == "possessive_pronouns":
        return choose_possessive_frames(batch_size)

    if skill_id == "adjective_position":
        chosen_frames = []

        for adjective_kind in random.sample(ADJECTIVE_KINDS, batch_size):
            chosen_frames.append({"skill_id": "adjective_position",
                                  "prompt_line": ADJECTIVE_FRAME_TEMPLATE.format(adjective_kind=adjective_kind)})

        return chosen_frames

    if skill_id == "subject_pronouns":
        return choose_subject_frames(batch_size)

    if skill_id == "much_many":
        return choose_much_many_frames(batch_size)

    return []


def choose_much_many_frames(batch_size):
    sentence_kinds = list(MUCH_MANY_KINDS_OF_A_BATCH)
    random.shuffle(sentence_kinds)
    chosen_frames = []

    for sentence_kind in sentence_kinds[:batch_size]:
        prompt_line = MUCH_MANY_FRAME_TEMPLATE.format(sentence_kind_text=MUCH_MANY_SENTENCE_KINDS[sentence_kind])
        chosen_frames.append({"skill_id": "much_many", "prompt_line": prompt_line, "sentence_kind": sentence_kind})

    return chosen_frames


# ---------- checking and completing one exercise ----------

def owner_comes_before_the_gap(sentence, owner):
    gap_index = sentence.index("___")

    return contains_whole_words(sentence[:gap_index], owner)


def action_comes_before_the_gap(sentence, verb_forms):
    gap_index = sentence.index("___")

    for verb_form in verb_forms:
        if contains_whole_words(sentence[:gap_index], verb_form):
            return True

    return False


def is_plural_or_uncountable(noun):
    noun = noun.lower()

    if noun in UNCOUNTABLE_NOUNS or noun in IRREGULAR_PLURALS:
        return True

    if noun.endswith("ss") or noun.endswith("us") or noun.endswith("is"):
        return False

    return noun.endswith("s")


def word_before_the_gap(sentence):
    words_before = sentence[:sentence.index("___")].split()

    if len(words_before) == 0:
        return ""

    return words_before[-1].lower()


def apply_possessive_frame(draft, frame):
    # Returns (the changed draft, "") or (None, the reason to drop it).
    if normalize_answer(draft.expected_answer) != frame["answer"]:
        return None, "the expected answer is not the owner's possessive: " + draft.expected_answer

    if not owner_comes_before_the_gap(draft.sentence, frame["owner"]):
        return None, "the owner is not in the sentence before the gap: " + frame["owner"]

    if not action_comes_before_the_gap(draft.sentence, frame["verb_forms"]):
        return None, "the action is not before the gap: " + frame["verb_forms"][0]

    # The thing right after the gap, or after one adjective ("___ old car").
    thing_pattern = r"___\s+([A-Za-z'-]+\s+)?" + re.escape(frame["thing"]) + r"\b"

    if re.search(thing_pattern, draft.sentence, re.IGNORECASE) is None:
        return None, "the thing is not right after the gap: " + frame["thing"]

    changed_draft = draft.model_copy(update={"accepted_answers": [], "trap": frame["trap"],
                                             "trap_why": frame["trap_why"]})

    return changed_draft, ""


def apply_adjective_frame(draft, frame):
    # The answer must be 2 words; the brackets must hold the same 2 words. The code writes them in the wrong order.
    answer_words = normalize_answer(draft.expected_answer).split()

    if len(answer_words) != 2:
        return None, "the expected answer is not one adjective + one noun: " + draft.expected_answer

    if not is_plural_or_uncountable(answer_words[1]):
        return None, "the noun is not plural or uncountable: " + answer_words[1]

    if word_before_the_gap(draft.sentence) in ARTICLES_BEFORE_A_SINGULAR_NOUN:
        return None, "a / an before the gap: " + word_before_the_gap(draft.sentence)

    bracket_texts = re.findall(r"\(([^)]*)\)", draft.sentence)

    if len(bracket_texts) != 1:
        return None, "the sentence needs exactly one clue in brackets"

    bracket_words = []

    for bracket_word in bracket_texts[0].split("/"):
        bracket_words.append(normalize_answer(bracket_word))

    if sorted(bracket_words) != sorted(answer_words):
        return None, "the words in brackets are not the words of the answer: (" + bracket_texts[0] + ")"

    expected_words = draft.expected_answer.split()
    wrong_order = expected_words[1] + " " + expected_words[0]
    new_clue = "(" + expected_words[1] + " / " + expected_words[0] + ")"
    new_sentence = draft.sentence.replace("(" + bracket_texts[0] + ")", new_clue)
    trap_why = ADJECTIVE_WHY_TEMPLATE.format(answer=draft.expected_answer, trap=wrong_order)

    changed_draft = draft.model_copy(update={"sentence": new_sentence, "accepted_answers": [], "trap": wrong_order,
                                             "trap_why": trap_why})

    return changed_draft, ""


def apply_subject_frame(draft, frame):
    if normalize_answer(draft.expected_answer) != frame["answer"]:
        return None, "the expected answer is not the pronoun of the frame: " + draft.expected_answer

    if frame["owner"] != "" and not owner_comes_before_the_gap(draft.sentence, frame["owner"]):
        return None, "the person is not in the sentence before the gap: " + frame["owner"]

    # No trap is saved for this skill (skills.NO_TRAP_SKILL_IDS, 2026-12-04): exercises.create_gap_exercises() drops it.
    changed_draft = draft.model_copy(update={"accepted_answers": []})

    return changed_draft, ""


def is_a_negative_sentence(sentence):
    if "n't" in sentence.lower().replace("’", "'"):
        return True

    for negative_word in NEGATIVE_WORDS:
        if contains_whole_words(sentence, negative_word):
            return True

    return False


def make_clue_always_muito(sentence):
    return OTHER_MUCH_MANY_CLUES_PATTERN.sub(MUCH_MANY_CLUE, sentence)


def apply_much_many_frame(draft, frame):
    # The sentence must be the kind of its position. The AI's answers, trap and why stay; the clue becomes (muito).
    if frame["sentence_kind"] == "question" and not draft.sentence.strip().endswith("?"):
        return None, "the sentence is not a question (much_many: questions and negatives only)"

    if frame["sentence_kind"] == "negative" and not is_a_negative_sentence(draft.sentence):
        return None, "the sentence is not negative (much_many: questions and negatives only)"

    changed_draft = draft.model_copy(update={"sentence": make_clue_always_muito(draft.sentence)})

    return changed_draft, ""


def apply_frame(draft, frame):
    if frame["skill_id"] == "possessive_pronouns":
        return apply_possessive_frame(draft, frame)

    if frame["skill_id"] == "adjective_position":
        return apply_adjective_frame(draft, frame)

    if frame["skill_id"] == "much_many":
        return apply_much_many_frame(draft, frame)

    return apply_subject_frame(draft, frame)


def apply_frames(valid_items, chosen_frames, rejected_items):
    # Like drop_items_without_their_word_trap(): each item is checked against the frame of ITS position.
    # Returns the kept items, changed by the code; the dropped ones go to rejected_items (for the log).
    kept_items = []

    for position, draft in valid_items:
        changed_draft, problem = apply_frame(draft, chosen_frames[position])

        if changed_draft is None:
            rejected_items.append({"position": position, "reason": problem, "item": draft.model_dump()})
            continue

        kept_items.append((position, changed_draft))

    return kept_items
