# Rule cards, batch 3 (10 B1 skills: tenses, modals, conditionals, passive) — for my review

Written by Claude on 2026-12-03, alone (auto mode). **Reviewed on 2026-12-04 and in the code (`tutor/rule_cards.py`).** After my OK, the cards go into
`tutor/rule_cards.py`. Batch 2 (the other 10 A2 skills) is still waiting for my review: review it first, because a
change I ask for there may also apply here.

## How to review

Same as batches 1 and 2: write `OK` or the change in each "My review" line. The style is the one approved in batch 1
(5 parts, the start of the card = what + when, English examples with a translation in brackets, "tu", pt-PT).

What Claude was careful about (lessons from batches 1 and 2):

- **A Portuguese tense is never said to equal an English one** when the meaning differs. Words used on purpose:
  "often translates", "looks like", "is not the same".
- **No claims about word history.**
- **Typical mistakes** come from `typical_mistake` in `tutor/skills.py`; a second mistake is added only when it is
  very common for Portuguese speakers. No mistake that is correct in American English ("Did you ever go...?").
- **B1 cards are a little longer** than A2 cards (the rules have more cases), but each part stays at 1 to 4 lines.

Doubts Claude wants me to check (also repeated under each card):

1. `future_forms`: is it OK to say that the futuro simples (farei) "is formal" in Portuguese? It is true for speech in
   Portugal, but it is a generalisation.
2. `conditional_second`: the card says "If I were you" is correct and "If I was you" is common in speech. Do I want
   the card to mention was at all?
3. `modals_obligation`: the card uses ter de (pt-PT), not ter que. Check that you like it.

---

## 21. `past_continuous` — Past continuous (B1)

**English**

- **What it is:** The past continuous (was / were + verb-ing) talks about an action in progress at a moment in the
  past.
- **When to use it:** For the longer, background action when a shorter action happened: I was cooking when you
  called (the short action is past simple). For what was happening at a time: At 9 I was driving to work. Often
  with while: while I was working. Verbs like know and want stay in the past simple: I knew, not I was knowing.
- **Examples:** I was writing the report when the power went off. · At nine o'clock we were still waiting for the
  client.
- **Compared with Portuguese:** It often translates estava a + infinitivo (estava a escrever), and for an action in
  progress they usually match. Portuguese can also use the pretérito imperfeito here (escrevia quando a luz foi
  abaixo), but the imperfeito is not the same as the past continuous: it is also used for past habits (Quando era
  pequena, ia à praia todos os dias), and there English uses the past simple or used to, never the past continuous.
- **Typical mistake:** I watched TV when she called. → I was watching TV when she called.

**Português (pt-PT)**

- **O que é:** O past continuous (was / were + verbo-ing) fala de uma ação que estava a decorrer num momento do
  passado.
- **Quando se usa:** Para a ação mais longa, de fundo, quando aconteceu uma ação mais curta: I was cooking when you
  called (a ação curta vai no past simple). Para o que estava a acontecer a uma certa hora: At 9 I was driving to
  work. Muitas vezes com while: while I was working. Verbos como know e want ficam no past simple: I knew, e não I
  was knowing.
- **Exemplos:** I was writing the report when the power went off. (Estava a escrever o relatório quando a luz foi
  abaixo.) · At nine o'clock we were still waiting for the client. (Às nove ainda estávamos à espera do cliente.)
- **Comparação com o português:** Muitas vezes traduz estava a + infinitivo (estava a escrever), e para uma ação a
  decorrer normalmente coincidem. O português também pode usar o pretérito imperfeito (escrevia quando a luz foi
  abaixo), mas o imperfeito não é o mesmo que o past continuous: também serve para hábitos do passado (Quando era
  pequena, ia à praia todos os dias), e aí o inglês usa o past simple ou used to, nunca o past continuous.
- **Erro típico:** I watched TV when she called. → I was watching TV when she called.

My review (2026-12-04): OK.

---

## 22. `present_perfect` — Present perfect vs past simple (B1)

**English**

- **What it is:** The present perfect (have / has + past participle) talks about a past action that is connected to
  now: its result matters now, or the time is not finished.
