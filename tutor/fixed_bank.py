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

from tutor import db, grading, help_ladder, prompts, skills
from tutor.fixed_bank_more import (
    ADVERB_BANK,
    ADVERB_WHY_TEMPLATES,
    ARTICLE_BANK,
    ARTICLE_WHY_TEMPLATES,
    COLLOCATION_BANK,
    COLLOCATION_WHY,
    COMPARATIVE_BANK,
    COMPARATIVE_WHY_TEMPLATES,
    CONDITIONAL_BANK,
    CONDITIONAL_WHY_TEMPLATES,
    CONTINUOUS_BANK,
    CONTINUOUS_WHY_TEMPLATES,
    DEDUCTION_BANK,
    DEDUCTION_WHY_TEMPLATES,
    FALSE_FRIENDS_BANK,
    FALSE_FRIENDS_FORM,
    FIRST_CONDITIONAL_BANK,
    FIRST_CONDITIONAL_WHY_TEMPLATES,
    FOR_SINCE_BANK,
    FOR_SINCE_WHY,
    HAVE_DONE_BANK,
    HAVE_DONE_WHY_TEMPLATES,
    INDIRECT_BANK,
    INDIRECT_WHY_TEMPLATES,
    INVERSION_BANK,
    INVERSION_WHY_TEMPLATES,
    IRREGULAR_BANK,
    IRREGULAR_WHY_TEMPLATES,
    MAKE_DO_BANK,
    MIXED_BANK,
    MIXED_WHY_TEMPLATES,
    NEW_FALSE_FRIEND_WHYS,
    NEW_MAKE_DO_WHYS,
    NO_ARTICLE_BANK,
    NO_ARTICLE_WHY_TEMPLATES,
    OBLIGATION_BANK,
    OBLIGATION_TRAPS,
    OBLIGATION_WHY_TEMPLATES,
    PAST_CONTINUOUS_BANK,
    PAST_CONTINUOUS_WHY_TEMPLATES,
    PHRASAL_BANK,
    PHRASAL_WHY,
    PLACE_BANK,
    PLACE_WHY_TEMPLATES,
    PREPOSITION_BANK,
    PREPOSITION_WHY,
    PRESENT_PERFECT_BANK,
    PRESENT_PERFECT_WHY_TEMPLATES,
    PRESENT_SIMPLE_BANK,
    PRESENT_SIMPLE_WHY_TEMPLATES,
    RELATIVE_BANK,
    RELATIVE_WHY_TEMPLATES,
    REPORTING_BANK,
    REPORTING_WHY_TEMPLATES,
    SEPARABLE_BANK,
    SEPARABLE_WHY_TEMPLATES,
    THIRD_CONDITIONAL_BANK,
    THIRD_CONDITIONAL_WHY_TEMPLATES,
    TIME_BANK,
    TIME_WHY_TEMPLATES,
    TO_BE_BANK,
    TO_BE_WHY_TEMPLATES,
    TOO_ENOUGH_BANK,
    TOO_ENOUGH_WHY_TEMPLATES,
    USED_TO_BANK,
    USED_TO_WHY_TEMPLATES,
    WISH_BANK,
    WISH_WHY_TEMPLATES,
)
from tutor.schemas import Exercise

FIXED_BANK_SKILL_IDS = ["possessive_pronouns", "adjective_position", "questions_negatives", "subject_pronouns",
                        "uncountable_nouns", "future_forms", "past_perfect", "spelling", "modals_obligation",
                        "have_something_done", "used_to", "passive_reporting", "to_be",
                        "phrasal_verbs_common", "false_friends", "irregular_verbs", "dependent_prepositions",
                        "comparatives_superlatives", "present_perfect_for_since", "conditional_second",
                        "common_collocations", "prepositions_time", "make_do", "articles_a_an",
                        "relative_pronouns", "present_continuous", "articles_no_article",
                        "prepositions_place", "present_perfect", "phrasal_verbs_separable", "wish",
                        "conditional_first", "too_enough", "present_simple", "indirect_questions",
                        "adverb_position", "inversion", "mixed_conditionals", "modals_deduction",
                        "past_continuous", "conditional_third"]

# The "model" column of a bank exercise: no AI wrote it.
BANK_MODEL = "fixed_bank"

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

# ---------- questions_negatives (reviewed by me, 2026-12-04; in the code 2026-12-07) ----------
# The 40 items of docs/review/fixed_bank_questions_negatives.md. "kind" chooses the why; "trap" is the Portuguese-
# speaker mistake of the card. My rules: the negatives also accept the full form ("does not drink"); a formal full
# negative question ("did you not go") is correct English too (no item has one yet).

QUESTIONS_NEGATIVES_WHY_TEMPLATES = {
    "question_present": ("In Portuguese a question has the same words as a normal sentence; only the voice changes. "
                         "So \"{trap}\" feels right. In English, a question with no other helper verb needs do or "
                         "does before the subject: {answer}."),
    "question_past": ("In Portuguese a question has the same words as a normal sentence; only the voice changes. "
                      "So \"{trap}\" feels right. In English, a past question needs did before the subject, and the "
                      "verb goes back to its base form: {answer}."),
    "negative_present": ("In Portuguese the verb keeps its form after não (ela não bebe), so \"{trap}\" feels "
                         "right. In English, doesn't already shows he / she / it, so the verb goes back to its base "
                         "form, with no -s: {answer}."),
    "negative_past": ("In Portuguese the verb keeps its past form after não (não vi), so \"{trap}\" feels right. "
                      "In English, didn't already shows the past, so the verb goes back to its base form: {answer}."),
    "no_do": ("With be and with modals (can, should...), English needs no do: the verb itself goes before the "
              "subject. \"{trap}\" keeps the order of a normal sentence. The question is: {answer}."),
}

