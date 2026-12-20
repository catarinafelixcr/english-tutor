"""The fixed list of grammar and vocabulary skills. The AI may only use ids from this list.

Rules (see CLAUDE.md, rule 10):
- A skill id is never renamed or deleted, because old attempts point to it.
- To retire a skill, set "active": False.

Fields of each skill:
- typical_mistake: one or more examples "wrong → right", separated by " ; ".
- tag_when (optional): when to choose this skill and not a similar one. Only for skills that overlap.
"""

from tutor.answers import answers_match

VALID_LEVELS = ["A2", "B1", "B2", "C1"]

CATEGORIES = [
    "verbs", "modals", "articles", "nouns_and_quantifiers", "prepositions", "pronouns", "comparatives",
    "conditionals", "passive_voice", "word_order", "phrasal_verbs", "collocations", "vocabulary", "spelling", "general",
]


# Each typical mistake is one that Portuguese speakers often make. Some are my own real mistakes.
SKILLS = [
    # ---------- verbs ----------
    {"id": "to_be", "name": "Verb to be", "level": "A2", "category": "verbs", "active": True,
     "typical_mistake": "I have 25 years. → I am 25 years old."},
    {"id": "there_is_are", "name": "There is / there are", "level": "A2", "category": "verbs", "active": True,
     "typical_mistake": "Have many people in the office. → There are many people in the office."},
    {"id": "present_simple", "name": "Present simple (he/she/it + s)", "level": "A2", "category": "verbs",
     "active": True, "typical_mistake": "She work in a bank. → She works in a bank."},
    {"id": "present_continuous", "name": "Present continuous", "level": "A2", "category": "verbs", "active": True,
     "typical_mistake": "I work on the report now. → I am working on the report now."},
    {"id": "past_simple", "name": "Past simple", "level": "A2", "category": "verbs", "active": True,
     "typical_mistake": "Yesterday I go to the office. → Yesterday I went to the office.",
     "tag_when": "The tense is wrong (present used for a finished past action). If the tense is right but the "
                 "irregular form is wrong (writed), use irregular_verbs."},
    {"id": "irregular_verbs", "name": "Irregular verb forms", "level": "A2", "category": "verbs", "active": True,
     "typical_mistake": "I writed the email. → I wrote the email. ; I have went there. → I have gone there.",
     "tag_when": "The past or participle form of an irregular verb is wrong, in any tense. Not a spelling mistake."},
    {"id": "past_continuous", "name": "Past continuous", "level": "B1", "category": "verbs", "active": True,
     "typical_mistake": "I watched TV when she called. → I was watching TV when she called."},
    {"id": "present_perfect", "name": "Present perfect vs past simple", "level": "B1", "category": "verbs",
     "active": True, "typical_mistake": "I have seen him yesterday. → I saw him yesterday.",
     "tag_when": "Present perfect and past simple are mixed up (have + a finished time like yesterday). "
                 "For an action that continues with for / since, use present_perfect_for_since."},
    {"id": "present_perfect_for_since", "name": "Present perfect with for / since", "level": "B1", "category": "verbs",
     "active": True, "typical_mistake": "I live here since 2020. → I have lived here since 2020.",
     "tag_when": "A present tense is used with for / since for something that started in the past and continues."},
    {"id": "future_forms", "name": "Future: will / going to / present continuous", "level": "B1", "category": "verbs",
     "active": True,
     "typical_mistake": "Tomorrow I go to the dentist at 10. → Tomorrow I am going to the dentist at 10."},
    {"id": "used_to", "name": "Used to / be used to", "level": "B1", "category": "verbs", "active": True,
     "typical_mistake": "I am used to wake up early. → I am used to waking up early."},
    {"id": "gerund_infinitive", "name": "Gerund or infinitive", "level": "B1", "category": "verbs", "active": True,
     "typical_mistake": "I enjoy to read. → I enjoy reading. ; "
                        "Is it possible create an app? → Is it possible to create an app?"},
    {"id": "past_perfect", "name": "Past perfect", "level": "B2", "category": "verbs", "active": True,
     "typical_mistake": "When I arrived, the meeting already finished. → "
                        "When I arrived, the meeting had already finished."},
    {"id": "reported_speech", "name": "Reported speech (say / tell)", "level": "B2", "category": "verbs",
     "active": True, "typical_mistake": "She said me that she was busy. → She told me that she was busy."},

    # ---------- modals ----------
    {"id": "modals_base_verb", "name": "Modal + base verb (can, could, should, must)", "level": "A2",
     "category": "modals", "active": True,
     "typical_mistake": "I can to speak English. → I can speak English. ; You should to rest. → You should rest."},
    {"id": "modals_obligation", "name": "Must / have to / don't have to", "level": "B1", "category": "modals",
     "active": True, "typical_mistake": "You mustn't come, it is optional. → You don't have to come, it is optional."},
    {"id": "modals_deduction", "name": "Must / might / can't have (deduction)", "level": "B2", "category": "modals",
     "active": True, "typical_mistake": "He must forget the meeting. → He must have forgotten the meeting."},

    # ---------- articles ----------
    {"id": "articles_a_an", "name": "A / an (jobs and single things)", "level": "A2", "category": "articles",
     "active": True, "typical_mistake": "She is engineer. → She is an engineer."},
    {"id": "articles_no_article", "name": "No article: general ideas, possessives, names", "level": "B1",
     "category": "articles", "active": True,
     "typical_mistake": "The life is hard. → Life is hard. ; I spoke with the my brother. → I spoke with my brother. ; "
                        "I love the Portugal. → I love Portugal. ; I have the Claude Pro. → I have Claude Pro."},

    # ---------- nouns and quantifiers ----------
    {"id": "uncountable_nouns", "name": "Uncountable nouns", "level": "A2", "category": "nouns_and_quantifiers",
     "active": True, "typical_mistake": "I need some informations. → I need some information."},
    {"id": "much_many", "name": "Much / many / a lot of", "level": "A2", "category": "nouns_and_quantifiers",
     "active": True, "typical_mistake": "How much people came? → How many people came?"},

    # ---------- prepositions ----------
    {"id": "prepositions_time", "name": "Prepositions of time (in / on / at / none)", "level": "A2",
     "category": "prepositions", "active": True,
     "typical_mistake": "The meeting is in Monday. → The meeting is on Monday. ; "
                        "I have Claude Pro in this month. → I have Claude Pro this month."},
    {"id": "prepositions_place", "name": "Prepositions of place (in / on / at)", "level": "A2",
     "category": "prepositions", "active": True, "typical_mistake": "I am in the bus stop. → I am at the bus stop."},
    {"id": "dependent_prepositions", "name": "Verb or adjective + preposition", "level": "B1",
     "category": "prepositions", "active": True, "typical_mistake": "It depends of you. → It depends on you."},

    # ---------- pronouns ----------
    {"id": "subject_pronouns", "name": "Subject pronouns (no missing subject)", "level": "A2", "category": "pronouns",
     "active": True,
     "typical_mistake": "Is raining. → It is raining. ; "
                        "I don't know if is right or not. → I don't know if it is right or not."},
    {"id": "possessive_pronouns", "name": "Possessives (his / her / their)", "level": "A2", "category": "pronouns",
     "active": True, "typical_mistake": "My brother and her wife. → My brother and his wife."},
    {"id": "relative_pronouns", "name": "Relative pronouns (who / which / that / whose)", "level": "B1",
     "category": "pronouns", "active": True, "typical_mistake": "The man which called you. → The man who called you."},

    # ---------- comparatives ----------
    {"id": "comparatives_superlatives", "name": "Comparatives and superlatives", "level": "A2",
     "category": "comparatives", "active": True,
     "typical_mistake": "This task is more easy than that. → This task is easier than that. ; "
                        "The more beautiful city of the world. → The most beautiful city in the world."},
    {"id": "too_enough", "name": "Too / enough / as ... as", "level": "B1", "category": "comparatives", "active": True,
     "typical_mistake": "I am enough old to decide. → I am old enough to decide."},

    # ---------- conditionals ----------
    {"id": "conditional_first", "name": "Zero and first conditional", "level": "B1", "category": "conditionals",
     "active": True, "typical_mistake": "If it will rain, I stay home. → If it rains, I will stay home."},
    {"id": "conditional_second", "name": "Second conditional", "level": "B1", "category": "conditionals",
     "active": True, "typical_mistake": "If I would have money, I would travel. → If I had money, I would travel."},
    {"id": "conditional_third", "name": "Third conditional", "level": "B2", "category": "conditionals", "active": True,
     "typical_mistake": "If I had known, I would come. → If I had known, I would have come."},
    {"id": "wish", "name": "Wish / if only", "level": "B2", "category": "conditionals", "active": True,
     "typical_mistake": "I wish I can speak better. → I wish I could speak better."},
    {"id": "mixed_conditionals", "name": "Mixed conditionals", "level": "C1", "category": "conditionals",
     "active": True,
     "typical_mistake": "If I took that job, I would be rich now. → If I had taken that job, I would be rich now."},

    # ---------- passive voice ----------
    {"id": "passive_voice", "name": "Passive voice (present and past)", "level": "B1", "category": "passive_voice",
     "active": True,
     "typical_mistake": "The report wrote by Ana yesterday. → The report was written by Ana yesterday."},
    {"id": "have_something_done", "name": "Have something done", "level": "B2", "category": "passive_voice",
     "active": True, "typical_mistake": "I cut my hair yesterday (at the hairdresser). → I had my hair cut yesterday."},
    {"id": "passive_reporting", "name": "Reporting passive (it is said that)", "level": "C1",
     "category": "passive_voice", "active": True,
     "typical_mistake": "Says that the company will close. → It is said that the company will close."},

    # ---------- word order ----------
    {"id": "questions_negatives", "name": "Questions and negatives (word order, do / does / did)", "level": "A2",
     "category": "word_order", "active": True,
     "typical_mistake": "I no like coffee. → I don't like coffee. ; Where you work? → Where do you work? ; "
                        "What he is asking? → What is he asking?"},
    {"id": "adjective_position", "name": "Adjective before the noun", "level": "A2", "category": "word_order",
     "active": True, "typical_mistake": "I have a car red. → I have a red car."},
    {"id": "adverb_position", "name": "Position of adverbs (always, often, never)", "level": "A2",
     "category": "word_order", "active": True, "typical_mistake": "I go always to the gym. → I always go to the gym."},
    {"id": "indirect_questions", "name": "Indirect questions", "level": "B2", "category": "word_order", "active": True,
     "typical_mistake": "Can you tell me where is the station? → Can you tell me where the station is?"},
    {"id": "inversion", "name": "Inversion after negative adverbs", "level": "C1", "category": "word_order",
     "active": True, "typical_mistake": "Never I have seen this. → Never have I seen this."},

    # ---------- phrasal verbs ----------
    {"id": "phrasal_verbs_common", "name": "Common phrasal verbs", "level": "B1", "category": "phrasal_verbs",
     "active": True, "typical_mistake": "Please fill this form. → Please fill in this form."},
    {"id": "phrasal_verbs_separable", "name": "Phrasal verbs with pronouns (turn it off)", "level": "B2",
     "category": "phrasal_verbs", "active": True, "typical_mistake": "Turn off it. → Turn it off."},

    # ---------- collocations ----------
    {"id": "make_do", "name": "Make vs do", "level": "B1", "category": "collocations", "active": True,
     "typical_mistake": "I did a mistake. → I made a mistake.",
     "tag_when": "Only when make and do are mixed up."},
    {"id": "common_collocations", "name": "Common collocations", "level": "B2", "category": "collocations",
     "active": True, "typical_mistake": "Can I make a question? → Can I ask a question?",
     "tag_when": "Two words that usually go together are wrong (make a question). Not make vs do."},

    # ---------- vocabulary ----------
    {"id": "word_choice", "name": "Word choice", "level": "B1", "category": "vocabulary", "active": True,
     "typical_mistake": "I lost the bus. → I missed the bus.",
     "tag_when": "One word is used instead of another with a different meaning. Not a collocation, "
                 "not make vs do, not a false friend."},
    {"id": "false_friends", "name": "False friends (Portuguese / English)", "level": "B1", "category": "vocabulary",
     "active": True, "typical_mistake": "Actually I live in Lisbon (= atualmente). → Currently I live in Lisbon.",
     "tag_when": "The English word looks like a Portuguese word but means something else (actually, pretend, assist)."},

    # ---------- spelling ----------
    {"id": "spelling", "name": "Spelling", "level": "A2", "category": "spelling", "active": True,
     "typical_mistake": "I have finised the report. → I have finished the report.",
     "tag_when": "Wrong letters in a word. Not capital letters (capitalization), "
                 "not irregular forms (irregular_verbs)."},
    {"id": "capitalization", "name": "Capital letters", "level": "A2", "category": "spelling", "active": True,
     "typical_mistake": "on monday i speak english. → On Monday I speak English.",
     "tag_when": "Only capital letters: start of a sentence, I, days, months, languages, nationalities, names."},

    # ---------- general (never recommended as grammar skills) ----------
    {"id": "writing_general", "name": "Writing (no mistakes found)", "level": "A2", "category": "general",
     "active": True, "typical_mistake": "Used only for a free text with no mistakes."},
    {"id": "listening", "name": "Listening (dictation)", "level": "A2", "category": "general", "active": True,
     "typical_mistake": "Used for dictation answers."},
    {"id": "speaking", "name": "Speaking (read aloud)", "level": "A2", "category": "general", "active": True,
     "typical_mistake": "Used for read-aloud answers."},
]