- **When to use it:** With ever, never, already, yet, just, and with today, this week, this year (the time is not
  finished). Also when no time is said. **Never with a finished time** (yesterday, last week, in 2020, two days
  ago): there, use the past simple.
- **Examples:** I have already sent the file. · Have you ever been to London?
- **Compared with Portuguese:** The pretérito perfeito composto (tenho trabalhado) looks like the present perfect,
  but it is not the same: it means a repeated or continuing action up to now (Tenho trabalhado muito → I have been
  working a lot). For one finished action, Portuguese uses the pretérito perfeito simples (Já enviei o ficheiro),
  where English often needs the present perfect (I have already sent the file). In English the time decides:
  finished time → past simple; connected to now → present perfect.
- **Typical mistake:** I have seen him yesterday. → I saw him yesterday.

**Português (pt-PT)**

- **O que é:** O present perfect (have / has + particípio passado) fala de uma ação passada que está ligada ao
  agora: o resultado conta agora, ou o tempo ainda não terminou.
- **Quando se usa:** Com ever, never, already, yet, just, e com today, this week, this year (o tempo ainda não
  terminou). Também quando não se diz o tempo. **Nunca com um tempo terminado** (yesterday, last week, in 2020, two
  days ago): aí usa-se o past simple.
- **Exemplos:** I have already sent the file. (Já enviei o ficheiro.) · Have you ever been to London? (Já alguma vez
  foste a Londres?)
- **Comparação com o português:** O pretérito perfeito composto (tenho trabalhado) parece-se com o present perfect,
  mas não é a mesma coisa: quer dizer uma ação repetida ou que continua até agora (Tenho trabalhado muito → I have
  been working a lot). Para uma ação única e terminada, o português usa o pretérito perfeito simples (Já enviei o
  ficheiro), onde o inglês muitas vezes precisa do present perfect (I have already sent the file). Em inglês é o
  tempo que decide: tempo terminado → past simple; ligado ao agora → present perfect.
- **Erro típico:** I have seen him yesterday. → I saw him yesterday.

My review (2026-12-04): OK.

---

## 23. `present_perfect_for_since` — Present perfect with for / since (B1)

**English**

- **What it is:** The present perfect (have + past participle, or have been + verb-ing) with for or since talks
  about something that started in the past and is still true now.
- **When to use it:** for + a length of time (for three years, for two hours). since + the moment it started (since
  2020, since Monday, since I was a child). The question is How long have you...? Use have been + -ing for an
  activity (I have been working), and have + participle for a state (I have known her).
- **Examples:** I have lived in Lisbon since 2020. · We have been working on this model for two months.
- **Compared with Portuguese:** Portuguese uses the presente with há and desde (Vivo em Lisboa desde 2020. Trabalho
  aqui há três anos). English cannot use the present here: the action started in the past, so it needs the present
  perfect. Careful: há três anos here is for three years, not three years ago (ago is for a finished action:
  I moved here three years ago).
- **Typical mistake:** I live here since 2020. → I have lived here since 2020.

**Português (pt-PT)**

- **O que é:** O present perfect (have + particípio passado, ou have been + verbo-ing) com for ou since fala de uma
  coisa que começou no passado e ainda é verdade agora.
- **Quando se usa:** for + uma duração (for three years, for two hours). since + o momento em que começou (since 2020,
  since Monday, since I was a child). A pergunta é How long have you...? Usa-se have been + -ing para uma atividade
  (I have been working), e have + particípio para um estado (I have known her).
- **Exemplos:** I have lived in Lisbon since 2020. (Vivo em Lisboa desde 2020.) · We have been working on this model
  for two months. (Estamos a trabalhar neste modelo há dois meses.)
- **Comparação com o português:** O português usa o presente com há e desde (Vivo em Lisboa desde 2020. Trabalho aqui
  há três anos). O inglês não pode usar o presente aqui: a ação começou no passado, por isso precisa do present
  perfect. Cuidado: aqui há três anos é for three years, e não three years ago (ago é para uma ação terminada:
  I moved here three years ago — mudei-me para cá há três anos).