QUESTIONS_NEGATIVES_BANK = [
    {"sentence": "What time ___ (you / start) work every morning?", "answer": "do you start",
     "trap": "you start", "kind": "question_present", "hint": "Your routine before the office"},
    {"sentence": "How often ___ (your brother / go) to the gym?", "answer": "does your brother go",
     "trap": "your brother goes", "kind": "question_present", "hint": "Exercise habits"},
    {"sentence": "___ (you / drink) coffee every morning?", "answer": "Do you drink",
     "trap": "You drink", "kind": "question_present", "hint": "A habit at breakfast"},
    {"sentence": "What ___ (she / usually / eat) for lunch?", "answer": "does she usually eat",
     "trap": "she usually eats", "kind": "question_present", "hint": "Her midday meal"},
    {"sentence": "___ (the shop / open) on Sundays?", "answer": "Does the shop open",
     "trap": "The shop opens", "kind": "question_present", "hint": "Planning to buy something at the weekend"},
    {"sentence": "How many hours ___ (your team / work) every week?", "answer": "does your team work",
     "trap": "your team works", "kind": "question_present", "hint": "The length of a normal working week"},
    {"sentence": "Where ___ (your parents / spend) every summer?", "answer": "do your parents spend",
     "trap": "your parents spend", "kind": "question_present", "hint": "Family holidays each year"},
    {"sentence": "___ (your manager / check) the reports every Friday?", "answer": "Does your manager check",
     "trap": "Your manager checks", "kind": "question_present", "hint": "A weekly task at the office"},
    {"sentence": "Why ___ (you / take) the train to work every day?", "answer": "do you take",
     "trap": "you take", "kind": "question_present", "hint": "Asking about a daily choice of transport"},
    {"sentence": "How ___ (your children / get) to school every morning?", "answer": "do your children get",
     "trap": "your children get", "kind": "question_present", "hint": "The way to school"},
    {"sentence": "When ___ (the museum / close) on weekdays?", "answer": "does the museum close",
     "trap": "the museum closes", "kind": "question_present", "hint": "Planning a visit after work"},
    {"sentence": "Which bus ___ (you / usually / take) to the airport?", "answer": "do you usually take",
     "trap": "you usually take", "kind": "question_present", "hint": "Travelling to catch a flight"},
    {"sentence": "Where ___ (you / go) on holiday last summer?", "answer": "did you go",
     "trap": "you went", "kind": "question_past", "hint": "A trip some months ago"},
    {"sentence": "What time ___ (the meeting / start) yesterday?", "answer": "did the meeting start",
     "trap": "the meeting started", "kind": "question_past", "hint": "A work event the day before"},
    {"sentence": "___ (you / see) the email from the client yesterday?", "answer": "Did you see",
     "trap": "You saw", "kind": "question_past", "hint": "A message that arrived the day before"},
    {"sentence": "Why ___ (Ana / leave) the party so early last night?", "answer": "did Ana leave",
     "trap": "Ana left", "kind": "question_past", "hint": "She went home before everyone else"},
    {"sentence": "How much ___ (your new phone / cost) when you bought it?", "answer": "did your new phone cost",
     "trap": "your new phone cost", "kind": "question_past", "hint": "The price in the shop"},
    {"sentence": "Who ___ (you / meet) at the conference last week?", "answer": "did you meet",
     "trap": "you met", "kind": "question_past", "hint": "New people at a work event"},
    {"sentence": "___ (your team / finish) the project on time last month?", "answer": "Did your team finish",
     "trap": "Your team finished", "kind": "question_past", "hint": "A deadline in the past"},
    {"sentence": "What ___ (you / have) for dinner yesterday?", "answer": "did you have",
     "trap": "you had", "kind": "question_past", "hint": "The last meal of the day before"},
    {"sentence": "Where ___ (they / buy) their car two years ago?", "answer": "did they buy",
     "trap": "they bought", "kind": "question_past", "hint": "A big purchase some time ago"},
    {"sentence": "How long ___ (the flight / take) last Friday?", "answer": "did the flight take",
     "trap": "the flight took", "kind": "question_past", "hint": "The hours in the air"},
    {"sentence": "My sister ___ (not / drink) coffee after six o'clock: she can't sleep.", "answer": "doesn't drink",
     "trap": "doesn't drinks", "kind": "negative_present",
     "hint": "A problem with sleep", "accepted": ["does not drink"]},
    {"sentence": "My boss ___ (not / like) cold weather, so he loves the summer in Portugal.", "answer": "doesn't like",
     "trap": "doesn't likes", "kind": "negative_present", "hint": "A favourite season", "accepted": ["does not like"]},
    {"sentence": "Our office ___ (not / open) on Saturdays.", "answer": "doesn't open",
     "trap": "doesn't opens", "kind": "negative_present", "hint": "The weekend at work", "accepted": ["does not open"]},
    {"sentence": "My father ___ (not / watch) TV during dinner. It is a family rule.", "answer": "doesn't watch",
     "trap": "doesn't watches", "kind": "negative_present",
     "hint": "A rule at the table", "accepted": ["does not watch"]},
    {"sentence": "He ___ (not / work) on Fridays, so he is at home today.", "answer": "doesn't work",
     "trap": "doesn't works", "kind": "negative_present",
     "hint": "A free day every week", "accepted": ["does not work"]},
    {"sentence": "My sister ___ (not / have) a car because she lives in the city centre.", "answer": "doesn't have",
     "trap": "doesn't has", "kind": "negative_present", "hint": "Life without driving", "accepted": ["does not have"]},
    {"sentence": "I ___ (not / see) the film last night because I was tired.", "answer": "didn't see",
     "trap": "didn't saw", "kind": "negative_past", "hint": "An evening on the sofa", "accepted": ["did not see"]},
    {"sentence": "She ___ (not / come) to the meeting yesterday.", "answer": "didn't come",
     "trap": "didn't came", "kind": "negative_past", "hint": "An empty chair at work", "accepted": ["did not come"]},
    {"sentence": "We ___ (not / go) out last weekend: it rained all the time.", "answer": "didn't go",
     "trap": "didn't went", "kind": "negative_past",
     "hint": "Bad weather on Saturday and Sunday", "accepted": ["did not go"]},
    {"sentence": "The client ___ (not / answer) my email last week.", "answer": "didn't answer",
     "trap": "didn't answered", "kind": "negative_past", "hint": "Waiting for a reply", "accepted": ["did not answer"]},
    {"sentence": "They ___ (not / finish) the report on Friday, so they worked on Saturday.", "answer": "didn't finish",
     "trap": "didn't finished", "kind": "negative_past",
     "hint": "Extra work at the weekend", "accepted": ["did not finish"]},
    {"sentence": "My brother ___ (not / call) me on my birthday last year.", "answer": "didn't call",
     "trap": "didn't called", "kind": "negative_past", "hint": "A forgotten special day", "accepted": ["did not call"]},
    {"sentence": "___ (you / be) tired after work every day?", "answer": "Are you",
     "trap": "You are", "kind": "no_do", "hint": "Your energy at the end of the day"},
    {"sentence": "Where ___ (he / be) from?", "answer": "is he",
     "trap": "he is", "kind": "no_do", "hint": "A new colleague from another country"},
    {"sentence": "What ___ (she / be / ask) about the report at the moment?", "answer": "is she asking",
     "trap": "she is asking", "kind": "no_do", "hint": "A question in the middle of a meeting"},
    {"sentence": "___ (you / can / help) me with this form, please?", "answer": "Can you help",
     "trap": "You can help", "kind": "no_do",
     "hint": "Asking a favour with some paperwork", "accepted": ["Could you help"]},
    {"sentence": "___ (we / should / book) the hotel today or wait?", "answer": "Should we book",
     "trap": "We should book", "kind": "no_do", "hint": "Deciding when to reserve a room"},
    {"sentence": "Why ___ (the trains / be) so slow these days?", "answer": "are the trains",
     "trap": "the trains are", "kind": "no_do", "hint": "A problem with public transport"},
]


# ---------- subject_pronouns (reviewed by one subagent, 2026-12-07) ----------
# The 30 items of docs/review/fixed_bank_subject_pronouns.md. NO trap (skills.NO_TRAP_SKILL_IDS, my decision of
# 2026-12-04): a wrong answer goes to the AI grader. The frames of this skill (tutor/frames.py) are no longer used.