# ---------- the clue of a fill-the-gap exercise (Step 2, Part 3b) ----------

# What the learner sees in brackets after the gap. Found 2026-11-19: with a verb in brackets for every skill,
# 5 of 5 word_choice exercises tested tenses. The clue must fit the skill:
# - base_word:  the base word to change: a verb (go), a noun (information) or an adjective (easy)
# - words:      the words to use, in their base form: (he / ask). For word order and multi-word structures
# - portuguese: the Portuguese word to say in English: (fazer), (perder). For vocabulary skills: the Portuguese
#               word is exactly what leads to the typical mistake
# - add_words:  the noun or time words to use: (last week), (life), (engineer). The learner adds the word they need
#               before them, or nothing: "last week", "Life", "an engineer". Added after the demo of 2026-11-19:
#               a gap cannot say "no word here", so the AI put the whole noun in the gap
#               ("___ is the key" → communication)
# - none:       no brackets; the sentence is the only clue
# No "choice" clue like (make / do): two options in brackets are a 50% guess (my rule, 2026-11-19).
GAP_CLUE_TYPES = ["base_word", "words", "portuguese", "add_words", "none"]

# Every fill-the-gap skill, and only those (a test checks it). A new skill must be added here too.
GAP_CLUES = {
    # verbs
    "to_be": "portuguese", "there_is_are": "none", "present_simple": "base_word", "present_continuous": "base_word",
    "past_simple": "base_word", "irregular_verbs": "base_word", "past_continuous": "base_word",
    "present_perfect": "base_word", "present_perfect_for_since": "base_word", "future_forms": "base_word",
    "used_to": "words", "gerund_infinitive": "base_word", "past_perfect": "base_word",
    "reported_speech": "portuguese",

    # modals
    "modals_base_verb": "words", "modals_obligation": "portuguese", "modals_deduction": "words",

    # articles, nouns and quantifiers
    "articles_a_an": "add_words", "articles_no_article": "add_words", "uncountable_nouns": "base_word",
    "much_many": "portuguese",

    # prepositions and pronouns
    "prepositions_time": "add_words", "prepositions_place": "add_words", "dependent_prepositions": "none",
    # subject_pronouns: "none" since 2026-12-03 (was base_word: 4 of 4 bad); the gap is only the pronoun.
    "subject_pronouns": "none", "possessive_pronouns": "none", "relative_pronouns": "none",

    # comparatives and conditionals
    "comparatives_superlatives": "base_word", "too_enough": "words",
    "conditional_first": "base_word", "conditional_second": "base_word", "conditional_third": "base_word",
    "wish": "base_word", "mixed_conditionals": "base_word",

    # passive voice and word order
    "passive_voice": "base_word", "have_something_done": "words", "passive_reporting": "words",
    "questions_negatives": "words", "adjective_position": "words", "adverb_position": "words",
    "indirect_questions": "words", "inversion": "words",

    # phrasal verbs, collocations, vocabulary and spelling
    "phrasal_verbs_common": "base_word", "phrasal_verbs_separable": "words",
    "make_do": "portuguese", "common_collocations": "portuguese",
    "word_choice": "portuguese", "false_friends": "portuguese", "spelling": "portuguese",
}


