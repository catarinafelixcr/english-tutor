"""Code-built frames (strategy c, 2026-12-03) for skills whose batches were often bad.

The CODE chooses the structure of each exercise; the AI only writes a sentence around it; the code then checks
the sentence keeps the frame, and sets what it knows better than the AI (the trap, its why, the clue order).

- possessive_pronouns and adjective_position had frames too (2026-12-03 and 2026-12-04). They failed, and since
  2026-12-04 these 2 skills use the fixed bank (tutor/fixed_bank.py), so their frames were removed on 2026-12-07
  (dead code, code health E2). The experiments are in docs/JOURNAL.md and docs/review/2026-12-04-session*.md.
- subject_pronouns: no words in brackets (my decision, 2026-12-03); the gap is only the pronoun. The code chooses
  the case: the weather, the time, "it is + adjective + to", or a person named in the first part of the sentence.
- much_many (2026-12-04, my decision): only questions and negatives, where much / many are natural (as the rule card
  says). In a positive sentence "a lot of" is also right, so the exercise did not test the skill (#53-#55).
"""

import random
import re

from tutor.schemas import contains_whole_words, normalize_answer

FRAMED_SKILL_IDS = ["subject_pronouns", "much_many"]

# ---------- subject_pronouns ----------

# kind: "man", "woman" or "people". The pronoun follows the person: my sister → she.
PEOPLE = [
    {"owner": "my brother", "kind": "man"}, {"owner": "my father", "kind": "man"},
    {"owner": "my uncle", "kind": "man"}, {"owner": "my grandfather", "kind": "man"},
    {"owner": "my sister", "kind": "woman"}, {"owner": "my mother", "kind": "woman"},
    {"owner": "my aunt", "kind": "woman"}, {"owner": "my grandmother", "kind": "woman"},
    {"owner": "my parents", "kind": "people"}, {"owner": "my neighbours", "kind": "people"},
]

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
    if skill_id == "subject_pronouns":
        return SUBJECT_PERSON_TEMPLATE + SUBJECT_IT_TEMPLATE

    if skill_id == "much_many":
        return MUCH_MANY_FRAME_TEMPLATE + MUCH_MANY_SENTENCE_KINDS["question"] + MUCH_MANY_SENTENCE_KINDS["negative"]

    return ""


# ---------- choosing the frames of a batch ----------

def choose_subject_frames(batch_size):
    chosen_frames = []

    for subject_case in SUBJECT_CASES:
        chosen_frames.append({"skill_id": "subject_pronouns",
                              "prompt_line": SUBJECT_IT_TEMPLATE.format(case_text=subject_case["text"]),
                              "owner": "", "answer": subject_case["answer"]})

    for owner in random.sample(PEOPLE, SUBJECT_PERSON_COUNT):
        chosen_frames.append({"skill_id": "subject_pronouns",
                              "prompt_line": SUBJECT_PERSON_TEMPLATE.format(owner=owner["owner"]),
                              "owner": owner["owner"], "answer": SUBJECT_PRONOUNS[owner["kind"]]})

    random.shuffle(chosen_frames)

    return chosen_frames[:batch_size]


def choose_frames(skill_id, batch_size):
    # One frame per exercise of the batch, or an empty list for a skill with no frames.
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