SUBJECT_PRONOUNS_BANK = [
    {"sentence": "I bought a new laptop last week, and ___ is already very slow.",
     "answer": "it", "hint": "A computer that disappoints"},
    {"sentence": "We visited the castle on Saturday, but ___ was closed for repairs.",
     "answer": "it", "hint": "A trip to an old building"},
    {"sentence": "My sister lost her bag on the train, but ___ was found the next day.",
     "answer": "it", "hint": "Something left on public transport"},
    {"sentence": "Don't eat that soup now, because ___ is still very hot.",
     "answer": "it", "hint": "A meal that needs to cool down"},
    {"sentence": "I can't use my phone today because ___ has no battery.",
     "answer": "it", "hint": "A device that needs charging"},
    {"sentence": "We love this restaurant because ___ has a beautiful view of the river.",
     "answer": "it", "hint": "A favourite place to eat"},
    {"sentence": "Please don't sit on that chair, because ___ is broken.",
     "answer": "it", "hint": "A piece of furniture with a problem"},
    {"sentence": "I read your report yesterday, and ___ was very clear.",
     "answer": "it", "hint": "Feedback on a document"},
    {"sentence": "I took the bus this morning, but ___ was full, so I waited for the next one.",
     "answer": "it", "hint": "A busy morning on public transport"},
    {"sentence": "This old printer is slow, but ___ still prints very well.",
     "answer": "it", "hint": "Office equipment that is many years old"},
    {"sentence": "Take an umbrella with you, because ___ is raining outside.",
     "answer": "it", "hint": "The weather now"},
    {"sentence": "Let's go home now, because ___ is very late.",
     "answer": "it", "hint": "The time at night"},
    {"sentence": "I don't want to walk to the station, because ___ is too far from here.",
     "answer": "it", "hint": "The distance to the trains"},
    {"sentence": "Wear a warm coat today, because ___ is very cold outside.",
     "answer": "it", "hint": "The weather in winter"},
    {"sentence": "I like learning English, but ___ is not easy to remember all the irregular verbs.",
     "answer": "it", "hint": "An opinion about studying"},
    {"sentence": "My brother can't come to the party, because ___ has to work on Saturday.",
     "answer": "he", "hint": "A family member with a busy weekend"},
    {"sentence": "My mother called me at lunch, because ___ wanted to talk about the holidays.",
     "answer": "she", "hint": "A phone call from home"},
    {"sentence": "Our neighbours are very kind, and ___ always help us with the garden.",
     "answer": "they", "hint": "People who live next door"},
    {"sentence": "My aunt is on holiday this week, so ___ is not answering any calls.",
     "answer": "she", "hint": "A relative who is away"},
    {"sentence": "Ana and I work in the same office, and ___ have lunch together every day.",
     "answer": "we", "hint": "Two colleagues and their routine"},
    {"sentence": "You look tired today. Did ___ sleep well last night?",
     "answer": "you", "hint": "A question to a friend in the morning"},
    {"sentence": "I was hungry after the meeting, so ___ ate a sandwich.",
     "answer": "I", "hint": "A late lunch"},
    {"sentence": "Pedro is my best friend, and ___ lives near my house.",
     "answer": "he", "hint": "A friendship"},
    {"sentence": "The children were tired after school, so ___ went to bed early.",
     "answer": "they", "hint": "The end of a long day"},
    {"sentence": "My parents are retired, so ___ have a lot of free time now.",
     "answer": "they", "hint": "Life after work"},
    {"sentence": "My sister is a nurse, and ___ works at night three times a week.",
     "answer": "she", "hint": "A job in a hospital"},
    {"sentence": "My brother and I are twins, so ___ have the same birthday.",
     "answer": "we", "hint": "Two people born on the same day"},
    {"sentence": "Your English is very good. Where did ___ learn it?",
     "answer": "you", "hint": "A compliment and a question"},
    {"sentence": "I called my uncle this morning, but ___ was still asleep.",
     "answer": "he", "hint": "An early phone call"},
    {"sentence": "My cousins visited us in May, and ___ stayed for two weeks.",
     "answer": "they", "hint": "A family visit"},
]

# ---------- uncountable_nouns (reviewed by one subagent, 2026-12-07) ----------
# The 30 items of docs/review/fixed_bank_uncountable_nouns.md. The trap is the plural a Portuguese speaker writes
# (informações → "informations") or the plural verb ("the news are").

UNCOUNTABLE_WHY_TEMPLATES = {
    "noun": ("In Portuguese this word has a plural, so \"{trap}\" feels right. In English {answer} is uncountable: it "
             "has no plural and no a / an (some {answer}, a lot of {answer})."),
    "verb": ("The subject is uncountable, so it is singular in English, even when the Portuguese word is plural or "
             "feels plural: {answer}, not {trap}."),
}

UNCOUNTABLE_BANK = [
    {"sentence": "Can you give me some ___ (advice) about my CV?",
     "answer": "advice", "trap": "advices", "kind": "noun", "hint": "Help before a job interview"},
    {"sentence": "My teacher always gives me good ___ (advice) before an exam.",
     "answer": "advice", "trap": "advices", "kind": "noun", "hint": "Help from someone who knows more"},
    {"sentence": "I need more ___ (information) about the train times.",
     "answer": "information", "trap": "informations", "kind": "noun", "hint": "Planning a trip"},
    {"sentence": "The website has a lot of useful ___ (information) for tourists.",
     "answer": "information", "trap": "informations", "kind": "noun", "hint": "Reading before a holiday"},
    {"sentence": "We bought some new ___ (furniture) for the living room.",
     "answer": "furniture", "trap": "furnitures", "kind": "noun", "hint": "Making a home more comfortable"},
    {"sentence": "There is too much ___ (furniture) in this small office.",
     "answer": "furniture", "trap": "furnitures", "kind": "noun", "hint": "A room with no space to walk"},
    {"sentence": "How much ___ (luggage) can I take on the plane?",
     "answer": "luggage", "trap": "luggages", "kind": "noun", "hint": "Rules at the airport"},
    {"sentence": "She always travels with a lot of ___ (luggage).",
     "answer": "luggage", "trap": "luggages", "kind": "noun", "hint": "Packing for a trip"},
    {"sentence": "The children have a lot of ___ (homework) tonight.",
     "answer": "homework", "trap": "homeworks", "kind": "noun", "hint": "Work for school after class"},
    {"sentence": "Our team got some very good ___ (feedback) from the client.",
     "answer": "feedback", "trap": "feedbacks", "kind": "noun", "hint": "Comments after a presentation"},
    {"sentence": "Thank you for all your ___ (feedback) on my report.",
     "answer": "feedback", "trap": "feedbacks", "kind": "noun", "hint": "Comments on a document"},
    {"sentence": "We need some new ___ (software) for the data analysis.",
     "answer": "software", "trap": "softwares", "kind": "noun", "hint": "Programs for the computer"},
    {"sentence": "The gym has a lot of modern ___ (equipment).",
     "answer": "equipment", "trap": "equipments", "kind": "noun", "hint": "Machines for exercise"},
    {"sentence": "I listen to a lot of ___ (music) when I work.",
     "answer": "music", "trap": "musics", "kind": "noun", "hint": "Sounds that help to concentrate"},
    {"sentence": "She has a lot of ___ (knowledge) about statistics.",
     "answer": "knowledge", "trap": "knowledges", "kind": "noun", "hint": "An expert in numbers"},
    {"sentence": "The police found new ___ (evidence) against the thief.",
     "answer": "evidence", "trap": "evidences", "kind": "noun", "hint": "A crime investigation"},
    {"sentence": "You are making good ___ (progress) with your English.",
     "answer": "progress", "trap": "progresses", "kind": "noun", "hint": "Getting better at a language"},
    {"sentence": "There is a lot of ___ (traffic) in the city centre every morning.",
     "answer": "traffic", "trap": "traffics", "kind": "noun", "hint": "Cars on the road at rush hour"},
    {"sentence": "She is doing ___ (research) on climate change at the university.",
     "answer": "research", "trap": "researches", "kind": "noun", "hint": "Work as a scientist"},
    {"sentence": "I don't have much ___ (money) left at the end of the month.",
     "answer": "money", "trap": "moneys", "kind": "noun", "hint": "A small salary"},
    {"sentence": "Please be quiet: the news ___ (be) on TV right now.",
     "answer": "is", "trap": "are", "kind": "verb", "hint": "Someone wants to hear the programme"},
    {"sentence": "The information on this page ___ (be) wrong at the moment, so please don't use it.",
     "answer": "is", "trap": "are", "kind": "verb", "hint": "A mistake on a website"},
    {"sentence": "Sorry, your luggage ___ (be) too heavy, so you need to pay extra.",
     "answer": "is", "trap": "are", "kind": "verb", "hint": "A problem at the check-in desk"},
    {"sentence": "Come and see our new flat: the furniture ___ (be) very modern.",
     "answer": "is", "trap": "are", "kind": "verb", "hint": "A home that looks new"},
    {"sentence": "Read this book: the advice in it ___ (be) very useful for beginners.",
     "answer": "is", "trap": "are", "kind": "verb", "hint": "A guide for people who are starting"},
    {"sentence": "My hair ___ (be) too long, so I need a haircut.",
     "answer": "is", "trap": "are", "kind": "verb", "hint": "A visit to the hairdresser soon"},
    {"sentence": "Don't drive to work today: the traffic in Lisbon ___ (be) terrible right now.",
     "answer": "is", "trap": "are", "kind": "verb", "hint": "Driving to work in the capital"},
    {"sentence": "Be careful with these machines: the equipment in this hospital ___ (be) very expensive.",
     "answer": "is", "trap": "are", "kind": "verb", "hint": "Machines that cost a lot"},
    {"sentence": "Don't forget: this software ___ (need) an update every month.",
     "answer": "needs", "trap": "need", "kind": "verb", "hint": "Keeping a program safe"},
    {"sentence": "Please don't take anything: all the money in this box ___ (belong) to the school.",
     "answer": "belongs", "trap": "belong", "kind": "verb", "hint": "Money collected for a good cause"},
]

