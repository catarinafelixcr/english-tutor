"""Code checks for new exercises of some skills (2026-12-07, docs/review/paused_skills_2026-12-07.md, groups 2 and 3).

They run on every new batch, after the frames and before the blind solver (exercises.create_gap_exercises). Each
check returns (the draft, maybe changed, "") or (None, the reason to drop it), like frames.apply_frame().

- every skill: a negative answer ("cannot find") needs "not" in the clue: "(can / find)" makes the learner guess the
  negative (stock check 2026-12-05, #32 and #229).
- past_perfect: no "before" or "after" in the sentence: there the past simple is right too ("Before I asked, she
  reviewed it"), #209 and #212.
- conditional_first and conditional_third: the other modals are added to the accepted answers ("can go", "could have
  reviewed"). My rule (2026-12-07): such a sentence is kept only if the other modal is accepted.
- present_continuous (2026-12-07, after its baseline: 4 bad of 8): the AI's signal must contain a "now" word (now,
  right now, at the moment, look, listen). Not "currently" (unnatural at the end, twice), not "today" or "this week"
  (they allow other tenses).
- too_enough (2026-12-10, after the clue-type demo: 3 of 5 bad): the clue must contain "too" or "enough"; Gemini
  kept writing "as ... as" sentences, another skill (also #218 and #219 in the stock check of 2026-12-05).
- irregular_verbs: the answer must be the past or the past participle of the verb in brackets, from the table below
  ("(be)" with the answer "brought" was #27).
- every skill (browser test, 2026-12-19): the hint never says "the" + a person who is not in the sentence. #21 "Can
  you speak louder? I ___ (listen) to your ideas" had the hint "You are paying attention to the manager". Measured on
  the stock: 11 of 407 Gemini hints, 0 bank hints; about half of the 11 only use a synonym ("the boss" for "a
  manager"), but "when in doubt, drop".
"""

import re

from tutor.schemas import contains_whole_words, normalize_answer

NEGATIVE_WORDS_IN_ANSWERS = ["not", "cannot"]

CLUE_PATTERN = re.compile(r"\(([^)]*)\)")

# The people a hint may name with "the" only when the sentence names them too (plural forms included).
PEOPLE_WORDS = ["manager", "boss", "teacher", "doctor", "client", "colleague", "waiter", "waitress", "director",
                "customer", "neighbour", "neighbor", "receptionist", "driver", "nurse", "dentist", "chef", "guide",
                "student", "professor", "lawyer", "landlord", "pilot", "engineer", "analyst", "developer",
                "interviewer"]

THE_PERSON_PATTERN = re.compile(r"\bthe (" + "|".join(PEOPLE_WORDS) + r")s?\b", re.IGNORECASE)

WORD_PATTERN = re.compile(r"[a-z]+")

