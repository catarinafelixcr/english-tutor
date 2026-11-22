# Rule cards, batch 1 (10 A2 skills) — reviewed

Written by Claude on 2026-11-22. **My review (2026-11-22):** cards 1, 3, 4, 5, 6, 8, 9 OK; changes in 2, 7 and 10;
the style decisions OK. Cards 1 and 3–10 are in `tutor/rule_cards.py`.

**Card 2 (`there_is_are`) is NOT in the code yet.** My wording says that haver "has the same origin as" have.
Claude's note: as far as Claude knows, Latin *habere* (→ haver) and English *have* are a classic FALSE cognate: they
look alike, but *have* comes from the same root as Latin *capere* (to take). What is true: haver used to mean "ter"
(to have), like Latin *habere*. Two wordings to choose from are under card 2.

## How to review

For each card, write in the "My review" line: `OK`, or what to change. Things to look at:

- Is the rule right and simple enough for an A2 learner?
- **The Portuguese comparison never says a Portuguese tense equals an English one when the meaning differs** (my rule).
  Words used here on purpose: "often translates", "looks like", "is not the same". Never "is", "equals" or "=" for tenses.
- Is the Portuguese European Portuguese (tu, estar a + infinitivo, equipa, portátil), not Brazilian?
- Are the 2 examples natural, and not the same sentences as the exercises?

## Style decisions Claude made (change them if you want)

1. **Five parts, the same order in both languages**: what it is · when to use it · 2 examples · compared with
   Portuguese · typical mistake. The plan asks for these five.
2. **"What it is" and "When to use it" are the "start of the card"** shown at help step 3 ("What rule is this?").
   The examples, the Portuguese comparison and the typical mistake are in a "See the whole card" box under it.
3. **The English examples stay in English in the Portuguese card**, with a translation in brackets. The examples
   teach English, so they are never translated alone.
4. **The Portuguese card uses "tu"** (friendly, as a tutor speaks in Portugal).
5. **The typical mistake comes from `typical_mistake` in `tutor/skills.py`**, sometimes with one more common
   mistake (past_simple: "Did you went?").
6. Short: each part is 1 to 3 lines. A card is a reminder, not a lesson (lessons are Step 3, Learn).

---

## 1. `to_be` — Verb to be (A2)

**English**

- **What it is:** The verb be (am, is, are) links the subject to a description: age, job, feeling, place or name.
- **When to use it:** For your age (I am 32), for how you feel (I am cold, I am hungry), and to say what something
  is or where it is.
- **Examples:** I am 32 years old. · We are tired after the meeting.
- **Compared with Portuguese:** Portuguese uses ter for age, hunger and cold (tenho 32 anos, tenho fome, tenho frio).
  English uses be: I am 32, I am hungry, I am cold. Ser and estar are both be in English.
- **Typical mistake:** I have 25 years. → I am 25 years old.

**Português (pt-PT)**

- **O que é:** O verbo be (am, is, are) liga o sujeito a uma descrição: idade, profissão, sentimento, lugar ou nome.
- **Quando se usa:** Para a idade (I am 32), para o que sentes (I am cold, I am hungry), e para dizer o que uma
  coisa é ou onde está.
- **Exemplos:** I am 32 years old. (Tenho 32 anos.) · We are tired after the meeting. (Estamos cansados depois da
  reunião.)
- **Comparação com o português:** Em português usamos ter para a idade, a fome e o frio (tenho 32 anos, tenho fome,
  tenho frio). Em inglês usa-se be: I am 32, I am hungry, I am cold. Ser e estar são os dois be em inglês.
- **Erro típico:** I have 25 years. → I am 25 years old.

My review:

---

## 2. `there_is_are` — There is / there are (A2)

**English**

- **What it is:** There is / there are says that something exists, or that it is in a place.
- **When to use it:** There is + one thing or an uncountable noun (there is a problem, there is some milk).
  There are + more than one (there are three files). In the past: there was / there were.
- **Examples:** There is a problem with the data. · There are many people in the office.
- **Compared with Portuguese:** Portuguese says há (há um problema, há muita gente). Há comes from the verb haver,
  which is related to have, so many Portuguese speakers translate it as have. But English never uses have here: it
  needs there + be, and be agrees with the noun after it (there is one, there are two).