# Skills whose new exercises are saved with NO trap (my decision, 2026-12-04). subject_pronouns: the real mistake is
# leaving the subject out, which a gap cannot show; the AI's traps were nonsense ("finishes", "Is"). The AI still
# writes a trap field (the batch schema needs one), but the code never saves it: the AI grader grades every answer.
NO_TRAP_SKILL_IDS = ["subject_pronouns"]


# ---------- known Portuguese → English traps (Step 2, Part 3b) ----------

# For these skills, the code gives the prompt ONE pair per exercise, instead of asking the AI to find a trap.
# Found in the demo of 2026-11-19: asked to find one, the AI chose words with one obvious translation
# (adotar → adopt), so the exercises tested nothing.
# - portuguese: the word in brackets (European Portuguese)
# - answer:     the right English word in this kind of sentence
# - trap:       the word a Portuguese speaker writes by mistake
# - used_for:   the kind of sentence where the answer is needed (it guides the AI)
# - why:        why the trap is wrong, reviewed by me (docs/review/trap_whys.md, 2026-11-19). An exercise made from
#               a pair saves THIS text as trap_why, never Gemini's (Gemini's reasons were vague or odd: #93, #96).
# - trap_forms: (optional) other forms of the trap ("lost" for "lose"): a trap in one of these forms is confirmed too
# - also_right: (optional) other answers that are right too; the AI puts them in accepted_answers. Only words that fit
#               the SAME structure as the answer (allow was removed from deixar: let me go / allow me TO go)
# - gap_at_end: (optional) True when the gap must be the last word of the sentence (yet)
# - sentence_words: (optional, make_do) the sentence must contain one of these words, so an exercise can never get
#               the why of another pair (#107: a sentence about plans got the phone-call why). Reviewed 2026-12-03.
# - safe:       True only when the trap is clearly wrong in every sentence Gemini writes for this pair (decided
#               2026-11-22, after 8 of 28 demo traps were correct English). A safe pair's trap is confirmed from
#               the start: the code grades it with no AI. An unsafe pair's trap starts unconfirmed: the AI checks
#               it once. RULE (PLAN.md): a pair becomes safe only with at least 3 hand-checked exercises, 0 dropped,
#               and my OK. Default False. On 2026-11-22 no pair qualifies.
# word_choice: one Portuguese word, two English words with different meanings.
# false_friends: an English word that looks like the Portuguese word but means something else.
# make_do: the brackets always show fazer; the noun after the gap (in used_for) decides make or do.
MAKE_TRAP_FORMS = ["makes", "made", "making"]
DO_TRAP_FORMS = ["does", "did", "doing", "done"]

