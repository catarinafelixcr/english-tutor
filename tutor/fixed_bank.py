"""The fixed bank: reviewed exercises written once, for the skills where Gemini kept writing bad sentences.

My decision (2026-12-04): after 4 tries with Gemini, each fix moved the problem somewhere else, so
possessive_pronouns and adjective_position stop using Gemini. Claude wrote 30 exercises per skill, I reviewed them
(docs/review/fixed_bank_possessives_adjectives.md), and Practice takes these 2 skills from here, with no request.

The traps are confirmed from the start (graded by code, no AI): they are clear and were reviewed by hand.

Order of the exercises (my rule, 2026-12-04):
1. the ones I never answered, in the order of the bank;
2. when all were answered: first the ones I got wrong (the first try was wrong or partial, or I saw the answer),
   then the ones answered longest ago.
The exercise I answered last never comes straight back, when there is another one.
"""

import json

from tutor import db, prompts
from tutor.schemas import Exercise

FIXED_BANK_SKILL_IDS = ["possessive_pronouns", "adjective_position"]

# The "model" column of a bank exercise: no AI wrote it.
BANK_MODEL = "fixed_bank"
BANK_LEVEL = "A2"

# help_level 4 = I saw the answer: it comes back like a wrong one (PLAN.md, Step 2, Part 3c).
SAW_THE_ANSWER_HELP_LEVEL = 4

POSSESSIVE_WHY_TEMPLATE = ("In English, body parts take a possessive: {owner} → {answer} {thing}. Portuguese uses "
                           "the article ({portuguese}), so \"the\" feels right, but English says {answer} {thing}.")

# Items 13 and 15 (my review, 2026-12-04): a voice or a breath is not a body part.
VOICE_OR_BREATH_WHY_TEMPLATE = ("In English, your body and things like your voice or breath take a possessive: "
                                "{owner} → {answer} {thing}. Portuguese uses the article ({portuguese}), so \"the\" "
                                "feels right, but English says {answer} {thing}.")

ADJECTIVE_WHY_TEMPLATE = ("In English the adjective comes before the noun: {answer}. Portuguese usually puts it "
                          "after ({portuguese}), so \"{trap}\" feels right, but English says {answer}.")

