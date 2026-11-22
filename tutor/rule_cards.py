"""Rule cards (Step 2, Part 3c): one short card per learning skill, in English and European Portuguese.

Shown at step 3 of the help ladder (tutor/help_ladder.py). The texts are REVIEWED by me before they come here:
each batch is first written in docs/review/rule_cards_batch_N.md.

Batch 1 (reviewed 2026-11-22): 10 A2 cards. Every other skill still shows "The rule card for this skill is not
written yet." until its batch is reviewed.

The shape of one card (both languages have the same 5 parts):

    "to_be": {
        "en": {"what": "...", "when": "...", "examples": ["...", "..."], "portuguese": "...", "mistake": "..."},
        "pt": {"what": "...", "when": "...", "examples": ["...", "..."], "portuguese": "...", "mistake": "..."},
    }

Rule from PLAN.md: the "portuguese" part never says a Portuguese tense equals an English one when the meaning
differs ("pretérito perfeito composto" is not the present perfect).
"""

from tutor import skills

CARD_LANGUAGES = ["en", "pt"]

CARD_TEXT_PARTS = ["what", "when", "portuguese", "mistake"]

EXAMPLES_PER_CARD = 2

RULE_CARDS = {
    # ---------- batch 1 (A2), reviewed 2026-11-22 ----------
    "to_be": {
        "en": {
            "what": "The verb be (am, is, are) links the subject to a description: age, job, feeling, place or name.",
            "when": "For your age (I am 32), for how you feel (I am cold, I am hungry), and to say what something "
                    "is or where it is.",
            "examples": ["I am 32 years old.", "We are tired after the meeting."],
            "portuguese": "Portuguese uses ter for age, hunger and cold (tenho 32 anos, tenho fome, tenho frio). "
                          "English uses be: I am 32, I am hungry, I am cold. Ser and estar are both be in English.",
            "mistake": "I have 25 years. → I am 25 years old.",
        },
        "pt": {
            "what": "O verbo be (am, is, are) liga o sujeito a uma descrição: idade, profissão, sentimento, lugar ou "
                    "nome.",
            "when": "Para a idade (I am 32), para o que sentes (I am cold, I am hungry), e para dizer o que uma "
                    "coisa é ou onde está.",
            "examples": ["I am 32 years old. (Tenho 32 anos.)",
                         "We are tired after the meeting. (Estamos cansados depois da reunião.)"],
            "portuguese": "Em português usamos ter para a idade, a fome e o frio (tenho 32 anos, tenho fome, tenho "
                          "frio). Em inglês usa-se be: I am 32, I am hungry, I am cold. Ser e estar são os dois be "
                          "em inglês.",
            "mistake": "I have 25 years. → I am 25 years old.",
        },
    },
    # No word history here: haver and have look alike, but they are a false cognate (my review, 2026-11-22).
    "there_is_are": {
        "en": {
            "what": "There is / there are says that something exists, or that it is in a place.",
            "when": "There is + one thing or an uncountable noun (there is a problem, there is some milk). There "
                    "are + more than one (there are three files). In the past: there was / there were.",
            "examples": ["There is a problem with the data.", "There are many people in the office."],
            "portuguese": "Portuguese says há (há um problema, há muita gente). Há looks like have, so many "
                          "Portuguese speakers translate it as have. But English never uses have to say that "
                          "something exists: it needs there + be, and be agrees with the noun after it (there is "
                          "one, there are two).",
            "mistake": "Have many people in the office. → There are many people in the office.",
        },
        "pt": {
            "what": "There is / there are diz que uma coisa existe, ou que está num lugar.",
            "when": "There is + uma coisa ou um nome incontável (there is a problem, there is some milk). There "
                    "are + mais do que uma (there are three files). No passado: there was / there were.",
            "examples": ["There is a problem with the data. (Há um problema com os dados.)",
                         "There are many people in the office. (Há muita gente no escritório.)"],
            "portuguese": "Em português dizemos há (há um problema, há muita gente). Há parece-se com have, por isso "
                          "muitos portugueses traduzem por have. Mas o inglês nunca usa have para dizer que uma "
                          "coisa existe: precisa de there + be, e be concorda com o nome que vem a seguir (there is "
                          "one, there are two).",
            "mistake": "Have many people in the office. → There are many people in the office.",
        },
    },
    "present_simple": {
        "en": {
            "what": "The present simple talks about habits, facts and things that are always true.",
            "when": "With always, usually, often, every day. With he, she or it, the verb takes -s or -es: "
                    "she works, he goes, it finishes.",
            "examples": ["She works in a bank.", "My manager usually checks the report on Fridays."],
            "portuguese": "In Portuguese the verb changes for every person (eu trabalho, tu trabalhas, ela trabalha). "
                          "In English only he, she and it change: she works. The presente and the present simple "
                          "are not the same: Portuguese can use the presente for an action happening now (O que "
                          "fazes aqui?), where English needs the present continuous (What are you doing here?).",
            "mistake": "She work in a bank. → She works in a bank.",
        },
        "pt": {
            "what": "O present simple fala de hábitos, factos e coisas que são sempre verdade.",
            "when": "Com always, usually, often, every day. Com he, she ou it, o verbo leva -s ou -es: "
                    "she works, he goes, it finishes.",
            "examples": ["She works in a bank. (Ela trabalha num banco.)",
                         "My manager usually checks the report on Fridays. (O meu chefe costuma ver o relatório às "
                         "sextas.)"],
            "portuguese": "Em português o verbo muda em todas as pessoas (eu trabalho, tu trabalhas, ela trabalha). "
                          "Em inglês só he, she e it mudam: she works. O presente e o present simple não são a "
                          "mesma coisa: em português podemos usar o presente para uma ação que está a acontecer "
                          "agora (O que fazes aqui?), e o inglês precisa do present continuous (What are you doing "
                          "here?).",
            "mistake": "She work in a bank. → She works in a bank.",
        },
    },
    "present_continuous": {
        "en": {
            "what": "The present continuous (am / is / are + verb-ing) talks about something happening now, or "
                    "around now.",
            "when": "With now, at the moment, today, this week. Also for a plan already arranged: I am meeting Ana "
                    "tomorrow. Verbs like know, want and like usually stay in the present simple: I know, not I am "
                    "knowing.",
            "examples": ["I am working on the report now.", "We are testing a new model this week."],
            "portuguese": "It looks like estar a + infinitivo (estou a trabalhar), and for an action happening now "
                          "they often match. But they are not the same: Portuguese can use the simple presente for "
                          "now (O que fazes aqui?), and English cannot (What are you doing here?). English also uses "
                          "it for arranged plans, where Portuguese uses the presente (Amanhã janto com a Ana → I am "
                          "having dinner with Ana tomorrow).",
            "mistake": "I work on the report now. → I am working on the report now.",
        },
        "pt": {
            "what": "O present continuous (am / is / are + verbo-ing) fala de uma coisa que está a acontecer agora, "
                    "ou por estes dias.",
            "when": "Com now, at the moment, today, this week. Também para um plano já combinado: I am meeting Ana "
                    "tomorrow. Verbos como know, want e like ficam normalmente no present simple: I know, e não I "
                    "am knowing.",
            "examples": ["I am working on the report now. (Estou a trabalhar no relatório agora.)",
                         "We are testing a new model this week. (Esta semana estamos a testar um modelo novo.)"],
            "portuguese": "Parece-se com estar a + infinitivo (estou a trabalhar), e para uma ação que está a "
                          "acontecer agora muitas vezes coincidem. Mas não são a mesma coisa: em português podemos "
                          "usar o presente simples para agora (O que fazes aqui?), e em inglês não (What are you "
                          "doing here?). O inglês também o usa para planos combinados, onde o português usa o "
                          "presente (Amanhã janto com a Ana → I am having dinner with Ana tomorrow).",
            "mistake": "I work on the report now. → I am working on the report now.",
        },
    },
    "past_simple": {
        "en": {
            "what": "The past simple talks about a finished action at a finished time in the past.",
            "when": "With yesterday, last week, in 2020, two days ago. Regular verbs add -ed (worked); irregular "
                    "verbs have their own form (go → went). Questions and negatives use did + the base verb: Did "
                    "you go? I didn't go.",
            "examples": ["Yesterday I went to the office.", "We finished the analysis last Friday."],
            "portuguese": "It often translates the pretérito perfeito simples (fui, acabei), but they are not the "
                          "same tense. Portuguese also uses the pretérito perfeito simples where English uses the "
                          "present perfect: Já comeste? → Have you eaten? · Ainda não acabei. → I haven't finished "
                          "yet. The past simple needs a finished time, said in the sentence or clear from it.",
            "mistake": "Yesterday I go to the office. → Yesterday I went to the office. · Did you went? → Did you "
                       "go?",
        },
        "pt": {
            "what": "O past simple fala de uma ação terminada, num tempo do passado que também já terminou.",
            "when": "Com yesterday, last week, in 2020, two days ago. Os verbos regulares levam -ed (worked); os "
                    "irregulares têm a sua própria forma (go → went). As perguntas e as negativas usam did + o "
                    "verbo na forma base: Did you go? I didn't go.",
            "examples": ["Yesterday I went to the office. (Ontem fui ao escritório.)",
                         "We finished the analysis last Friday. (Acabámos a análise na sexta passada.)"],
            "portuguese": "Muitas vezes traduz o pretérito perfeito simples (fui, acabei), mas não são o mesmo tempo. "
                          "O português também usa o pretérito perfeito simples onde o inglês usa o present perfect: "
                          "Já comeste? → Have you eaten? · Ainda não acabei. → I haven't finished yet. O past simple "
                          "precisa de um tempo terminado, dito na frase ou claro pela frase.",
            "mistake": "Yesterday I go to the office. → Yesterday I went to the office. · Did you went? → Did you "
                       "go?",
        },
    },
    "articles_a_an": {
        "en": {
            "what": "A and an mean \"one\". Use a before a consonant sound, and an before a vowel sound.",
            "when": "With a job (she is an engineer), and with one countable thing you mention for the first time "
                    "(I have a question). The sound decides, not the letter: an hour, a university.",
            "examples": ["She is an engineer.", "I need a new laptop."],
            "portuguese": "Portuguese uses no article for a job after ser (Ela é engenheira). English needs a or an: "
                          "She is an engineer. Um / uma change with the gender of the noun; a / an change only with "
                          "the sound of the next word.",
            "mistake": "She is engineer. → She is an engineer.",
        },
        "pt": {
            "what": "A e an querem dizer \"um / uma\". Usa-se a antes de um som de consoante, e an antes de um som "
                    "de vogal.",
            "when": "Com uma profissão (she is an engineer), e com uma coisa contável que referes pela primeira vez "
                    "(I have a question). É o som que decide, não a letra: an hour, a university.",
            "examples": ["She is an engineer. (Ela é engenheira.)",
                         "I need a new laptop. (Preciso de um portátil novo.)"],
            "portuguese": "Em português não usamos artigo com a profissão depois de ser (Ela é engenheira). O inglês "
                          "precisa de a ou an: She is an engineer. Um / uma mudam com o género do nome; a / an mudam "
                          "só com o som da palavra seguinte.",
            "mistake": "She is engineer. → She is an engineer.",
        },
    },
    "prepositions_time": {
        "en": {
            "what": "In, on and at say when something happens. Some time words take no preposition.",
            "when": "at + a clock time (at 9 o'clock), and also at night · on + a day or a date (on Monday, on 3 "
                    "May) · in + a month, a year, a season or a part of the day (in May, in 2026, in the morning). "
                    "No preposition before this, next, last, every, today, tomorrow: this month, next Monday.",
            "examples": ["The meeting is on Monday at 10.", "We moved to Lisbon in 2020."],
            "portuguese": "Portuguese uses em for days and months (na segunda-feira, em maio) and a for clock times "
                          "(às dez). English has three words, and the choice depends on the kind of time. Portuguese "
                          "also says neste mês, na próxima semana, but English uses no preposition there: this "
                          "month, next week.",
            "mistake": "The meeting is in Monday. → The meeting is on Monday. · I have Claude Pro in this month. → "
                       "I have Claude Pro this month.",
        },
        "pt": {
            "what": "In, on e at dizem quando uma coisa acontece. Algumas palavras de tempo não levam preposição.",
            "when": "at + uma hora (at 9 o'clock), e também at night · on + um dia ou uma data (on Monday, on 3 "
                    "May) · in + um mês, um ano, uma estação ou uma parte do dia (in May, in 2026, in the morning). "
                    "Sem preposição antes de this, next, last, every, today, tomorrow: this month, next Monday.",
            "examples": ["The meeting is on Monday at 10. (A reunião é na segunda às 10.)",
                         "We moved to Lisbon in 2020. (Mudámo-nos para Lisboa em 2020.)"],
            "portuguese": "Em português usamos em para os dias e os meses (na segunda-feira, em maio) e a para as "
                          "horas (às dez). O inglês tem três palavras, e a escolha depende do tipo de tempo. Também "
                          "dizemos neste mês, na próxima semana, mas em inglês não há preposição: this month, next "
                          "week.",
            "mistake": "The meeting is in Monday. → The meeting is on Monday. · I have Claude Pro in this month. → "
                       "I have Claude Pro this month.",
        },
    },
    "subject_pronouns": {
        "en": {
            "what": "An English sentence always needs a subject: I, you, he, she, it, we, they.",
            "when": "Always, even when the subject is clear. For the weather, the time and distances, the subject is "
                    "it: It is raining. It is 5 o'clock. After if, that and because, the new part needs its own "
                    "subject too: I don't know if it is right.",
            "examples": ["It is raining.", "I don't know if it is right or not."],
            "portuguese": "Portuguese can leave out the subject, because the verb shows the person (Está a chover. "
                          "Não sei se está certo.). English verbs do not show the person, so the subject must be "
                          "there.",
            "mistake": "Is raining. → It is raining. · I don't know if is right or not. → I don't know if it is right "
                       "or not.",
        },
        "pt": {
            "what": "Uma frase em inglês precisa sempre de um sujeito: I, you, he, she, it, we, they.",
            "when": "Sempre, mesmo quando o sujeito é claro. Para o tempo (meteorologia), as horas e as distâncias, o "
                    "sujeito é it: It is raining. It is 5 o'clock. Depois de if, that e because, a nova parte da "
                    "frase também precisa do seu sujeito: I don't know if it is right.",
            "examples": ["It is raining. (Está a chover.)",
                         "I don't know if it is right or not. (Não sei se está certo ou não.)"],
            "portuguese": "Em português podemos não dizer o sujeito, porque o verbo mostra a pessoa (Está a chover. "
                          "Não sei se está certo.). Os verbos em inglês não mostram a pessoa, por isso o sujeito tem "
                          "de estar lá.",
            "mistake": "Is raining. → It is raining. · I don't know if is right or not. → I don't know if it is right "
                       "or not.",
        },
    },
    "much_many": {
        "en": {
            "what": "Much and many mean a big quantity. A lot of works with both kinds of noun.",
            "when": "many + a countable plural noun (many people, many files) · much + an uncountable noun (much "
                    "time, much information), mostly in questions and negatives · How many…? / How much…? In "
                    "positive sentences, a lot of sounds more natural: I have a lot of work.",
            "examples": ["How many people came?", "We don't have much time."],
            "portuguese": "Portuguese uses muito for everything and changes only the ending (muito tempo, muitas "
                          "pessoas). English chooses the word by the kind of noun. Careful with people: muita gente "
                          "is singular in Portuguese, but people is plural in English, so it is many people.",
            "mistake": "How much people came? → How many people came?",
        },
        "pt": {
            "what": "Much e many querem dizer uma grande quantidade. A lot of funciona com os dois tipos de nome.",
            "when": "many + um nome contável no plural (many people, many files) · much + um nome incontável (much "
                    "time, much information), sobretudo em perguntas e negativas · How many…? / How much…? Em "
                    "frases afirmativas, a lot of soa mais natural: I have a lot of work.",
            "examples": ["How many people came? (Quantas pessoas vieram?)",
                         "We don't have much time. (Não temos muito tempo.)"],
            "portuguese": "Em português usamos muito para tudo e só muda a terminação (muito tempo, muitas pessoas). "
                          "O inglês escolhe a palavra pelo tipo de nome. Cuidado com people: muita gente é singular "
                          "em português, mas people é plural em inglês, por isso é many people.",
            "mistake": "How much people came? → How many people came?",
        },
    },
    "questions_negatives": {
        "en": {
            "what": "In a question, the helper verb (do, be, can...) comes before the subject. When there is no "
                    "other helper, questions and negatives need do, does or did, with the base verb.",
            "when": "Negative: I don't like, she doesn't work, we didn't go. Question: do / does / did + subject + "
                    "base verb: Where do you work? With be and with modals there is no do: What is he asking? Can "
                    "you help?",
            "examples": ["I don't like coffee.", "Where do you work?"],
            "portuguese": "Portuguese makes a negative with não before the verb, and a yes/no question often only "
                          "with the voice (Não gosto de café. Gostas de café? → Do you like coffee?). English needs "
                          "the helper verb do, and in a question the helper comes before the subject.",
            "mistake": "I no like coffee. → I don't like coffee. · Where you work? → Where do you work? · What he is "
                       "asking? → What is he asking?",
        },
        "pt": {
            "what": "Numa pergunta, o verbo auxiliar (do, be, can...) vem antes do sujeito. Quando não há outro "
                    "auxiliar, as perguntas e as negativas precisam de do, does ou did, com o verbo na forma base.",
            "when": "Negativa: I don't like, she doesn't work, we didn't go. Pergunta: do / does / did + sujeito + "
                    "verbo na forma base: Where do you work? Com be e com os modais não há do: What is he asking? "
                    "Can you help?",
            "examples": ["I don't like coffee. (Não gosto de café.)", "Where do you work? (Onde trabalhas?)"],
            "portuguese": "Em português fazemos a negativa com não antes do verbo, e uma pergunta de sim ou não "
                          "muitas vezes só com a entoação (Não gosto de café. Gostas de café? → Do you like "
                          "coffee?). O inglês precisa do verbo auxiliar do, e numa pergunta o auxiliar vem antes do "
                          "sujeito.",
            "mistake": "I no like coffee. → I don't like coffee. · Where you work? → Where do you work? · What he is "
                       "asking? → What is he asking?",
        },
    },
}


def find_card_problems(skill_id, card):
    # A list of problems with one card ([] = the card is fine). The test checks every card in RULE_CARDS.
    learning_skill_ids = []

    for skill in skills.get_learning_skills():
        learning_skill_ids.append(skill["id"])

    if skill_id not in learning_skill_ids:
        return [skill_id + ": not a learning skill"]

    problems = []

    if sorted(card) != sorted(CARD_LANGUAGES):
        problems.append(skill_id + ": the languages must be exactly " + ", ".join(CARD_LANGUAGES))
        return problems

    for language in CARD_LANGUAGES:
        card_text = card[language]

        for text_part in CARD_TEXT_PARTS:
            if not isinstance(card_text.get(text_part), str) or card_text[text_part].strip() == "":
                problems.append(skill_id + " (" + language + "): the part '" + text_part + "' is empty")

        examples = card_text.get("examples")

        if not isinstance(examples, list) or len(examples) != EXAMPLES_PER_CARD:
            problems.append(skill_id + " (" + language + "): it needs exactly " + str(EXAMPLES_PER_CARD) + " examples")
            continue

        for example in examples:
            if not isinstance(example, str) or example.strip() == "":
                problems.append(skill_id + " (" + language + "): an example is empty")

    return problems