# ---------- future_forms (B1, reviewed by one subagent, 2026-12-07) ----------
# The 30 items of docs/review/fixed_bank_future_forms.md. Every natural future form is accepted; the trap is the
# Portuguese-speaker mistake, the present simple for the future ("Amanhã vejo o médico" → "I see the doctor").

FUTURE_WHY_TEMPLATES = {
    "decision": ("In Portuguese the present can talk about the future, so \"{trap}\" feels right. In English a "
                 "decision or an offer made now needs a future form: {answer}."),
    "plan": ("In Portuguese the present can talk about the future, so \"{trap}\" feels right. In English a plan "
             "decided before needs a future form: {answer}."),
    "evidence": ("In Portuguese the present can talk about the future, so \"{trap}\" feels right. In English, when you "
                 "can see now what will happen, you need a future form: {answer}."),
    "arrangement": ("In Portuguese the present can talk about the future, so \"{trap}\" feels right. In English an "
                    "arrangement with a time or another person takes the present continuous: {answer}."),
}

FUTURE_BANK = [
    {"sentence": "The phone is ringing. Stay there, I ___ (answer) it.",
     "answer": "will answer", "trap": "answer", "kind": "decision", "hint": "A call during dinner",
     "accepted": ["'ll answer"]},
    {"sentence": "This bag looks heavy. I ___ (help) you with it.",
     "answer": "will help", "trap": "help", "kind": "decision", "hint": "An offer to a neighbour",
     "accepted": ["'ll help"]},
    {"sentence": "It's cold in here. I ___ (close) the window.",
     "answer": "will close", "trap": "close", "kind": "decision", "hint": "A sudden idea in a cold room",
     "accepted": ["'ll close", "am going to close", "'m going to close"]},
    {"sentence": "Don't worry about the report. I ___ (send) it to you tonight, I promise.",
     "answer": "will send", "trap": "send", "kind": "decision", "hint": "A promise to a colleague",
     "accepted": ["'ll send"]},
    {"sentence": "I'm thirsty. I think I ___ (have) a glass of water.",
     "answer": "will have", "trap": "have", "kind": "decision", "hint": "A choice made right now",
     "accepted": ["'ll have", "am going to have", "'m going to have"]},
    {"sentence": "We forgot to buy bread. No problem, I ___ (get) some on my way home.",
     "answer": "will get", "trap": "get", "kind": "decision", "hint": "Solving a small problem at once",
     "accepted": ["'ll get"]},
    {"sentence": "You look tired. I ___ (cook) dinner tonight.",
     "answer": "will cook", "trap": "cook", "kind": "decision", "hint": "An offer at home",
     "accepted": ["'ll cook", "am going to cook", "'m going to cook"]},
    {"sentence": "Thank you for the invitation. I ___ (come) to your party on Saturday.",
     "answer": "will come", "trap": "come", "kind": "decision", "hint": "Saying yes to a friend",
     "accepted": ["'ll come", "am coming", "'m coming"]},
    {"sentence": "I've already bought the paint: I ___ (paint) the kitchen this weekend.",
     "answer": "am going to paint", "trap": "paint", "kind": "plan", "hint": "A home project with everything ready",
     "accepted": ["'m going to paint", "am painting", "'m painting"]},
    {"sentence": "She has decided: she ___ (study) medicine at university next year.",
     "answer": "is going to study", "trap": "studies", "kind": "plan", "hint": "A choice about her future",
     "accepted": ["'s going to study", "will study", "is studying", "'s studying"]},
    {"sentence": "We have been saving money all year because we ___ (buy) a new car in the summer.",
     "answer": "are going to buy", "trap": "buy", "kind": "plan", "hint": "A big purchase planned for months",
     "accepted": ["'re going to buy", "are buying", "'re buying"]},
    {"sentence": "I have my running shoes ready: I ___ (start) running next Monday.",
     "answer": "am going to start", "trap": "start", "kind": "plan", "hint": "A new healthy habit",
     "accepted": ["'m going to start", "am starting", "'m starting"]},
    {"sentence": "My brother has found a flat in Lisbon, so he ___ (move) there next month.",
     "answer": "is going to move", "trap": "moves", "kind": "plan", "hint": "A new home in the capital",
     "accepted": ["'s going to move", "is moving", "'s moving"]},
    {"sentence": "Why are you wearing your coat? — I ___ (walk) the dog before it gets dark.",
     "answer": "am going to walk", "trap": "walk", "kind": "plan", "hint": "Time outside with a pet",
     "accepted": ["'m going to walk"]},
    {"sentence": "They have found a teacher because they ___ (learn) Spanish this year.",
     "answer": "are going to learn", "trap": "learn", "kind": "plan", "hint": "A new language",
     "accepted": ["'re going to learn", "are learning", "'re learning"]},
    {"sentence": "I've written a list: I ___ (clean) the whole flat tomorrow.",
     "answer": "am going to clean", "trap": "clean", "kind": "plan", "hint": "A busy day at home",
     "accepted": ["'m going to clean", "am cleaning", "'m cleaning"]},
    {"sentence": "Look at those dark clouds: it ___ (rain) soon.",
     "answer": "is going to rain", "trap": "rains", "kind": "evidence", "hint": "The sky before a storm",
     "accepted": ["'s going to rain", "will rain", "'ll rain"]},
    {"sentence": "Be careful. That glass is at the edge of the table: it ___ (fall).",
     "answer": "is going to fall", "trap": "falls", "kind": "evidence",
     "hint": "A small accident in the kitchen soon",
     "accepted": ["'s going to fall", "will fall", "'ll fall"]},
    {"sentence": "The bus is very late: we ___ (miss) the start of the film.",
     "answer": "are going to miss", "trap": "miss", "kind": "evidence", "hint": "Running late for the cinema",
     "accepted": ["'re going to miss", "will miss", "'ll miss"]},
    {"sentence": "Look at the score: our team ___ (win) the match.",
     "answer": "is going to win", "trap": "wins", "kind": "evidence", "hint": "The last minutes of a game",
     "accepted": ["'s going to win", "will win", "'ll win"]},
    {"sentence": "She is very pale and she feels sick: I think she ___ (faint).",
     "answer": "is going to faint", "trap": "faints", "kind": "evidence", "hint": "Someone who does not feel well",
     "accepted": ["'s going to faint", "will faint", "'ll faint"]},
    {"sentence": "The battery is at two percent: my phone ___ (die) in a minute.",
     "answer": "is going to die", "trap": "dies", "kind": "evidence", "hint": "A device with no power left",
     "accepted": ["'s going to die", "will die", "'ll die"]},
    {"sentence": "I ___ (meet) Ana at six tonight. We arranged it yesterday.",
     "answer": "am meeting", "trap": "meet", "kind": "arrangement", "hint": "A plan with a friend",
     "accepted": ["'m meeting", "am going to meet", "'m going to meet"]},
    {"sentence": "I ___ (go) to the dentist tomorrow afternoon: I made the appointment last week.",
     "answer": "am going", "trap": "go", "kind": "arrangement", "hint": "An appointment you booked",
     "accepted": ["'m going", "am going to go", "'m going to go"]},
    {"sentence": "My parents ___ (visit) us next weekend. They are arriving on Saturday at noon.",
     "answer": "are visiting", "trap": "visit", "kind": "arrangement", "hint": "Family coming to stay",
     "accepted": ["'re visiting", "are going to visit", "'re going to visit", "will visit", "'ll visit"]},
    {"sentence": "I can't go to the gym tomorrow: I ___ (see) the doctor at ten.",
     "answer": "am seeing", "trap": "see", "kind": "arrangement", "hint": "An appointment in the morning",
     "accepted": ["'m seeing", "am going to see", "'m going to see"]},
    {"sentence": "Sorry, I can't have lunch with you on Thursday: I ___ (have) lunch with a client.",
     "answer": "am having", "trap": "have", "kind": "arrangement", "hint": "A busy day at work",
     "accepted": ["'m having", "am going to have", "'m going to have"]},
    {"sentence": "I ___ (have) dinner with Marta tonight: she booked a table for eight.",
     "answer": "am having", "trap": "have", "kind": "arrangement", "hint": "An evening out with a friend",
     "accepted": ["'m having", "am going to have", "'m going to have"]},
    {"sentence": "Ana ___ (come) for dinner tonight: I invited her on Monday.",
     "answer": "is coming", "trap": "comes", "kind": "arrangement", "hint": "A guest at home this evening",
     "accepted": ["'s coming", "is going to come", "'s going to come"]},
    {"sentence": "We ___ (play) tennis with Rui after work today: he booked the court.",
     "answer": "are playing", "trap": "play", "kind": "arrangement", "hint": "Sport with a friend later today",
     "accepted": ["'re playing", "are going to play", "'re going to play"]},
]

