"""Rule cards (Step 2, Part 3c): one short card per learning skill, in English and European Portuguese.

Shown at step 3 of the help ladder (tutor/help_ladder.py). The texts are REVIEWED by me before they come here:
each batch is first written in docs/review/rule_cards_batch_N.md.

Batch 1 (reviewed 2026-11-22): 10 A2 cards. Batches 2 to 5 (reviewed 2026-12-04): the other 40 cards, copied
from the review files by scripts/rule_cards_from_review.py (never by hand). All 50 learning skills have a card.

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
    # ---------- batch 2 (A2), reviewed 2026-12-04 ----------
    "irregular_verbs": {
        "en": {
            "what": "Irregular verbs do not add -ed. They have their own past form and past participle: go → went → "
                    "gone, write → wrote → written.",
            "when": "The past form is for the past simple (I wrote). The past participle comes after have / has / had "
                    "and in the passive (I have written, it was written). These forms are learned by heart, the most "
                    "common first: be, have, do, go, make, take, write, see, get, give.",
            "examples": ["I wrote the email yesterday.",
                         "She has gone home."],
            "portuguese": "Portuguese has irregular verbs too (fazer → fiz, ir → fui), so the idea is not new. The "
                          "difference: an English verb has three forms to learn (go, went, gone), and the past and "
                          "the participle are often different words. Writed and goed look logical, but they do not "
                          "exist.",
            "mistake": "I writed the email. → I wrote the email. · I have went there. → I have gone there.",
        },
        "pt": {
            "what": "Os verbos irregulares não levam -ed. Têm a sua própria forma do passado e do particípio passado: "
                    "go → went → gone, write → wrote → written.",
            "when": "A forma do passado é para o past simple (I wrote). O particípio passado vem depois de have / has "
                    "/ had e na voz passiva (I have written, it was written). Estas formas aprendem-se de cor, "
                    "primeiro as mais comuns: be, have, do, go, make, take, write, see, get, give.",
            "examples": ["I wrote the email yesterday. (Escrevi o email ontem.)",
                         "She has gone home. (Ela já foi para casa.)"],
            "portuguese": "O português também tem verbos irregulares (fazer → fiz, ir → fui), por isso a ideia não é "
                          "nova. A diferença: um verbo inglês tem três formas para aprender (go, went, gone), e o "
                          "passado e o particípio são muitas vezes palavras diferentes. Writed e goed parecem "
                          "lógicos, mas não existem.",
            "mistake": "I writed the email. → I wrote the email. · I have went there. → I have gone there.",
        },
    },
    "modals_base_verb": {
        "en": {
            "what": "Modal verbs (can, could, should, must, will, would, may, might) are followed by the base verb, "
                    "with no to.",
            "when": "Modal + base verb: I can speak, you should rest, she must go. The modal never takes -s (she can, "
                    "not she cans), and questions and negatives need no do: Can you help? I can't come. Careful: have "
                    "to and ought to are not like this, they keep their to (I have to go).",
            "examples": ["I can speak English.",
                         "You should rest this weekend."],
            "portuguese": "In Portuguese, poder and dever are followed by an infinitive (posso falar, deves "
                          "descansar). The English infinitive often has to (to speak), so many Portuguese speakers "
                          "add it: I can to speak. After a modal, English uses the base verb with no to.",
            "mistake": "I can to speak English. → I can speak English. · You should to rest. → You should rest.",
        },
        "pt": {
            "what": "Os verbos modais (can, could, should, must, will, would, may, might) são seguidos do verbo na "
                    "forma base, sem to.",
            "when": "Modal + verbo na forma base: I can speak, you should rest, she must go. O modal nunca leva -s "
                    "(she can, e não she cans), e as perguntas e as negativas não precisam de do: Can you help? I "
                    "can't come. Cuidado: have to e ought to não são assim, mantêm o to (I have to go).",
            "examples": ["I can speak English. (Sei falar inglês.)",
                         "You should rest this weekend. (Devias descansar este fim de semana.)"],
            "portuguese": "Em português, poder e dever são seguidos de um infinitivo (posso falar, deves descansar). "
                          "O infinitivo inglês tem muitas vezes to (to speak), por isso muitos portugueses "
                          "acrescentam-no: I can to speak. Depois de um modal, o inglês usa o verbo na forma base, "
                          "sem to.",
            "mistake": "I can to speak English. → I can speak English. · You should to rest. → You should rest.",
        },
    },
    "uncountable_nouns": {
        "en": {
            "what": "Uncountable nouns have no plural and no a / an: information, advice, news, money, furniture, "
                    "feedback, research.",
            "when": "With a singular verb (the information is correct), and with some, much, a lot of or a piece of "
                    "(a piece of advice). Never informations or an advice. News ends in s but is singular too: The "
                    "news is good.",
            "examples": ["I need some information about the project.",
                         "She gave me good advice."],
            "portuguese": "Many of these nouns are countable in Portuguese: informações, conselhos, notícias, móveis. "
                          "In English they are uncountable, so they never take -s. To count them, use a piece of: two "
                          "pieces of advice.",
            "mistake": "I need some informations. → I need some information.",
        },
        "pt": {
            "what": "Os nomes incontáveis não têm plural nem a / an: information, advice, news, money, furniture, "
                    "feedback, research.",
            "when": "Com o verbo no singular (the information is correct), e com some, much, a lot of ou a piece of "
                    "(a piece of advice). Nunca informations nem an advice. News acaba em s mas também é singular: "
                    "The news is good.",
            "examples": ["I need some information about the project. (Preciso de algumas informações sobre o projeto.)",
                         "She gave me good advice. (Ela deu-me bons conselhos.)"],
            "portuguese": "Muitos destes nomes são contáveis em português: informações, conselhos, notícias, móveis. "
                          "Em inglês são incontáveis, por isso nunca levam -s. Para os contar, usa-se a piece of: two "
                          "pieces of advice.",
            "mistake": "I need some informations. → I need some information.",
        },
    },
    "prepositions_place": {
        "en": {
            "what": "In, on and at say where something or someone is.",
            "when": "in + inside a space (in the room, in Lisbon) · on + a surface (on the table, on the wall, on the "
                    "second floor) · at + a point, or a place where something happens (at the bus stop, at work, at "
                    "home, at the door). Transport: on for big transport where you can stand and walk (on the bus, on "
                    "the train, on the plane), in for small ones where you only sit (in the car, in a taxi).",
            "examples": ["I am at the bus stop.",
                         "Your keys are on the table."],
            "portuguese": "Portuguese uses em for almost all of these (na paragem, na mesa, no escritório). English "
                          "has three words. A good guide: in for inside, on for a surface, at for a point on the map "
                          "or a place where you do something (at the station, at work).",
            "mistake": "I am in the bus stop. → I am at the bus stop.",
        },
        "pt": {
            "what": "In, on e at dizem onde uma coisa ou uma pessoa está.",
            "when": "in + dentro de um espaço (in the room, in Lisbon) · on + uma superfície (on the table, on the "
                    "wall, on the second floor) · at + um ponto, ou um lugar onde algo acontece (at the bus stop, at "
                    "work, at home, at the door). Transportes: on para os grandes, onde podes estar de pé e andar (on "
                    "the bus, on the train, on the plane); in para os pequenos, onde só vais sentado (in the car, in "
                    "a taxi).",
            "examples": ["I am at the bus stop. (Estou na paragem do autocarro.)",
                         "Your keys are on the table. (As tuas chaves estão na mesa.)"],
            "portuguese": "Em português usamos em para quase tudo (na paragem, na mesa, no escritório). O inglês tem "
                          "três palavras. Uma boa regra: in para dentro, on para uma superfície, at para um ponto no "
                          "mapa ou um lugar onde fazes alguma coisa (at the station, at work).",
            "mistake": "I am in the bus stop. → I am at the bus stop.",
        },
    },
    "possessive_pronouns": {
        "en": {
            "what": "His, her, its and their say who something belongs to. The word depends on the OWNER, not on the "
                    "thing.",
            "when": "his = of a man (his wife) · her = of a woman (her husband) · its = of a thing or an animal (its "
                    "colour) · their = of more than one person (their house).",
            "examples": ["My brother and his wife live in Porto.",
                         "Ana called her manager."],
            "portuguese": "Seu / sua agree with the thing (o meu irmão e a sua mulher: sua because mulher is "
                          "feminine). English agrees with the owner: my brother → his wife. Dele and dela work like "
                          "English (a mulher dele = his wife).",
            "mistake": "My brother and her wife. → My brother and his wife.",
        },
        "pt": {
            "what": "His, her, its e their dizem a quem uma coisa pertence. A palavra depende do DONO, não da coisa.",
            "when": "his = de um homem (his wife) · her = de uma mulher (her husband) · its = de uma coisa ou de um "
                    "animal (its colour) · their = de mais do que uma pessoa (their house).",
            "examples": ["My brother and his wife live in Porto. (O meu irmão e a mulher dele vivem no Porto.)",
                         "Ana called her manager. (A Ana ligou ao chefe dela.)"],
            "portuguese": "Seu / sua concordam com a coisa (o meu irmão e a sua mulher: sua porque mulher é "
                          "feminino). O inglês concorda com o dono: my brother → his wife. Dele e dela funcionam como "
                          "o inglês (a mulher dele = his wife).",
            "mistake": "My brother and her wife. → My brother and his wife.",
        },
    },
    "comparatives_superlatives": {
        "en": {
            "what": "A comparative compares two things (easier, more expensive). A superlative says which one is "
                    "first in a group (the easiest, the most expensive).",
            "when": "Short adjectives (one syllable, or two syllables ending in -y: easy, busy) take -er / the -est "
                    "(cheap → cheaper → the cheapest, easy → easier → the easiest). Long adjectives take more / the "
                    "most (more interesting, the most interesting). Two irregular ones: good → better → the best, bad "
                    "→ worse → the worst. After a comparative comes than. After a superlative: in + a place or a "
                    "group (in the world, in the team); of + a period of time (of the week, of my life).",
            "examples": ["This task is easier than that one.",
                         "It is the most important meeting of the week."],
            "portuguese": "Portuguese uses mais for almost everything (mais fácil, o mais bonito). English uses more "
                          "only with long adjectives: easier, not more easy. And o mais bonito do mundo becomes the "
                          "most beautiful in the world: in, not of, before a place.",
            "mistake": "This task is more easy than that. → This task is easier than that. · The more beautiful city "
                       "of the world. → The most beautiful city in the world.",
        },
        "pt": {
            "what": "Um comparativo compara duas coisas (easier, more expensive). Um superlativo diz qual é o "
                    "primeiro de um grupo (the easiest, the most expensive).",
            "when": "Os adjetivos curtos (uma sílaba, ou duas sílabas acabadas em -y: easy, busy) levam -er / the "
                    "-est (cheap → cheaper → the cheapest, easy → easier → the easiest). Os adjetivos longos levam "
                    "more / the most (more interesting, the most interesting). Dois irregulares: good → better → the "
                    "best, bad → worse → the worst. Depois de um comparativo vem than. Depois de um superlativo: in + "
                    "um lugar ou um grupo (in the world, in the team); of + um período de tempo (of the week, of my "
                    "life).",
            "examples": ["This task is easier than that one. (Esta tarefa é mais fácil do que aquela.)",
                         "It is the most important meeting of the week. (É a reunião mais importante da semana.)"],
            "portuguese": "Em português usamos mais para quase tudo (mais fácil, o mais bonito). O inglês só usa more "
                          "com os adjetivos longos: easier, e não more easy. E o mais bonito do mundo fica the most "
                          "beautiful in the world: in, e não of, antes de um lugar.",
            "mistake": "This task is more easy than that. → This task is easier than that. · The more beautiful city "
                       "of the world. → The most beautiful city in the world.",
        },
    },
    "adjective_position": {
        "en": {
            "what": "In English the adjective comes before the noun: a red car, a new laptop.",
            "when": "Adjective + noun: a big meeting room, an important email. After be, the adjective stands alone: "
                    "The car is red. The adjective never takes -s: red cars, not reds cars.",
            "examples": ["I have a red car.",
                         "We need a new laptop for the team."],
            "portuguese": "Portuguese usually puts the adjective after the noun (um carro vermelho), and the "
                          "adjective agrees with the noun (carros vermelhos). English puts it before, and it never "
                          "changes: a red car, red cars.",
            "mistake": "I have a car red. → I have a red car.",
        },
        "pt": {
            "what": "Em inglês o adjetivo vem antes do nome: a red car, a new laptop.",
            "when": "Adjetivo + nome: a big meeting room, an important email. Depois de be, o adjetivo fica sozinho: "
                    "The car is red. O adjetivo nunca leva -s: red cars, e não reds cars.",
            "examples": ["I have a red car. (Tenho um carro vermelho.)",
                         "We need a new laptop for the team. (Precisamos de um portátil novo para a equipa.)"],
            "portuguese": "Em português o adjetivo vem normalmente depois do nome (um carro vermelho), e concorda com "
                          "ele (carros vermelhos). Em inglês vem antes, e nunca muda: a red car, red cars.",
            "mistake": "I have a car red. → I have a red car.",
        },
    },
    "adverb_position": {
        "en": {
            "what": "Adverbs of frequency (always, usually, often, sometimes, never) go before the main verb, but "
                    "after be.",
            "when": "Before the main verb: I always go, she never drinks coffee. After be: He is always late. With a "
                    "helper verb, between the helper and the main verb: I have never seen it. Sometimes can also "
                    "start the sentence.",
            "examples": ["I always go to the gym on Mondays.",
                         "She is often late for meetings."],
            "portuguese": "Portuguese usually puts the adverb after the verb (vou sempre ao ginásio). English puts it "
                          "before the main verb: I always go to the gym. With be it comes after, as in Portuguese: "
                          "Ele está sempre atrasado → He is always late.",
            "mistake": "I go always to the gym. → I always go to the gym.",
        },
        "pt": {
            "what": "Os advérbios de frequência (always, usually, often, sometimes, never) vêm antes do verbo "
                    "principal, mas depois de be.",
            "when": "Antes do verbo principal: I always go, she never drinks coffee. Depois de be: He is always late. "
                    "Com um verbo auxiliar, entre o auxiliar e o verbo principal: I have never seen it. Sometimes "
                    "também pode começar a frase.",
            "examples": ["I always go to the gym on Mondays. (Vou sempre ao ginásio às segundas.)",
                         "She is often late for meetings. (Ela chega muitas vezes atrasada às reuniões.)"],
            "portuguese": "Em português o advérbio vem normalmente depois do verbo (vou sempre ao ginásio). Em inglês "
                          "vem antes do verbo principal: I always go to the gym. Com be vem depois, como em "
                          "português: Ele está sempre atrasado → He is always late.",
            "mistake": "I go always to the gym. → I always go to the gym.",
        },
    },
    "spelling": {
        "en": {
            "what": "A spelling slip is a wrong or missing letter in a word you know.",
            "when": "Check the endings that change a word: -ed (finished), -ing (writing: the e goes), -ies "
                    "(studies), double letters (stopped, running, beginning), and silent letters (know, Wednesday, "
                    "which).",
            "examples": ["I have finished the report.",
                         "She is writing the summary."],
            "portuguese": "Portuguese spelling follows the sound closely; English spelling often does not (know, "
                          "Wednesday). Words that look like Portuguese often have different letters: different "
                          "(diferente), necessary (necessário), recommend (recomendar).",
            "mistake": "I have finised the report. → I have finished the report.",
        },
        "pt": {
            "what": "Um erro de ortografia é uma letra errada ou que falta numa palavra que conheces.",
            "when": "Atenção às terminações que mudam uma palavra: -ed (finished), -ing (writing: o e desaparece), "
                    "-ies (studies), letras dobradas (stopped, running, beginning), e letras que não se leem (know, "
                    "Wednesday, which).",
            "examples": ["I have finished the report. (Acabei o relatório.)",
                         "She is writing the summary. (Ela está a escrever o resumo.)"],
            "portuguese": "A ortografia portuguesa segue muito o som; a inglesa muitas vezes não (know, Wednesday). "
                          "Palavras parecidas com o português têm muitas vezes letras diferentes: different "
                          "(diferente), necessary (necessário), recommend (recomendar).",
            "mistake": "I have finised the report. → I have finished the report.",
        },
    },
    "capitalization": {
        "en": {
            "what": "Some words always start with a capital letter, wherever they are in the sentence.",
            "when": "The first word of a sentence, the pronoun I, names of people and places, days (Monday), months "
                    "(May), languages (English) and nationalities (Portuguese).",
            "examples": ["On Monday I speak English with my team.",
                         "My colleague is Portuguese."],
            "portuguese": "In Portuguese, days, months, languages and nationalities have a small letter "
                          "(segunda-feira, maio, inglês, português). In English they always have a capital letter: "
                          "Monday, May, English, Portuguese. And I is always a capital letter, even in the middle of "
                          "a sentence.",
            "mistake": "on monday i speak english. → On Monday I speak English.",
        },
        "pt": {
            "what": "Algumas palavras começam sempre com letra maiúscula, em qualquer lugar da frase.",
            "when": "A primeira palavra da frase, o pronome I, os nomes de pessoas e de lugares, os dias (Monday), os "
                    "meses (May), as línguas (English) e as nacionalidades (Portuguese).",
            "examples": ["On Monday I speak English with my team. (À segunda falo inglês com a minha equipa.)",
                         "My colleague is Portuguese. (O meu colega é português.)"],
            "portuguese": "Em português, os dias, os meses, as línguas e as nacionalidades escrevem-se com letra "
                          "minúscula (segunda-feira, maio, inglês, português). Em inglês têm sempre maiúscula: "
                          "Monday, May, English, Portuguese. E I é sempre maiúsculo, mesmo a meio da frase.",
            "mistake": "on monday i speak english. → On Monday I speak English.",
        },
    },
    # ---------- batch 3 (B1), reviewed 2026-12-04 ----------
    "past_continuous": {
        "en": {
            "what": "The past continuous (was / were + verb-ing) talks about an action in progress at a moment in the "
                    "past.",
            "when": "For the longer, background action when a shorter action happened: I was cooking when you called "
                    "(the short action is past simple). For what was happening at a time: At 9 I was driving to work. "
                    "Often with while: while I was working. Verbs like know and want stay in the past simple: I knew, "
                    "not I was knowing.",
            "examples": ["I was writing the report when the power went off.",
                         "At nine o'clock we were still waiting for the client."],
            "portuguese": "It often translates estava a + infinitivo (estava a escrever), and for an action in "
                          "progress they usually match. Portuguese can also use the pretérito imperfeito here "
                          "(escrevia quando a luz foi abaixo), but the imperfeito is not the same as the past "
                          "continuous: it is also used for past habits (Quando era pequena, ia à praia todos os "
                          "dias), and there English uses the past simple or used to, never the past continuous.",
            "mistake": "I watched TV when she called. → I was watching TV when she called.",
        },
        "pt": {
            "what": "O past continuous (was / were + verbo-ing) fala de uma ação que estava a decorrer num momento do "
                    "passado.",
            "when": "Para a ação mais longa, de fundo, quando aconteceu uma ação mais curta: I was cooking when you "
                    "called (a ação curta vai no past simple). Para o que estava a acontecer a uma certa hora: At 9 I "
                    "was driving to work. Muitas vezes com while: while I was working. Verbos como know e want ficam "
                    "no past simple: I knew, e não I was knowing.",
            "examples": ["I was writing the report when the power went off. (Estava a escrever o relatório quando a "
                         "luz foi abaixo.)",
                         "At nine o'clock we were still waiting for the client. (Às nove ainda estávamos à espera do "
                         "cliente.)"],
            "portuguese": "Muitas vezes traduz estava a + infinitivo (estava a escrever), e para uma ação a decorrer "
                          "normalmente coincidem. O português também pode usar o pretérito imperfeito (escrevia "
                          "quando a luz foi abaixo), mas o imperfeito não é o mesmo que o past continuous: também "
                          "serve para hábitos do passado (Quando era pequena, ia à praia todos os dias), e aí o "
                          "inglês usa o past simple ou used to, nunca o past continuous.",
            "mistake": "I watched TV when she called. → I was watching TV when she called.",
        },
    },
    "present_perfect": {
        "en": {
            "what": "The present perfect (have / has + past participle) talks about a past action that is connected "
                    "to now: its result matters now, or the time is not finished.",
            "when": "With ever, never, already, yet, just, and with today, this week, this year (the time is not "
                    "finished). Also when no time is said. Never with a finished time (yesterday, last week, in 2020, "
                    "two days ago): there, use the past simple.",
            "examples": ["I have already sent the file.",
                         "Have you ever been to London?"],
            "portuguese": "The pretérito perfeito composto (tenho trabalhado) looks like the present perfect, but it "
                          "is not the same: it means a repeated or continuing action up to now (Tenho trabalhado "
                          "muito → I have been working a lot). For one finished action, Portuguese uses the pretérito "
                          "perfeito simples (Já enviei o ficheiro), where English often needs the present perfect (I "
                          "have already sent the file). In English the time decides: finished time → past simple; "
                          "connected to now → present perfect.",
            "mistake": "I have seen him yesterday. → I saw him yesterday.",
        },
        "pt": {
            "what": "O present perfect (have / has + particípio passado) fala de uma ação passada que está ligada ao "
                    "agora: o resultado conta agora, ou o tempo ainda não terminou.",
            "when": "Com ever, never, already, yet, just, e com today, this week, this year (o tempo ainda não "
                    "terminou). Também quando não se diz o tempo. Nunca com um tempo terminado (yesterday, last week, "
                    "in 2020, two days ago): aí usa-se o past simple.",
            "examples": ["I have already sent the file. (Já enviei o ficheiro.)",
                         "Have you ever been to London? (Já alguma vez foste a Londres?)"],
            "portuguese": "O pretérito perfeito composto (tenho trabalhado) parece-se com o present perfect, mas não "
                          "é a mesma coisa: quer dizer uma ação repetida ou que continua até agora (Tenho trabalhado "
                          "muito → I have been working a lot). Para uma ação única e terminada, o português usa o "
                          "pretérito perfeito simples (Já enviei o ficheiro), onde o inglês muitas vezes precisa do "
                          "present perfect (I have already sent the file). Em inglês é o tempo que decide: tempo "
                          "terminado → past simple; ligado ao agora → present perfect.",
            "mistake": "I have seen him yesterday. → I saw him yesterday.",
        },
    },
    "present_perfect_for_since": {
        "en": {
            "what": "The present perfect (have + past participle, or have been + verb-ing) with for or since talks "
                    "about something that started in the past and is still true now.",
            "when": "for + a length of time (for three years, for two hours). since + the moment it started (since "
                    "2020, since Monday, since I was a child). The question is How long have you...? Use have been + "
                    "-ing for an activity (I have been working), and have + participle for a state (I have known her).",
            "examples": ["I have lived in Lisbon since 2020.",
                         "We have been working on this model for two months."],
            "portuguese": "Portuguese uses the presente with há and desde (Vivo em Lisboa desde 2020. Trabalho aqui "
                          "há três anos). English cannot use the present here: the action started in the past, so it "
                          "needs the present perfect. Careful: há três anos here is for three years, not three years "
                          "ago (ago is for a finished action: I moved here three years ago).",
            "mistake": "I live here since 2020. → I have lived here since 2020.",
        },
        "pt": {
            "what": "O present perfect (have + particípio passado, ou have been + verbo-ing) com for ou since fala de "
                    "uma coisa que começou no passado e ainda é verdade agora.",
            "when": "for + uma duração (for three years, for two hours). since + o momento em que começou (since "
                    "2020, since Monday, since I was a child). A pergunta é How long have you...? Usa-se have been + "
                    "-ing para uma atividade (I have been working), e have + particípio para um estado (I have known "
                    "her).",
            "examples": ["I have lived in Lisbon since 2020. (Vivo em Lisboa desde 2020.)",
                         "We have been working on this model for two months. (Estamos a trabalhar neste modelo há "
                         "dois meses.)"],
            "portuguese": "O português usa o presente com há e desde (Vivo em Lisboa desde 2020. Trabalho aqui há "
                          "três anos). O inglês não pode usar o presente aqui: a ação começou no passado, por isso "
                          "precisa do present perfect. Cuidado: aqui há três anos é for three years, e não three "
                          "years ago (ago é para uma ação terminada: I moved here three years ago — mudei-me para cá "
                          "há três anos).",
            "mistake": "I live here since 2020. → I have lived here since 2020.",
        },
    },
    "future_forms": {
        "en": {
            "what": "English has several ways to talk about the future. The choice depends on how and when you "
                    "decided.",
            "when": "will: a decision at the moment you speak, an offer or a promise, a prediction (I'll help you. It "
                    "will be hard). going to: a plan you decided before (I'm going to change jobs), or a prediction "
                    "from what you see now (Look at those clouds: it's going to rain). Present continuous: an "
                    "arrangement with a time, often with other people (I'm meeting Ana at 6). Present simple: only "
                    "for timetables (The train leaves at 8).",
            "examples": ["I'm going to start a new course in January.",
                         "We're having dinner with the client on Friday."],
            "portuguese": "Portuguese often uses the presente for the future (Amanhã vou ao dentista. Amanhã janto "
                          "com a Ana). English uses the present simple for the future only for timetables: a personal "
                          "plan needs going to or the present continuous. Ir + infinitivo (vou mudar) looks like "
                          "going to and often matches. The futuro simples (farei) is not the same as will: in "
                          "Portugal it is not used much in everyday speech, while will is very common.",
            "mistake": "Tomorrow I go to the dentist at 10. → Tomorrow I am going to the dentist at 10.",
        },
        "pt": {
            "what": "O inglês tem várias formas de falar do futuro. A escolha depende de como e quando decidiste.",
            "when": "will: uma decisão no momento em que falas, uma oferta ou uma promessa, uma previsão (I'll help "
                    "you. It will be hard). going to: um plano que decidiste antes (I'm going to change jobs), ou uma "
                    "previsão a partir do que vês agora (Look at those clouds: it's going to rain). Present "
                    "continuous: um compromisso marcado, muitas vezes com outras pessoas (I'm meeting Ana at 6). "
                    "Present simple: só para horários (The train leaves at 8).",
            "examples": ["I'm going to start a new course in January. (Vou começar um curso novo em janeiro.)",
                         "We're having dinner with the client on Friday. (Na sexta jantamos com o cliente.)"],
            "portuguese": "O português usa muitas vezes o presente para o futuro (Amanhã vou ao dentista. Amanhã "
                          "janto com a Ana). O inglês só usa o present simple para o futuro nos horários: um plano "
                          "pessoal precisa de going to ou do present continuous. Ir + infinitivo (vou mudar) "
                          "parece-se com going to e muitas vezes coincide. O futuro simples (farei) não é o mesmo que "
                          "will: em Portugal não se usa muito na fala do dia a dia, e will é muito comum.",
            "mistake": "Tomorrow I go to the dentist at 10. → Tomorrow I am going to the dentist at 10.",
        },
    },
    "used_to": {
        "en": {
            "what": "used to + base verb is a past habit or state that is not true now. be used to + verb-ing (or a "
                    "noun) means that something is normal for you, not strange or difficult. get used to + verb-ing "
                    "means to become used to it.",
            "when": "used to only for the past (I used to smoke = I don't now). Negative and question: didn't use to, "
                    "Did you use to...? be used to and get used to work at any time: I am used to working late. You "
                    "will get used to it.",
            "examples": ["I used to live in Porto.",
                         "After a year, I am used to working from home."],
            "portuguese": "used to often translates costumava (Costumava viver no Porto) or the pretérito imperfeito "
                          "(Vivia no Porto). But costumar in the present (Costumo acordar cedo) is not used to: "
                          "English uses the present simple with usually (I usually wake up early). be used to "
                          "translates estar habituado a: Portuguese uses the infinitive after a (habituado a "
                          "acordar), but English needs -ing (used to waking up), because to is a preposition here.",
            "mistake": "I am used to wake up early. → I am used to waking up early. · I use to wake up early. → I "
                       "usually wake up early.",
        },
        "pt": {
            "what": "used to + verbo na forma base é um hábito ou um estado do passado que já não é verdade. be used "
                    "to + verbo-ing (ou um nome) quer dizer que uma coisa é normal para ti, não é estranha nem "
                    "difícil. get used to + verbo-ing quer dizer habituar-se.",
            "when": "used to só para o passado (I used to smoke = já não fumo). Negativa e pergunta: didn't use to, "
                    "Did you use to...? be used to e get used to funcionam em qualquer tempo: I am used to working "
                    "late. You will get used to it.",
            "examples": ["I used to live in Porto. (Eu vivia no Porto. / Costumava viver no Porto.)",
                         "After a year, I am used to working from home. (Depois de um ano, já me habituei a "
                         "trabalhar a partir de casa.)"],
            "portuguese": "used to traduz muitas vezes costumava (Costumava viver no Porto) ou o pretérito imperfeito "
                          "(Vivia no Porto). Mas costumar no presente (Costumo acordar cedo) não é used to: o inglês "
                          "usa o present simple com usually (I usually wake up early). be used to traduz estar "
                          "habituado a: o português usa o infinitivo depois de a (habituado a acordar), mas o inglês "
                          "precisa de -ing (used to waking up), porque aqui to é uma preposição.",
            "mistake": "I am used to wake up early. → I am used to waking up early. · I use to wake up early. → I "
                       "usually wake up early.",
        },
    },
    "gerund_infinitive": {
        "en": {
            "what": "When one verb follows another, the second one takes -ing (the gerund) or to + base verb (the "
                    "infinitive). The first word decides which.",
            "when": "-ing after enjoy, finish, avoid, mind, suggest, keep, and always after a preposition (interested "
                    "in learning, before leaving, thank you for coming). to + verb after want, need, decide, hope, "
                    "plan, would like, and after an adjective (It is possible to create, It is easy to use). -ing can "
                    "also be the subject: Swimming is good for you.",
            "examples": ["I enjoy reading on the train.",
                         "We decided to change the model."],
            "portuguese": "Portuguese uses the infinitive in all these places (Gosto de ler. Decidimos mudar. Antes "
                          "de sair. É possível criar uma app). English must choose: after a preposition it is always "
                          "-ing (before leaving), where Portuguese has the infinitive (antes de sair). After an "
                          "adjective English needs to: It is possible to create, not It is possible create.",
            "mistake": "I enjoy to read. → I enjoy reading. · Is it possible create an app? → Is it possible to "
                       "create an app?",
        },
        "pt": {
            "what": "Quando um verbo vem a seguir a outro, o segundo leva -ing (o gerund) ou to + verbo na forma base "
                    "(o infinitive). É a primeira palavra que decide.",
            "when": "-ing depois de enjoy, finish, avoid, mind, suggest, keep, e sempre depois de uma preposição "
                    "(interested in learning, before leaving, thank you for coming). to + verbo depois de want, need, "
                    "decide, hope, plan, would like, e depois de um adjetivo (It is possible to create, It is easy to "
                    "use). O -ing também pode ser o sujeito: Swimming is good for you.",
            "examples": ["I enjoy reading on the train. (Gosto de ler no comboio.)",
                         "We decided to change the model. (Decidimos mudar o modelo.)"],
            "portuguese": "O português usa o infinitivo em todos estes casos (Gosto de ler. Decidimos mudar. Antes de "
                          "sair. É possível criar uma app). O inglês tem de escolher: depois de uma preposição é "
                          "sempre -ing (before leaving), onde o português tem o infinitivo (antes de sair). Depois de "
                          "um adjetivo, o inglês precisa de to: It is possible to create, e não It is possible create.",
            "mistake": "I enjoy to read. → I enjoy reading. · Is it possible create an app? → Is it possible to "
                       "create an app?",
        },
    },
    "modals_obligation": {
        "en": {
            "what": "must and have to say that something is necessary. mustn't says that something is not allowed. "
                    "don't have to says that something is not necessary.",
            "when": "have to for rules and obligations from outside (I have to wear a badge at work). must for an "
                    "obligation the speaker feels, and in written rules (I must call my mother. Visitors must sign "
                    "in). must has no past: use had to (Yesterday I had to work late). mustn't = it is forbidden; "
                    "don't have to = you can, but it is not necessary.",
            "examples": ["You don't have to come; the meeting is optional.",
                         "You mustn't share your password."],
            "portuguese": "ter de and dever cover must and have to. The trap is the negative: não tens de vir means "
                          "it is not necessary (You don't have to come), and não podes means it is not allowed (You "
                          "mustn't / You can't). mustn't is not the same as não tens de.",
            "mistake": "You mustn't come, it is optional. → You don't have to come, it is optional. · Yesterday I "
                       "must work late. → Yesterday I had to work late.",
        },
        "pt": {
            "what": "must e have to dizem que uma coisa é necessária. mustn't diz que uma coisa não é permitida. "
                    "don't have to diz que uma coisa não é necessária.",
            "when": "have to para regras e obrigações que vêm de fora (I have to wear a badge at work). must para uma "
                    "obrigação que quem fala sente, e em regras escritas (I must call my mother. Visitors must sign "
                    "in). must não tem passado: usa-se had to (Yesterday I had to work late). mustn't = é proibido; "
                    "don't have to = podes, mas não é necessário.",
            "examples": ["You don't have to come; the meeting is optional. (Não tens de vir; a reunião é opcional.)",
                         "You mustn't share your password. (Não podes partilhar a tua palavra-passe.)"],
            "portuguese": "ter de e dever cobrem must e have to. A armadilha é a negativa: não tens de vir quer dizer "
                          "que não é necessário (You don't have to come), e não podes quer dizer que não é permitido "
                          "(You mustn't / You can't). mustn't não é o mesmo que não tens de.",
            "mistake": "You mustn't come, it is optional. → You don't have to come, it is optional. · Yesterday I "
                       "must work late. → Yesterday I had to work late.",
        },
    },
    "conditional_first": {
        "en": {
            "what": "Zero conditional: if + present, present — something that is always true. First conditional: if + "
                    "present, will + verb — a real possibility in the future.",
            "when": "Zero for facts and habits (If you heat ice, it melts. If I'm tired, I go to bed early). First "
                    "for a real future situation (If it rains tomorrow, we will stay at home). After if, when, as "
                    "soon as, before and until, never will: use the present, even for the future (When you arrive, "
                    "call me).",
            "examples": ["If you press this button, the machine stops.",
                         "If the client agrees, we will start on Monday."],
            "portuguese": "For the future, Portuguese uses the futuro do conjuntivo after se and quando (Se chover "
                          "amanhã, ficamos em casa. Quando chegares, liga-me). English has no such form: it uses the "
                          "present simple (If it rains, When you arrive). will goes only in the other part of the "
                          "sentence.",
            "mistake": "If it will rain, I stay home. → If it rains, I will stay home.",
        },
        "pt": {
            "what": "Zero conditional: if + presente, presente — uma coisa que é sempre verdade. First conditional: "
                    "if + presente, will + verbo — uma possibilidade real no futuro.",
            "when": "Zero para factos e hábitos (If you heat ice, it melts. If I'm tired, I go to bed early). First "
                    "para uma situação real no futuro (If it rains tomorrow, we will stay at home). Depois de if, "
                    "when, as soon as, before e until, nunca will: usa-se o presente, mesmo para o futuro (When you "
                    "arrive, call me).",
            "examples": ["If you press this button, the machine stops. (Se carregares neste botão, a máquina para.)",
                         "If the client agrees, we will start on Monday. (Se o cliente concordar, começamos na "
                         "segunda.)"],
            "portuguese": "Para o futuro, o português usa o futuro do conjuntivo depois de se e quando (Se chover "
                          "amanhã, ficamos em casa. Quando chegares, liga-me). O inglês não tem esta forma: usa o "
                          "present simple (If it rains, When you arrive). O will vai só na outra parte da frase.",
            "mistake": "If it will rain, I stay home. → If it rains, I will stay home.",
        },
    },
    "conditional_second": {
        "en": {
            "what": "if + past simple, would + base verb: an imaginary or unlikely situation, now or in the future.",
            "when": "For something that is not true now (If I had more time, I would learn Japanese), or that is "
                    "unlikely (If I won the lottery, I would stop working). With be, were is correct for every "
                    "person: If I were you, I would ask. Never would in the if part. In everyday speech you will also "
                    "hear If I was you; If I were you is always correct.",
            "examples": ["If I had more time, I would learn to play the piano.",
                         "If I were you, I would talk to the manager."],
            "portuguese": "Portuguese uses the pretérito imperfeito do conjuntivo after se (Se eu tivesse dinheiro, "
                          "viajava / viajaria). English uses the past simple after if (If I had money). It looks like "
                          "a past tense, but the meaning is present or future: the past form shows that the situation "
                          "is imaginary.",
            "mistake": "If I would have money, I would travel. → If I had money, I would travel.",
        },
        "pt": {
            "what": "if + past simple, would + verbo na forma base: uma situação imaginária ou pouco provável, agora "
                    "ou no futuro.",
            "when": "Para uma coisa que não é verdade agora (If I had more time, I would learn Japanese), ou que é "
                    "pouco provável (If I won the lottery, I would stop working). Com be, were está correto para "
                    "todas as pessoas: If I were you, I would ask. Nunca would na parte do if. Na fala do dia a dia "
                    "também vais ouvir If I was you; If I were you está sempre correto.",
            "examples": ["If I had more time, I would learn to play the piano. (Se tivesse mais tempo, aprendia a "
                         "tocar piano.)",
                         "If I were you, I would talk to the manager. (Se fosse a ti, falava com o chefe.)"],
            "portuguese": "O português usa o pretérito imperfeito do conjuntivo depois de se (Se eu tivesse dinheiro, "
                          "viajava / viajaria). O inglês usa o past simple depois de if (If I had money). Parece um "
                          "tempo do passado, mas o sentido é presente ou futuro: a forma do passado mostra que a "
                          "situação é imaginária.",
            "mistake": "If I would have money, I would travel. → If I had money, I would travel.",
        },
    },
    "passive_voice": {
        "en": {
            "what": "The passive is be + past participle. It puts first the thing that receives the action, when who "
                    "does it is not important or not known.",
            "when": "Present: is / are + participle (The reports are checked every week). Past: was / were + "
                    "participle (The app was released in 2024). To say who did it, use by (by Ana). Irregular verbs "
                    "use their past participle: written, made, sent, built.",
            "examples": ["The data is updated every night.",
                         "The report was written by Ana."],
            "portuguese": "Portuguese has a passive with ser too (O relatório foi escrito pela Ana), so the idea is "
                          "the same. But Portuguese often uses se instead (Aqui fala-se inglês. Os dados atualizam-se "
                          "todas as noites), and English has no se for this: it uses the passive (English is spoken "
                          "here. The data is updated every night). Without be, the sentence is wrong.",
            "mistake": "The report wrote by Ana yesterday. → The report was written by Ana yesterday.",
        },
        "pt": {
            "what": "A passiva é be + particípio passado. Põe em primeiro lugar a coisa que recebe a ação, quando "
                    "quem a faz não é importante ou não se sabe.",
            "when": "Presente: is / are + particípio (The reports are checked every week). Passado: was / were + "
                    "particípio (The app was released in 2024). Para dizer quem fez, usa-se by (by Ana). Os verbos "
                    "irregulares usam o seu particípio passado: written, made, sent, built.",
            "examples": ["The data is updated every night. (Os dados são atualizados todas as noites.)",
                         "The report was written by Ana. (O relatório foi escrito pela Ana.)"],
            "portuguese": "O português também tem uma passiva com ser (O relatório foi escrito pela Ana), por isso a "
                          "ideia é a mesma. Mas o português usa muitas vezes o se (Aqui fala-se inglês. Os dados "
                          "atualizam-se todas as noites), e o inglês não tem se para isto: usa a passiva (English is "
                          "spoken here. The data is updated every night). Sem be, a frase está errada.",
            "mistake": "The report wrote by Ana yesterday. → The report was written by Ana yesterday.",
        },
    },
    # ---------- batch 4 (B1), reviewed 2026-12-04 ----------
    "articles_no_article": {
        "en": {
            "what": "English uses no article (no the) for general ideas, before my / your / his..., and with most "
                    "names of people, cities, countries, companies and products.",
            "when": "General ideas, with uncountable or plural nouns: Life is short. Data is important. I like dogs. "
                    "With possessives: my brother, never the my brother. With names: Ana, Lisbon, Portugal, Google, "
                    "Claude Pro. But use the for one specific thing (The life of a nurse is hard), and with a few "
                    "countries: the UK, the USA, the Netherlands.",
            "examples": ["Life is short.",
                         "I spoke with Ana and my brother yesterday."],
            "portuguese": "Portuguese uses the definite article in many of these places: A vida é curta. O meu irmão. "
                          "Falei com a Ana. Adoro a França. English drops it: Life is short, my brother, I spoke with "
                          "Ana, I love France. A general idea in Portuguese often has o / a / os / as; in English it "
                          "has nothing.",
            "mistake": "The life is hard. → Life is hard. · I spoke with the my brother. → I spoke with my brother.",
        },
        "pt": {
            "what": "O inglês não usa artigo (não usa the) para ideias gerais, antes de my / your / his..., e com a "
                    "maior parte dos nomes de pessoas, cidades, países, empresas e produtos.",
            "when": "Ideias gerais, com nomes incontáveis ou no plural: Life is short. Data is important. I like "
                    "dogs. Com possessivos: my brother, nunca the my brother. Com nomes: Ana, Lisbon, Portugal, "
                    "Google, Claude Pro. Mas usa-se the para uma coisa concreta (The life of a nurse is hard), e com "
                    "alguns países: the UK, the USA, the Netherlands.",
            "examples": ["Life is short. (A vida é curta.)",
                         "I spoke with Ana and my brother yesterday. (Ontem falei com a Ana e com o meu irmão.)"],
            "portuguese": "O português usa o artigo definido em muitos destes casos: A vida é curta. O meu irmão. "
                          "Falei com a Ana. Adoro a França. O inglês tira-o: Life is short, my brother, I spoke with "
                          "Ana, I love France. Uma ideia geral em português tem muitas vezes o / a / os / as; em "
                          "inglês não tem nada.",
            "mistake": "The life is hard. → Life is hard. · I spoke with the my brother. → I spoke with my brother.",
        },
    },
    "dependent_prepositions": {
        "en": {
            "what": "Many verbs and adjectives are followed by one fixed preposition. The preposition is learned "
                    "together with the word.",
            "when": "Common ones: depend on, listen to, wait for, look for, agree with, think about, pay for, "
                    "interested in, good at, afraid of, married to, different from. Some verbs take no preposition in "
                    "English but take one in Portuguese, and the other way round: discuss the plan, not discuss about "
                    "the plan (think of falar sobre), enter the room (entrar na sala).",
            "examples": ["It depends on the data.",
                         "She is very good at statistics."],
            "portuguese": "Portuguese also has fixed prepositions, but they are often different: depender de → depend "
                          "on, ser bom a → be good at, casado com → married to. And some Portuguese verbs have no "
                          "preposition where English needs one: ouvir música → listen to music, esperar o autocarro → "
                          "wait for the bus, procurar as chaves → look for the keys.",
            "mistake": "It depends of you. → It depends on you. · I am waiting the bus. → I am waiting for the bus.",
        },
        "pt": {
            "what": "Muitos verbos e adjetivos são seguidos de uma preposição fixa. A preposição aprende-se junto com "
                    "a palavra.",
            "when": "Alguns comuns: depend on, listen to, wait for, look for, agree with, think about, pay for, "
                    "interested in, good at, afraid of, married to, different from. Alguns verbos não têm preposição "
                    "em inglês mas têm em português, e vice-versa: discuss the plan, e não discuss about the plan "
                    "(pensa em falar sobre), enter the room (entrar na sala).",
            "examples": ["It depends on the data. (Depende dos dados.)",
                         "She is very good at statistics. (Ela é muito boa a estatística.)"],
            "portuguese": "O português também tem preposições fixas, mas muitas vezes são diferentes: depender de → "
                          "depend on, ser bom a → be good at, casado com → married to. E alguns verbos portugueses "
                          "não têm preposição onde o inglês precisa de uma: ouvir música → listen to music, esperar o "
                          "autocarro → wait for the bus, procurar as chaves → look for the keys.",
            "mistake": "It depends of you. → It depends on you. · I am waiting the bus. → I am waiting for the bus.",
        },
    },
    "relative_pronouns": {
        "en": {
            "what": "who, which, that and whose join a second part to a noun, to say which one you mean or to add "
                    "information about it.",
            "when": "who for people · which for things and animals · that for people or things, to say which one you "
                    "mean · whose for possession (the client whose order was late). Extra information between commas "
                    "uses who or which, never that: My laptop, which is old, still works. When the pronoun is the "
                    "object, it can be left out: the file (that) you sent.",
            "examples": ["The analyst who built the model has left.",
                         "The file that you sent me is empty."],
            "portuguese": "Portuguese uses que for people and things (o homem que ligou, o ficheiro que enviaste). "
                          "English chooses by the noun: who for people, which for things; that works for both only "
                          "when it says which one you mean. cujo translates as whose (o cliente cuja encomenda chegou "
                          "tarde → the client whose order was late).",
            "mistake": "The man which called you. → The man who called you.",
        },
        "pt": {
            "what": "who, which, that e whose juntam uma segunda parte a um nome, para dizer de qual se trata ou para "
                    "acrescentar informação sobre ele.",
            "when": "who para pessoas · which para coisas e animais · that para pessoas ou coisas, para dizer de qual "
                    "se trata · whose para posse (the client whose order was late). Informação extra entre vírgulas "
                    "usa who ou which, nunca that: My laptop, which is old, still works. Quando o pronome é o "
                    "complemento, pode ficar de fora: the file (that) you sent.",
            "examples": ["The analyst who built the model has left. (O analista que fez o modelo já saiu.)",
                         "The file that you sent me is empty. (O ficheiro que me enviaste está vazio.)"],
            "portuguese": "O português usa que para pessoas e coisas (o homem que ligou, o ficheiro que enviaste). O "
                          "inglês escolhe pelo nome: who para pessoas, which para coisas; that serve para os dois só "
                          "quando diz de qual se trata. cujo traduz-se por whose (o cliente cuja encomenda chegou "
                          "tarde → the client whose order was late).",
            "mistake": "The man which called you. → The man who called you.",
        },
    },
    "too_enough": {
        "en": {
            "what": "too means more than is good or possible. enough means as much as is needed. as ... as says that "
                    "two things are equal.",
            "when": "too + adjective (too hot, too late); too much / too many + noun. enough after an adjective (old "
                    "enough, good enough) but before a noun (enough time, enough money). as + adjective + as (as fast "
                    "as); not as ... as for a difference (not as fast as).",
            "examples": ["This laptop is too slow for the model.",
                         "Is the room big enough for twenty people?"],
            "portuguese": "demasiado often translates too, and suficiente / suficientemente translates enough. The "
                          "trap is the order: Portuguese says suficientemente grande, English says big enough. And "
                          "too is not the same as muito: muito quente is very hot (fine), demasiado quente is too hot "
                          "(a problem). tão ... como translates as ... as (tão rápido como → as fast as).",
            "mistake": "I am enough old to decide. → I am old enough to decide.",
        },
        "pt": {
            "what": "too quer dizer mais do que é bom ou possível. enough quer dizer tanto quanto é preciso. as ... "
                    "as diz que duas coisas são iguais.",
            "when": "too + adjetivo (too hot, too late); too much / too many + nome. enough depois de um adjetivo "
                    "(old enough, good enough) mas antes de um nome (enough time, enough money). as + adjetivo + as "
                    "(as fast as); not as ... as para uma diferença (not as fast as).",
            "examples": ["This laptop is too slow for the model. (Este portátil é demasiado lento para o modelo.)",
                         "Is the room big enough for twenty people? (A sala é suficientemente grande para vinte "
                         "pessoas?)"],
            "portuguese": "demasiado traduz muitas vezes too, e suficiente / suficientemente traduz enough. A "
                          "armadilha é a ordem: em português dizemos suficientemente grande, em inglês diz-se big "
                          "enough. E too não é o mesmo que muito: muito quente é very hot (está bem), demasiado "
                          "quente é too hot (é um problema). tão ... como traduz-se por as ... as (tão rápido como → "
                          "as fast as).",
            "mistake": "I am enough old to decide. → I am old enough to decide.",
        },
    },
    "phrasal_verbs_common": {
        "en": {
            "what": "A phrasal verb is a verb + a small word (up, out, in, off, on, after...). Together they have "
                    "their own meaning, often different from the verb alone.",
            "when": "In everyday English they are more common than the formal one-word verb: find out (discover), "
                    "give up (stop trying), look after (take care of), fill in (complete a form), turn on / turn off, "
                    "carry on (continue), set up (prepare, install). The small word cannot be left out: it changes "
                    "the meaning.",
            "examples": ["Please fill in this form.",
                         "I found out that the data was wrong."],
            "portuguese": "Portuguese uses one verb for these (preencher, descobrir, desistir, tomar conta). The "
                          "English one-word verb sometimes exists but sounds formal (discover, continue), or does not "
                          "exist with this meaning. Translating word by word, a Portuguese speaker often drops the "
                          "small word (fill this form) or chooses the formal verb.",
            "mistake": "Please fill this form. → Please fill in this form.",
        },
        "pt": {
            "what": "Um phrasal verb é um verbo + uma palavra pequena (up, out, in, off, on, after...). Juntos têm um "
                    "sentido próprio, muitas vezes diferente do verbo sozinho.",
            "when": "No inglês do dia a dia são mais comuns do que o verbo formal de uma só palavra: find out "
                    "(descobrir), give up (desistir), look after (tomar conta de), fill in (preencher), turn on / "
                    "turn off (ligar / desligar), carry on (continuar), set up (preparar, instalar). A palavra "
                    "pequena não pode ficar de fora: muda o sentido.",
            "examples": ["Please fill in this form. (Preenche este formulário, por favor.)",
                         "I found out that the data was wrong. (Descobri que os dados estavam errados.)"],
            "portuguese": "O português usa um só verbo para estes casos (preencher, descobrir, desistir, tomar "
                          "conta). O verbo inglês de uma só palavra às vezes existe mas soa formal (discover, "
                          "continue), ou não existe com este sentido. Ao traduzir palavra a palavra, muitas vezes "
                          "deixamos cair a palavra pequena (fill this form) ou escolhemos o verbo formal.",
            "mistake": "Please fill this form. → Please fill in this form.",
        },
    },
    "make_do": {
        "en": {
            "what": "fazer is make or do in English. The noun after it decides which one, and many pairs must be "
                    "learned by heart.",
            "when": "make: make a mistake, make a phone call, make plans, make a promise, make progress, make a "
                    "complaint, make noise, make the bed. do: do homework, do the dishes, do the shopping, do "
                    "exercise, do your best, do someone a favour, do research. A general idea, not a perfect rule: "
                    "make often has a result (something new), do is often an activity or a job.",
            "examples": ["I made a mistake in the report.",
                         "Can you do me a favour?"],
            "portuguese": "Portuguese uses fazer for all of these. English splits it in two, so the Portuguese word "
                          "does not help: you must know the noun. And not every fazer is make or do: fazer uma "
                          "pergunta → ask a question, faço 30 anos → I turn 30.",
            "mistake": "I did a mistake. → I made a mistake. · I need to make my homework. → I need to do my homework.",
        },
        "pt": {
            "what": "fazer é make ou do em inglês. É o nome que vem a seguir que decide, e muitos pares têm de se "
                    "aprender de cor.",
            "when": "make: make a mistake, make a phone call, make plans, make a promise, make progress, make a "
                    "complaint, make noise, make the bed. do: do homework, do the dishes, do the shopping, do "
                    "exercise, do your best, do someone a favour, do research. Uma ideia geral, não uma regra "
                    "perfeita: make tem muitas vezes um resultado (uma coisa nova), do é muitas vezes uma atividade "
                    "ou uma tarefa.",
            "examples": ["I made a mistake in the report. (Fiz um erro no relatório.)",
                         "Can you do me a favour? (Podes fazer-me um favor?)"],
            "portuguese": "O português usa fazer para todos estes casos. O inglês divide-o em dois, por isso a "
                          "palavra portuguesa não ajuda: é preciso conhecer o nome. E nem todo o fazer é make ou do: "
                          "fazer uma pergunta → ask a question, faço 30 anos → I turn 30.",
            "mistake": "I did a mistake. → I made a mistake. · I need to make my homework. → I need to do my homework.",
        },
    },
    "word_choice": {
        "en": {
            "what": "One Portuguese word can have two English translations with different meanings. The situation "
                    "decides the English word, not the Portuguese one.",
            "when": "Common pairs: perder → miss (a bus, a meeting, a chance) / lose (your keys) · lembrar → remember "
                    "(you) / remind (you make another person remember) · emprestar → lend (you give) / borrow (you "
                    "take) · conhecer → meet (the first time) / know. Ask yourself: who does what, and is it the "
                    "first time?",
            "examples": ["I missed the train this morning.",
                         "Can you lend me your charger?"],
            "portuguese": "In Portuguese one word covers both meanings (perdi o comboio, perdi as chaves). In English "
                          "the two words are not synonyms, and the wrong one changes the meaning: I lost the train "
                          "sounds as if the train has disappeared.",
            "mistake": "I lost the bus. → I missed the bus. · Can you borrow me your pen? → Can you lend me your pen?",
        },
        "pt": {
            "what": "Uma palavra portuguesa pode ter duas traduções em inglês com sentidos diferentes. É a situação "
                    "que decide a palavra inglesa, não a palavra portuguesa.",
            "when": "Pares comuns: perder → miss (um autocarro, uma reunião, uma oportunidade) / lose (as chaves) · "
                    "lembrar → remember (tu) / remind (fazes outra pessoa lembrar-se) · emprestar → lend (tu dás) / "
                    "borrow (tu recebes) · conhecer → meet (a primeira vez) / know. Pergunta a ti mesma ou a ti "
                    "mesmo: quem faz o quê, e é a primeira vez?",
            "examples": ["I missed the train this morning. (Perdi o comboio hoje de manhã.)",
                         "Can you lend me your charger? (Podes emprestar-me o teu carregador?)"],
            "portuguese": "Em português uma palavra cobre os dois sentidos (perdi o comboio, perdi as chaves). Em "
                          "inglês as duas palavras não são sinónimos, e a errada muda o sentido: I lost the train soa "
                          "como se o comboio tivesse desaparecido.",
            "mistake": "I lost the bus. → I missed the bus. · Can you borrow me your pen? → Can you lend me your pen?",
        },
    },
    "false_friends": {
        "en": {
            "what": "False friends are English words that look like Portuguese words but mean something different.",
            "when": "Common ones: actually = na verdade (atualmente is currently) · pretend = fingir (pretender is "
                    "intend) · assist = ajudar (assistir a is attend, or watch) · push = empurrar (puxar is pull). "
                    "When an English word looks very like a Portuguese one, check its meaning before you use it.",
            "examples": ["Currently, I work as a data scientist.",
                         "I attended a conference last week."],
            "portuguese": "The two words look alike, so the Portuguese meaning comes to mind first. But the meanings "
                          "are not the same, and the sentence says something else: Actually I live in Lisbon means "
                          "\"in fact\", not \"at the moment\".",
            "mistake": "Actually I live in Lisbon (= atualmente). → Currently I live in Lisbon. · I assisted a "
                       "meeting. → I attended a meeting.",
        },
        "pt": {
            "what": "Os falsos amigos são palavras inglesas parecidas com palavras portuguesas, mas que querem dizer "
                    "outra coisa.",
            "when": "Alguns comuns: actually = na verdade (atualmente é currently) · pretend = fingir (pretender é "
                    "intend) · assist = ajudar (assistir a é attend, ou watch) · push = empurrar (puxar é pull). "
                    "Quando uma palavra inglesa é muito parecida com uma portuguesa, confirma o sentido antes de a "
                    "usar.",
            "examples": ["Currently, I work as a data scientist. (Atualmente, trabalho como cientista de dados.)",
                         "I attended a conference last week. (Na semana passada assisti a uma conferência.)"],
            "portuguese": "As duas palavras são parecidas, por isso o sentido português vem primeiro à cabeça. Mas os "
                          "sentidos não são os mesmos, e a frase diz outra coisa: Actually I live in Lisbon quer "
                          "dizer \"na verdade\", e não \"neste momento\".",
            "mistake": "Actually I live in Lisbon (= atualmente). → Currently I live in Lisbon. · I assisted a "
                       "meeting. → I attended a meeting.",
        },
    },
    # ---------- batch 5 (B2 and C1), reviewed 2026-12-04 ----------
    "past_perfect": {
        "en": {
            "what": "The past perfect (had + past participle) talks about an action that happened before another "
                    "action in the past.",
            "when": "When you tell a story in the past and need to go further back: When I arrived, the meeting had "
                    "already started. Often with already, just, never, by the time, before. When the order is already "
                    "clear (after, then), the past simple is also fine: After I finished, I went home.",
            "examples": ["When I arrived, the meeting had already finished.",
                         "She had never used Python before she started this job."],
            "portuguese": "It often translates tinha + particípio (tinha acabado), and here they usually match. The "
                          "mistake comes from using the past simple for both actions: then the listener cannot see "
                          "which one happened first. English needs had to show it.",
            "mistake": "When I arrived, the meeting already finished. → When I arrived, the meeting had already "
                       "finished.",
        },
        "pt": {
            "what": "O past perfect (had + particípio passado) fala de uma ação que aconteceu antes de outra ação no "
                    "passado.",
            "when": "Quando contas uma história no passado e precisas de recuar mais: When I arrived, the meeting had "
                    "already started. Muitas vezes com already, just, never, by the time, before. Quando a ordem já é "
                    "clara (after, then), o past simple também está bem: After I finished, I went home.",
            "examples": ["When I arrived, the meeting had already finished. (Quando cheguei, a reunião já tinha "
                         "acabado.)",
                         "She had never used Python before she started this job. (Ela nunca tinha usado Python antes "
                         "de começar este trabalho.)"],
            "portuguese": "Muitas vezes traduz tinha + particípio (tinha acabado), e aqui normalmente coincidem. O "
                          "erro vem de usar o past simple nas duas ações: assim quem ouve não percebe qual aconteceu "
                          "primeiro. O inglês precisa de had para o mostrar.",
            "mistake": "When I arrived, the meeting already finished. → When I arrived, the meeting had already "
                       "finished.",
        },
    },
    "reported_speech": {
        "en": {
            "what": "Reported speech tells what someone said without their exact words. say and tell both introduce "
                    "it.",
            "when": "tell + a person: She told me (that) she was busy. say without a person (or say to + person): She "
                    "said (that) she was busy. After a past verb like said, the tense often moves one step back: \"I "
                    "am busy\" → She said she was busy; \"I will call\" → He said he would call. If it is still true "
                    "now, the present can stay: She said she lives in Porto.",
            "examples": ["She told me that she was busy.",
                         "He said he would send the file today."],
            "portuguese": "dizer works with or without a person (Ela disse-me que estava ocupada. Ela disse que "
                          "estava ocupada). English splits it: tell needs the person, and say cannot take the person "
                          "directly (said me is wrong). Portuguese also moves the tense back (disse que estava), so "
                          "this part is similar.",
            "mistake": "She said me that she was busy. → She told me that she was busy.",
        },
        "pt": {
            "what": "O discurso indireto conta o que alguém disse sem usar as palavras exatas. say e tell "
                    "introduzem-no os dois.",
            "when": "tell + uma pessoa: She told me (that) she was busy. say sem pessoa (ou say to + pessoa): She "
                    "said (that) she was busy. Depois de um verbo no passado como said, o tempo recua muitas vezes um "
                    "passo: \"I am busy\" → She said she was busy; \"I will call\" → He said he would call. Se ainda "
                    "é verdade agora, o presente pode ficar: She said she lives in Porto.",
            "examples": ["She told me that she was busy. (Ela disse-me que estava ocupada.)",
                         "He said he would send the file today. (Ele disse que enviava o ficheiro hoje.)"],
            "portuguese": "dizer funciona com ou sem pessoa (Ela disse-me que estava ocupada. Ela disse que estava "
                          "ocupada). O inglês divide-o: tell precisa da pessoa, e say não pode levar a pessoa "
                          "diretamente (said me está errado). O português também recua o tempo (disse que estava), "
                          "por isso esta parte é parecida.",
            "mistake": "She said me that she was busy. → She told me that she was busy.",
        },
    },
    "modals_deduction": {
        "en": {
            "what": "must, might / may / could and can't show how sure you are that something is true, now or in the "
                    "past.",
            "when": "Now: must be (I am sure it is true), might / may / could be (maybe), can't be (I am sure it is "
                    "not true). Past: modal + have + past participle: He must have forgotten. She might have missed "
                    "the train. It can't have been easy. For \"sure it is not true\", use can't, not mustn't.",
            "examples": ["The office is dark: they must have gone home.",
                         "She is not answering; she might be in a meeting."],
            "portuguese": "Portuguese uses dever and poder in the same way (Ela pode estar numa reunião. Ele deve "
                          "ter-se esquecido), so the structure is a good memory help: deve ter esquecido → must have "
                          "forgotten. The mistake is to leave out have: He must forget means he is obliged to forget. "
                          "And não pode ser translates as it can't be, not it mustn't be.",
            "mistake": "He must forget the meeting. → He must have forgotten the meeting.",
        },
        "pt": {
            "what": "must, might / may / could e can't mostram até que ponto tens a certeza de que uma coisa é "
                    "verdade, agora ou no passado.",
            "when": "Agora: must be (tenho a certeza de que é verdade), might / may / could be (talvez), can't be "
                    "(tenho a certeza de que não é verdade). Passado: modal + have + particípio passado: He must have "
                    "forgotten. She might have missed the train. It can't have been easy. Para \"tenho a certeza de "
                    "que não é\", usa-se can't, e não mustn't.",
            "examples": ["The office is dark: they must have gone home. (O escritório está às escuras: devem ter ido "
                         "para casa.)",
                         "She is not answering; she might be in a meeting. (Ela não atende; pode estar numa reunião.)"],
            "portuguese": "O português usa dever e poder da mesma maneira (Ela pode estar numa reunião. Ele deve "
                          "ter-se esquecido), por isso a estrutura ajuda a lembrar: deve ter esquecido → must have "
                          "forgotten. O erro é deixar cair o have: He must forget quer dizer que ele é obrigado a "
                          "esquecer. E não pode ser traduz-se por it can't be, e não por it mustn't be.",
            "mistake": "He must forget the meeting. → He must have forgotten the meeting.",
        },
    },
    "conditional_third": {
        "en": {
            "what": "if + past perfect, would have + past participle: an imaginary past (something that did not "
                    "happen) and its imaginary result.",
            "when": "For regrets and for \"what if\" about the past: If I had known, I would have come (I did not "
                    "know, so I did not come). could have or might have can replace would have. Never would in the if "
                    "part.",
            "examples": ["If I had known about the meeting, I would have come.",
                         "If we had tested the model, we would have found the error."],
            "portuguese": "Portuguese uses se + tivesse + particípio (Se eu tivesse sabido, teria vindo / tinha "
                          "vindo), and the parts are close: tivesse sabido → had known, teria vindo → would have "
                          "come. The mistake is to stop half way: would come instead of would have come.",
            "mistake": "If I had known, I would come. → If I had known, I would have come.",
        },
        "pt": {
            "what": "if + past perfect, would have + particípio passado: um passado imaginário (uma coisa que não "
                    "aconteceu) e o seu resultado imaginário.",
            "when": "Para arrependimentos e para \"e se\" sobre o passado: If I had known, I would have come (não "
                    "sabia, por isso não vim). could have ou might have podem substituir would have. Nunca would na "
                    "parte do if.",
            "examples": ["If I had known about the meeting, I would have come. (Se eu tivesse sabido da reunião, "
                         "tinha vindo.)",
                         "If we had tested the model, we would have found the error. (Se tivéssemos testado o "
                         "modelo, tínhamos encontrado o erro.)"],
            "portuguese": "O português usa se + tivesse + particípio (Se eu tivesse sabido, teria vindo / tinha "
                          "vindo), e as partes são parecidas: tivesse sabido → had known, teria vindo → would have "
                          "come. O erro é parar a meio: would come em vez de would have come.",
            "mistake": "If I had known, I would come. → If I had known, I would have come.",
        },
    },
    "wish": {
        "en": {
            "what": "wish and if only talk about something you want to be different from reality.",
            "when": "A wish about now: wish + past simple (I wish I had more time. I wish I could speak better). A "
                    "regret about the past: wish + past perfect (I wish I had studied more). A complaint about what "
                    "someone does: wish + would (I wish you would stop talking). After wish, the verb goes one step "
                    "back in time.",
            "examples": ["I wish I could speak English better.",
                         "I wish I had started earlier."],
            "portuguese": "Portuguese uses quem me dera or gostava (Quem me dera falar melhor. Gostava de ter mais "
                          "tempo. Quem me dera ter começado mais cedo). English uses a past form after wish: now → "
                          "past simple, past → past perfect. A present after wish (I wish I can) is wrong.",
            "mistake": "I wish I can speak better. → I wish I could speak better.",
        },
        "pt": {
            "what": "wish e if only falam de uma coisa que querias que fosse diferente da realidade.",
            "when": "Um desejo sobre o agora: wish + past simple (I wish I had more time. I wish I could speak "
                    "better). Um arrependimento sobre o passado: wish + past perfect (I wish I had studied more). Uma "
                    "queixa sobre o que alguém faz: wish + would (I wish you would stop talking). Depois de wish, o "
                    "verbo recua um passo no tempo.",
            "examples": ["I wish I could speak English better. (Quem me dera falar inglês melhor.)",
                         "I wish I had started earlier. (Quem me dera ter começado mais cedo.)"],
            "portuguese": "O português usa quem me dera ou gostava (Quem me dera falar melhor. Gostava de ter mais "
                          "tempo. Quem me dera ter começado mais cedo). O inglês usa uma forma do passado depois de "
                          "wish: agora → past simple, passado → past perfect. Um presente depois de wish (I wish I "
                          "can) está errado.",
            "mistake": "I wish I can speak better. → I wish I could speak better.",
        },
    },
    "have_something_done": {
        "en": {
            "what": "have + object + past participle says that someone else does something for you, usually a service.",
            "when": "For haircuts, repairs, deliveries, cleaning, checks: I had my hair cut. We are having the office "
                    "painted. get something done is more informal. It is also used for something bad that happened to "
                    "you: He had his phone stolen.",
            "examples": ["I had my hair cut yesterday.",
                         "We need to have the laptop repaired."],
            "portuguese": "Portuguese often says it as if you did it yourself (Cortei o cabelo ontem), and everyone "
                          "understands that a hairdresser did it. In English, I cut my hair means that you did it "
                          "yourself. To show that someone else did it, English needs have + object + participle. When "
                          "Portuguese uses mandar + verb (mandei arranjar o carro), English uses have something done.",
            "mistake": "I cut my hair yesterday (at the hairdresser). → I had my hair cut yesterday.",
        },
        "pt": {
            "what": "have + objeto + particípio passado diz que outra pessoa faz uma coisa por ti, normalmente um "
                    "serviço.",
            "when": "Para cortes de cabelo, arranjos, entregas, limpezas, revisões: I had my hair cut. We are having "
                    "the office painted. get something done é mais informal. Também se usa para uma coisa má que te "
                    "aconteceu: He had his phone stolen.",
            "examples": ["I had my hair cut yesterday. (Ontem fui cortar o cabelo.)",
                         "We need to have the laptop repaired. (Temos de mandar arranjar o portátil.)"],
            "portuguese": "Em português dizemos muitas vezes como se fôssemos nós a fazer (Cortei o cabelo ontem), e "
                          "toda a gente percebe que foi o cabeleireiro. Em inglês, I cut my hair quer dizer que foste "
                          "tu que o cortaste. Para mostrar que foi outra pessoa, o inglês precisa de have + objeto + "
                          "particípio. Quando o português usa mandar + verbo (mandei arranjar o carro), o inglês usa "
                          "have something done.",
            "mistake": "I cut my hair yesterday (at the hairdresser). → I had my hair cut yesterday.",
        },
    },
    "indirect_questions": {
        "en": {
            "what": "An indirect question is a question inside another sentence (Can you tell me..., Do you know..., "
                    "I wonder...). After the first part, the words take the order of a normal sentence, not a "
                    "question.",
            "when": "question word + subject + verb, with no do / does / did: Can you tell me where the station is? "
                    "Do you know what time it starts? For a yes/no question, use if or whether: Do you know if she is "
                    "coming? It is more polite than a direct question.",
            "examples": ["Can you tell me where the station is?",
                         "Do you know if the meeting has started?"],
            "portuguese": "Portuguese keeps the same order in both (Onde é a estação? Sabe onde é a estação?), so the "
                          "question order goes into the English sentence too. In English the order changes: Where is "
                          "the station? → Can you tell me where the station is?",
            "mistake": "Can you tell me where is the station? → Can you tell me where the station is?",
        },
        "pt": {
            "what": "Uma pergunta indireta é uma pergunta dentro de outra frase (Can you tell me..., Do you know..., "
                    "I wonder...). Depois da primeira parte, as palavras ficam na ordem de uma frase normal, e não de "
                    "uma pergunta.",
            "when": "palavra interrogativa + sujeito + verbo, sem do / does / did: Can you tell me where the station "
                    "is? Do you know what time it starts? Para uma pergunta de sim ou não, usa-se if ou whether: Do "
                    "you know if she is coming? É mais educado do que uma pergunta direta.",
            "examples": ["Can you tell me where the station is? (Pode dizer-me onde é a estação?)",
                         "Do you know if the meeting has started? (Sabes se a reunião já começou?)"],
            "portuguese": "O português mantém a mesma ordem nos dois casos (Onde é a estação? Sabe onde é a "
                          "estação?), por isso a ordem da pergunta passa para a frase inglesa. Em inglês a ordem "
                          "muda: Where is the station? → Can you tell me where the station is?",
            "mistake": "Can you tell me where is the station? → Can you tell me where the station is?",
        },
    },
    "phrasal_verbs_separable": {
        "en": {
            "what": "Many phrasal verbs can be split by their object (turn off the light / turn the light off). With "
                    "a pronoun (it, them, her...), the pronoun must go in the middle.",
            "when": "turn it off, pick her up, fill it in, throw them away, put it on, give it back. With a noun, "
                    "both orders are fine: turn off the TV / turn the TV off. Not every phrasal verb splits: look "
                    "after her, not look her after.",
            "examples": ["The music is too loud: please turn it down.",
                         "I printed the form and filled it in."],
            "portuguese": "Portuguese has no phrasal verbs, and its pronoun stays with the verb (desliga-o, vou "
                          "buscá-la). In English the pronoun goes between the verb and the small word: turn it off, "
                          "pick her up.",
            "mistake": "Turn off it. → Turn it off. · I will pick up you at 8. → I will pick you up at 8.",
        },
        "pt": {
            "what": "Muitos phrasal verbs podem ser separados pelo complemento (turn off the light / turn the light "
                    "off). Com um pronome (it, them, her...), o pronome tem de ficar no meio.",
            "when": "turn it off, pick her up, fill it in, throw them away, put it on, give it back. Com um nome, as "
                    "duas ordens estão bem: turn off the TV / turn the TV off. Nem todos os phrasal verbs se separam: "
                    "look after her, e não look her after.",
            "examples": ["The music is too loud: please turn it down. (A música está muito alta: baixa-a, por favor.)",
                         "I printed the form and filled it in. (Imprimi o formulário e preenchi-o.)"],
            "portuguese": "O português não tem phrasal verbs, e o pronome fica junto ao verbo (desliga-o, vou "
                          "buscá-la). Em inglês o pronome vai entre o verbo e a palavra pequena: turn it off, pick "
                          "her up.",
            "mistake": "Turn off it. → Turn it off. · I will pick up you at 8. → I will pick you up at 8.",
        },
    },
    "common_collocations": {
        "en": {
            "what": "A collocation is two or more words that native speakers usually use together (ask a question, "
                    "take a photo, heavy rain). Another word may be grammatical, but it sounds wrong.",
            "when": "Learn the noun with its verb or adjective: ask a question, take a photo, take a break, pay "
                    "attention, have a shower (take a shower in American English), catch a cold, heavy traffic, "
                    "strong coffee, a high price. Not make vs do: that is its own skill.",
            "examples": ["Can I ask a question?",
                         "Let's take a short break."],
            "portuguese": "Portuguese has its own collocations, and translated word by word they give an English pair "
                          "that sounds wrong: fazer uma pergunta → ask a question, tirar uma fotografia → take a "
                          "photo, tomar banho → have a shower, prestar atenção → pay attention.",
            "mistake": "Can I make a question? → Can I ask a question?",
        },
        "pt": {
            "what": "Uma colocação são duas ou mais palavras que os falantes nativos costumam usar juntas (ask a "
                    "question, take a photo, heavy rain). Outra palavra pode estar gramaticalmente certa, mas soa mal.",
            "when": "Aprende o nome com o seu verbo ou adjetivo: ask a question, take a photo, take a break, pay "
                    "attention, have a shower (take a shower em inglês americano), catch a cold, heavy traffic, "
                    "strong coffee, a high price. Não é make vs do: isso é outra competência.",
            "examples": ["Can I ask a question? (Posso fazer uma pergunta?)",
                         "Let's take a short break. (Vamos fazer uma pausa curta.)"],
            "portuguese": "O português tem as suas próprias colocações, e traduzidas palavra a palavra dão um par "
                          "inglês que soa mal: fazer uma pergunta → ask a question, tirar uma fotografia → take a "
                          "photo, tomar banho → have a shower, prestar atenção → pay attention.",
            "mistake": "Can I make a question? → Can I ask a question?",
        },
    },
    "mixed_conditionals": {
        "en": {
            "what": "A mixed conditional mixes two times: a past condition with a present result, or a present "
                    "condition with a past result.",
            "when": "Past → now: if + past perfect, would + base verb (If I had taken that job, I would be rich now). "
                    "Now → past: if + past simple, would have + past participle (If I spoke German, I would have "
                    "applied for that job). Each part takes the form of its own time.",
            "examples": ["If I had studied medicine, I would be a doctor now.",
                         "If she were more careful, she wouldn't have made that mistake."],
            "portuguese": "Portuguese mixes the times in the same way (Se tivesse aceitado aquele emprego, agora "
                          "tinha muito dinheiro), so the idea is not new. The difficulty is English: each part needs "
                          "its own form, chosen by its own time, and a past condition needs the past perfect (had "
                          "taken), not the past simple.",
            "mistake": "If I took that job, I would be rich now. → If I had taken that job, I would be rich now.",
        },
        "pt": {
            "what": "Uma condicional mista mistura dois tempos: uma condição no passado com um resultado no presente, "
                    "ou uma condição no presente com um resultado no passado.",
            "when": "Passado → agora: if + past perfect, would + verbo na forma base (If I had taken that job, I "
                    "would be rich now). Agora → passado: if + past simple, would have + particípio passado (If I "
                    "spoke German, I would have applied for that job). Cada parte leva a forma do seu próprio tempo.",
            "examples": ["If I had studied medicine, I would be a doctor now. (Se tivesse estudado medicina, agora "
                         "era médico.)",
                         "If she were more careful, she wouldn't have made that mistake. (Se ela fosse mais "
                         "cuidadosa, não tinha cometido aquele erro.)"],
            "portuguese": "O português mistura os tempos da mesma maneira (Se tivesse aceitado aquele emprego, agora "
                          "tinha muito dinheiro), por isso a ideia não é nova. A dificuldade está no inglês: cada "
                          "parte precisa da sua forma, escolhida pelo seu tempo, e uma condição no passado precisa do "
                          "past perfect (had taken), e não do past simple.",
            "mistake": "If I took that job, I would be rich now. → If I had taken that job, I would be rich now.",
        },
    },
    "passive_reporting": {
        "en": {
            "what": "The reporting passive says what people in general say, think or believe, without saying who: It "
                    "is said that..., He is believed to...",
            "when": "In news and formal writing. Two forms: It + passive + that (It is said that the company will "
                    "close), or subject + passive + to + verb (The company is said to be in trouble; for the past: He "
                    "is believed to have left the country). Verbs: say, think, believe, expect, know, report.",
            "examples": ["It is expected that prices will rise.",
                         "The CEO is said to be leaving the company."],
            "portuguese": "Portuguese uses se or the verb alone in the plural (Diz-se que a empresa vai fechar. Dizem "
                          "que...). English has no se for this, and every sentence needs a subject: It is said "
                          "that..., or, informally, People say that... A sentence that starts with Says that has no "
                          "subject, so it is wrong.",
            "mistake": "Says that the company will close. → It is said that the company will close.",
        },
        "pt": {
            "what": "A passiva de relato diz o que as pessoas em geral dizem, pensam ou acreditam, sem dizer quem: It "
                    "is said that..., He is believed to...",
            "when": "Em notícias e na escrita formal. Duas formas: It + passiva + that (It is said that the company "
                    "will close), ou sujeito + passiva + to + verbo (The company is said to be in trouble; para o "
                    "passado: He is believed to have left the country). Verbos: say, think, believe, expect, know, "
                    "report.",
            "examples": ["It is expected that prices will rise. (Espera-se que os preços subam.)",
                         "The CEO is said to be leaving the company. (Diz-se que o CEO vai deixar a empresa.)"],
            "portuguese": "O português usa o se ou o verbo sozinho no plural (Diz-se que a empresa vai fechar. Dizem "
                          "que...). O inglês não tem se para isto, e todas as frases precisam de sujeito: It is said "
                          "that..., ou, de forma informal, People say that... Uma frase que começa por Says that não "
                          "tem sujeito, por isso está errada.",
            "mistake": "Says that the company will close. → It is said that the company will close.",
        },
    },
    "inversion": {
        "en": {
            "what": "After a negative or limiting word at the start of a sentence (Never, Rarely, Not only, Only "
                    "then, No sooner, Hardly), the helper verb comes before the subject, as in a question.",
            "when": "In formal or emphatic English: Never have I seen this. Rarely do we get such clean data. Not "
                    "only did she finish early, but she also helped the others. If there is no helper verb, add do / "
                    "does / did. In everyday speech, the normal order is more common: I have never seen this.",
            "examples": ["Never have I seen such clean data.",
                         "Not only did she finish the report, but she also checked it."],
            "portuguese": "Portuguese can put nunca first and keep the normal order (Nunca vi isto). English cannot: "
                          "when Never comes first, the helper verb and the subject change places. If it sounds too "
                          "formal, keep the normal order: I have never seen this.",
            "mistake": "Never I have seen this. → Never have I seen this.",
        },
        "pt": {
            "what": "Depois de uma palavra negativa ou restritiva no início da frase (Never, Rarely, Not only, Only "
                    "then, No sooner, Hardly), o verbo auxiliar vem antes do sujeito, como numa pergunta.",
            "when": "No inglês formal ou enfático: Never have I seen this. Rarely do we get such clean data. Not only "
                    "did she finish early, but she also helped the others. Se não houver verbo auxiliar, junta-se do "
                    "/ does / did. Na fala do dia a dia, a ordem normal é mais comum: I have never seen this.",
            "examples": ["Never have I seen such clean data. (Nunca vi dados tão limpos.)",
                         "Not only did she finish the report, but she also checked it. (Ela não só acabou o "
                         "relatório, como também o reviu.)"],
            "portuguese": "O português pode pôr nunca no início e manter a ordem normal (Nunca vi isto). O inglês não "
                          "pode: quando Never vem primeiro, o auxiliar e o sujeito trocam de lugar. Se soar demasiado "
                          "formal, mantém a ordem normal: I have never seen this.",
            "mistake": "Never I have seen this. → Never have I seen this.",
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