- **Typical mistake:** Have many people in the office. → There are many people in the office.

**Português (pt-PT)**

- **O que é:** There is / there are diz que uma coisa existe, ou que está num lugar.
- **Quando se usa:** There is + uma coisa ou um nome incontável (there is a problem, there is some milk).
  There are + mais do que uma (there are three files). No passado: there was / there were.
- **Exemplos:** There is a problem with the data. (Há um problema com os dados.) · There are many people in the
  office. (Há muita gente no escritório.)
- **Comparação com o português:** Em português dizemos há (há um problema, há muita gente). Há vem do verbo haver,
  que tem a mesma origem que have, por isso muitos portugueses traduzem por have. Mas o inglês nunca usa have aqui:
  precisa de there + be, e be concorda com o nome que vem a seguir (there is one, there are two).
- **Erro típico:** Have many people in the office. → There are many people in the office.

My review: change the comparison (done above, my wording). **Waiting:** "same origin" may be false (see the top).
Choose one:

- **A (meaning, true):** EN "Há comes from the verb haver, which used to mean 'to have' (like Latin habere), so many
  Portuguese speakers translate it as have." · PT "Há vem do verbo haver, que antigamente queria dizer 'ter' (como o
  latim habere), por isso muitos portugueses traduzem por have."
- **B (look, true):** EN "Há (from haver) looks like have, and haver once meant 'to have', so many Portuguese speakers
  translate it as have." · PT "Há (do verbo haver) parece-se com have, e haver já quis dizer 'ter', por isso muitos
  portugueses traduzem por have."

---

## 3. `present_simple` — Present simple, he/she/it + s (A2)

**English**

- **What it is:** The present simple talks about habits, facts and things that are always true.
- **When to use it:** With always, usually, often, every day. With he, she or it, the verb takes -s or -es:
  she works, he goes, it finishes.
- **Examples:** She works in a bank. · My manager usually checks the report on Fridays.
- **Compared with Portuguese:** In Portuguese the verb changes for every person (eu trabalho, tu trabalhas, ela
  trabalha). In English only he, she and it change: she works. The presente and the present simple are not the
  same: Portuguese can use the presente for an action happening now (O que fazes aqui?), where English needs the
  present continuous (What are you doing here?).
- **Typical mistake:** She work in a bank. → She works in a bank.

**Português (pt-PT)**

- **O que é:** O present simple fala de hábitos, factos e coisas que são sempre verdade.
- **Quando se usa:** Com always, usually, often, every day. Com he, she ou it, o verbo leva -s ou -es:
  she works, he goes, it finishes.
- **Exemplos:** She works in a bank. (Ela trabalha num banco.) · My manager usually checks the report on Fridays.
  (O meu chefe costuma ver o relatório às sextas.)
- **Comparação com o português:** Em português o verbo muda em todas as pessoas (eu trabalho, tu trabalhas, ela
  trabalha). Em inglês só he, she e it mudam: she works. O presente e o present simple não são a mesma coisa: em
  português podemos usar o presente para uma ação que está a acontecer agora (O que fazes aqui?), e o inglês
  precisa do present continuous (What are you doing here?).
- **Erro típico:** She work in a bank. → She works in a bank.

My review:

---

## 4. `present_continuous` — Present continuous (A2)

**English**

- **What it is:** The present continuous (am / is / are + verb-ing) talks about something happening now, or around
  now.
- **When to use it:** With now, at the moment, today, this week. Also for a plan already arranged: I am meeting Ana
  tomorrow. Verbs like know, want and like usually stay in the present simple: I know, not I am knowing.
- **Examples:** I am working on the report now. · We are testing a new model this week.
- **Compared with Portuguese:** It looks like estar a + infinitivo (estou a trabalhar), and for an action happening
  now they often match. But they are not the same: Portuguese can use the simple presente for now (O que fazes
  aqui?), and English cannot (What are you doing here?). English also uses it for arranged plans, where Portuguese
  uses the presente (Amanhã janto com a Ana → I am having dinner with Ana tomorrow).