WORD_TRAPS = {
    "word_choice": [
        {"portuguese": "perder", "answer": "miss", "trap": "lose", "trap_forms": ["loses", "lost", "losing"],
         "used_for": "a bus, a train, a flight, a meeting or a chance that you do not catch",
         "why": "Lose is for something you cannot find any more, like your keys. A bus, a train, a meeting or a "
                "chance that goes without you: you miss it.",
         "safe": False},
        {"portuguese": "lembrar", "answer": "remind", "trap": "remember",
         "trap_forms": ["remembers", "remembered", "remembering"],
         "used_for": "making ANOTHER person remember something (lembra-me de...)",
         "why": "You remember something yourself. When you make ANOTHER person remember, you remind them: "
                "remind me to call.",
         "safe": False},
        {"portuguese": "emprestar", "answer": "lend", "trap": "borrow",
         "trap_forms": ["borrows", "borrowed", "borrowing"],
         "used_for": "giving something to another person for a short time",
         "why": "Borrow is to take something from someone for a short time. To give it for a short time, use lend: "
                "I lend you my pen.",
         "safe": False},
        {"portuguese": "esperar", "answer": "hope", "trap": "wait", "trap_forms": ["waits", "waited", "waiting"],
         "used_for": "wanting something good to happen (espero que...)",
         "why": "Wait is for time that passes until something happens. To want something good to happen, use hope: "
                "I hope you are well.",
         "safe": False},
        {"portuguese": "esperar", "answer": "expect", "trap": "wait", "trap_forms": ["waits", "waited", "waiting"],
         "used_for": "thinking that something will happen (esperamos 50 pessoas)",
         "why": "Wait is for time that passes until something happens. To think that something will happen, use "
                "expect: we expect 50 people.",
         "safe": False},
        # Exercise #96 (2026-11-19): "I like to hear quiet music" is correct English, so the trap was not wrong.
        {"portuguese": "ouvir", "answer": "listen to", "trap": "hear", "trap_forms": ["hears", "heard", "hearing"],
         "used_for": "ONLY sentences where hear is clearly wrong: an order (Listen to me!), or listening with "
                     "attention (carefully, every word). Never music or a podcast you like: hear can be right there",
         "why": "Hear is when a sound comes to you, even without trying. To pay attention on purpose, use listen to: "
                "listen to me.",
         "safe": False},
        # Exercise #74 (2026-11-19): "we will see a short demonstration video" is correct English.
        {"portuguese": "ver", "answer": "watch", "trap": "see", "trap_forms": ["sees", "saw", "seen", "seeing"],
         "used_for": "ONLY TV (watch TV), or watching something on purpose for a long time (watch the children, "
                     "watch the whole match). Never a film or a video: see a film is normal English",
         "why": "See is when something is in front of your eyes. To look at something on purpose for a long time "
                "(TV, the children, a whole match), use watch.",
         "safe": False},
        {"portuguese": "ganhar", "answer": "earn", "trap": "win", "trap_forms": ["wins", "won", "winning"],
         "used_for": "money you get for your work (a salary). Never a prize, a game or the lottery: win money is "
                     "correct there",
         "why": "Win is for a game, a prize or a competition. Money you get for your work is earned.",
         "safe": False},
        # Exercise #76 (2026-11-19): "bring the documents to the conference room" is right if the speaker is there.
        {"portuguese": "levar", "answer": "take", "trap": "bring", "trap_forms": ["brings", "brought", "bringing"],
         "used_for": "carrying something from here to another place. The sentence MUST show where the speaker is "
                     "and that the place is somewhere else (from my desk to the client's office, home with you)",
         "why": "Bring is to carry something TO the place where you are (or where the listener is). From here to "
                "another place, use take.",
         "safe": False},
        {"portuguese": "conhecer", "answer": "meet", "trap": "know",
         "trap_forms": ["knows", "knew", "known", "knowing"],
         "used_for": "seeing a person for the first time (conheci-o ontem)",
         "why": "Know is for a person you have known for some time. The first time you see someone, use meet: "
                "I met him yesterday.",
         "safe": False},
        {"portuguese": "passar", "answer": "spend", "trap": "pass", "trap_forms": ["passes", "passed", "passing"],
         "used_for": "an amount of time (three days, the weekend) or money (passei o fim de semana em casa). "
                     "Never pass the time",
         "why": "Pass is to go past something, or to succeed in a test. Time and money are spent: I spent the "
                "weekend at home.",
         "safe": False},
        {"portuguese": "ficar", "answer": "get", "trap": "stay", "trap_forms": ["stays", "stayed", "staying"],
         "also_right": ["become"],
         "used_for": "ONLY a change of state: ficar cansado, ficar nervoso, ficar doente",
         "why": "Stay is to remain in a place or in the same state. A change (ficar cansado, ficar doente) uses get: "
                "I got tired.",
         "safe": False},

        # The 17 pairs approved on 2026-11-19 ("acabar de" removed: it is a tense, not a word choice).
        {"portuguese": "tirar", "answer": "get", "trap": "take", "trap_forms": ["takes", "took", "taken", "taking"],
         "used_for": "a grade or a mark in a test or an exam (tirei 15)",
         "why": "In English you do not take a grade: you get it. Get a good grade, get 15 in the test.",
         "safe": False},
        {"portuguese": "marcar", "answer": "make", "trap": "mark", "trap_forms": ["marks", "marked", "marking"],
         "also_right": ["book", "schedule"],
         "used_for": "an appointment with a doctor or a dentist, or a meeting (marcar uma consulta)",
         "why": "Mark is to put a sign on something. An appointment or a meeting is made (or booked): make an "
                "appointment.",
         "safe": False},
        {"portuguese": "fazer", "answer": "turn", "trap": "make", "trap_forms": MAKE_TRAP_FORMS,
         "used_for": "a birthday: the age a person reaches (faço 30 anos)",
         "why": "In English you do not make years. The age changes with turn: I turn 30 tomorrow.",
         "safe": False},
        {"portuguese": "ainda", "answer": "yet", "trap": "still", "gap_at_end": True,
         "used_for": "a negative sentence or a question, with the gap as the LAST word (ainda não acabei)",
         "why": "Still is for something that continues. In a negative sentence or a question, at the end, use yet: "
                "I haven't finished yet.",
         "safe": False},
        {"portuguese": "pedir", "answer": "order", "trap": "ask", "trap_forms": ["asks", "asked", "asking"],
         "also_right": ["ask for"],
         "used_for": "food or a drink in a restaurant or a café, with the food AFTER the gap",
         "why": "Ask is for a question or a favour. Food and drinks in a restaurant are ordered: I ordered a coffee.",
         "safe": False},
        {"portuguese": "tocar", "answer": "play", "trap": "touch", "trap_forms": ["touches", "touched", "touching"],
         "used_for": "a musical instrument (toco piano)",
         "why": "Touch is to put your hand on something. Music on an instrument is played: she plays the piano.",
         "safe": False},
        {"portuguese": "adormecer", "answer": "fall asleep", "trap": "sleep",
         "trap_forms": ["sleeps", "slept", "sleeping"],
         "used_for": "the moment someone starts to sleep, often without wanting to",
         "why": "Sleep is the state of sleeping. The moment you start to sleep is fall asleep: I fell asleep on the "
                "sofa.",
         "safe": False},
        {"portuguese": "receita", "answer": "prescription", "trap": "recipe", "trap_forms": ["recipes"],
         "used_for": "the paper from the doctor for medicine",
         "why": "A recipe tells you how to cook a dish. The paper from the doctor for medicine is a prescription.",
         "safe": False},
        {"portuguese": "conta", "answer": "bill", "trap": "account", "trap_forms": ["accounts"],
         "also_right": ["check"],
         "used_for": "what you pay at the end of a meal in a restaurant",
         "why": "An account is at a bank or on a website. In a restaurant you ask for the bill (check in American "
                "English).",
         "safe": False},
        {"portuguese": "nota", "answer": "grade", "trap": "note", "trap_forms": ["notes"], "also_right": ["mark"],
         "used_for": "the number or letter a teacher gives to your work at school",
         "why": "A note is a short written message. The number or letter for your work at school is a grade (mark "
                "in British English).",
         "safe": False},
        {"portuguese": "lugar", "answer": "seat", "trap": "place", "trap_forms": ["places"],
         "used_for": "where you sit in a train, a cinema, a plane or a bus",
         "why": "Place is a general word for an area or a position. Where you sit in a train, a cinema or a plane "
                "is a seat.",
         "safe": False},
        {"portuguese": "carregar", "answer": "charge", "trap": "load", "trap_forms": ["loads", "loaded", "loading"],
         "used_for": "a phone, a laptop or a battery (carregar o telemóvel)",
         "why": "Load is to put things into a car, a machine or a program. A phone or a battery is charged.",
         "safe": False},
        {"portuguese": "desligar", "answer": "hang up", "trap": "turn off",
         "trap_forms": ["turns off", "turned off", "turning off"],
         "used_for": "ending a phone call (desliguei a chamada)",
         "why": "Turn off is for a machine or a light. To end a phone call, say hang up.",
         "safe": False},
        {"portuguese": "ficar com", "answer": "keep", "trap": "stay with",
         "trap_forms": ["stays with", "stayed with", "staying with"],
         "used_for": "having something and not giving it back (fica com o troco)",
         "why": "Stay with is to be with a person or in a place. To have something and not give it back, say keep: "
                "keep the change.",
         "safe": False},
        {"portuguese": "deixar", "answer": "let", "trap": "leave", "trap_forms": ["leaves", "left", "leaving"],
         "used_for": "giving permission: let + person + verb (deixa-me ajudar)",
         "why": "Leave is to go away from a place, or to put something somewhere. To give permission, say let: "
                "let me help you.",
         "safe": False},
        {"portuguese": "subir", "answer": "rise", "trap": "raise", "trap_forms": ["raises", "raised", "raising"],
         "also_right": ["go up", "increase"],
         "used_for": "prices, numbers or temperatures that go up BY THEMSELVES (no object after the gap)",
         "why": "Raise always needs an object: you raise something. When prices go up by themselves, they rise.",
         "safe": False},
        {"portuguese": "pôr", "answer": "put on", "trap": "put", "trap_forms": ["puts", "putting"],
         "used_for": "clothes, shoes or a coat (pôr o casaco)",
         "why": "Put alone is to place something somewhere. Clothes go on your body: put on your coat.",
         "safe": False},
    ],
    "false_friends": [
        {"portuguese": "atualmente", "answer": "currently", "trap": "actually",
         "also_right": ["nowadays", "at the moment"], "used_for": "at the present time",
         "why": "Actually means \"na verdade\". For something true now, at the present time, say currently.",
         "safe": False},
        {"portuguese": "assistir a", "answer": "attend", "trap": "assist",
         "trap_forms": ["assists", "assisted", "assisting"],
         "used_for": "being present at a meeting, a class or a conference",
         "why": "Assist means to help. To be present at a meeting, a class or a conference, say attend.",
         "safe": False},
        {"portuguese": "assistir a", "answer": "watch", "trap": "assist",
         "trap_forms": ["assists", "assisted", "assisting"],
         "used_for": "a film, a match, a show",
         "why": "Assist means to help. For a film, a match or a show, say watch.",
         "safe": False},
        {"portuguese": "pretender", "answer": "intend", "trap": "pretend",
         "trap_forms": ["pretends", "pretended", "pretending"], "used_for": "having a plan to do something",
         "why": "Pretend means \"fingir\". To have a plan to do something, say intend: I intend to stay.",
         "safe": False},
        {"portuguese": "realizar", "answer": "carry out", "trap": "realize",
         "trap_forms": ["realizes", "realized", "realizing", "realise", "realises", "realised", "realising"],
         "used_for": "doing a project, a study, a test or a task",
         "why": "Realize means \"perceber, dar-se conta\". To do a project, a study or a test, say carry out.",
         "safe": False},
        {"portuguese": "puxar", "answer": "pull", "trap": "push", "trap_forms": ["pushes", "pushed", "pushing"],
         "used_for": "moving something toward you",
         "why": "Push is \"empurrar\". To move something toward you is pull: pull the door.",
         "safe": False},
        {"portuguese": "eventualmente", "answer": "possibly", "trap": "eventually",
         "used_for": "something that may happen, or not",
         "why": "Eventually means \"finalmente, no fim\". For something that may happen, or not, say possibly.",
         "safe": False},
        {"portuguese": "livraria", "answer": "bookshop", "trap": "library", "trap_forms": ["libraries"],
         "also_right": ["bookstore"], "used_for": "a shop that sells books",
         "why": "A library lends books for free (\"biblioteca\"). A shop that sells books is a bookshop.",
         "safe": False},
        {"portuguese": "constipação", "answer": "cold", "trap": "constipation",
         "used_for": "a small illness with a runny nose (estou com uma constipação)",
         "why": "Constipation is a problem of the stomach (\"prisão de ventre\"). A small illness with a runny nose "
                "is a cold.",
         "safe": False},
        {"portuguese": "sensível", "answer": "sensitive", "trap": "sensible",
         "used_for": "a person who is easily hurt or upset, or skin that reacts easily",
         "why": "Sensible means \"sensato\". A person who is easily hurt, or skin that reacts easily, is sensitive.",
         "safe": False},
        {"portuguese": "parentes", "answer": "relatives", "trap": "parents",
         "used_for": "the people of your family: uncles, cousins, grandparents",
         "why": "Parents are only your mother and father (\"pais\"). Uncles, cousins and grandparents are relatives.",
         "safe": False},
        {"portuguese": "compromisso", "answer": "appointment", "trap": "compromise", "trap_forms": ["compromises"],
         "used_for": "a meeting at a fixed time (tenho um compromisso às três)",
         "why": "A compromise is an agreement where each side gives a little (\"cedência\"). A meeting at a fixed "
                "time is an appointment.",
         "safe": False},
        {"portuguese": "resumir", "answer": "summarize", "trap": "resume",
         "trap_forms": ["resumes", "resumed", "resuming"], "also_right": ["summarise", "sum up"],
         "used_for": "saying the main points in a few words",
         "why": "Resume means to start again after a pause (\"retomar\"). To say the main points in a few words, "
                "say summarize.",
         "safe": False},
        {"portuguese": "data", "answer": "date", "trap": "data",
         "used_for": "the day of the month: the date of the meeting",
         "why": "Data means information and numbers (\"dados\"). The day of the month is the date.",
         "safe": False},
        {"portuguese": "pasta", "answer": "folder", "trap": "pasta", "used_for": "a place for files on a computer",
         "why": "Pasta is food (\"massa\"). A place for files on a computer is a folder.",
         "safe": False},
        # "custom" removed from also_right (2026-11-19): "I have a custom of..." is not natural English.
        {"portuguese": "costume", "answer": "habit", "trap": "costume", "trap_forms": ["costumes"],
         "used_for": "something you usually do (tenho o costume de...)",
         "why": "A costume is clothes for a party or a play (\"fantasia\"). Something you usually do is a habit.",
         "safe": False},
        {"portuguese": "esquisito", "answer": "strange", "trap": "exquisite", "used_for": "unusual, odd",
         "why": "Exquisite means very beautiful and delicate (\"requintado\"). Unusual or odd is strange.",
         "safe": False},
        {"portuguese": "fábrica", "answer": "factory", "trap": "fabric", "trap_forms": ["fabrics"],
         "used_for": "a building where things are made",
         "why": "Fabric is cloth (\"tecido\"). A building where things are made is a factory.",
         "safe": False},
        {"portuguese": "discussão", "answer": "argument", "trap": "discussion", "trap_forms": ["discussions"],
         "used_for": "a quarrel: the sentence must show clearly that the people were angry (shouting, slamming a "
                     "door), or discussion would also be right",
         "why": "A discussion is a calm talk about a topic. When people are angry and shout, it is an argument.",
         "safe": False},
        {"portuguese": "atender", "answer": "answer", "trap": "attend",
         "trap_forms": ["attends", "attended", "attending"],
         "used_for": "a phone that rings (atender o telefone, atender uma chamada)",
         "why": "Attend means to be present at an event (\"assistir a\"). To pick up a phone that rings, say answer: "
                "answer the phone.",
         "safe": False},
    ],
    # Approved on 2026-11-19 (docs/review/make_do_pairs.md and trap_whys.md).
    "make_do": [
        {"portuguese": "fazer", "answer": "make", "trap": "do", "trap_forms": DO_TRAP_FORMS,
         "used_for": "a mistake (fazer um erro)",
         "sentence_words": ["mistake", "mistakes"],
         "why": "With a mistake, English uses make: make a mistake. Do is for tasks and work.",
         "safe": False},
        {"portuguese": "fazer", "answer": "make", "trap": "do", "trap_forms": DO_TRAP_FORMS,
         "used_for": "a phone call (fazer uma chamada)",
         "sentence_words": ["call", "calls"],
         "why": "With a phone call, English uses make: make a call. Do is for tasks and work.",
         "safe": False},
        {"portuguese": "fazer", "answer": "make", "trap": "do", "trap_forms": DO_TRAP_FORMS,
         "used_for": "noise (fazer barulho)",
         "sentence_words": ["noise"],
         "why": "With noise, English uses make: make noise. Make is for things we cause or create.",
         "safe": False},
        {"portuguese": "fazer", "answer": "make", "trap": "do", "trap_forms": DO_TRAP_FORMS,
         "used_for": "plans for the weekend or for a trip (fazer planos)",
         "sentence_words": ["plans", "plan"],
         "why": "With plans, English uses make: make plans. Make is for things we create.",
         "safe": False},
        {"portuguese": "fazer", "answer": "make", "trap": "do", "trap_forms": DO_TRAP_FORMS,
         "used_for": "the bed (fazer a cama)",
         "sentence_words": ["bed"],
         "why": "With the bed, English uses make: make the bed. It is a fixed expression.",
         "safe": False},
        {"portuguese": "fazer", "answer": "make", "trap": "do", "trap_forms": DO_TRAP_FORMS,
         "used_for": "a promise (fazer uma promessa)",
         "sentence_words": ["promise", "promises"],
         "why": "With a promise, English uses make: make a promise.",
         "safe": False},
        {"portuguese": "fazer", "answer": "make", "trap": "do", "trap_forms": DO_TRAP_FORMS,
         "used_for": "progress (fazer progressos)",
         "sentence_words": ["progress"],
         "why": "With progress, English uses make: make progress.",
         "safe": False},
        {"portuguese": "fazer", "answer": "make", "trap": "do", "trap_forms": DO_TRAP_FORMS,
         "used_for": "a complaint (fazer uma reclamação)",
         "sentence_words": ["complaint", "complaints"],
         "why": "With a complaint, English uses make: make a complaint.",
         "safe": False},
        {"portuguese": "fazer", "answer": "do", "trap": "make", "trap_forms": MAKE_TRAP_FORMS,
         "used_for": "homework (fazer os trabalhos de casa)",
         "sentence_words": ["homework"],
         "why": "With homework, English uses do: do your homework. Do is for tasks and work.",
         "safe": False},
        {"portuguese": "fazer", "answer": "do", "trap": "make", "trap_forms": MAKE_TRAP_FORMS, "also_right": ["get"],
         "used_for": "exercise or sport at the gym (fazer exercício)",
         "sentence_words": ["exercise", "exercises", "sport", "sports"],
         "why": "With exercise and yoga, English uses do: do exercise, do yoga (ball sports use play).",
         "safe": False},
        {"portuguese": "fazer", "answer": "do", "trap": "make", "trap_forms": MAKE_TRAP_FORMS,
         "used_for": "the shopping (fazer as compras)",
         "sentence_words": ["shopping"],
         "why": "With the shopping, English uses do: do the shopping. Do is for jobs at home.",
         "safe": False},
        {"portuguese": "fazer", "answer": "do", "trap": "make", "trap_forms": MAKE_TRAP_FORMS, "also_right": ["wash"],
         "used_for": "ONLY the dishes (fazer a loiça). Never the washing-up: wash would be wrong there",
         "sentence_words": ["dishes"],
         "why": "With the dishes, English uses do: do the dishes. Do is for jobs at home.",
         "safe": False},
        {"portuguese": "fazer", "answer": "do", "trap": "make", "trap_forms": MAKE_TRAP_FORMS,
         "used_for": "someone a favour (fazer um favor)",
         "sentence_words": ["favour", "favor"],
         "why": "With a favour, English uses do: do someone a favour.",
         "safe": False},
        {"portuguese": "fazer", "answer": "do", "trap": "make", "trap_forms": MAKE_TRAP_FORMS,
         "used_for": "your best (fazer o seu melhor)",
         "sentence_words": ["best"],
         "why": "With your best, English uses do: do your best.",
         "safe": False},
        {"portuguese": "fazer", "answer": "do", "trap": "make", "trap_forms": MAKE_TRAP_FORMS,
         "used_for": "business with a company (fazer negócio)",
         "sentence_words": ["business"],
         "why": "With business, English uses do: do business with a company.",
         "safe": False},
        {"portuguese": "fazer", "answer": "do", "trap": "make", "trap_forms": MAKE_TRAP_FORMS,
         "also_right": ["carry out"], "used_for": "research (fazer uma pesquisa)",
         "sentence_words": ["research"],
         "why": "With research, English uses do: do research. Do is for work and study.",
         "safe": False},
    ],
}


