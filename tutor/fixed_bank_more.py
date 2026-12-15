"""Two more reviewed banks (2026-12-15): modals_obligation (B1) and have_something_done (B2).

Only the items and the whys; tutor/fixed_bank.py makes the exercises. Gemini's sentences for these skills almost
always had a second right answer ("have to" = "must"), so the blind solver dropped them (refill of 2026-12-15).
Written by Claude, reviewed by one subagent. Review file: docs/review/fixed_bank_obligation_have_done.md.

Rules of the items:
- Each sentence gives its reason ("it is optional", "it is forbidden", "yesterday"), so it is right or wrong also in
  Fix the error, where the Portuguese clue is not shown.
- "by a professional", "at the dry cleaner's": something in the sentence shows that another person does the work.
- Every other natural answer is accepted. The trap is always wrong, so the code grades it.
"""

# ---------- modals_obligation ----------

NOT_NECESSARY = ["do not have to", "don't need to", "do not need to", "needn't", "need not"]

# "Breakfast is included, so we won't have to pay": natural in two of the items.
WILL_NOT_BE_NECESSARY = ["won't have to", "will not have to", "won't need to", "will not need to"]

NOT_NECESSARY_HE_SHE = ["does not have to", "doesn't need to", "does not need to", "needn't", "need not"]

NECESSARY = ["must", "need to", "have got to", "'ve got to"]

# After a noun ("Drivers 've got to") the short form is not normal in writing.
NECESSARY_AFTER_A_NOUN = ["must", "need to", "have got to"]

NECESSARY_HE_SHE = ["must", "needs to", "has got to", "'s got to"]

NOT_ALLOWED = ["must not", "can't", "cannot", "can not", "may not", "aren't allowed to", "are not allowed to"]

OBLIGATION_TRAPS = {"not_necessary": "mustn't", "past": "must", "necessary": "must to", "not_allowed": "don't have to"}

OBLIGATION_WHY_TEMPLATES = {
    "not_necessary": ("\"{trap}\" means that it is not allowed. Here it is only not necessary (não ter de), so "
                      "English uses {answer}."),
    "past": ("In English, \"{trap}\" has no past form for an obligation. The obligation is in the past here, so "
             "English uses {answer}."),
    "necessary": ("\"{trap}\" is never right in English: after must, the verb comes with no \"to\". Say {answer}, or "
                  "must alone."),
    "not_allowed": ("\"{trap}\" means that it is not necessary, but you can do it. Here it is not allowed (não "
                    "poder), so English uses {answer}."),
}