# One item = one exercise. "why" is given only where no template fits (do your best, adjective item 24);
# "why_template" chooses another template; "accepted": other answers that are also right ("broke a leg", my review
# of 2026-12-04: never graded wrong).
POSSESSIVE_BANK = [
    {"sentence": "My brother broke ___ arm playing football.", "answer": "his", "owner": "my brother",
     "thing": "arm", "portuguese": "partiu o braço", "hint": "An accident during a game",
     "accepted": ["an"]},
    {"sentence": "Ana slipped on the ice and broke ___ leg.", "answer": "her", "owner": "Ana", "thing": "leg",
     "portuguese": "partiu a perna", "hint": "A fall in winter", "accepted": ["a"]},
    {"sentence": "My father cut ___ finger while he was making dinner.", "answer": "his", "owner": "my father",
     "thing": "finger", "portuguese": "cortou o dedo", "hint": "A small accident with a knife", "accepted": ["a"]},
    {"sentence": "My sister hurt ___ back when she moved the sofa.", "answer": "her", "owner": "my sister",
     "thing": "back", "portuguese": "magoou as costas", "hint": "Carrying something very heavy"},
    {"sentence": "The children washed ___ hands before lunch.", "answer": "their", "owner": "the children",
     "thing": "hands", "portuguese": "lavaram as mãos", "hint": "Getting ready to eat"},
    {"sentence": "Every night, my son brushes ___ teeth before bed.", "answer": "his", "owner": "my son",
     "thing": "teeth", "portuguese": "lava os dentes", "hint": "A habit in the bathroom"},
    {"sentence": "The students raised ___ hands to answer the question.", "answer": "their",
     "owner": "the students", "thing": "hands", "portuguese": "levantaram a mão", "hint": "In class, wanting to speak"},
    {"sentence": "My grandmother closed ___ eyes and listened to the music.", "answer": "her",
     "owner": "my grandmother", "thing": "eyes", "portuguese": "fechou os olhos", "hint": "Relaxing with a song"},
    {"sentence": "Pedro twisted ___ ankle during the football game.", "answer": "his", "owner": "Pedro",
     "thing": "ankle", "portuguese": "torceu o tornozelo", "hint": "A sports injury", "accepted": ["an"]},
    {"sentence": "My mother brushes ___ hair every morning.", "answer": "her", "owner": "my mother", "thing": "hair",
     "portuguese": "escova o cabelo", "hint": "Getting ready in front of the mirror"},
    {"sentence": "The baby is crying because she hit ___ head on the table.", "answer": "her",
     "owner": "the baby (she)", "thing": "head", "portuguese": "bateu com a cabeça",
     "hint": "A small accident at home"},
    {"sentence": "My boss shook ___ head: he did not like the idea.", "answer": "his", "owner": "my boss",
     "thing": "head", "portuguese": "abanou a cabeça", "hint": "Saying no without words"},
    {"sentence": "Maria lost ___ voice after singing all night at the party.", "answer": "her", "owner": "Maria",
     "thing": "voice", "portuguese": "perdeu a voz", "hint": "Too much singing",
     "why_template": "voice_or_breath"},
    {"sentence": "My uncle burned ___ hand on the hot pan.", "answer": "his", "owner": "my uncle", "thing": "hand",
     "portuguese": "queimou a mão", "hint": "An accident in the kitchen"},
    {"sentence": "The swimmers held ___ breath underwater.", "answer": "their", "owner": "the swimmers",
     "thing": "breath", "portuguese": "sustiveram a respiração", "hint": "Staying under the water",
     "why_template": "voice_or_breath"},
    {"sentence": "João always does ___ best at work.", "answer": "his", "owner": "João", "thing": "best",
     "portuguese": "dar o melhor", "hint": "Trying very hard",
     "why": ("English says do + possessive + best: João → his best. Portuguese says dar o (seu) melhor, so "
             "\"the\" feels right, but English says do his best.")},
    {"sentence": "We crossed ___ fingers and waited for the results.", "answer": "our", "owner": "we",
     "thing": "fingers", "portuguese": "cruzámos os dedos", "hint": "Hoping for good news"},
    {"sentence": "I washed ___ face with cold water to wake up.", "answer": "my", "owner": "I", "thing": "face",
     "portuguese": "lavei a cara", "hint": "Early in the morning"},
    {"sentence": "My father hurt ___ knee when he was running.", "answer": "his", "owner": "my father",
     "thing": "knee", "portuguese": "magoou o joelho", "hint": "A problem during exercise"},
    {"sentence": "The kids are brushing ___ teeth in the bathroom.", "answer": "their", "owner": "the kids",
     "thing": "teeth", "portuguese": "estão a lavar os dentes", "hint": "Before going to sleep"},
    {"sentence": "Sofia blew ___ nose because she had a cold.", "answer": "her", "owner": "Sofia", "thing": "nose",
     "portuguese": "assoou o nariz", "hint": "Being ill in winter"},
    {"sentence": "My parents shook ___ heads when they saw the price.", "answer": "their", "owner": "my parents",
     "thing": "heads", "portuguese": "abanaram a cabeça", "hint": "Something too expensive"},
    {"sentence": "Rita did ___ best in the exam, but it was very difficult.", "answer": "her", "owner": "Rita",
     "thing": "best", "portuguese": "dar o melhor", "hint": "A hard test",
     "why": ("English says do + possessive + best: Rita → her best. Portuguese says dar o (seu) melhor, so "
             "\"the\" feels right, but English says do her best.")},
    {"sentence": "Tiago broke ___ leg skiing last winter.", "answer": "his", "owner": "Tiago", "thing": "leg",
     "portuguese": "partiu a perna", "hint": "A holiday in the snow", "accepted": ["a"]},
    {"sentence": "The players lifted ___ arms to celebrate the goal.", "answer": "their", "owner": "the players",
     "thing": "arms", "portuguese": "levantaram os braços", "hint": "A happy moment in a match"},
    {"sentence": "Mr Silva cut ___ hand on a broken glass.", "answer": "his", "owner": "Mr Silva", "thing": "hand",
     "portuguese": "cortou a mão", "hint": "Cleaning up after an accident"},
    {"sentence": "The cooks wash ___ hands before they touch the food.", "answer": "their", "owner": "the cooks",
     "thing": "hands", "portuguese": "lavam as mãos", "hint": "Rules in a restaurant kitchen"},
    {"sentence": "Ana opened ___ eyes when the alarm rang.", "answer": "her", "owner": "Ana", "thing": "eyes",
     "portuguese": "abriu os olhos", "hint": "Waking up"},
    {"sentence": "My grandfather hurt ___ shoulder in the garden.", "answer": "his", "owner": "my grandfather",
     "thing": "shoulder", "portuguese": "magoou o ombro", "hint": "Working outside"},
    {"sentence": "Inês dried ___ hair after the shower.", "answer": "her", "owner": "Inês", "thing": "hair",
     "portuguese": "secou o cabelo", "hint": "After washing"},
]