def get_skill(skill_id):
    for skill in SKILLS:
        if skill["id"] == skill_id:
            return skill

    return None


def is_valid_skill_id(skill_id):
    return get_skill(skill_id) is not None


def get_active_skills():
    active_skills = []

    for skill in SKILLS:
        if skill["active"]:
            active_skills.append(skill)

    return active_skills


def get_learning_skills():
    # Active skills that can be taught and tagged: everything except the "general" category.
    # Prompts that create or tag grammar exercises must use this list, never SKILLS.
    learning_skills = []

    for skill in get_active_skills():
        if skill["category"] != "general":
            learning_skills.append(skill)

    return learning_skills


def get_fill_the_gap_skills():
    # Learning skills that a fill-the-gap exercise can test. Not capitalization: the code check ignores
    # capital letters, so a capitalization gap could never be wrong (PLAN.md, Step 2).
    fill_the_gap_skills = []

    for skill in get_learning_skills():
        if skill["id"] != "capitalization":
            fill_the_gap_skills.append(skill)

    return fill_the_gap_skills


def get_fill_the_gap_skill_ids():
    fill_the_gap_skill_ids = []

    for skill in get_fill_the_gap_skills():
        fill_the_gap_skill_ids.append(skill["id"])

    return fill_the_gap_skill_ids