# base: (past simple, past participle). Plain data, no library (CLAUDE.md, rule 9).
IRREGULAR_VERBS = {
    "be": ("was", "been"), "become": ("became", "become"), "begin": ("began", "begun"), "bite": ("bit", "bitten"),
    "break": ("broke", "broken"), "bring": ("brought", "brought"), "build": ("built", "built"),
    "buy": ("bought", "bought"), "catch": ("caught", "caught"), "choose": ("chose", "chosen"),
    "come": ("came", "come"), "cost": ("cost", "cost"), "cut": ("cut", "cut"), "do": ("did", "done"),
    "draw": ("drew", "drawn"), "drink": ("drank", "drunk"), "drive": ("drove", "driven"), "eat": ("ate", "eaten"),
    "fall": ("fell", "fallen"), "feel": ("felt", "felt"), "fight": ("fought", "fought"), "find": ("found", "found"),
    "fly": ("flew", "flown"), "forget": ("forgot", "forgotten"), "forgive": ("forgave", "forgiven"),
    "freeze": ("froze", "frozen"), "get": ("got", "got"), "give": ("gave", "given"), "go": ("went", "gone"),
    "grow": ("grew", "grown"), "hang": ("hung", "hung"), "have": ("had", "had"), "hear": ("heard", "heard"),
    "hide": ("hid", "hidden"), "hit": ("hit", "hit"), "hold": ("held", "held"), "hurt": ("hurt", "hurt"),
    "keep": ("kept", "kept"), "know": ("knew", "known"), "lead": ("led", "led"), "leave": ("left", "left"),
    "lend": ("lent", "lent"), "let": ("let", "let"), "lie": ("lay", "lain"), "lose": ("lost", "lost"),
    "make": ("made", "made"), "mean": ("meant", "meant"), "meet": ("met", "met"), "pay": ("paid", "paid"),
    "put": ("put", "put"), "read": ("read", "read"), "ride": ("rode", "ridden"), "ring": ("rang", "rung"),
    "rise": ("rose", "risen"), "run": ("ran", "run"), "say": ("said", "said"), "see": ("saw", "seen"),
    "sell": ("sold", "sold"), "send": ("sent", "sent"), "set": ("set", "set"), "shake": ("shook", "shaken"),
    "shine": ("shone", "shone"), "shoot": ("shot", "shot"), "show": ("showed", "shown"), "shut": ("shut", "shut"),
    "sing": ("sang", "sung"), "sink": ("sank", "sunk"), "sit": ("sat", "sat"), "sleep": ("slept", "slept"),
    "speak": ("spoke", "spoken"), "spend": ("spent", "spent"), "stand": ("stood", "stood"),
    "steal": ("stole", "stolen"), "stick": ("stuck", "stuck"), "swim": ("swam", "swum"), "take": ("took", "taken"),
    "teach": ("taught", "taught"), "tear": ("tore", "torn"), "tell": ("told", "told"),
    "think": ("thought", "thought"), "throw": ("threw", "thrown"), "understand": ("understood", "understood"),
    "wake": ("woke", "woken"), "wear": ("wore", "worn"), "win": ("won", "won"), "write": ("wrote", "written"),
}

# "be" has two past forms.
OTHER_PAST_FORMS = {"be": ["were"]}

PRESENT_CONTINUOUS_SIGNALS = ["now", "right now", "at the moment", "look", "listen"]

FIRST_CONDITIONAL_OTHER_MODALS = ["can", "may", "might", "could"]
# Not "can't" / "cannot": "the client can't be happy" is unnatural (blind check of 2026-12-07).
FIRST_CONDITIONAL_OTHER_NEGATIVES = ["may not", "might not"]
THIRD_CONDITIONAL_OTHER_MODALS = ["could have", "might have"]
THIRD_CONDITIONAL_OTHER_NEGATIVES = ["couldn't have", "might not have"]


def find_clue(sentence):
    # The text inside the first brackets, or "" when the sentence has no clue.
    match = CLUE_PATTERN.search(sentence)

    if match is None:
        return ""

    return match.group(1)


def is_negative_answer(answer):
    answer = normalize_answer(answer).replace("’", "'")

    if "n't" in answer:
        return True

    for negative_word in NEGATIVE_WORDS_IN_ANSWERS:
        if contains_whole_words(answer, negative_word):
            return True

    return False


def check_negative_clue(draft):
    clue = find_clue(draft.sentence)

    if clue == "" or not is_negative_answer(draft.expected_answer):
        return draft, ""

    if contains_whole_words(clue, "not"):
        return draft, ""

    return None, "a negative answer needs not in the clue: (" + clue + ")"


def check_past_perfect(draft):
    for sequence_word in ["before", "after"]:
        if contains_whole_words(draft.sentence, sequence_word):
            return None, "past_perfect with " + sequence_word + ": the past simple is right there too"

    return draft, ""


def split_first_word(answer, first_words):
    # ("will", "go") for "will go" when the answer starts with one of first_words; (None, None) otherwise.
    for first_word in first_words:
        if answer.startswith(first_word + " "):
            return first_word, answer[len(first_word) + 1:]

    return None, None


