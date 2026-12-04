"""Code-built frames (strategy c, 2026-12-03) for the 3 skills whose batches were 14 of 14 bad.

The CODE chooses the structure of each exercise; the AI only writes a sentence around it; the code then checks
the sentence keeps the frame, and sets what it knows better than the AI (the trap, its why, the clue order).

- possessive_pronouns: the code chooses the owner and the thing. The thing's Portuguese gender is the OPPOSITE of
  the owner's (my brother + a mala → bag): there a Portuguese speaker writes the possessive of the thing ("her
  bag"), so the code knows the trap and writes its why.
- adjective_position: the AI writes the correct "adjective noun"; the code writes them in brackets in the WRONG
  order ("(weights / heavy)"). On 2026-12-03 the AI wrote them in the right order 5 times of 5: nothing to do.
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

# Things with a FEMININE Portuguese word (for a man: the trap is "her") and with a MASCULINE one (for a woman or
# for people: the trap is "his").
FEMININE_THINGS = [{"thing": "bag", "portuguese": "a mala"}, {"thing": "bike", "portuguese": "a bicicleta"},
                   {"thing": "house", "portuguese": "a casa"}, {"thing": "wife", "portuguese": "a mulher"},
                   {"thing": "wallet", "portuguese": "a carteira"}, {"thing": "keys", "portuguese": "as chaves"}]
MASCULINE_THINGS = [{"thing": "car", "portuguese": "o carro"}, {"thing": "phone", "portuguese": "o telemóvel"},
                    {"thing": "husband", "portuguese": "o marido"}, {"thing": "coat", "portuguese": "o casaco"},
                    {"thing": "laptop", "portuguese": "o portátil"},
                    {"thing": "passport", "portuguese": "o passaporte"}]

POSSESSIVE_FRAME_TEMPLATE = ("frame: the owner is {owner} ({kind_text}), the thing is {thing} | write {owner} in the "
                             "sentence, before the gap, as the subject; the gap is right before {thing}, which "
                             "belongs to {owner} | expected_answer: {answer}")

POSSESSIVE_WHY_TEMPLATE = ("In English the possessive goes with the owner, not with the thing: {owner} → {answer} "
                           "{thing}. In Portuguese seu/sua follows the thing ({portuguese}), so {trap} feels right, "
                           "but {trap} is for {trap_kind_text}.")

KIND_TEXTS = {"man": "one man", "woman": "one woman", "people": "two or more people"}

# ---------- adjective_position ----------

ADJECTIVE_KINDS = ["a colour", "the size", "the age (new, old)", "an opinion (nice, boring)",
                   "the weather or a feeling"]

ADJECTIVE_FRAME_TEMPLATE = ("frame: expected_answer is ONE adjective about {adjective_kind} + ONE noun, in the "
                            "correct order; the brackets have the same two words (the code will change their "
                            "order); articles and other words stay outside the gap")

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

MUCH_MANY_FRAME_TEMPLATE = "frame: {sentence_kind_text}"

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

def choose_possessive_frame(owner):
    # A man gets a thing with a FEMININE Portuguese word; a woman or people get a MASCULINE one.
    if owner["kind"] == "man":
        return make_possessive_frame(owner, random.choice(FEMININE_THINGS))

    return make_possessive_frame(owner, random.choice(MASCULINE_THINGS))


def make_possessive_frame(owner, thing):
    # The trap is the possessive a Portuguese speaker takes from the thing's gender (a mala → her).
    trap = "his"

    if owner["kind"] == "man":
        trap = "her"

    answer = POSSESSIVE_ANSWERS[owner["kind"]]
    trap_kind = "man"

    if trap == "her":
        trap_kind = "woman"

    prompt_line = POSSESSIVE_FRAME_TEMPLATE.format(owner=owner["owner"], kind_text=KIND_TEXTS[owner["kind"]],
                                                   thing=thing["thing"], answer=answer)
    trap_why = POSSESSIVE_WHY_TEMPLATE.format(owner=owner["owner"], answer=answer, thing=thing["thing"],
                                              portuguese=thing["portuguese"], trap=trap,
                                              trap_kind_text=KIND_TEXTS[trap_kind])

    return {"skill_id": "possessive_pronouns", "prompt_line": prompt_line, "owner": owner["owner"],
            "thing": thing["thing"], "answer": answer, "trap": trap, "trap_why": trap_why}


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
        chosen_frames = []

        for owner in random.sample(POSSESSIVE_OWNERS, batch_size):
            chosen_frames.append(choose_possessive_frame(owner))

        return chosen_frames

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


def apply_possessive_frame(draft, frame):
    # Returns (the changed draft, "") or (None, the reason to drop it).
    if normalize_answer(draft.expected_answer) != frame["answer"]:
        return None, "the expected answer is not the owner's possessive: " + draft.expected_answer

    if not owner_comes_before_the_gap(draft.sentence, frame["owner"]):
        return None, "the owner is not in the sentence before the gap: " + frame["owner"]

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


def apply_much_many_frame(draft, frame):
    # The sentence must be the kind of its position. The AI's answers, trap and why stay.
    if frame["sentence_kind"] == "question" and not draft.sentence.strip().endswith("?"):
        return None, "the sentence is not a question (much_many: questions and negatives only)"

    if frame["sentence_kind"] == "negative" and not is_a_negative_sentence(draft.sentence):
        return None, "the sentence is not negative (much_many: questions and negatives only)"

    return draft, ""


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