def get_gap_clue(skill_id):
    # The clue type of a fill-the-gap skill: "base_word", "words", "portuguese" or "none".
    if skill_id not in GAP_CLUES:
        raise ValueError("this skill has no gap clue (not a fill-the-gap skill): " + skill_id)

    return GAP_CLUES[skill_id]


def get_word_traps(skill_id):
    # The known Portuguese → English traps of a skill, or an empty list (most skills have none).
    if skill_id not in WORD_TRAPS:
        return []

    return WORD_TRAPS[skill_id]


def get_trap_and_its_forms(word_trap):
    # The trap and its other forms, if the pair lists them: "do" + ["does", "did", "doing", "done"].
    trap_texts = [word_trap["trap"]]

    if "trap_forms" in word_trap:
        trap_texts = trap_texts + word_trap["trap_forms"]

    return trap_texts


def trap_matches_the_pair(word_trap, trap):
    # True if this trap is the pair's trap or one of its listed forms ("did" for "do").
    for trap_text in get_trap_and_its_forms(word_trap):
        if answers_match(trap_text, trap):
            return True

    return False


def is_a_reviewed_why(skill_id, trap_why):
    # True if this text is the reviewed why of one of the skill's pairs. A reviewed why is kept when the AI
    # confirms the trap (it is better than the grader's text).
    if not trap_why:
        return False

    for word_trap in get_word_traps(skill_id):
        if word_trap["why"] == trap_why.strip():
            return True

    return False


