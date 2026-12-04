# Rule cards, batch 4 (the other 8 B1 skills: articles, prepositions, pronouns, vocabulary) — for my review

Written by Claude on 2026-12-03, alone (auto mode). **Reviewed on 2026-12-04 and in the code (`tutor/rule_cards.py`).** After my OK, the cards go into
`tutor/rule_cards.py`. Review batch 2 first, then 3, then this one.

## How to review

Same as the other batches: write `OK` or the change in each "My review" line. Same style (5 parts, the start of the
card = what + when, English examples with a translation in brackets, "tu", pt-PT).

The three vocabulary cards (`make_do`, `word_choice`, `false_friends`) use **only pairs that are already in the
reviewed lists** (`skills.WORD_TRAPS`) or the skill's own `typical_mistake`, so no new pair enters the app through a
card.

Doubts Claude wants me to check (also repeated under each card):

1. `articles_no_article`: the card says that pt-PT uses an article with people's names (a Ana, o João). True for
   everyday speech in Portugal; check that you agree with the wording.
2. `dependent_prepositions`: "ser bom a" (pt-PT) vs "ser bom em" (pt-BR). The card uses "boa a matemática".
3. `make_do`: the card gives a GENERAL idea (make = a result, something new; do = an activity or a job) and says it
   is not a perfect rule. Do I want the general idea at all, or only the lists?
4. `false_friends`: 4 pairs in "when to use it". Too many for one card?

---

## 31. `articles_no_article` — No article: general ideas, possessives, names (B1)

**English**

- **What it is:** English uses no article (no the) for general ideas, before my / your / his..., and with most
  names of people, cities, countries, companies and products.
- **When to use it:** General ideas, with uncountable or plural nouns: Life is short. Data is important. I like
  dogs. With possessives: my brother, never the my brother. With names: Ana, Lisbon, Portugal, Google, Claude Pro.
  But use the for one specific thing (The life of a nurse is hard), and with a few countries: the UK, the USA, the
  Netherlands.
- **Examples:** Life is short. · I spoke with Ana and my brother yesterday.
- **Compared with Portuguese:** Portuguese uses the definite article in many of these places: A vida é curta. O meu
  irmão. Falei com a Ana. Adoro a França. English drops it: Life is short, my brother, I spoke with Ana, I love
  France. A general idea in Portuguese often has o / a / os / as; in English it has nothing.
- **Typical mistake:** The life is hard. → Life is hard. · I spoke with the my brother. → I spoke with my brother.

**Português (pt-PT)**

- **O que é:** O inglês não usa artigo (não usa the) para ideias gerais, antes de my / your / his..., e com a maior
  parte dos nomes de pessoas, cidades, países, empresas e produtos.
- **Quando se usa:** Ideias gerais, com nomes incontáveis ou no plural: Life is short. Data is important. I like
  dogs. Com possessivos: my brother, nunca the my brother. Com nomes: Ana, Lisbon, Portugal, Google, Claude Pro. Mas
  usa-se the para uma coisa concreta (The life of a nurse is hard), e com alguns países: the UK, the USA, the
  Netherlands.
- **Exemplos:** Life is short. (A vida é curta.) · I spoke with Ana and my brother yesterday. (Ontem falei com a Ana
  e com o meu irmão.)
- **Comparação com o português:** O português usa o artigo definido em muitos destes casos: A vida é curta. O meu
  irmão. Falei com a Ana. Adoro a França. O inglês tira-o: Life is short, my brother, I spoke with Ana, I love
  France. Uma ideia geral em português tem muitas vezes o / a / os / as; em inglês não tem nada.
- **Erro típico:** The life is hard. → Life is hard. · I spoke with the my brother. → I spoke with my brother.

My review (2026-12-04): OK. Claude's note: (doubt 1: articles with people's names in pt-PT)

---

## 32. `dependent_prepositions` — Verb or adjective + preposition (B1)

**English**

- **What it is:** Many verbs and adjectives are followed by one fixed preposition. The preposition is learned
  together with the word.
- **When to use it:** Common ones: depend on, listen to, wait for, look for, agree with, think about, pay for,
  interested in, good at, afraid of, married to, different from. Some verbs take no preposition in English but
  take one in Portuguese, and the other way round: discuss the plan, not discuss about the plan (think of falar
  sobre), enter the room (entrar na sala).
- **Examples:** It depends on the data. · She is very good at statistics.
- **Compared with Portuguese:** Portuguese also has fixed prepositions, but they are often different: depender de →
  depend on, ser bom a → be good at, casado com → married to. And some Portuguese verbs have no preposition where
  English needs one: ouvir música → listen to music, esperar o autocarro → wait for the bus, procurar as chaves →
  look for the keys.