# ---------- past_perfect (B2, reviewed by one subagent, 2026-12-07) ----------
# The 30 items of docs/review/fixed_bank_past_perfect.md. The trap is the present perfect inside a past story (always
# wrong); a past simple answer is not a trap, the AI grader decides it.

PAST_PERFECT_WHY = ("In English, an action finished before another past moment needs had + past participle: "
                    "{answer}. \"{trap}\" (have / has) is for the present, so it does not fit a story in the past.")

PAST_PERFECT_BANK = [
    {"sentence": "By the time we arrived at the cinema, the film ___ (start).",
     "answer": "had started", "trap": "has started", "kind": "by_the_time", "hint": "Late for a film",
     "accepted": ["'d started", "had already started"]},
    {"sentence": "By the time I got to the station, the last train ___ (leave).",
     "answer": "had left", "trap": "has left", "kind": "by_the_time", "hint": "Missing the transport home",
     "accepted": ["'d left", "had already left"]},
    {"sentence": "By the time the meeting began, the director ___ (read) all the reports.",
     "answer": "had read", "trap": "has read", "kind": "by_the_time", "hint": "A well-prepared boss",
     "accepted": ["'d read", "had already read"]},
    {"sentence": "By the time the client called back, we ___ (fix) the bug.",
     "answer": "had fixed", "trap": "have fixed", "kind": "by_the_time", "hint": "A problem solved in time",
     "accepted": ["'d fixed", "had already fixed"]},
    {"sentence": "By the time she finished university, she ___ (learn) four languages.",
     "answer": "had learned", "trap": "has learned", "kind": "by_the_time", "hint": "A student with many skills",
     "accepted": ["'d learned", "had already learned", "had learnt", "'d learnt", "had already learnt"]},
    {"sentence": "By the time the police arrived, the thief ___ (escape).",
     "answer": "had escaped", "trap": "has escaped", "kind": "by_the_time", "hint": "A crime with a quick exit",
     "accepted": ["'d escaped", "had already escaped"]},
    {"sentence": "By the time I woke up, my parents ___ (go) to work.",
     "answer": "had gone", "trap": "have gone", "kind": "by_the_time", "hint": "An empty house in the morning",
     "accepted": ["'d gone", "had already gone"]},
    {"sentence": "By the time we reached the beach, the rain ___ (stop).",
     "answer": "had stopped", "trap": "has stopped", "kind": "by_the_time", "hint": "Better weather at the coast",
     "accepted": ["'d stopped", "had already stopped"]},
    {"sentence": "By the time the guests came, my mother ___ (cook) dinner for ten people.",
     "answer": "had cooked", "trap": "has cooked", "kind": "by_the_time", "hint": "A big family meal ready",
     "accepted": ["'d cooked", "had already cooked"]},
    {"sentence": "By the time I found my keys, the taxi ___ (drive) away.",
     "answer": "had driven", "trap": "has driven", "kind": "by_the_time", "hint": "A lost ride",
     "accepted": ["'d driven", "had already driven"]},
    {"sentence": "By the time the shop opened, a long queue ___ (form) outside.",
     "answer": "had formed", "trap": "has formed", "kind": "by_the_time", "hint": "A sale that many people wanted",
     "accepted": ["'d formed", "had already formed"]},
    {"sentence": "By the time the report was ready, the manager ___ (leave) for the airport.",
     "answer": "had left", "trap": "has left", "kind": "by_the_time", "hint": "A document that came too late",
     "accepted": ["'d left", "had already left"]},
    {"sentence": "She was nervous because she ___ (never / fly) before.",
     "answer": "had never flown", "trap": "has never flown", "kind": "never_before", "hint": "A first trip by plane",
     "accepted": ["'d never flown"]},
    {"sentence": "I ___ (never / see) snow before I moved to Canada.",
     "answer": "had never seen", "trap": "have never seen", "kind": "never_before",
     "hint": "A new country with a cold winter",
     "accepted": ["'d never seen"]},
    {"sentence": "He didn't know the city because he ___ (never / be) there before.",
     "answer": "had never been", "trap": "has never been", "kind": "never_before", "hint": "A visitor without a map",
     "accepted": ["'d never been"]},
    {"sentence": "We ___ (never / try) Indian food before that dinner.",
     "answer": "had never tried", "trap": "have never tried", "kind": "never_before", "hint": "A new kind of meal",
     "accepted": ["'d never tried"]},
    {"sentence": "They were surprised because they ___ (never / meet) a famous actor before.",
     "answer": "had never met", "trap": "have never met", "kind": "never_before", "hint": "A special guest at a party",
     "accepted": ["'d never met"]},
    {"sentence": "I felt lost on the first day because I ___ (never / work) in a big company before.",
     "answer": "had never worked", "trap": "have never worked", "kind": "never_before",
     "hint": "A new job in a large office",
     "accepted": ["'d never worked"]},
    {"sentence": "When I arrived at the party, most of my friends ___ (already / go) home.",
     "answer": "had already gone", "trap": "have already gone", "kind": "already_when", "hint": "Arriving very late",
     "accepted": ["'d already gone"]},
    {"sentence": "When we got to the restaurant, they ___ (already / close) the kitchen.",
     "answer": "had already closed", "trap": "have already closed", "kind": "already_when",
     "hint": "A late dinner plan",
     "accepted": ["'d already closed"]},
    {"sentence": "When I called Ana, she ___ (already / hear) the news.",
     "answer": "had already heard", "trap": "has already heard", "kind": "already_when",
     "hint": "Information that travelled fast",
     "accepted": ["'d already heard"]},
    {"sentence": "When the teacher came in, the students ___ (already / finish) the test.",
     "answer": "had already finished", "trap": "have already finished", "kind": "already_when", "hint": "A fast class",
     "accepted": ["'d already finished"]},
    {"sentence": "When I opened the email, my colleague ___ (already / solve) the problem.",
     "answer": "had already solved", "trap": "has already solved", "kind": "already_when", "hint": "A helpful teammate",
     "accepted": ["'d already solved"]},
    {"sentence": "When my brother got home, we ___ (already / eat) all the cake.",
     "answer": "had already eaten", "trap": "have already eaten", "kind": "already_when",
     "hint": "Nothing left for him",
     "accepted": ["'d already eaten"]},
    {"sentence": "By the time the plane landed, I ___ (watch) three films.",
     "answer": "had watched", "trap": "have watched", "kind": "by_the_time", "hint": "A long flight",
     "accepted": ["'d watched", "had already watched"]},
    {"sentence": "By the time the doctor saw me, the nurse ___ (take) my blood pressure twice.",
     "answer": "had taken", "trap": "has taken", "kind": "by_the_time", "hint": "A long wait at the hospital",
     "accepted": ["'d taken", "had already taken"]},
    {"sentence": "By the time we sold the house, we ___ (paint) every room.",
     "answer": "had painted", "trap": "have painted", "kind": "by_the_time", "hint": "A home ready for new owners",
     "accepted": ["'d painted", "had already painted"]},
    {"sentence": "By the time the office closed, the team ___ (answer) every email.",
     "answer": "had answered", "trap": "has answered", "kind": "by_the_time", "hint": "A productive afternoon",
     "accepted": ["'d answered", "had already answered"]},
    {"sentence": "When the ambulance arrived, the man ___ (already / wake) up.",
     "answer": "had already woken", "trap": "has already woken", "kind": "already_when",
     "hint": "Help that came a little late",
     "accepted": ["'d already woken"]},
    {"sentence": "By the time I understood the joke, everybody else ___ (stop) laughing.",
     "answer": "had stopped", "trap": "has stopped", "kind": "by_the_time", "hint": "Being slow to laugh",
     "accepted": ["'d stopped", "had already stopped"]},
]