# The brackets show the Portuguese order (noun / adjective); the answer is the English order.
ADJECTIVE_BANK = [
    {"sentence": "I always buy ___ (peppers / red) for my salad.", "answer": "red peppers",
     "portuguese": "pimentos vermelhos", "hint": "Vegetables of one colour"},
    {"sentence": "We drink ___ (water / cold) when it is very hot.", "answer": "cold water",
     "portuguese": "água fria", "hint": "A drink on a summer day"},
    {"sentence": "My father loves ___ (food / Italian).", "answer": "Italian food", "portuguese": "comida italiana",
     "hint": "Pizza and pasta"},
    {"sentence": "In winter I wear ___ (clothes / warm).", "answer": "warm clothes", "portuguese": "roupa quente",
     "hint": "What you put on when it is cold"},
    {"sentence": "She prefers ___ (wine / white) with fish.", "answer": "white wine", "portuguese": "vinho branco",
     "hint": "A drink with dinner"},
    {"sentence": "The supermarket sells ___ (bread / fresh) every morning.", "answer": "fresh bread",
     "portuguese": "pão fresco", "hint": "Baked today"},
    {"sentence": "I can't sleep because my neighbours play ___ (music / loud).", "answer": "loud music",
     "portuguese": "música alta", "hint": "Too much noise at night"},
    {"sentence": "In Lisbon you can use ___ (transport / public) to get around.", "answer": "public transport",
     "portuguese": "transportes públicos", "hint": "Buses, trams and the metro"},
    {"sentence": "My team writes ___ (emails / short) to save time.", "answer": "short emails",
     "portuguese": "emails curtos", "hint": "Messages with few words"},
    {"sentence": "He drinks ___ (tea / green) every afternoon.", "answer": "green tea", "portuguese": "chá verde",
     "hint": "A hot drink from Asia"},
    {"sentence": "We always look for ___ (flights / cheap) to London.", "answer": "cheap flights",
     "portuguese": "voos baratos", "hint": "Travelling with little money"},
    {"sentence": "Do you like ___ (food / spicy)?", "answer": "spicy food", "portuguese": "comida picante",
     "hint": "Meals that burn your mouth"},
    {"sentence": "For long walks you need ___ (shoes / comfortable).", "answer": "comfortable shoes",
     "portuguese": "sapatos confortáveis", "hint": "Walking for hours"},
    {"sentence": "I don't like ___ (meetings / long) on Friday afternoons.", "answer": "long meetings",
     "portuguese": "reuniões longas", "hint": "Work that never ends before the weekend"},
    {"sentence": "Our manager has ___ (ideas / interesting) for the new project.", "answer": "interesting ideas",
     "portuguese": "ideias interessantes", "hint": "Good thoughts for work"},
    {"sentence": "The model needs ___ (data / clean) to work well.", "answer": "clean data",
     "portuguese": "dados limpos", "hint": "Information with no errors"},
    {"sentence": "She listens to ___ (music / Brazilian) when she cooks.", "answer": "Brazilian music",
     "portuguese": "música brasileira", "hint": "Songs from South America"},
    {"sentence": "There are ___ (dishes / dirty) in the sink again.", "answer": "dirty dishes",
     "portuguese": "loiça suja", "hint": "Nobody washed up"},
    {"sentence": "This blog gives ___ (tips / useful) for travellers.", "answer": "useful tips",
     "portuguese": "dicas úteis", "hint": "Good advice for a trip"},
    {"sentence": "We work with ___ (colleagues / friendly).", "answer": "friendly colleagues",
     "portuguese": "colegas simpáticos", "hint": "Nice people at the office"},
    {"sentence": "There were ___ (seats / empty) in the cinema last night.", "answer": "empty seats",
     "portuguese": "lugares vazios", "hint": "Not many people came"},
    {"sentence": "I never answer ___ (emails / important) on my phone.", "answer": "important emails",
     "portuguese": "emails importantes", "hint": "Work messages that need care"},
    {"sentence": "My grandmother makes ___ (cakes / delicious).", "answer": "delicious cakes",
     "portuguese": "bolos deliciosos", "hint": "Sweet food from the oven"},
    {"sentence": "Portugal has ___ (beaches / beautiful).", "answer": "beautiful beaches",
     "portuguese": "praias bonitas", "hint": "Sand and sea",
     "why": ("In English the adjective comes before the noun: beautiful beaches. Portuguese often puts it after "
             "(praias bonitas), so \"beaches beautiful\" feels right, but English says beautiful beaches.")},
    {"sentence": "At the market they sell ___ (fruit / local).", "answer": "local fruit", "portuguese": "fruta local",
     "hint": "Food grown near here"},
    {"sentence": "I prefer ___ (coffee / strong) in the morning.", "answer": "strong coffee",
     "portuguese": "café forte", "hint": "A drink to wake up"},
    {"sentence": "The company is looking for ___ (people / creative).", "answer": "creative people",
     "portuguese": "pessoas criativas", "hint": "New workers with ideas"},
    {"sentence": "We had ___ (weather / sunny) all week.", "answer": "sunny weather", "portuguese": "tempo soalheiro",
     "hint": "A week with no rain"},
    {"sentence": "My son reads ___ (books / funny) before bed.", "answer": "funny books",
     "portuguese": "livros engraçados", "hint": "Stories that make you laugh"},
    {"sentence": "Big cities have ___ (streets / busy).", "answer": "busy streets", "portuguese": "ruas movimentadas",
     "hint": "Many cars and people"},
]