- **Typical mistake:** It depends of you. → It depends on you. · I am waiting the bus. → I am waiting for the bus.

**Português (pt-PT)**

- **O que é:** Muitos verbos e adjetivos são seguidos de uma preposição fixa. A preposição aprende-se junto com a
  palavra.
- **Quando se usa:** Alguns comuns: depend on, listen to, wait for, look for, agree with, think about, pay for,
  interested in, good at, afraid of, married to, different from. Alguns verbos não têm preposição em inglês mas têm
  em português, e vice-versa: discuss the plan, e não discuss about the plan (pensa em falar sobre), enter the
  room (entrar na sala).
- **Exemplos:** It depends on the data. (Depende dos dados.) · She is very good at statistics. (Ela é muito boa a
  estatística.)
- **Comparação com o português:** O português também tem preposições fixas, mas muitas vezes são diferentes: depender
  de → depend on, ser bom a → be good at, casado com → married to. E alguns verbos portugueses não têm preposição
  onde o inglês precisa de uma: ouvir música → listen to music, esperar o autocarro → wait for the bus, procurar as
  chaves → look for the keys.
- **Erro típico:** It depends of you. → It depends on you. · I am waiting the bus. → I am waiting for the bus.

My review (2026-12-04): changed: "discuss the plan, not discuss about the plan (think of falar sobre)". Claude's note: (doubt 2: "ser bom a")

---

## 33. `relative_pronouns` — Relative pronouns: who / which / that / whose (B1)

**English**

- **What it is:** who, which, that and whose join a second part to a noun, to say which one you mean or to add
  information about it.
- **When to use it:** who for people · which for things and animals · that for people or things, to say which one
  you mean · whose for possession (the client whose order was late). Extra information between commas uses who or
  which, never that: My laptop, which is old, still works. When the pronoun is the object, it can be left out: the
  file (that) you sent.
- **Examples:** The analyst who built the model has left. · The file that you sent me is empty.
- **Compared with Portuguese:** Portuguese uses que for people and things (o homem que ligou, o ficheiro que
  enviaste). English chooses by the noun: who for people, which for things; that works for both only when it says
  which one you mean. cujo translates as whose (o cliente cuja encomenda chegou tarde → the client whose order was
  late).
- **Typical mistake:** The man which called you. → The man who called you.

**Português (pt-PT)**

- **O que é:** who, which, that e whose juntam uma segunda parte a um nome, para dizer de qual se trata ou para
  acrescentar informação sobre ele.
- **Quando se usa:** who para pessoas · which para coisas e animais · that para pessoas ou coisas, para dizer de qual
  se trata · whose para posse (the client whose order was late). Informação extra entre vírgulas usa who ou which,
  nunca that: My laptop, which is old, still works. Quando o pronome é o complemento, pode ficar de fora: the file
  (that) you sent.
- **Exemplos:** The analyst who built the model has left. (O analista que fez o modelo já saiu.) · The file that you
  sent me is empty. (O ficheiro que me enviaste está vazio.)
- **Comparação com o português:** O português usa que para pessoas e coisas (o homem que ligou, o ficheiro que
  enviaste). O inglês escolhe pelo nome: who para pessoas, which para coisas; that serve para os dois só quando diz
  de qual se trata. cujo traduz-se por whose (o cliente cuja encomenda chegou tarde → the client whose order was
  late).
- **Erro típico:** The man which called you. → The man who called you.

My review (2026-12-04): OK.

---

## 34. `too_enough` — Too / enough / as ... as (B1)

**English**

- **What it is:** too means more than is good or possible. enough means as much as is needed. as ... as says that
  two things are equal.
- **When to use it:** too + adjective (too hot, too late); too much / too many + noun. **enough after an adjective**
  (old enough, good enough) but **before a noun** (enough time, enough money). as + adjective + as (as fast as);
  not as ... as for a difference (not as fast as).
- **Examples:** This laptop is too slow for the model. · Is the room big enough for twenty people?
- **Compared with Portuguese:** demasiado often translates too, and suficiente / suficientemente translates enough.
  The trap is the order: Portuguese says suficientemente grande, English says big enough. And too is not the same
  as muito: muito quente is very hot (fine), demasiado quente is too hot (a problem). tão ... como translates as ...
  as (tão rápido como → as fast as).
- **Typical mistake:** I am enough old to decide. → I am old enough to decide.

**Português (pt-PT)**

- **O que é:** too quer dizer mais do que é bom ou possível. enough quer dizer tanto quanto é preciso. as ... as diz
  que duas coisas são iguais.
- **Quando se usa:** too + adjetivo (too hot, too late); too much / too many + nome. **enough depois de um adjetivo**
  (old enough, good enough) mas **antes de um nome** (enough time, enough money). as + adjetivo + as (as fast as);
  not as ... as para uma diferença (not as fast as).
