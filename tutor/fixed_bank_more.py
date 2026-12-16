"""Five more reviewed banks: modals_obligation (B1), have_something_done (B2), used_to (B1), passive_reporting (C1),
all of 2026-12-15, and to_be (A2, 2026-12-16).

Only the items and the whys; tutor/fixed_bank.py makes the exercises. Gemini's sentences for these skills almost
always had a second right answer ("have to" = "must"), so the blind solver dropped them (refill of 2026-12-15).
Written by Claude, reviewed by one subagent. Review files: docs/review/fixed_bank_obligation_have_done.md,
docs/review/fixed_bank_used_to_reporting.md and docs/review/fixed_bank_to_be.md.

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


# ---------- used_to ----------

# The clue has "use" in it: with only "(live)", "lived" would be right too. "didn't used to" is never a trap: many
# native speakers write it.
USED_TO_WHY_TEMPLATES = {
    "habit": ("A past habit or situation that is not true now is used to + verb: {answer}. \"{trap}\" is not "
              "possible here: without did, the form is always used to, with a d. For a habit now (costumo), English "
              "says \"I usually...\"."),
    "negative": ("This is about the past, so English needs did: {answer}. \"{trap}\" is in the present, and used to "
                 "(costumava) has no present form."),
    "question": ("This is about the past, so the question needs did: {answer}. \"{trap}\" is in the present, and used "
                 "to (costumava) has no present form."),
    "be": ("be used to (estar habituado a) is followed by the -ing form: {answer}. Portuguese uses the infinitive "
           "(habituado a fazer), so \"{trap}\" feels right, but it is wrong in English."),
    "get": ("get used to (habituar-se a) is followed by the -ing form: {answer}. Portuguese uses the infinitive "
            "(habituar-se a fazer), so \"{trap}\" feels right, but it is wrong in English."),
}

USED_TO_BANK = [
    {"sentence": "I ___ (use / live) in Porto, but I moved to Lisbon five years ago.",
     "answer": "used to live", "trap": "use to live", "kind": "habit", "hint": "An old address"},
    {"sentence": "My father ___ (use / smoke), but he stopped when I was born.",
     "answer": "used to smoke", "trap": "uses to smoke", "kind": "habit", "hint": "A bad habit that ended"},
    {"sentence": "We ___ (use / have) a dog, but it died last year.",
     "answer": "used to have", "trap": "use to have", "kind": "habit", "hint": "A pet the family misses"},
    {"sentence": "She ___ (use / play) tennis every weekend, but now she has no time.",
     "answer": "used to play", "trap": "uses to play", "kind": "habit", "hint": "A hobby before life got busy"},
    {"sentence": "There ___ (use / be) a cinema in this street, but it closed in 2015.",
     "answer": "used to be", "trap": "use to be", "kind": "habit", "hint": "The street has changed"},
    {"sentence": "When I was a child, I ___ (use / spend) every summer at my grandmother's house.",
     "answer": "used to spend", "trap": "use to spend", "kind": "habit", "hint": "Happy holidays long ago"},
    {"sentence": "This building ___ (use / be) a school, but now it is a hotel.",
     "answer": "used to be", "trap": "uses to be", "kind": "habit", "hint": "Guests sleep in the old classrooms"},
    {"sentence": "He ___ (use / work) in a bank before he became a teacher.",
     "answer": "used to work", "trap": "uses to work", "kind": "habit", "hint": "A change of career"},
    {"sentence": "They ___ (use / go) to the office by car, but now they take the train.",
     "answer": "used to go", "trap": "use to go", "kind": "habit", "hint": "A new way of travelling"},
    {"sentence": "People ___ (use / write) more letters before email existed.",
     "answer": "used to write", "trap": "use to write", "kind": "habit", "hint": "Paper, envelopes and stamps"},

    {"sentence": "I ___ (not / use / like) olives, but now I love them.",
     "answer": "didn't use to like", "trap": "don't use to like", "kind": "negative", "hint": "A change of taste",
     "accepted": ["did not use to like", "used not to like", "never used to like",
                  "used to not like"]},
    {"sentence": "My sister ___ (not / use / drink) coffee, but now she has three cups a day.",
     "answer": "didn't use to drink", "trap": "doesn't use to drink", "kind": "negative",
     "hint": "A new morning habit",
     "accepted": ["did not use to drink", "used not to drink", "never used to drink",
                  "used to not drink"]},
    {"sentence": "We ___ (not / use / eat) out much, but now we go to a restaurant every Friday.",
     "answer": "didn't use to eat", "trap": "don't use to eat", "kind": "negative",
     "hint": "Dinner was usually at home",
     "accepted": ["did not use to eat", "used not to eat", "never used to eat",
                  "used to not eat"]},
    {"sentence": "He ___ (not / use / speak) English at work, but now he has meetings in English every day.",
     "answer": "didn't use to speak", "trap": "doesn't use to speak", "kind": "negative",
     "hint": "His job has become more international",
     "accepted": ["did not use to speak", "used not to speak", "never used to speak",
                  "used to not speak"]},

    {"sentence": "Where ___ (you / use / live) before you came to Lisbon?",
     "answer": "did you use to live", "trap": "do you use to live", "kind": "question", "hint": "The old address"},
    {"sentence": "What games ___ (you / use / play) when you were a child?",
     "answer": "did you use to play", "trap": "do you use to play", "kind": "question", "hint": "Childhood fun"},
    {"sentence": "How ___ (people / use / find) their way before phones had maps?",
     "answer": "did people use to find", "trap": "do people use to find", "kind": "question",
     "hint": "Travelling without GPS"},

    {"sentence": "I have lived in London for ten years, so I ___ (be / use / drive) on the left now.",
     "answer": "am used to driving", "trap": "am used to drive", "kind": "be", "hint": "It no longer feels strange",
     "accepted": ["'m used to driving"]},
    {"sentence": "She is a nurse, so she ___ (be / use / get) up at five, and it is not hard for her now.",
     "answer": "is used to getting", "trap": "is used to get", "kind": "be", "hint": "Early mornings feel normal",
     "accepted": ["'s used to getting"]},
    {"sentence": "My parents sold their car two years ago, and now they ___ (be / use / take) the bus.",
     "answer": "are used to taking", "trap": "are used to take", "kind": "be",
     "hint": "Public transport feels normal", "accepted": ["'re used to taking"]},
    {"sentence": "After a month in the new office, he still ___ (not / be / use / share) a desk.",
     "answer": "isn't used to sharing", "trap": "isn't used to share", "kind": "be",
     "hint": "He always had his own space", "accepted": ["is not used to sharing", "'s not used to sharing"]},
    {"sentence": "I am Portuguese, so I ___ (not / be / use / eat) dinner at six: it feels too early.",
     "answer": "am not used to eating", "trap": "am not used to eat", "kind": "be",
     "hint": "A strange time for a meal", "accepted": ["'m not used to eating"]},
    {"sentence": "After three years in this flat, we ___ (be / use / hear) the trains at night, so we sleep well.",
     "answer": "are used to hearing", "trap": "are used to hear", "kind": "be", "hint": "The noise is normal for us",
     "accepted": ["'re used to hearing"]},
    {"sentence": "After ten years as a lawyer, I ___ (be / use / read) long reports.",
     "answer": "am used to reading", "trap": "am used to read", "kind": "be", "hint": "Many pages feel normal",
     "accepted": ["'m used to reading"]},
    {"sentence": "It was her first time on stage, and she was nervous because she ___ (not / be / use / speak) in "
                 "front of so many people.",
     "answer": "wasn't used to speaking", "trap": "wasn't used to speak", "kind": "be",
     "hint": "A big audience was new for her", "accepted": ["was not used to speaking"]},

    {"sentence": "The new keyboard feels strange, but you will ___ (get / use / type) on it soon.",
     "answer": "get used to typing", "trap": "get used to type", "kind": "get", "hint": "It will feel normal"},
    {"sentence": "When I moved to Berlin, I slowly ___ (get / use / speak) German at work.",
     "answer": "got used to speaking", "trap": "got used to speak", "kind": "get",
     "hint": "It became normal after some time"},
    {"sentence": "I can't ___ (get / use / wake) up so early: I am always tired.",
     "answer": "get used to waking", "trap": "get used to wake", "kind": "get", "hint": "It still feels hard"},
    {"sentence": "After a few months in Japan, he finally ___ (get / use / eat) with chopsticks.",
     "answer": "got used to eating", "trap": "got used to eat", "kind": "get", "hint": "It became easy for him"},
    {"sentence": "It takes time to ___ (get / use / live) alone.",
     "answer": "get used to living", "trap": "get used to live", "kind": "get",
     "hint": "An empty flat feels strange at first"},
]


# ---------- passive_reporting ----------

# "It says that..." is never a trap: it is right when "it" is a newspaper. The trap leaves the subject out, like
# Portuguese (diz-se que).
REPORTING_WHY_TEMPLATES = {
    "it": ("An English sentence needs a subject. Portuguese says diz-se que, pensa-se que, with no subject, so "
           "\"{trap}\" feels right, but English says {answer} that..."),
    "person": ("After a subject like this one, the reporting passive is be + past participle + to + verb: {answer}. "
               "\"{trap}\" is not possible in this sentence."),
    "past": ("The action is in the past, but people say or believe it now, so English uses to have + past participle: "
             "{answer}. \"{trap}\" is about the present or the future."),
}

REPORTING_BANK = [
    {"sentence": "In my village ___ (it / say) that the old castle has a ghost.",
     "answer": "it is said", "trap": "says", "kind": "it", "hint": "A story that everybody tells",
     "accepted": ["it's said"]},
    {"sentence": "Nowadays ___ (it / think) that too much sugar is bad for the heart.",
     "answer": "it is thought", "trap": "thinks", "kind": "it", "hint": "The general opinion about food",
     "accepted": ["it's thought"]},
    {"sentence": "At work ___ (it / expect) that the director will leave soon.",
     "answer": "it is expected", "trap": "expects", "kind": "it", "hint": "Nobody will be surprised",
     "accepted": ["it's expected"]},
    {"sentence": "In many countries ___ (it / believe) that the number 13 brings bad luck.",
     "answer": "it is believed", "trap": "believes", "kind": "it", "hint": "A common superstition",
     "accepted": ["it's believed"]},
    {"sentence": "Today ___ (it / know) that smoking causes cancer.",
     "answer": "it is known", "trap": "knows", "kind": "it", "hint": "A fact from medicine",
     "accepted": ["it's known"]},
    {"sentence": "On the radio this morning ___ (it / report) that two climbers are missing.",
     "answer": "it was reported", "trap": "reported", "kind": "it", "hint": "Bad news from the mountains",
     "accepted": ["it has been reported", "it's been reported"]},
    {"sentence": "In Portugal ___ (it / say) that Saint Martin brings good weather in November.",
     "answer": "it is said", "trap": "says", "kind": "it", "hint": "A tradition about a warm autumn week",
     "accepted": ["it's said"]},
    {"sentence": "In this region ___ (it / estimate) that one house in five is empty.",
     "answer": "it is estimated", "trap": "estimates", "kind": "it", "hint": "Not an exact number",
     "accepted": ["it's estimated", "it has been estimated", "it's been estimated"]},
    {"sentence": "At the moment ___ (it / hope) that the new bridge will open in May.",
     "answer": "it is hoped", "trap": "hopes", "kind": "it", "hint": "Everybody wants this date",
     "accepted": ["it's hoped"]},
    {"sentence": "In football ___ (it / say) that the best team does not always win.",
     "answer": "it is said", "trap": "says", "kind": "it", "hint": "A popular idea about sport",
     "accepted": ["it's said"]},

    {"sentence": "The new hospital ___ (say / be) the best in the country today.",
     "answer": "is said to be", "trap": "is said that is", "kind": "person", "hint": "A very good reputation"},
    {"sentence": "The stolen painting ___ (believe / be) in a private house now.",
     "answer": "is believed to be", "trap": "is believed that is", "kind": "person", "hint": "A mystery about art"},
    {"sentence": "This restaurant ___ (say / have) the best fish in town.",
     "answer": "is said to have", "trap": "is said that has", "kind": "person", "hint": "Everybody recommends it"},
    {"sentence": "The president ___ (expect / arrive) at six this evening.",
     "answer": "is expected to arrive", "trap": "is expected that arrives", "kind": "person",
     "hint": "The official plan for the visit", "accepted": ["was expected to arrive"]},
    {"sentence": "The two companies ___ (think / have) the same owner now.",
     "answer": "are thought to have", "trap": "are thought that have", "kind": "person",
     "hint": "A popular opinion about two businesses"},
    {"sentence": "Prices ___ (expect / rise) again next year.",
     "answer": "are expected to rise", "trap": "are expected that rise", "kind": "person",
     "hint": "Bad news for shoppers"},
    {"sentence": "My neighbour never talks about money, but he ___ (say / be) very rich.",
     "answer": "is said to be", "trap": "is said that is", "kind": "person", "hint": "A rumour in the street",
     "accepted": ["'s said to be"]},
    {"sentence": "Cats ___ (know / sleep) more than twelve hours a day.",
     "answer": "are known to sleep", "trap": "are known that sleep", "kind": "person", "hint": "A fact about pets"},

    {"sentence": "The police are looking for the thief, who ___ (believe / leave) the country last night.",
     "answer": "is believed to have left", "trap": "is believed to leave", "kind": "past", "hint": "A quick escape"},
    {"sentence": "The writer ___ (say / write) her first book when she was only twelve.",
     "answer": "is said to have written", "trap": "is said to write", "kind": "past", "hint": "A very young talent",
     "accepted": ["was said to have written"]},
    {"sentence": "The ship ___ (think / sink) in a storm in 1650.",
     "answer": "is thought to have sunk", "trap": "is thought to sink", "kind": "past", "hint": "Lost at sea",
     "accepted": ["was thought to have sunk", "is thought to have been sunk"]},
    {"sentence": "The old king ___ (say / die) of a broken heart in 1820.",
     "answer": "is said to have died", "trap": "is said to die", "kind": "past", "hint": "A sad story from history",
     "accepted": ["was said to have died"]},
    {"sentence": "The fire ___ (believe / start) in the kitchen last night.",
     "answer": "is believed to have started", "trap": "is believed to start", "kind": "past",
     "hint": "What the firefighters think",
     "accepted": ["was believed to have started", "is believed to have been started"]},
    {"sentence": "The two ministers ___ (report / meet) in secret last week.",
     "answer": "are reported to have met", "trap": "are reported to meet", "kind": "past",
     "hint": "A story in the newspapers", "accepted": ["were reported to have met"]},
]

# ---------- to_be (2026-12-16) ----------

# The clue is the Portuguese verb: "(ter)" leads to the typical mistake ("I have 32 years old"), and it says which
# meaning is needed, so "became" or "looks" do not fit. "feel" is natural with hungry or cold, so it is accepted.
# The short forms ('m, 's, 're) are accepted after a pronoun; after a noun the AI grades them.
TO_BE_WHY_TEMPLATES = {
    "ter": ("Portuguese says \"{portuguese}\", but English says \"{english}\", with the verb be. So the right "
            "form here is \"{answer}\", not \"{trap}\"."),
    "agreement": "{subject} = {pronoun}, so we say \"{answer}\" here, not \"{trap}\".",
    "born": ("Portuguese has one verb, nascer. English says \"be born\", with was or were: \"{answer}\", not "
             "only \"{trap}\"."),
}

TO_BE_BANK = [
    {"sentence": "My sister ___ (ter) 25 years old, and she still lives with our parents.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter 25 anos", "english": "be 25 years old",
     "hint": "The number of candles on her cake"},
    {"sentence": "I ___ (ter) very hungry: can we have lunch now?",
     "answer": "am", "trap": "have", "kind": "ter", "portuguese": "ter fome", "english": "be hungry",
     "hint": "Time to eat", "accepted": ["'m", "feel"]},
    {"sentence": "My parents ___ (estar) on holiday this week, so their house is empty.",
     "answer": "are", "trap": "is", "kind": "agreement", "subject": "My parents", "pronoun": "they",
     "hint": "Nobody will open the door"},
    {"sentence": "I ___ (ter) 32 years old, and my birthday is in May.",
     "answer": "am", "trap": "have", "kind": "ter", "portuguese": "ter 32 anos", "english": "be 32 years old",
     "hint": "The number of candles on my last cake", "accepted": ["'m"]},
    {"sentence": "My son ___ (ter) afraid of dogs, so we never go to that park.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter medo", "english": "be afraid",
     "hint": "Big animals make him cry"},
    {"sentence": "I ___ (nascer) in Lisbon, but I grew up in Faro.",
     "answer": "was born", "trap": "born", "kind": "born", "hint": "The first day of my life"},
    {"sentence": "How old ___ (ter) your daughter? She looks very young.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter ... anos", "english": "be ... years old",
     "hint": "A question about a child's age"},
    {"sentence": "I ___ (ter) very cold, so please close the window.",
     "answer": "am", "trap": "have", "kind": "ter", "portuguese": "ter frio", "english": "be cold",
     "hint": "A jacket would help", "accepted": ["'m", "feel"]},
    {"sentence": "You ___ (ter) right about the price: it is cheaper online.",
     "answer": "are", "trap": "have", "kind": "ter", "portuguese": "ter razão", "english": "be right",
     "hint": "I agree with you", "accepted": ["'re", "were"]},
    {"sentence": "My brother and I ___ (ser) very different: he loves sport, but I hate it.",
     "answer": "are", "trap": "am", "kind": "agreement", "subject": "My brother and I", "pronoun": "we",
     "hint": "Two people with opposite tastes"},
    {"sentence": "The children ___ (ter) thirsty: can you give them some water?",
     "answer": "are", "trap": "have", "kind": "ter", "portuguese": "ter sede", "english": "be thirsty",
     "hint": "They played in the sun all morning", "accepted": ["feel"]},
    {"sentence": "The tower ___ (ter) 50 metres high, and you can see the sea from the top.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter 50 metros de altura",
     "english": "be 50 metres high", "hint": "A lot of stairs"},
    {"sentence": "I can't talk now because I ___ (ter) in a hurry.",
     "answer": "am", "trap": "have", "kind": "ter", "portuguese": "ter pressa", "english": "be in a hurry",
     "hint": "The train leaves in five minutes", "accepted": ["'m"]},
    {"sentence": "Where ___ (estar) my glasses? I can't read the menu without them.",
     "answer": "are", "trap": "is", "kind": "agreement", "subject": "My glasses", "pronoun": "they",
     "hint": "Maybe on your head"},
    {"sentence": "I ___ (não ter) hungry, thank you: I had a big lunch.",
     "answer": "am not", "trap": "don't have", "kind": "ter", "portuguese": "não ter fome",
     "english": "not be hungry", "hint": "A polite no to more food",
     "accepted": ["'m not", "don't feel", "do not feel"]},
    {"sentence": "I ___ (ter) only 18 years old when I left home.",
     "answer": "was", "trap": "had", "kind": "ter", "portuguese": "ter 18 anos", "english": "be 18 years old",
     "hint": "Living alone very early"},
    {"sentence": "It ___ (fazer) very cold today, so take your coat.",
     "answer": "is", "trap": "makes", "kind": "ter", "hint": "Winter weather", "accepted": ["'s"],
     "why": "Portuguese can say \"faz frio\", but English uses the verb be for the weather: \"it is cold\", not \"it "
            "makes cold\"."},
    {"sentence": "It is late, and the baby ___ (ter) sleepy.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter sono", "english": "be sleepy",
     "hint": "Time for bed", "accepted": ["feels"]},
    {"sentence": "My parents ___ (nascer) in Angola, but now they live in Portugal.",
     "answer": "were born", "trap": "born", "kind": "born", "hint": "Their first country"},
    {"sentence": "My grandparents ___ (ter) both 80 years old, and they still dance every Saturday.",
     "answer": "are", "trap": "have", "kind": "ter", "portuguese": "ter 80 anos", "english": "be 80 years old",
     "hint": "An active old couple"},
    {"sentence": "You ___ (ter) lucky: this is the last ticket.",
     "answer": "are", "trap": "have", "kind": "ter", "portuguese": "ter sorte", "english": "be lucky",
     "hint": "One minute later, and no concert", "accepted": ["'re", "were"]},
    {"sentence": "Everybody ___ (estar) here now, so we can start the meeting.",
     "answer": "is", "trap": "are", "kind": "agreement", "hint": "No empty chairs", "accepted": ["'s"],
     "why": "Everybody means many people, but in English it takes a singular verb, like he or she: everybody is, "
            "not \"everybody are\"."},
    {"sentence": "She ___ (não ter) afraid of flying: she takes a plane every month.",
     "answer": "isn't", "trap": "doesn't have", "kind": "ter", "portuguese": "não ter medo",
     "english": "not be afraid", "hint": "A relaxed traveller", "accepted": ["is not", "'s not"]},
    {"sentence": "Please ___ (ter) careful: the floor is wet.",
     "answer": "be", "trap": "have", "kind": "ter", "portuguese": "ter cuidado", "english": "be careful",
     "hint": "A sign in a supermarket"},
    {"sentence": "How old ___ (ter) you when you got your first job?",
     "answer": "were", "trap": "had", "kind": "ter", "portuguese": "ter ... anos", "english": "be ... years old",
     "hint": "A question about the past"},
    {"sentence": "Our new table ___ (ter) two metres long, so eight people can sit at it.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter dois metros de comprimento",
     "english": "be two metres long", "hint": "Big dinners at home"},
    {"sentence": "She explains everything twice: she ___ (ter) very patient.",
     "answer": "is", "trap": "has", "kind": "ter", "hint": "A good teacher never gets angry", "accepted": ["'s"],
     "why": "\"Patient\" is an adjective, so it needs the verb be: \"she is patient\". With \"has\", English needs the "
            "noun: \"she has patience\"."},
    {"sentence": "This house ___ (ter) 200 years old, so the walls are very thick.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter 200 anos", "english": "be 200 years old",
     "hint": "A place with a long history"},
    {"sentence": "He never shares his toys: he ___ (ter) jealous of his new baby sister.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter ciúmes", "english": "be jealous",
     "hint": "A small boy who wants all the attention", "accepted": ["'s", "feels"]},
    {"sentence": "Her shop ___ (ter) very successful: there is always a queue at the door.",
     "answer": "is", "trap": "has", "kind": "ter", "portuguese": "ter sucesso", "english": "be successful",
     "hint": "A lot of happy customers", "accepted": ["has been"]},
]