# ---------- building the exercises ----------

def make_item_version(exercise_fields):
    # One version per ITEM (like a prompt version): an item whose text changes gets a new version, so its old saved
    # exercise is never shown again; the other items keep their version, their row and their answer history.
    item_text = json.dumps(exercise_fields, ensure_ascii=False, sort_keys=True)

    return prompts.make_prompt_version(BANK_MODEL, item_text)


def make_possessive_why(item):
    if "why" in item:
        return item["why"]

    why_template = POSSESSIVE_WHY_TEMPLATE

    if item.get("why_template") == "voice_or_breath":
        why_template = VOICE_OR_BREATH_WHY_TEMPLATE

    return why_template.format(owner=item["owner"], answer=item["answer"], thing=item["thing"],
                                          portuguese=item["portuguese"])


def make_adjective_trap(answer):
    # "red peppers" → "peppers red": the Portuguese order.
    adjective, noun = answer.split(" ")

    return noun + " " + adjective


def make_adjective_why(item):
    if "why" in item:
        return item["why"]

    return ADJECTIVE_WHY_TEMPLATE.format(answer=item["answer"], portuguese=item["portuguese"],
                                         trap=make_adjective_trap(item["answer"]))


def make_bank_exercise(skill_id, item, trap, trap_why):
    accepted_answers = item.get("accepted", [])
    exercise_fields = {"skill_id": skill_id, "sentence": item["sentence"], "answer": item["answer"],
                       "accepted_answers": accepted_answers, "hint": item["hint"], "trap": trap,
                       "trap_why": trap_why}

    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level=BANK_LEVEL,
                    prompt_text=item["sentence"], expected_answer=item["answer"], accepted_answers=accepted_answers,
                    hint=item["hint"], trap=trap, trap_why=trap_why, trap_confirmed=True, model=BANK_MODEL,
                    prompt_version=make_item_version(exercise_fields))


def get_bank_exercises(skill_id):
    # The bank of one skill as Exercise models, in the order of the bank.
    bank_exercises = []

    if skill_id == "possessive_pronouns":
        for item in POSSESSIVE_BANK:
            bank_exercises.append(make_bank_exercise(skill_id, item, "the", make_possessive_why(item)))

    if skill_id == "adjective_position":
        for item in ADJECTIVE_BANK:
            trap = make_adjective_trap(item["answer"])
            bank_exercises.append(make_bank_exercise(skill_id, item, trap, make_adjective_why(item)))

    return bank_exercises


# ---------- the bank in the database ----------

def get_current_versions(skill_id):
    current_versions = []

    for exercise in get_bank_exercises(skill_id):
        current_versions.append(exercise.prompt_version)

    return current_versions