- **Exemplos:** This laptop is too slow for the model. (Este portátil é demasiado lento para o modelo.) · Is the room
  big enough for twenty people? (A sala é suficientemente grande para vinte pessoas?)
- **Comparação com o português:** demasiado traduz muitas vezes too, e suficiente / suficientemente traduz enough. A
  armadilha é a ordem: em português dizemos suficientemente grande, em inglês diz-se big enough. E too não é o mesmo
  que muito: muito quente é very hot (está bem), demasiado quente é too hot (é um problema). tão ... como traduz-se
  por as ... as (tão rápido como → as fast as).
- **Erro típico:** I am enough old to decide. → I am old enough to decide.

My review (2026-12-04): OK.

---

## 35. `phrasal_verbs_common` — Common phrasal verbs (B1)

**English**

- **What it is:** A phrasal verb is a verb + a small word (up, out, in, off, on, after...). Together they have their
  own meaning, often different from the verb alone.
- **When to use it:** In everyday English they are more common than the formal one-word verb: find out
  (discover), give up (stop trying), look after (take care of), fill in (complete a form), turn on / turn off, carry
  on (continue), set up (prepare, install). The small word cannot be left out: it changes the meaning.
- **Examples:** Please fill in this form. · I found out that the data was wrong.
- **Compared with Portuguese:** Portuguese uses one verb for these (preencher, descobrir, desistir, tomar conta).
  The English one-word verb sometimes exists but sounds formal (discover, continue), or does not exist with this
  meaning. Translating word by word, a Portuguese speaker often drops the small word (fill this form) or chooses
  the formal verb.
- **Typical mistake:** Please fill this form. → Please fill in this form.

**Português (pt-PT)**

- **O que é:** Um phrasal verb é um verbo + uma palavra pequena (up, out, in, off, on, after...). Juntos têm um
  sentido próprio, muitas vezes diferente do verbo sozinho.
- **Quando se usa:** No inglês do dia a dia são mais comuns do que o verbo formal de uma só palavra: find out
  (descobrir), give up (desistir), look after (tomar conta de), fill in (preencher), turn on / turn off (ligar /
  desligar), carry on (continuar), set up (preparar, instalar). A palavra pequena não pode ficar de fora: muda o
  sentido.
- **Exemplos:** Please fill in this form. (Preenche este formulário, por favor.) · I found out that the data was
  wrong. (Descobri que os dados estavam errados.)
- **Comparação com o português:** O português usa um só verbo para estes casos (preencher, descobrir, desistir, tomar
  conta). O verbo inglês de uma só palavra às vezes existe mas soa formal (discover, continue), ou não existe com
  este sentido. Ao traduzir palavra a palavra, muitas vezes deixamos cair a palavra pequena (fill this form) ou
  escolhemos o verbo formal.
- **Erro típico:** Please fill this form. → Please fill in this form.

My review (2026-12-04): OK.

---

## 36. `make_do` — Make vs do (B1)

**English**

- **What it is:** fazer is make or do in English. The noun after it decides which one, and many pairs must be learned
  by heart.
- **When to use it:** make: make a mistake, make a phone call, make plans, make a promise, make progress, make a
  complaint, make noise, make the bed. do: do homework, do the dishes, do the shopping, do exercise, do your best,
  do someone a favour, do research. A general idea, not a perfect rule: make often has a result (something new),
  do is often an activity or a job.
- **Examples:** I made a mistake in the report. · Can you do me a favour?
- **Compared with Portuguese:** Portuguese uses fazer for all of these. English splits it in two, so the Portuguese
  word does not help: you must know the noun. And not every fazer is make or do: fazer uma pergunta → ask a
  question, faço 30 anos → I turn 30.
- **Typical mistake:** I did a mistake. → I made a mistake. · I need to make my homework. → I need to do my
  homework.

**Português (pt-PT)**

- **O que é:** fazer é make ou do em inglês. É o nome que vem a seguir que decide, e muitos pares têm de se aprender
  de cor.
- **Quando se usa:** make: make a mistake, make a phone call, make plans, make a promise, make progress, make a
  complaint, make noise, make the bed. do: do homework, do the dishes, do the shopping, do exercise, do your best,
  do someone a favour, do research. Uma ideia geral, não uma regra perfeita: make tem muitas vezes um resultado
  (uma coisa nova), do é muitas vezes uma atividade ou uma tarefa.
- **Exemplos:** I made a mistake in the report. (Fiz um erro no relatório.) · Can you do me a favour? (Podes
  fazer-me um favor?)