- **Erro típico:** I live here since 2020. → I have lived here since 2020.

My review (2026-12-04): OK.

---

## 24. `future_forms` — Future: will / going to / present continuous (B1)

**English**

- **What it is:** English has several ways to talk about the future. The choice depends on how and when you decided.
- **When to use it:** will: a decision at the moment you speak, an offer or a promise, a prediction (I'll help you.
  It will be hard). going to: a plan you decided before (I'm going to change jobs), or a prediction from what you
  see now (Look at those clouds: it's going to rain). Present continuous: an arrangement with a time, often with
  other people (I'm meeting Ana at 6). Present simple: only for timetables (The train leaves at 8).
- **Examples:** I'm going to start a new course in January. · We're having dinner with the client on Friday.
- **Compared with Portuguese:** Portuguese often uses the presente for the future (Amanhã vou ao dentista. Amanhã
  janto com a Ana). English uses the present simple for the future only for timetables: a personal plan needs
  going to or the present continuous. Ir + infinitivo (vou mudar) looks like going to and often matches. The
  futuro simples (farei) is not the same as will: in Portugal it is not used much in everyday speech,
  while will is very common.
- **Typical mistake:** Tomorrow I go to the dentist at 10. → Tomorrow I am going to the dentist at 10.

**Português (pt-PT)**

- **O que é:** O inglês tem várias formas de falar do futuro. A escolha depende de como e quando decidiste.
- **Quando se usa:** will: uma decisão no momento em que falas, uma oferta ou uma promessa, uma previsão (I'll help
  you. It will be hard). going to: um plano que decidiste antes (I'm going to change jobs), ou uma previsão a partir
  do que vês agora (Look at those clouds: it's going to rain). Present continuous: um compromisso marcado, muitas
  vezes com outras pessoas (I'm meeting Ana at 6). Present simple: só para horários (The train leaves at 8).
- **Exemplos:** I'm going to start a new course in January. (Vou começar um curso novo em janeiro.) · We're having
  dinner with the client on Friday. (Na sexta jantamos com o cliente.)
- **Comparação com o português:** O português usa muitas vezes o presente para o futuro (Amanhã vou ao dentista.
  Amanhã janto com a Ana). O inglês só usa o present simple para o futuro nos horários: um plano pessoal precisa de
  going to ou do present continuous. Ir + infinitivo (vou mudar) parece-se com going to e muitas vezes coincide. O
  futuro simples (farei) não é o mesmo que will: em Portugal não se usa muito na fala do dia a dia, e will
  é muito comum.
- **Erro típico:** Tomorrow I go to the dentist at 10. → Tomorrow I am going to the dentist at 10.

My review (2026-12-04): changed: "not used much in everyday speech". Claude's note: (doubt 1: "the futuro simples is formal in speech" is a generalisation; keep or remove?)

---

## 25. `used_to` — Used to / be used to (B1)

**English**

- **What it is:** used to + base verb is a past habit or state that is not true now. be used to + verb-ing (or a
  noun) means that something is normal for you, not strange or difficult. get used to + verb-ing means to become
  used to it.
- **When to use it:** used to only for the past (I used to smoke = I don't now). Negative and question: didn't use
  to, Did you use to...? be used to and get used to work at any time: I am used to working late. You will get used
  to it.
- **Examples:** I used to live in Porto. · After a year, I am used to working from home.
- **Compared with Portuguese:** used to often translates costumava (Costumava viver no Porto) or the pretérito
  imperfeito (Vivia no Porto). But costumar in the present (Costumo acordar cedo) is not used to: English uses the
  present simple with usually (I usually wake up early). be used to translates estar habituado a: Portuguese uses
  the infinitive after a (habituado a acordar), but English needs -ing (used to waking up), because to is a
  preposition here.
- **Typical mistake:** I am used to wake up early. → I am used to waking up early. · I use to wake up early. → I
  usually wake up early.

**Português (pt-PT)**

- **O que é:** used to + verbo na forma base é um hábito ou um estado do passado que já não é verdade. be used to +
  verbo-ing (ou um nome) quer dizer que uma coisa é normal para ti, não é estranha nem difícil. get used to +
  verbo-ing quer dizer habituar-se.
- **Quando se usa:** used to só para o passado (I used to smoke = já não fumo). Negativa e pergunta: didn't use to,
  Did you use to...? be used to e get used to funcionam em qualquer tempo: I am used to working late. You will get
  used to it.
- **Exemplos:** I used to live in Porto. (Eu vivia no Porto. / Costumava viver no Porto.) · After a year, I am used
  to working from home. (Depois de um ano, já me habituei a trabalhar a partir de casa.)
- **Comparação com o português:** used to traduz muitas vezes costumava (Costumava viver no Porto) ou o pretérito
  imperfeito (Vivia no Porto). Mas costumar no presente (Costumo acordar cedo) não é used to: o inglês usa o present
  simple com usually (I usually wake up early). be used to traduz estar habituado a: o português usa o infinitivo
  depois de a (habituado a acordar), mas o inglês precisa de -ing (used to waking up), porque aqui to é uma
  preposição.
- **Erro típico:** I am used to wake up early. → I am used to waking up early. · I use to wake up early. → I
  usually wake up early.

My review (2026-12-04): OK.

---

## 26. `gerund_infinitive` — Gerund or infinitive (B1)

**English**

- **What it is:** When one verb follows another, the second one takes -ing (the gerund) or to + base verb (the
  infinitive). The first word decides which.
- **When to use it:** -ing after enjoy, finish, avoid, mind, suggest, keep, and **always after a preposition**
  (interested in learning, before leaving, thank you for coming). to + verb after want, need, decide, hope, plan,
  would like, and after an adjective (It is possible to create, It is easy to use). -ing can also be the subject:
  Swimming is good for you.
- **Examples:** I enjoy reading on the train. · We decided to change the model.
- **Compared with Portuguese:** Portuguese uses the infinitive in all these places (Gosto de ler. Decidimos mudar.
  Antes de sair. É possível criar uma app). English must choose: after a preposition it is always -ing (before
  leaving), where Portuguese has the infinitive (antes de sair). After an adjective English needs to: It is
  possible to create, not It is possible create.
- **Typical mistake:** I enjoy to read. → I enjoy reading. · Is it possible create an app? → Is it possible to
  create an app?

**Português (pt-PT)**

- **O que é:** Quando um verbo vem a seguir a outro, o segundo leva -ing (o gerund) ou to + verbo na forma base (o
  infinitive). É a primeira palavra que decide.
- **Quando se usa:** -ing depois de enjoy, finish, avoid, mind, suggest, keep, e **sempre depois de uma preposição**
  (interested in learning, before leaving, thank you for coming). to + verbo depois de want, need, decide, hope,
  plan, would like, e depois de um adjetivo (It is possible to create, It is easy to use). O -ing também pode ser o
  sujeito: Swimming is good for you.
- **Exemplos:** I enjoy reading on the train. (Gosto de ler no comboio.) · We decided to change the model.
  (Decidimos mudar o modelo.)
- **Comparação com o português:** O português usa o infinitivo em todos estes casos (Gosto de ler. Decidimos mudar.
  Antes de sair. É possível criar uma app). O inglês tem de escolher: depois de uma preposição é sempre -ing (before
  leaving), onde o português tem o infinitivo (antes de sair). Depois de um adjetivo, o inglês precisa de to: It is
  possible to create, e não It is possible create.
- **Erro típico:** I enjoy to read. → I enjoy reading. · Is it possible create an app? → Is it possible to create
  an app?

My review (2026-12-04): OK.

---

## 27. `modals_obligation` — Must / have to / don't have to (B1)

**English**

- **What it is:** must and have to say that something is necessary. mustn't says that something is not allowed.
  don't have to says that something is not necessary.
- **When to use it:** have to for rules and obligations from outside (I have to wear a badge at work). must for an
  obligation the speaker feels, and in written rules (I must call my mother. Visitors must sign in). must has no
  past: use had to (Yesterday I had to work late). mustn't = it is forbidden; don't have to = you can, but it is
  not necessary.
- **Examples:** You don't have to come; the meeting is optional. · You mustn't share your password.
- **Compared with Portuguese:** ter de and dever cover must and have to. The trap is the negative: não tens de vir
  means it is not necessary (You don't have to come), and não podes means it is not allowed (You mustn't / You
  can't). mustn't is not the same as não tens de.
- **Typical mistake:** You mustn't come, it is optional. → You don't have to come, it is optional. · Yesterday I
  must work late. → Yesterday I had to work late.

**Português (pt-PT)**

- **O que é:** must e have to dizem que uma coisa é necessária. mustn't diz que uma coisa não é permitida. don't
  have to diz que uma coisa não é necessária.
- **Quando se usa:** have to para regras e obrigações que vêm de fora (I have to wear a badge at work). must para uma
  obrigação que quem fala sente, e em regras escritas (I must call my mother. Visitors must sign in). must não tem
  passado: usa-se had to (Yesterday I had to work late). mustn't = é proibido; don't have to = podes, mas não é
  necessário.
- **Exemplos:** You don't have to come; the meeting is optional. (Não tens de vir; a reunião é opcional.) · You
  mustn't share your password. (Não podes partilhar a tua palavra-passe.)
- **Comparação com o português:** ter de e dever cobrem must e have to. A armadilha é a negativa: não tens de vir quer
  dizer que não é necessário (You don't have to come), e não podes quer dizer que não é permitido (You mustn't /
  You can't). mustn't não é o mesmo que não tens de.
- **Erro típico:** You mustn't come, it is optional. → You don't have to come, it is optional. · Yesterday I must
  work late. → Yesterday I had to work late.

My review (2026-12-04): OK. Claude's note: (doubt 3: ter de, not ter que)

---

## 28. `conditional_first` — Zero and first conditional (B1)

**English**

- **What it is:** Zero conditional: if + present, present — something that is always true. First conditional: if +
  present, will + verb — a real possibility in the future.
- **When to use it:** Zero for facts and habits (If you heat ice, it melts. If I'm tired, I go to bed early). First
  for a real future situation (If it rains tomorrow, we will stay at home). **After if, when, as soon as, before and
  until, never will**: use the present, even for the future (When you arrive, call me).
- **Examples:** If you press this button, the machine stops. · If the client agrees, we will start on Monday.
- **Compared with Portuguese:** For the future, Portuguese uses the futuro do conjuntivo after se and quando (Se
  chover amanhã, ficamos em casa. Quando chegares, liga-me). English has no such form: it uses the present simple
  (If it rains, When you arrive). will goes only in the other part of the sentence.
- **Typical mistake:** If it will rain, I stay home. → If it rains, I will stay home.

**Português (pt-PT)**

- **O que é:** Zero conditional: if + presente, presente — uma coisa que é sempre verdade. First conditional: if +
  presente, will + verbo — uma possibilidade real no futuro.
- **Quando se usa:** Zero para factos e hábitos (If you heat ice, it melts. If I'm tired, I go to bed early). First
  para uma situação real no futuro (If it rains tomorrow, we will stay at home). **Depois de if, when, as soon as,
  before e until, nunca will**: usa-se o presente, mesmo para o futuro (When you arrive, call me).
- **Exemplos:** If you press this button, the machine stops. (Se carregares neste botão, a máquina para.) · If the
  client agrees, we will start on Monday. (Se o cliente concordar, começamos na segunda.)
- **Comparação com o português:** Para o futuro, o português usa o futuro do conjuntivo depois de se e quando (Se
  chover amanhã, ficamos em casa. Quando chegares, liga-me). O inglês não tem esta forma: usa o present simple (If
  it rains, When you arrive). O will vai só na outra parte da frase.
- **Erro típico:** If it will rain, I stay home. → If it rains, I will stay home.

My review (2026-12-04): OK.

---

## 29. `conditional_second` — Second conditional (B1)

**English**

- **What it is:** if + past simple, would + base verb: an imaginary or unlikely situation, now or in the future.
- **When to use it:** For something that is not true now (If I had more time, I would learn Japanese), or that is
  unlikely (If I won the lottery, I would stop working). With be, were is correct for every person: If I were you,
  I would ask. **Never would in the if part.** In everyday speech you will also hear If I was you; If I were you is
  always correct.
- **Examples:** If I had more time, I would learn to play the piano. · If I were you, I would talk to the manager.
- **Compared with Portuguese:** Portuguese uses the pretérito imperfeito do conjuntivo after se (Se eu tivesse
  dinheiro, viajava / viajaria). English uses the past simple after if (If I had money). It looks like a past
  tense, but the meaning is present or future: the past form shows that the situation is imaginary.
- **Typical mistake:** If I would have money, I would travel. → If I had money, I would travel.

**Português (pt-PT)**

- **O que é:** if + past simple, would + verbo na forma base: uma situação imaginária ou pouco provável, agora ou no
  futuro.
- **Quando se usa:** Para uma coisa que não é verdade agora (If I had more time, I would learn Japanese), ou que é
  pouco provável (If I won the lottery, I would stop working). Com be, were está correto para todas as pessoas: If I
  were you, I would ask. **Nunca would na parte do if.** Na fala do dia a dia também vais ouvir If I was you; If I
  were you está sempre correto.
- **Exemplos:** If I had more time, I would learn to play the piano. (Se tivesse mais tempo, aprendia a tocar
  piano.) · If I were you, I would talk to the manager. (Se fosse a ti, falava com o chefe.)
- **Comparação com o português:** O português usa o pretérito imperfeito do conjuntivo depois de se (Se eu tivesse
  dinheiro, viajava / viajaria). O inglês usa o past simple depois de if (If I had money). Parece um tempo do
  passado, mas o sentido é presente ou futuro: a forma do passado mostra que a situação é imaginária.
- **Erro típico:** If I would have money, I would travel. → If I had money, I would travel.

My review (2026-12-04): changed: one line about If I was you. Claude's note: (doubt 2: the card does not mention "If I was you"; should it?)

---

## 30. `passive_voice` — Passive voice, present and past (B1)

**English**

- **What it is:** The passive is be + past participle. It puts first the thing that receives the action, when who
  does it is not important or not known.
- **When to use it:** Present: is / are + participle (The reports are checked every week). Past: was / were +
  participle (The app was released in 2024). To say who did it, use by (by Ana). Irregular verbs use their past
  participle: written, made, sent, built.
- **Examples:** The data is updated every night. · The report was written by Ana.
- **Compared with Portuguese:** Portuguese has a passive with ser too (O relatório foi escrito pela Ana), so the idea
  is the same. But Portuguese often uses se instead (Aqui fala-se inglês. Os dados atualizam-se todas as noites),
  and English has no se for this: it uses the passive (English is spoken here. The data is updated every night).
  Without be, the sentence is wrong.
- **Typical mistake:** The report wrote by Ana yesterday. → The report was written by Ana yesterday.

**Português (pt-PT)**

- **O que é:** A passiva é be + particípio passado. Põe em primeiro lugar a coisa que recebe a ação, quando quem a
  faz não é importante ou não se sabe.
- **Quando se usa:** Presente: is / are + particípio (The reports are checked every week). Passado: was / were +
  particípio (The app was released in 2024). Para dizer quem fez, usa-se by (by Ana). Os verbos irregulares usam o
  seu particípio passado: written, made, sent, built.
- **Exemplos:** The data is updated every night. (Os dados são atualizados todas as noites.) · The report was written
  by Ana. (O relatório foi escrito pela Ana.)
- **Comparação com o português:** O português também tem uma passiva com ser (O relatório foi escrito pela Ana), por
  isso a ideia é a mesma. Mas o português usa muitas vezes o se (Aqui fala-se inglês. Os dados atualizam-se todas as
  noites), e o inglês não tem se para isto: usa a passiva (English is spoken here. The data is updated every night).
  Sem be, a frase está errada.
- **Erro típico:** The report wrote by Ana yesterday. → The report was written by Ana yesterday.

My review (2026-12-04): OK.