def is_trap_from_the_list(skill_id, trap):
    # True if this trap is the trap of one of the skill's reviewed pairs, or one of its listed forms.
    # Used by the version-4 migration. New exercises use trap_matches_the_pair() with THEIR pair (exercises.py).
    # Strict on purpose: a form that is not in the list is not trusted.
    for word_trap in get_word_traps(skill_id):
        if trap_matches_the_pair(word_trap, trap):
            return True

    return False


def get_fill_the_gap_skills_up_to_level(level):
    # Fill-the-gap skills at this level or below: for B1, the A2 and B1 skills.
    allowed_levels = VALID_LEVELS[:VALID_LEVELS.index(level) + 1]
    selected_skills = []

    for skill in get_fill_the_gap_skills():
        if skill["level"] in allowed_levels:
            selected_skills.append(skill)

    return selected_skills


def category_and_level_order(skill):
    # Used to sort skills: first by the order of CATEGORIES, then from A2 to C1.
    return CATEGORIES.index(skill["category"]), VALID_LEVELS.index(skill["level"])


def get_fill_the_gap_skills_by_category():
    # The fill-the-gap skills for the skill selector: grouped by category (verbs first), easy levels first.
    # sorted() keeps the order of skills.py when two skills have the same category and level.
    return sorted(get_fill_the_gap_skills(), key=category_and_level_order)