# ---------- spelling (reviewed by one subagent, 2026-12-09; my decision (b) of 2026-12-07) ----------
# The 30 items of docs/review/fixed_bank_spelling.md: a Portuguese cognate in brackets, and the trap is the
# Portuguese-shaped spelling ("profissional", "recomend"). Any other misspelling goes to the AI grader.

SPELLING_WHY = ("In Portuguese the word is {portuguese}, so \"{trap}\" looks right. In English it is spelled "
                "{answer}.")

SPELLING_BANK = [
    {"sentence": "She is a very ___ (profissional) photographer.",
     "answer": "professional", "trap": "profissional", "portuguese": "profissional",
     "hint": "Someone who does this job very well"},
    {"sentence": "Can you ___ (recomendar) a good restaurant near the hotel?",
     "answer": "recommend", "trap": "recomend", "portuguese": "recomendar", "hint": "Asking a local for advice"},
    {"sentence": "Please write your email ___ (endereço) on the form.",
     "answer": "address", "trap": "adress", "portuguese": "endereço", "hint": "The place where your messages arrive"},
    {"sentence": "This sofa is very ___ (confortável).",
     "answer": "comfortable", "trap": "confortable", "portuguese": "confortável",
     "hint": "A good place to rest after work"},
    {"sentence": "It is ___ (necessário) to show your passport at the border.",
     "answer": "necessary", "trap": "necessery", "portuguese": "necessário", "hint": "A rule for every traveller"},
    {"sentence": "My brother and I have very ___ (diferente) hobbies.",
     "answer": "different", "trap": "diferent", "portuguese": "diferente", "hint": "Two people who like other things"},
    {"sentence": "This job is a great ___ (oportunidade) for my career.",
     "answer": "opportunity", "trap": "oportunity", "portuguese": "oportunidade",
     "hint": "A chance that does not come often"},
    {"sentence": "The hotel offers cheap ___ (acomodação) for students.",
     "answer": "accommodation", "trap": "acomodation", "portuguese": "acomodação",
     "hint": "A place to sleep on a trip", "accepted": ["accommodations"]},
    {"sentence": "Good ___ (comunicação) is important in a team.",
     "answer": "communication", "trap": "comunication", "portuguese": "comunicação",
     "hint": "Talking and listening at work"},
    {"sentence": "Please pay ___ (atenção) to the safety instructions.",
     "answer": "attention", "trap": "atention", "portuguese": "atenção", "hint": "Listening carefully before a flight"},
    {"sentence": "My son is very ___ (responsável): he always does his homework on time.",
     "answer": "responsible", "trap": "responsable", "portuguese": "responsável",
     "hint": "Someone you can trust with a task"},
    {"sentence": "Call the doctor ___ (imediatamente) if the pain gets worse.",
     "answer": "immediately", "trap": "imediately", "portuguese": "imediatamente",
     "hint": "Without waiting at all", "accepted": ["straightaway"]},
    {"sentence": "The internet ___ (conexão) in this café is very slow.",
     "answer": "connection", "trap": "conection", "portuguese": "conexão", "hint": "Getting online away from home"},
    {"sentence": "I wish you every ___ (sucesso) in your new job.",
     "answer": "success", "trap": "sucess", "portuguese": "sucesso", "hint": "A good wish for the future"},
    {"sentence": "My ___ (colega) helped me with the report today.",
     "answer": "colleague", "trap": "collegue", "portuguese": "colega",
     "hint": "Someone from the same office", "accepted": ["coworker", "co-worker"]},
    {"sentence": "I want to study ___ (psicologia) at university.",
     "answer": "psychology", "trap": "psicology", "portuguese": "psicologia", "hint": "The science of the mind"},
    {"sentence": "Modern ___ (tecnologia) changes the way we work.",
     "answer": "technology", "trap": "tecnology", "portuguese": "tecnologia",
     "hint": "Computers, phones and the internet"},
    {"sentence": "He is reading a book about Roman ___ (arquitetura).",
     "answer": "architecture", "trap": "arquitecture", "portuguese": "arquitetura",
     "hint": "Old buildings and how they were made"},
    {"sentence": "Don't ___ (exagerar): the test was not that hard.",
     "answer": "exaggerate", "trap": "exagerate", "portuguese": "exagerar",
     "hint": "Making something sound bigger than it is"},
    {"sentence": "The main ___ (personagem) of the film is a young doctor.",
     "answer": "character", "trap": "caracter", "portuguese": "personagem", "hint": "A person in a story"},
    {"sentence": "Our team meets every Monday in the ___ (escritório).",
     "answer": "office", "trap": "ofice", "portuguese": "escritório", "hint": "The place where people work at desks"},
    {"sentence": "The ___ (governo) announced new rules for taxes.",
     "answer": "government", "trap": "goverment", "portuguese": "governo", "hint": "The people who run the country"},
    {"sentence": "We need more ___ (exercício) and less time on the sofa.",
     "answer": "exercise", "trap": "exercice", "portuguese": "exercício", "hint": "Moving the body to stay healthy"},
    {"sentence": "The ___ (comunidade) in my town organises a market every Saturday.",
     "answer": "community", "trap": "comunity", "portuguese": "comunidade", "hint": "The people who live in one place"},
    {"sentence": "She speaks three ___ (línguas): Portuguese, English and French.",
     "answer": "languages", "trap": "languagues", "portuguese": "línguas",
     "hint": "Ways to talk to people from other countries"},
    {"sentence": "The ___ (efeito) of the medicine lasts six hours.",
     "answer": "effect", "trap": "efect", "portuguese": "efeito", "hint": "What happens after you take it"},
    {"sentence": "Water boils at a ___ (temperatura) of 100 degrees.",
     "answer": "temperature", "trap": "temperatura", "portuguese": "temperatura",
     "hint": "How hot or cold something is"},
    {"sentence": "The ___ (economia) of the country is growing this year.",
     "answer": "economy", "trap": "economie", "portuguese": "economia",
     "hint": "Money, jobs and business in a country"},
    {"sentence": "The ___ (aeroporto) is twenty minutes from the city centre by train.",
     "answer": "airport", "trap": "aeroport", "portuguese": "aeroporto", "hint": "The place where planes take off"},
    {"sentence": "My grandfather became a ___ (milionário) after selling his company.",
     "answer": "millionaire", "trap": "milionaire", "portuguese": "milionário", "hint": "A very rich person"},
]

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