OBLIGATION_BANK = [
    {"sentence": "You ___ (não ter de) come to the meeting: it is optional.",
     "answer": "don't have to", "kind": "not_necessary", "hint": "Nobody will mind if you stay at your desk",
     "accepted": NOT_NECESSARY},
    {"sentence": "Breakfast is included in the price, so we ___ (não ter de) pay for it.",
     "answer": "don't have to", "kind": "not_necessary", "hint": "Good news at the hotel",
     "accepted": NOT_NECESSARY + WILL_NOT_BE_NECESSARY},
    {"sentence": "I don't work on Sundays, so I ___ (não ter de) set an alarm.",
     "answer": "don't have to", "kind": "not_necessary", "hint": "A free morning",
     "accepted": NOT_NECESSARY},
    {"sentence": "The museum is free: you ___ (não ter de) buy a ticket.",
     "answer": "don't have to", "kind": "not_necessary", "hint": "Just walk in",
     "accepted": NOT_NECESSARY},
    {"sentence": "She works from home, so she ___ (não ter de) drive to the office.",
     "answer": "doesn't have to", "kind": "not_necessary", "hint": "No traffic for her",
     "accepted": NOT_NECESSARY_HE_SHE},
    {"sentence": "There is no hurry: you ___ (não ter de) finish the report today.",
     "answer": "don't have to", "kind": "not_necessary", "hint": "Tomorrow is fine too",
     "accepted": NOT_NECESSARY},
    {"sentence": "The shop delivers for free, so we ___ (não ter de) carry the boxes home.",
     "answer": "don't have to", "kind": "not_necessary", "hint": "Someone else brings them",
     "accepted": NOT_NECESSARY + WILL_NOT_BE_NECESSARY},
    {"sentence": "At my company we ___ (não ter de) wear a suit: we can choose our own clothes.",
     "answer": "don't have to", "kind": "not_necessary", "hint": "A relaxed office",
     "accepted": NOT_NECESSARY},
    {"sentence": "My son lives next door to his school, so he ___ (não ter de) take the bus.",
     "answer": "doesn't have to", "kind": "not_necessary", "hint": "A very short walk",
     "accepted": NOT_NECESSARY_HE_SHE},
    {"sentence": "Yesterday I ___ (ter de) work until nine in the evening.",
     "answer": "had to", "kind": "past", "hint": "A long day at the office", "accepted": ["needed to"]},
    {"sentence": "The lift was broken yesterday morning, so we ___ (ter de) use the stairs.",
     "answer": "had to", "kind": "past", "hint": "Seven floors on foot", "accepted": ["needed to"]},
    {"sentence": "Last week she ___ (ter de) cancel her trip because she was ill.",
     "answer": "had to", "kind": "past", "hint": "A holiday that did not happen", "accepted": ["needed to"]},
    {"sentence": "There were no buses last night, so we ___ (ter de) take a taxi.",
     "answer": "had to", "kind": "past", "hint": "The only way home", "accepted": ["needed to"]},
    {"sentence": "Last night I missed the last train, so I ___ (ter de) sleep at a friend's house.",
     "answer": "had to", "kind": "past", "hint": "No way home until the morning", "accepted": ["needed to"]},
    {"sentence": "When my grandfather was a child, he ___ (ter de) walk five kilometres to school.",
     "answer": "had to", "kind": "past", "hint": "Life without a school bus", "accepted": ["needed to"]},
    {"sentence": "In 2020 many people ___ (ter de) work from home.",
     "answer": "had to", "kind": "past", "hint": "The year of the pandemic", "accepted": ["needed to"]},
    {"sentence": "My laptop died last month, so I ___ (ter de) buy a new one the same day.",
     "answer": "had to", "kind": "past", "hint": "An expensive surprise", "accepted": ["needed to"]},
    {"sentence": "I ___ (ter de) show my badge at the door every morning.",
     "answer": "have to", "kind": "necessary", "hint": "A security rule at work", "accepted": NECESSARY},
    {"sentence": "Drivers ___ (ter de) stop at a red light.",
     "answer": "have to", "kind": "necessary", "hint": "A traffic rule", "accepted": NECESSARY_AFTER_A_NOUN},
    {"sentence": "In Portugal, children ___ (ter de) go to school until they are 18.",
     "answer": "have to", "kind": "necessary", "hint": "The law about education", "accepted": NECESSARY_AFTER_A_NOUN},
    {"sentence": "She ___ (ter de) wear a uniform at work: it is a company rule.",
     "answer": "has to", "kind": "necessary", "hint": "Everyone there dresses the same",
     "accepted": NECESSARY_HE_SHE},
    {"sentence": "All visitors ___ (ter de) sign the book at reception.",
     "answer": "have to", "kind": "necessary", "hint": "A rule at the entrance", "accepted": NECESSARY_AFTER_A_NOUN},
    {"sentence": "My brother ___ (ter de) take this medicine every day: the doctor was very clear.",
     "answer": "has to", "kind": "necessary", "hint": "Serious advice about his health",
     "accepted": NECESSARY_HE_SHE},
    {"sentence": "We ___ (ter de) leave now, or we will miss our flight.",
     "answer": "have to", "kind": "necessary", "hint": "Very little time left", "accepted": NECESSARY},
    {"sentence": "You ___ (não poder) smoke here: it is forbidden.",
     "answer": "mustn't", "kind": "not_allowed", "hint": "Look at the sign on the wall", "accepted": NOT_ALLOWED},
    {"sentence": "Passengers ___ (não poder) use their phones during take-off: it is against the rules.",
     "answer": "mustn't", "kind": "not_allowed", "hint": "A rule on the plane", "accepted": NOT_ALLOWED},
    {"sentence": "You ___ (não poder) tell Ana about the party, or you will spoil the surprise.",
     "answer": "mustn't", "kind": "not_allowed", "hint": "Keep it a secret",
     "accepted": ["must not", "can't", "cannot", "can not"]},
    {"sentence": "Students ___ (não poder) take their phones into the exam room: it is forbidden.",
     "answer": "mustn't", "kind": "not_allowed", "hint": "A strict rule for the test", "accepted": NOT_ALLOWED},
    {"sentence": "You ___ (não poder) park here: it is forbidden, because this space is for ambulances.",
     "answer": "mustn't", "kind": "not_allowed", "hint": "A place in front of the hospital",
     "accepted": NOT_ALLOWED},
    {"sentence": "Children ___ (não poder) swim here without an adult: it is forbidden, because the sea is dangerous.",
     "answer": "mustn't", "kind": "not_allowed", "hint": "A warning at the beach", "accepted": NOT_ALLOWED},
]