def make_category_title(category):
    # "nouns_and_quantifiers" → "Nouns and quantifiers"
    return category.replace("_", " ").capitalize()


def make_skill_label(skill):
    # The text of one option in the skill selector: "Verbs · Present perfect (B1)".
    # Streamlit's selectbox has no groups, so the category at the start does the grouping.
    return make_category_title(skill["category"]) + " · " + skill["name"] + " (" + skill["level"] + ")"


# ---------- level before skill (Step 2, Part 3b) ----------

def get_fill_the_gap_skills_for_level(level):
    # The skill selector after I chose a level: the skills OF this level first, then the lower levels, the
    # nearest level first (for B2: B2, then B1, then A2). Inside one level: grouped by category, like before.
    # Skills above the level are hidden: I choose the level first, so a higher skill makes no sense.
    level_position = VALID_LEVELS.index(level)
    skills_by_category = get_fill_the_gap_skills_by_category()
    ordered_skills = []

    for shown_level_position in range(level_position, -1, -1):
        shown_level = VALID_LEVELS[shown_level_position]

        for skill in skills_by_category:
            if skill["level"] == shown_level:
                ordered_skills.append(skill)

    return ordered_skills


def make_skill_label_for_level(skill, level):
    # A skill of the chosen level needs no level in its label: "Verbs · Present perfect".
    # A lower skill shows its level: "Verbs · Present simple (A2)".
    if skill["level"] == level:
        return make_category_title(skill["category"]) + " · " + skill["name"]

    return make_skill_label(skill)


def skills_as_prompt_text(skill_list):
    # One line per skill, for the AI: "to_be | Verb to be | A2 | typical mistake: ... | tag when: ..."
    prompt_lines = []

    for skill in skill_list:
        prompt_line = skill["id"] + " | " + skill["name"] + " | " + skill["level"]
        prompt_line = prompt_line + " | typical mistake: " + skill["typical_mistake"]

        if "tag_when" in skill:
            prompt_line = prompt_line + " | tag when: " + skill["tag_when"]

        prompt_lines.append(prompt_line)

    return "\n".join(prompt_lines)