def make_obligation_why(item):
    trap = OBLIGATION_TRAPS[item["kind"]]

    return OBLIGATION_WHY_TEMPLATES[item["kind"]].format(trap=trap, answer=item["answer"])


def make_have_done_why(item):
    if "why" in item:
        return item["why"]

    return HAVE_DONE_WHY_TEMPLATES[item["kind"]].format(trap=item["trap"], answer=item["answer"])


def make_to_be_why(item):
    if "why" in item:
        return item["why"]

    why_template = TO_BE_WHY_TEMPLATES[item["kind"]]

    if item["kind"] == "ter":
        return why_template.format(portuguese=item["portuguese"], english=item["english"], answer=item["answer"],
                                   trap=item["trap"])

    if item["kind"] == "agreement":
        return why_template.format(subject=item["subject"], pronoun=item["pronoun"], answer=item["answer"],
                                   trap=item["trap"])

    return why_template.format(answer=item["answer"], trap=item["trap"])


def make_false_friend_why(item):
    # The reviewed why of the pair (skills.WORD_TRAPS) + the exact form of this sentence ("attended").
    portuguese, pair_answer = item["pair"]
    pair_why = NEW_FALSE_FRIEND_WHYS.get(portuguese)

    for word_trap in skills.WORD_TRAPS["false_friends"]:
        if word_trap["portuguese"] == portuguese and word_trap["answer"] == pair_answer:
            pair_why = word_trap["why"]

    if pair_why is None:
        raise ValueError("no reviewed why for the pair: " + portuguese + " / " + pair_answer)

    return pair_why + FALSE_FRIENDS_FORM.format(answer=item["answer"], trap=item["trap"])


def make_make_do_why(item):
    # The reviewed why of the word that decides make or do (skills.WORD_TRAPS) + the exact form of this sentence.
    thing_why = NEW_MAKE_DO_WHYS.get(item["thing"])

    for word_trap in skills.WORD_TRAPS["make_do"]:
        if item["thing"] in word_trap["sentence_words"]:
            thing_why = word_trap["why"]

    if thing_why is None:
        raise ValueError("no reviewed why for make / do with: " + item["thing"])

    return thing_why + FALSE_FRIENDS_FORM.format(answer=item["answer"], trap=item["trap"])


def get_gap_only_sentences():
    # Sentences that never go to Fix the error: the trap is still possible English (no clue there), or the wrong word
    # can simply be deleted (relative_pronouns).
    gap_only_sentences = []

    for item in (FALSE_FRIENDS_BANK + COLLOCATION_BANK + RELATIVE_BANK + SEPARABLE_BANK + TOO_ENOUGH_BANK
                 + ADVERB_BANK + INVERSION_BANK + DEDUCTION_BANK
                 + PAST_CONTINUOUS_BANK):
        if item.get("only_gap"):
            gap_only_sentences.append(item["sentence"])

    return gap_only_sentences