def make_other_modal_answers(skill_id, expected_answer):
    # The other modals a native speaker may use in the main clause, or [] when the answer is not the usual form.
    answer = normalize_answer(expected_answer).replace("’", "'")

    if skill_id == "conditional_first":
        positive_modals = FIRST_CONDITIONAL_OTHER_MODALS
        negative_modals = FIRST_CONDITIONAL_OTHER_NEGATIVES
        positive_starts = ["will"]
        negative_starts = ["won't", "will not"]
    else:
        positive_modals = THIRD_CONDITIONAL_OTHER_MODALS
        negative_modals = THIRD_CONDITIONAL_OTHER_NEGATIVES
        positive_starts = ["would have"]
        negative_starts = ["wouldn't have", "would not have"]

    start, rest = split_first_word(answer, negative_starts)
    other_modals = negative_modals

    if start is None:
        start, rest = split_first_word(answer, positive_starts)
        other_modals = positive_modals

    if start is None:
        return []

    other_answers = []

    for other_modal in other_modals:
        other_answers.append(other_modal + " " + rest)

    return other_answers


def add_other_modals(draft, skill_id):
    accepted_answers = list(draft.accepted_answers)
    known_answers = [normalize_answer(draft.expected_answer)]

    for accepted_answer in accepted_answers:
        known_answers.append(normalize_answer(accepted_answer))

    for other_answer in make_other_modal_answers(skill_id, draft.expected_answer):
        if other_answer not in known_answers and normalize_answer(draft.trap or "") != other_answer:
            accepted_answers.append(other_answer)
            known_answers.append(other_answer)

    return draft.model_copy(update={"accepted_answers": accepted_answers}), ""


def check_present_continuous_signal(draft):
    for signal_word in PRESENT_CONTINUOUS_SIGNALS:
        if contains_whole_words(draft.signal, signal_word):
            return draft, ""

    return None, "present_continuous: the signal has no now word: " + draft.signal


def check_too_enough_clue(draft):
    clue = find_clue(draft.sentence)

    if contains_whole_words(clue, "too") or contains_whole_words(clue, "enough"):
        return draft, ""

    return None, "too_enough: the clue has no too or enough: (" + clue + ")"


def check_irregular_verb(draft):
    clue = normalize_answer(find_clue(draft.sentence))

    if clue not in IRREGULAR_VERBS:
        return None, "irregular_verbs: the verb in brackets is not in the irregular verb list: (" + clue + ")"

    past_form, participle = IRREGULAR_VERBS[clue]
    allowed_forms = [past_form, participle] + OTHER_PAST_FORMS.get(clue, [])

    for allowed_form in allowed_forms:
        if contains_whole_words(draft.expected_answer, allowed_form):
            return draft, ""

    return None, "irregular_verbs: the answer is not a past form of (" + clue + "): " + draft.expected_answer


def check_hint_people(draft):
    # "the manager" in the hint, and no manager in the sentence: the hint is about another situation.
    sentence_words = WORD_PATTERN.findall(draft.sentence.lower())

    for person_match in THE_PERSON_PATTERN.finditer(draft.hint):
        person_word = person_match.group(1).lower()

        if person_word in sentence_words or person_word + "s" in sentence_words:
            continue

        return None, "the hint names a person who is not in the sentence: " + person_match.group(0)

    return draft, ""


def apply_skill_check(draft, skill_id):
    checked_draft, problem = check_negative_clue(draft)

    if checked_draft is None:
        return None, problem

    checked_draft, problem = check_hint_people(checked_draft)

    if checked_draft is None:
        return None, problem

    if skill_id == "past_perfect":
        return check_past_perfect(checked_draft)

    if skill_id in ["conditional_first", "conditional_third"]:
        return add_other_modals(checked_draft, skill_id)

    if skill_id == "irregular_verbs":
        return check_irregular_verb(checked_draft)

    if skill_id == "present_continuous":
        return check_present_continuous_signal(checked_draft)

    if skill_id == "too_enough":
        return check_too_enough_clue(checked_draft)

    return checked_draft, ""


def apply_skill_checks(valid_items, skill_id, rejected_items):
    # Like frames.apply_frames(): returns the kept items (maybe changed); the dropped ones go to rejected_items.
    kept_items = []

    for position, draft in valid_items:
        checked_draft, problem = apply_skill_check(draft, skill_id)

        if checked_draft is None:
            rejected_items.append({"position": position, "reason": problem, "item": draft.model_dump()})
            continue

        kept_items.append((position, checked_draft))

    return kept_items