def save_missing_bank_exercises(skill_id, database_path=db.DEFAULT_DATABASE_PATH):
    # Safe to run many times: an item whose version is already saved is not saved again. A changed item has a new
    # version, so it is saved as a new exercise (the old row stays, for its attempts, but is never shown again).
    # The saved versions include the items I reported as bad: otherwise a reported item is saved again as a new row
    # with no report, and comes back (bug found on 2026-12-05).
    saved_versions = db.get_prompt_versions_by_model(skill_id, BANK_MODEL, database_path)

    for exercise in get_bank_exercises(skill_id):
        if exercise.prompt_version not in saved_versions:
            db.save_exercise(exercise, database_path)


def get_current_bank_exercises(skill_id, database_path=db.DEFAULT_DATABASE_PATH):
    # The saved exercises of the CURRENT bank only, as (exercise id, Exercise). Old versions and sentences I reported
    # as bad are left out.
    save_missing_bank_exercises(skill_id, database_path)
    current_versions = get_current_versions(skill_id)
    current_exercises = []

    for exercise_id, exercise in db.get_exercises_by_model(skill_id, BANK_MODEL, database_path):
        if exercise.prompt_version in current_versions:
            current_exercises.append((exercise_id, exercise))

    return current_exercises


def was_wrong(last_first_try):
    if last_first_try["verdict"] != "correct":
        return True

    return last_first_try["help_level"] == SAW_THE_ANSWER_HELP_LEVEL


def get_answered_at(last_first_try):
    return last_first_try["created_at"]


def order_bank_exercises(exercise_ids, last_first_tries):
    # exercise_ids: in the order of the bank. last_first_tries: exercise id → the first try of the last time I
    # answered it (verdict, help_level, created_at as ISO text). Returns the ids, the next one first.
    unanswered_ids = []
    wrong_tries = []
    right_tries = []

    for exercise_id in exercise_ids:
        if exercise_id not in last_first_tries:
            unanswered_ids.append(exercise_id)
            continue

        last_first_try = dict(last_first_tries[exercise_id], exercise_id=exercise_id)

        if was_wrong(last_first_try):
            wrong_tries.append(last_first_try)
        else:
            right_tries.append(last_first_try)

    # Answered longest ago first. ISO dates in UTC sort correctly as text.
    wrong_tries.sort(key=get_answered_at)
    right_tries.sort(key=get_answered_at)
    ordered_ids = list(unanswered_ids)

    for answered_try in wrong_tries + right_tries:
        ordered_ids.append(answered_try["exercise_id"])

    # The exercise I answered last never comes straight back (a wrong one would be first again at once).
    answered_tries = wrong_tries + right_tries

    if len(ordered_ids) > 1 and len(answered_tries) > 0:
        last_answered_id = max(answered_tries, key=get_answered_at)["exercise_id"]
        ordered_ids.remove(last_answered_id)
        ordered_ids.append(last_answered_id)

    return ordered_ids


def get_bank_order(skill_id, database_path=db.DEFAULT_DATABASE_PATH):
    # Every exercise of the current bank, the next one first, as a list of (exercise id, Exercise).
    bank_exercises = get_current_bank_exercises(skill_id, database_path)
    exercise_by_id = {}
    exercise_ids = []

    for exercise_id, exercise in bank_exercises:
        exercise_by_id[exercise_id] = exercise
        exercise_ids.append(exercise_id)

    last_first_tries = db.get_last_first_tries(exercise_ids, database_path)
    ordered_exercises = []

    for exercise_id in order_bank_exercises(exercise_ids, last_first_tries):
        ordered_exercises.append((exercise_id, exercise_by_id[exercise_id]))

    return ordered_exercises


def bank_has_items_left(skill_id, database_path=db.DEFAULT_DATABASE_PATH):
    # False when I reported every item of the bank as bad: "any skill" must not choose it (code health P1).
    return len(get_bank_order(skill_id, database_path)) > 0


def choose_next_bank_exercise(skill_id, database_path=db.DEFAULT_DATABASE_PATH):
    # The next exercise of the bank, as (exercise id, Exercise). A sentence I reported as bad never comes back.
    ordered_exercises = get_bank_order(skill_id, database_path)

    if len(ordered_exercises) == 0:
        raise ValueError("The fixed bank of " + skill_id + " has no exercise left (all reported as bad?).")

    return ordered_exercises[0]