def make_bank_exercise(skill_id, item, trap, trap_why):
    accepted_answers = item.get("accepted", [])
    exercise_fields = {"skill_id": skill_id, "sentence": item["sentence"], "answer": item["answer"],
                       "accepted_answers": accepted_answers, "hint": item["hint"], "trap": trap,
                       "trap_why": trap_why}

    # The level of the skill (A2 for the first banks, B1 for future_forms, 2026-12-07).
    level = skills.get_skill(skill_id)["level"]

    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level=level,
                    prompt_text=item["sentence"], expected_answer=item["answer"], accepted_answers=accepted_answers,
                    hint=item["hint"], trap=trap, trap_why=trap_why, trap_confirmed=trap is not None,
                    model=BANK_MODEL, prompt_version=make_item_version(exercise_fields))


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

    if skill_id == "questions_negatives":
        for item in QUESTIONS_NEGATIVES_BANK:
            why_template = QUESTIONS_NEGATIVES_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(trap=item["trap"], answer=item["answer"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "subject_pronouns":
        for item in SUBJECT_PRONOUNS_BANK:
            bank_exercises.append(make_bank_exercise(skill_id, item, None, None))

    if skill_id == "uncountable_nouns":
        for item in UNCOUNTABLE_BANK:
            trap_why = UNCOUNTABLE_WHY_TEMPLATES[item["kind"]].format(trap=item["trap"], answer=item["answer"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "future_forms":
        for item in FUTURE_BANK:
            trap_why = FUTURE_WHY_TEMPLATES[item["kind"]].format(trap=item["trap"], answer=item["answer"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "past_perfect":
        for item in PAST_PERFECT_BANK:
            trap_why = PAST_PERFECT_WHY.format(trap=item["trap"], answer=item["answer"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "spelling":
        for item in SPELLING_BANK:
            trap_why = SPELLING_WHY.format(portuguese=item["portuguese"], trap=item["trap"], answer=item["answer"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    # tutor/fixed_bank_more.py (2026-12-15).
    if skill_id == "modals_obligation":
        for item in OBLIGATION_BANK:
            trap = OBLIGATION_TRAPS[item["kind"]]
            bank_exercises.append(make_bank_exercise(skill_id, item, trap, make_obligation_why(item)))

    if skill_id == "have_something_done":
        for item in HAVE_DONE_BANK:
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], make_have_done_why(item)))

    if skill_id == "used_to":
        for item in USED_TO_BANK:
            trap_why = USED_TO_WHY_TEMPLATES[item["kind"]].format(trap=item["trap"], answer=item["answer"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "passive_reporting":
        for item in REPORTING_BANK:
            trap_why = REPORTING_WHY_TEMPLATES[item["kind"]].format(trap=item["trap"], answer=item["answer"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "to_be":
        for item in TO_BE_BANK:
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], make_to_be_why(item)))

    if skill_id == "phrasal_verbs_common":
        for item in PHRASAL_BANK:
            trap_why = PHRASAL_WHY.format(portuguese=item["portuguese"], answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "false_friends":
        for item in FALSE_FRIENDS_BANK:
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], make_false_friend_why(item)))

    if skill_id == "irregular_verbs":
        for item in IRREGULAR_BANK:
            why_template = IRREGULAR_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(forms=item["forms"], answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "dependent_prepositions":
        for item in PREPOSITION_BANK:
            trap_why = PREPOSITION_WHY.format(portuguese=item["portuguese"], english=item["english"],
                                              answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "comparatives_superlatives":
        for item in COMPARATIVE_BANK:
            why_template = COMPARATIVE_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(answer=item["answer"], trap=item["trap"], forms=item.get("forms", ""))
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "present_perfect_for_since":
        for item in FOR_SINCE_BANK:
            trap_why = FOR_SINCE_WHY.format(answer=item["answer"], trap=item["trap"], portuguese=item["portuguese"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "conditional_second":
        for item in CONDITIONAL_BANK:
            why_template = CONDITIONAL_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(answer=item["answer"], trap=item["trap"],
                                           portuguese=item.get("portuguese", ""))
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "common_collocations":
        for item in COLLOCATION_BANK:
            trap_why = COLLOCATION_WHY.format(english=item["english"], portuguese=item["portuguese"],
                                              answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "prepositions_time":
        for item in TIME_BANK:
            trap_why = TIME_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "make_do":
        for item in MAKE_DO_BANK:
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], make_make_do_why(item)))

    if skill_id == "articles_a_an":
        for item in ARTICLE_BANK:
            trap_why = ARTICLE_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "relative_pronouns":
        for item in RELATIVE_BANK:
            trap_why = RELATIVE_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "present_continuous":
        for item in CONTINUOUS_BANK:
            trap_why = CONTINUOUS_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "articles_no_article":
        for item in NO_ARTICLE_BANK:
            trap_why = NO_ARTICLE_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "prepositions_place":
        for item in PLACE_BANK:
            trap_why = PLACE_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "present_perfect":
        for item in PRESENT_PERFECT_BANK:
            why_template = PRESENT_PERFECT_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(answer=item["answer"], trap=item["trap"], time=item.get("time", ""),
                                           portuguese=item.get("portuguese", ""))
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "phrasal_verbs_separable":
        for item in SEPARABLE_BANK:
            trap_why = SEPARABLE_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "wish":
        for item in WISH_BANK:
            trap_why = WISH_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "conditional_first":
        for item in FIRST_CONDITIONAL_BANK:
            why_template = FIRST_CONDITIONAL_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "too_enough":
        for item in TOO_ENOUGH_BANK:
            trap_why = TOO_ENOUGH_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "present_simple":
        for item in PRESENT_SIMPLE_BANK:
            why_template = PRESENT_SIMPLE_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(subject=item["subject"], answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "indirect_questions":
        for item in INDIRECT_BANK:
            trap_why = INDIRECT_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "adverb_position":
        for item in ADVERB_BANK:
            adverb = item["sentence"].split(" / ")[1].split(")")[0]
            why_template = ADVERB_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(adverb=adverb, answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "inversion":
        for item in INVERSION_BANK:
            why_template = INVERSION_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(opener=item.get("opener", ""), answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "mixed_conditionals":
        for item in MIXED_BANK:
            trap_why = MIXED_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "modals_deduction":
        for item in DEDUCTION_BANK:
            modal = item["trap"].split(" ")[0]
            why_template = DEDUCTION_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(modal=modal, modal_capital=modal.capitalize(), answer=item["answer"],
                                           trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "past_continuous":
        for item in PAST_CONTINUOUS_BANK:
            verb = item["sentence"].split("(")[1].split(")")[0]
            why_template = PAST_CONTINUOUS_WHY_TEMPLATES[item["kind"]]
            trap_why = why_template.format(verb=verb, answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

    if skill_id == "conditional_third":
        for item in THIRD_CONDITIONAL_BANK:
            trap_why = THIRD_CONDITIONAL_WHY_TEMPLATES[item["kind"]].format(answer=item["answer"], trap=item["trap"])
            bank_exercises.append(make_bank_exercise(skill_id, item, item["trap"], trap_why))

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

    missing_exercises = []

    for exercise in get_bank_exercises(skill_id):
        if exercise.prompt_version not in saved_versions:
            missing_exercises.append(exercise)

    db.save_exercises(missing_exercises, database_path)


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


def get_bank_sentence_keys(database_path=db.DEFAULT_DATABASE_PATH):
    # exercise id → the finished right sentence, for every exercise made from a bank sentence: the gap item, its
    # fix-the-error copy and the old word-order copies. The same sentence has the same key in every exercise type, so
    # mastery can say "I saw it 3 days ago" (my rule, 2026-12-19).
    bank_sentence_keys = {}

    for exercise_id, exercise_type, prompt_text, expected_answer in db.get_sentences_by_prompt_name(BANK_MODEL,
                                                                                                  database_path):
        # Word order: the prompt is the mixed words, and the expected answer is already the whole sentence.
        if exercise_type == "word_order":
            right_sentence = expected_answer
        else:
            right_sentence = grading.build_sentence_with_answer(prompt_text, expected_answer)

        bank_sentence_keys[exercise_id] = " ".join(right_sentence.lower().split())

    return bank_sentence_keys


def was_wrong(last_first_try):
    if last_first_try["verdict"] != "correct":
        return True

    return last_first_try["help_level"] == help_ladder.SHOW_ANSWER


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