- **Comparação com o português:** O português usa fazer para todos estes casos. O inglês divide-o em dois, por isso a
  palavra portuguesa não ajuda: é preciso conhecer o nome. E nem todo o fazer é make ou do: fazer uma pergunta → ask
  a question, faço 30 anos → I turn 30.
- **Erro típico:** I did a mistake. → I made a mistake. · I need to make my homework. → I need to do my homework.

My review (2026-12-04): OK. Claude's note: (doubt 3: keep the "general idea"?)

---

## 37. `word_choice` — Word choice: one Portuguese word, two English words (B1)

**English**

- **What it is:** One Portuguese word can have two English translations with different meanings. The situation
  decides the English word, not the Portuguese one.
- **When to use it:** Common pairs: perder → miss (a bus, a meeting, a chance) / lose (your keys) · lembrar →
  remember (you) / remind (you make another person remember) · emprestar → lend (you give) / borrow (you take) ·
  conhecer → meet (the first time) / know. Ask yourself: who does what, and is it the first time?
- **Examples:** I missed the train this morning. · Can you lend me your charger?
- **Compared with Portuguese:** In Portuguese one word covers both meanings (perdi o comboio, perdi as chaves). In
  English the two words are not synonyms, and the wrong one changes the meaning: I lost the train sounds as if the
  train has disappeared.
- **Typical mistake:** I lost the bus. → I missed the bus. · Can you borrow me your pen? → Can you lend me your pen?

**Português (pt-PT)**

- **O que é:** Uma palavra portuguesa pode ter duas traduções em inglês com sentidos diferentes. É a situação que
  decide a palavra inglesa, não a palavra portuguesa.
- **Quando se usa:** Pares comuns: perder → miss (um autocarro, uma reunião, uma oportunidade) / lose (as chaves) ·
  lembrar → remember (tu) / remind (fazes outra pessoa lembrar-se) · emprestar → lend (tu dás) / borrow (tu
  recebes) · conhecer → meet (a primeira vez) / know. Pergunta a ti mesma ou a ti mesmo: quem faz o quê, e é a
  primeira vez?
- **Exemplos:** I missed the train this morning. (Perdi o comboio hoje de manhã.) · Can you lend me your charger?
  (Podes emprestar-me o teu carregador?)
- **Comparação com o português:** Em português uma palavra cobre os dois sentidos (perdi o comboio, perdi as chaves).
  Em inglês as duas palavras não são sinónimos, e a errada muda o sentido: I lost the train soa como se o comboio
  tivesse desaparecido.
- **Erro típico:** I lost the bus. → I missed the bus. · Can you borrow me your pen? → Can you lend me your pen?

My review (2026-12-04): OK.

---

## 38. `false_friends` — False friends, Portuguese / English (B1)

**English**

- **What it is:** False friends are English words that look like Portuguese words but mean something different.
- **When to use it:** Common ones: actually = na verdade (atualmente is currently) · pretend = fingir (pretender is
  intend) · assist = ajudar (assistir a is attend, or watch) · push = empurrar (puxar is pull). When an English word
  looks very like a Portuguese one, check its meaning before you use it.
- **Examples:** Currently, I work as a data scientist. · I attended a conference last week.
- **Compared with Portuguese:** The two words look alike, so the Portuguese meaning comes to mind first. But the
  meanings are not the same, and the sentence says something else: Actually I live in Lisbon means "in fact",
  not "at the moment".
- **Typical mistake:** Actually I live in Lisbon (= atualmente). → Currently I live in Lisbon. · I assisted a
  meeting. → I attended a meeting.

**Português (pt-PT)**

- **O que é:** Os falsos amigos são palavras inglesas parecidas com palavras portuguesas, mas que querem dizer outra
  coisa.
- **Quando se usa:** Alguns comuns: actually = na verdade (atualmente é currently) · pretend = fingir (pretender é
  intend) · assist = ajudar (assistir a é attend, ou watch) · push = empurrar (puxar é pull). Quando uma palavra
  inglesa é muito parecida com uma portuguesa, confirma o sentido antes de a usar.
- **Exemplos:** Currently, I work as a data scientist. (Atualmente, trabalho como cientista de dados.) · I attended a
  conference last week. (Na semana passada assisti a uma conferência.)
- **Comparação com o português:** As duas palavras são parecidas, por isso o sentido português vem primeiro à cabeça.
  Mas os sentidos não são os mesmos, e a frase diz outra coisa: Actually I live in Lisbon quer dizer "na verdade",
  e não "neste momento".
- **Erro típico:** Actually I live in Lisbon (= atualmente). → Currently I live in Lisbon. · I assisted a meeting.
  → I attended a meeting.

My review (2026-12-04): OK. Claude's note: (doubt 4: four pairs in "when to use it")