# ---------- have_something_done ----------

HAVE_DONE_WHY_TEMPLATES = {
    "order": ("Another person does this work, so English says have + the thing + past participle: {answer}. In "
              "\"{trap}\" the participle comes before the thing. Portuguese puts the verb first (mandar arranjar o "
              "carro), so that order feels right."),
    "form": ("Another person does this work, so English says have + the thing + past participle: {answer}. In "
             "\"{trap}\" the last verb is not a past participle."),
}

HAVE_DONE_BANK = [
    {"sentence": "My hair was too long, so I ___ (have / my hair / cut) at the new salon yesterday.",
     "answer": "had my hair cut", "trap": "had cut my hair", "kind": "order", "hint": "A visit to the hairdresser",
     "accepted": ["got my hair cut"]},
    {"sentence": "Our car broke down in July, so we ___ (have / it / repair) at a garage the next day.",
     "answer": "had it repaired", "trap": "had repaired it", "kind": "order", "hint": "A mechanic did the work",
     "accepted": ["got it repaired"]},
    {"sentence": "My suit was dirty after the wedding, so I ___ (have / it / clean) at the dry cleaner's the next day.",
     "answer": "had it cleaned", "trap": "had cleaned it", "kind": "order", "hint": "A service for clothes",
     "accepted": ["got it cleaned"]},
    {"sentence": "The old lock was not safe, so they ___ (have / a new one / install) last Friday.",
     "answer": "had a new one installed", "trap": "had a new one install", "kind": "form",
     "hint": "A safer door", "accepted": ["got a new one installed"]},
    {"sentence": "Our living room is a mess at the moment because we ___ (have / the walls / paint) by a professional.",
     "answer": "are having the walls painted", "trap": "are having painted the walls", "kind": "order",
     "hint": "Workers with brushes in the house",
     "accepted": ["'re having the walls painted", "are getting the walls painted", "'re getting the walls painted"]},
    {"sentence": "We are working from home this week because our boss ___ (have / the office / paint) by a local "
                 "company.",
     "answer": "is having the office painted", "trap": "is having painted the office", "kind": "order",
     "hint": "New colours at work",
     "accepted": ["'s having the office painted", "is getting the office painted", "'s getting the office painted"]},
    {"sentence": "Please wait a moment: she ___ (have / her photo / take) for her new passport.",
     "answer": "is having her photo taken", "trap": "is having taken her photo", "kind": "order",
     "hint": "A stranger with a camera",
     "accepted": ["'s having her photo taken", "is getting her photo taken", "'s getting her photo taken"]},
    {"sentence": "Your hair looks great. Which salon ___ (you / have / it / cut) at?",
     "answer": "did you have it cut", "trap": "did you have cut it", "kind": "order",
     "hint": "A question about the hairdresser", "accepted": ["did you get it cut"]},
    {"sentence": "Your eyes look tired. When ___ (you / have / them / test) at the optician's?",
     "answer": "did you have them tested", "trap": "did you have tested them", "kind": "order",
     "hint": "A question about an appointment", "accepted": ["did you get them tested"]},
    {"sentence": "He is at the dentist's right now: he ___ (have / a tooth / take out).",
     "answer": "is having a tooth taken out", "trap": "is having taken out a tooth", "kind": "order",
     "hint": "An unpleasant appointment",
     "accepted": ["'s having a tooth taken out", "is getting a tooth taken out", "'s getting a tooth taken out"]},
    {"sentence": "They are living in a hotel at the moment because they ___ (have / a new roof / build) by a local "
                 "builder.",
     "answer": "are having a new roof built", "trap": "are having built a new roof", "kind": "order",
     "hint": "Big work on their house",
     "accepted": ["'re having a new roof built", "are getting a new roof built", "'re getting a new roof built"]},
    {"sentence": "I can't use my car today because I ___ (have / it / service) at the garage.",
     "answer": "am having it serviced", "trap": "am having serviced it", "kind": "order",
     "hint": "The yearly check by a mechanic",
     "accepted": ["'m having it serviced", "am getting it serviced", "'m getting it serviced"]},
    {"sentence": "He is upset because he ___ (have / his phone / steal) on the metro yesterday.",
     "answer": "had his phone stolen", "trap": "had stolen his phone", "kind": "order",
     "hint": "He was the victim of a thief", "accepted": ["got his phone stolen"],
     "why": "Something bad happened to him, so English says have + the thing + past participle: had his phone stolen. "
            "\"had stolen his phone\" says that he was the thief."},
    {"sentence": "We ___ (have / our passports / check) twice at the airport yesterday.",
     "answer": "had our passports checked", "trap": "had our passports check", "kind": "form",
     "hint": "The police looked at them", "accepted": ["got our passports checked"]},
    {"sentence": "She ___ (have / her eyes / test) at the optician's every two years.",
     "answer": "has her eyes tested", "trap": "has her eyes test", "kind": "form", "hint": "A regular appointment",
     "accepted": ["gets her eyes tested"]},
    {"sentence": "He hates ironing, so he ___ (have / his shirts / iron) at the laundry every week.",
     "answer": "has his shirts ironed", "trap": "has his shirts iron", "kind": "form",
     "hint": "He pays for this service", "accepted": ["gets his shirts ironed"]},
    {"sentence": "My grandmother can't carry heavy bags, so she ___ (have / her shopping / deliver) every Friday.",
     "answer": "has her shopping delivered", "trap": "has her shopping deliver", "kind": "form",
     "hint": "The supermarket brings everything", "accepted": ["gets her shopping delivered"]},
    {"sentence": "We want to ___ (have / our family photo / take) by a professional.",
     "answer": "have our family photo taken", "trap": "have our family photo take", "kind": "form",
     "hint": "A picture for the living room", "accepted": ["get our family photo taken"]},
    {"sentence": "This tooth hurts. I need to ___ (have / it / check) by a dentist.",
     "answer": "have it checked", "trap": "have it check", "kind": "form", "hint": "An appointment for the pain",
     "accepted": ["get it checked"]},
    {"sentence": "My watch has stopped. I must ___ (have / it / repair) this week.",
     "answer": "have it repaired", "trap": "have it repair", "kind": "form", "hint": "A job for a specialist",
     "accepted": ["get it repaired"]},
    {"sentence": "This dress is too long, but you can ___ (have / it / shorten) at the shop.",
     "answer": "have it shortened", "trap": "have it shorten", "kind": "form", "hint": "A small change to clothes",
     "accepted": ["get it shortened"]},
    {"sentence": "Where can I ___ (have / this letter / translate) into English?",
     "answer": "have this letter translated", "trap": "have this letter translate", "kind": "form",
     "hint": "Looking for a language service", "accepted": ["get this letter translated"]},
    {"sentence": "You should ___ (have / your passport / renew) before the summer.",
     "answer": "have your passport renewed", "trap": "have your passport renew", "kind": "form",
     "hint": "The old one is nearly out of date", "accepted": ["get your passport renewed"]},
    {"sentence": "The roof is fine now: we ___ (have / it / repair) last month.",
     "answer": "had it repaired", "trap": "had it repair", "kind": "form", "hint": "No more water in the house",
     "accepted": ["got it repaired"]},
]