- **Typical mistake:** I work on the report now. → I am working on the report now.

**Português (pt-PT)**

- **O que é:** O present continuous (am / is / are + verbo-ing) fala de uma coisa que está a acontecer agora, ou
  por estes dias.
- **Quando se usa:** Com now, at the moment, today, this week. Também para um plano já combinado: I am meeting Ana
  tomorrow. Verbos como know, want e like ficam normalmente no present simple: I know, e não I am knowing.
- **Exemplos:** I am working on the report now. (Estou a trabalhar no relatório agora.) · We are testing a new model
  this week. (Esta semana estamos a testar um modelo novo.)
- **Comparação com o português:** Parece-se com estar a + infinitivo (estou a trabalhar), e para uma ação que está a
  acontecer agora muitas vezes coincidem. Mas não são a mesma coisa: em português podemos usar o presente simples
  para agora (O que fazes aqui?), e em inglês não (What are you doing here?). O inglês também o usa para planos
  combinados, onde o português usa o presente (Amanhã janto com a Ana → I am having dinner with Ana tomorrow).
- **Erro típico:** I work on the report now. → I am working on the report now.

My review:

---

## 5. `past_simple` — Past simple (A2)

**English**

- **What it is:** The past simple talks about a finished action at a finished time in the past.
- **When to use it:** With yesterday, last week, in 2020, two days ago. Regular verbs add -ed (worked); irregular
  verbs have their own form (go → went). Questions and negatives use did + the base verb: Did you go? I didn't go.
- **Examples:** Yesterday I went to the office. · We finished the analysis last Friday.
- **Compared with Portuguese:** It often translates the pretérito perfeito simples (fui, acabei), but they are not
  the same tense. Portuguese also uses the pretérito perfeito simples where English uses the present perfect:
  Já comeste? → Have you eaten? · Ainda não acabei. → I haven't finished yet. The past simple needs a finished time,
  said in the sentence or clear from it.
- **Typical mistake:** Yesterday I go to the office. → Yesterday I went to the office. · Did you went? → Did you go?

**Português (pt-PT)**

- **O que é:** O past simple fala de uma ação terminada, num tempo do passado que também já terminou.
- **Quando se usa:** Com yesterday, last week, in 2020, two days ago. Os verbos regulares levam -ed (worked); os
  irregulares têm a sua própria forma (go → went). As perguntas e as negativas usam did + o verbo na forma base:
  Did you go? I didn't go.
- **Exemplos:** Yesterday I went to the office. (Ontem fui ao escritório.) · We finished the analysis last Friday.
  (Acabámos a análise na sexta passada.)
- **Comparação com o português:** Muitas vezes traduz o pretérito perfeito simples (fui, acabei), mas não são o
  mesmo tempo. O português também usa o pretérito perfeito simples onde o inglês usa o present perfect:
  Já comeste? → Have you eaten? · Ainda não acabei. → I haven't finished yet. O past simple precisa de um tempo
  terminado, dito na frase ou claro pela frase.
- **Erro típico:** Yesterday I go to the office. → Yesterday I went to the office. · Did you went? → Did you go?

My review:

---

## 6. `articles_a_an` — A / an, jobs and single things (A2)

**English**

- **What it is:** A and an mean "one". Use a before a consonant sound, and an before a vowel sound.
- **When to use it:** With a job (she is an engineer), and with one countable thing you mention for the first time
  (I have a question). The sound decides, not the letter: an hour, a university.
- **Examples:** She is an engineer. · I need a new laptop.
- **Compared with Portuguese:** Portuguese uses no article for a job after ser (Ela é engenheira). English needs
  a or an: She is an engineer. Um / uma change with the gender of the noun; a / an change only with the sound of
  the next word.
- **Typical mistake:** She is engineer. → She is an engineer.

**Português (pt-PT)**

- **O que é:** A e an querem dizer "um / uma". Usa-se a antes de um som de consoante, e an antes de um som de vogal.
- **Quando se usa:** Com uma profissão (she is an engineer), e com uma coisa contável que referes pela primeira vez
  (I have a question). É o som que decide, não a letra: an hour, a university.
- **Exemplos:** She is an engineer. (Ela é engenheira.) · I need a new laptop. (Preciso de um portátil novo.)
- **Comparação com o português:** Em português não usamos artigo com a profissão depois de ser (Ela é engenheira).
  O inglês precisa de a ou an: She is an engineer. Um / uma mudam com o género do nome; a / an mudam só com o som
  da palavra seguinte.
- **Erro típico:** She is engineer. → She is an engineer.

My review:

---

## 7. `prepositions_time` — Prepositions of time: in / on / at / none (A2)

**English**

- **What it is:** In, on and at say when something happens. Some time words take no preposition.
- **When to use it:** at + a clock time (at 9 o'clock), and also at night · on + a day or a date (on Monday, on 3 May) ·
  in + a month, a year, a season or a part of the day (in May, in 2026, in the morning). No preposition before
  this, next, last, every, today, tomorrow: this month, next Monday.
- **Examples:** The meeting is on Monday at 10. · We moved to Lisbon in 2020.
- **Compared with Portuguese:** Portuguese uses em for days and months (na segunda-feira, em maio) and a for clock
  times (às dez). English has three words, and the choice depends on the kind of time. Portuguese also says neste
  mês, na próxima semana, but English uses no preposition there: this month, next week.
- **Typical mistake:** The meeting is in Monday. → The meeting is on Monday. · I have Claude Pro in this month. →
  I have Claude Pro this month.

**Português (pt-PT)**

- **O que é:** In, on e at dizem quando uma coisa acontece. Algumas palavras de tempo não levam preposição.
- **Quando se usa:** at + uma hora (at 9 o'clock), e também at night · on + um dia ou uma data (on Monday, on 3 May) ·
  in + um mês, um ano, uma estação ou uma parte do dia (in May, in 2026, in the morning). Sem preposição antes de
  this, next, last, every, today, tomorrow: this month, next Monday.
- **Exemplos:** The meeting is on Monday at 10. (A reunião é na segunda às 10.) · We moved to Lisbon in 2020.
  (Mudámo-nos para Lisboa em 2020.)
- **Comparação com o português:** Em português usamos em para os dias e os meses (na segunda-feira, em maio) e a
  para as horas (às dez). O inglês tem três palavras, e a escolha depende do tipo de tempo. Também dizemos neste
  mês, na próxima semana, mas em inglês não há preposição: this month, next week.
- **Erro típico:** The meeting is in Monday. → The meeting is on Monday. · I have Claude Pro in this month. →
  I have Claude Pro this month.

My review:

---

## 8. `subject_pronouns` — Subject pronouns, no missing subject (A2)

**English**

- **What it is:** An English sentence always needs a subject: I, you, he, she, it, we, they.
- **When to use it:** Always, even when the subject is clear. For the weather, the time and distances, the subject
  is it: It is raining. It is 5 o'clock. After if, that and because, the new part needs its own subject too:
  I don't know if it is right.
- **Examples:** It is raining. · I don't know if it is right or not.
- **Compared with Portuguese:** Portuguese can leave out the subject, because the verb shows the person (Está a
  chover. Não sei se está certo.). English verbs do not show the person, so the subject must be there.
- **Typical mistake:** Is raining. → It is raining. · I don't know if is right or not. → I don't know if it is right
  or not.

**Português (pt-PT)**

- **O que é:** Uma frase em inglês precisa sempre de um sujeito: I, you, he, she, it, we, they.
- **Quando se usa:** Sempre, mesmo quando o sujeito é claro. Para o tempo (meteorologia), as horas e as distâncias, o
  sujeito é it: It is raining. It is 5 o'clock. Depois de if, that e because, a nova parte da frase também precisa
  do seu sujeito: I don't know if it is right.
- **Exemplos:** It is raining. (Está a chover.) · I don't know if it is right or not. (Não sei se está certo ou não.)
- **Comparação com o português:** Em português podemos não dizer o sujeito, porque o verbo mostra a pessoa (Está a
  chover. Não sei se está certo.). Os verbos em inglês não mostram a pessoa, por isso o sujeito tem de estar lá.
- **Erro típico:** Is raining. → It is raining. · I don't know if is right or not. → I don't know if it is right
  or not.

My review:

---

## 9. `much_many` — Much / many / a lot of (A2)

**English**

- **What it is:** Much and many mean a big quantity. A lot of works with both kinds of noun.
- **When to use it:** many + a countable plural noun (many people, many files) · much + an uncountable noun (much
  time, much information), mostly in questions and negatives · How many…? / How much…? In positive sentences,
  a lot of sounds more natural: I have a lot of work.
- **Examples:** How many people came? · We don't have much time.
- **Compared with Portuguese:** Portuguese uses muito for everything and changes only the ending (muito tempo, muitas
  pessoas). English chooses the word by the kind of noun. Careful with people: muita gente is singular in
  Portuguese, but people is plural in English, so it is many people.
- **Typical mistake:** How much people came? → How many people came?

**Português (pt-PT)**

- **O que é:** Much e many querem dizer uma grande quantidade. A lot of funciona com os dois tipos de nome.
- **Quando se usa:** many + um nome contável no plural (many people, many files) · much + um nome incontável (much
  time, much information), sobretudo em perguntas e negativas · How many…? / How much…? Em frases afirmativas,
  a lot of soa mais natural: I have a lot of work.
- **Exemplos:** How many people came? (Quantas pessoas vieram?) · We don't have much time. (Não temos muito tempo.)
- **Comparação com o português:** Em português usamos muito para tudo e só muda a terminação (muito tempo, muitas
  pessoas). O inglês escolhe a palavra pelo tipo de nome. Cuidado com people: muita gente é singular em português,
  mas people é plural em inglês, por isso é many people.
- **Erro típico:** How much people came? → How many people came?

My review:

---

## 10. `questions_negatives` — Questions and negatives: word order, do / does / did (A2)

**English**

- **What it is:** In a question, the helper verb (do, be, can...) comes before the subject. When there is no other
  helper, questions and negatives need do, does or did, with the base verb.
- **When to use it:** Negative: I don't like, she doesn't work, we didn't go. Question: do / does / did + subject +
  base verb: Where do you work? With be and with modals there is no do: What is he asking? Can you help?
- **Examples:** I don't like coffee. · Where do you work?
- **Compared with Portuguese:** Portuguese makes a negative with não before the verb, and a yes/no question often
  only with the voice (Não gosto de café. Gostas de café? → Do you like coffee?). English needs the helper verb do,
  and in a question the helper comes before the subject.
- **Typical mistake:** I no like coffee. → I don't like coffee. · Where you work? → Where do you work? ·
  What he is asking? → What is he asking?

**Português (pt-PT)**

- **O que é:** Numa pergunta, o verbo auxiliar (do, be, can...) vem antes do sujeito. Quando não há outro auxiliar,
  as perguntas e as negativas precisam de do, does ou did, com o verbo na forma base.
- **Quando se usa:** Negativa: I don't like, she doesn't work, we didn't go. Pergunta: do / does / did + sujeito +
  verbo na forma base: Where do you work? Com be e com os modais não há do: What is he asking? Can you help?
- **Exemplos:** I don't like coffee. (Não gosto de café.) · Where do you work? (Onde trabalhas?)
- **Comparação com o português:** Em português fazemos a negativa com não antes do verbo, e uma pergunta de sim ou não
  muitas vezes só com a entoação (Não gosto de café. Gostas de café? → Do you like coffee?). O inglês precisa do verbo
  auxiliar do, e numa pergunta o auxiliar vem antes do sujeito.
- **Erro típico:** I no like coffee. → I don't like coffee. · Where you work? → Where do you work? ·
  What he is asking? → What is he asking?

My review:

---

## How the cards will look in `tutor/rule_cards.py` (after my OK, not now)

One dict per skill id, with the same 5 parts in each language. A test will check: every key is a learning skill
id, every part is filled in both languages, and every card has exactly 2 examples.

```python
RULE_CARDS = {
    "to_be": {
        "en": {"what": "...", "when": "...", "examples": ["...", "..."], "portuguese": "...", "mistake": "..."},
        "pt": {"what": "...", "when": "...", "examples": ["...", "..."], "portuguese": "...", "mistake": "..."},
    },
}
```
