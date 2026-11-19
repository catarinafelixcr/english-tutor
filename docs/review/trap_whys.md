# Trap reasons ("why") for every pair: for your review

Written 2026-11-19 by Claude. **Nothing here is in the code yet** (Step F waits for this review).

After your review, each pair in `skills.WORD_TRAPS` gets its `why`, and an exercise made from a pair saves the
pair's `why` as `trap_why`, never Gemini's text. The exercises already confirmed from a list (#72–#76,
#92–#95) get the new text through a one-time script.

**Style of every why:** 1–2 short sentences in simple English. First what the TRAP really means, then the right
word and when to use it. No reference to one sentence, because the same text is shown for every exercise of the
pair. A Portuguese word in brackets is added only when it really helps.

**How to review:** write OK, a change, or "remove" in the last column (or anywhere in the row).

Marks: ⚠️ = I have a doubt, explained under the table.

---

## word_choice: the 12 pairs already in the code

| # | Portuguese | Answer | Trap | Trap forms | Why | Your review |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | perder | miss | lose | loses, lost, losing | Lose is for something you cannot find any more, like your keys. A bus, a train, a meeting or a chance that goes without you: you miss it. | |
| 2 | lembrar | remind | remember | remembers, remembered, remembering | You remember something yourself. When you make ANOTHER person remember, you remind them: remind me to call. | |
| 3 | emprestar | lend | borrow | borrows, borrowed, borrowing | Borrow is to take something from someone for a short time. To give it for a short time, use lend: I lend you my pen. | |
| 4 | esperar | hope | wait | waits, waited, waiting | Wait is for time that passes until something happens. To want something good to happen, use hope: I hope you are well. | |
| 5 | esperar | expect | wait | waits, waited, waiting | Wait is for time that passes until something happens. To think that something will happen, use expect: we expect 50 people. | |
| 6 | ouvir | listen to | hear | hears, heard, hearing | Hear is when a sound comes to you, even without trying. To pay attention on purpose, use listen to: listen to me. | |
| 7 | ver | watch | see | sees, saw, seen, seeing | See is when something is in front of your eyes. To look at something on purpose for a long time (TV, the children, a whole match), use watch. ⚠️ changed | |
| 8 | ganhar | earn | win | wins, won, winning | Win is for a game, a prize or a competition. Money you get for your work is earned. | |
| 9 | levar | take | bring | brings, brought, bringing | Bring is to carry something TO the place where you are (or where the listener is). From here to another place, use take. ⚠️ changed | |
| 10 | conhecer | meet | know | knows, knew, known, knowing | Know is for a person you already know. The first time you see someone, use meet: I met him yesterday. | |
| 11 | passar | spend | pass | passes, passed, passing | Pass is to go past something, or to succeed in a test. Time and money are spent: I spent the weekend at home. | |
| 12 | ficar | get | stay | stays, stayed, staying | Stay is to remain in a place or in the same state. A change (ficar cansado, ficar doente) uses get: I got tired. | |

**⚠️ changed (2026-11-19, after #74 and #76 were dropped): the used_for of #6, #7 and #9 is now stricter in
`skills.py`** (already in the code, commits of tonight):

- #6 ouvir: ONLY sentences where hear is clearly wrong: an order (Listen to me!), or listening with attention
  (carefully, every word). Never music or a podcast you like (#96).
- #7 ver: ONLY TV (watch TV), or watching something on purpose for a long time (watch the children, watch the
  whole match). Never a film or a video: "see a film" is normal English (#74). I changed its why to match.
- #9 levar: the sentence MUST show where the speaker is and that the place is somewhere else (from my desk to
  the client's office, home with you). Otherwise "bring" can be right (#76).

## word_choice: the 17 new pairs you approved

`used_for` is new for these pairs: please check it too.

| # | Portuguese | Answer | Trap | Trap forms | also_right | used_for | Why | Your review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 13 | tirar (uma nota) | get | take | takes, took, taken, taking | | a grade or a mark in a test or an exam (tirei 15) | In English you do not take a grade: you get it. Get a good grade, get 15 in the test. | |
| 14 | marcar (consulta) | make | mark | marks, marked, marking | book, schedule | an appointment with a doctor or a dentist, or a meeting | Mark is to put a sign on something. An appointment or a meeting is made (or booked): make an appointment. | |
| 15 | fazer (anos) | turn | make | makes, made, making | | a birthday: the age a person reaches (faço 30 anos) | In English you do not make years. The age changes with turn: I turn 30 tomorrow. | |
| 16 | ainda (não) | yet | still | (none: not a verb) | | a negative sentence or a question, with the gap as the LAST word (ainda não acabei) | Still is for something that continues. In a negative sentence or a question, at the end, use yet: I haven't finished yet. | |
| 17 | pedir (restaurante) | order | ask | asks, asked, asking | ask for ⚠️ | food or a drink in a restaurant or a café, with the food AFTER the gap | Ask is for a question or a favour. Food and drinks in a restaurant are ordered: I ordered a coffee. | |
| 18 | tocar (instrumento) | play | touch | touches, touched, touching | | a musical instrument (toco piano) | Touch is to put your hand on something. Music on an instrument is played: she plays the piano. | |
| 19 | adormecer | fall asleep | sleep | sleeps, slept, sleeping | go to sleep ⚠️ | the moment someone starts to sleep, often without wanting to | Sleep is the state of sleeping. The moment you start to sleep is fall asleep: I fell asleep on the sofa. | |
| 20 | receita (médico) | prescription | recipe | recipes | | the paper from the doctor for medicine | A recipe tells you how to cook a dish. The paper from the doctor for medicine is a prescription. | |
| 21 | conta (restaurante) | bill | account | accounts | check | what you pay at the end of a meal | An account is at a bank or on a website. In a restaurant you ask for the bill (check in American English). | |
| 22 | nota (escola) | grade | note | notes | mark | the number or letter a teacher gives to your work | A note is a short written message. The number or letter for your work at school is a grade (mark in British English). | |
| 23 | lugar (comboio, cinema) | seat | place | places | | where you sit in a train, a cinema, a plane or a bus | Place is a general word for an area or a position. Where you sit in a train, a cinema or a plane is a seat. | |
| 24 | carregar (telemóvel) | charge | load | loads, loaded, loading | | a phone, a laptop or a battery | Load is to put things into a car, a machine or a program. A phone or a battery is charged. | |
| 25 | desligar (chamada) | hang up | turn off | turns off, turned off, turning off | | ending a phone call (desliguei a chamada) | Turn off is for a machine or a light. To end a phone call, say hang up. | |
| 26 | ficar com | keep | stay with | stays with, stayed with, staying with | | having something and not giving it back (fica com o troco) | Stay with is to be with a person or in a place. To have something and not give it back, say keep: keep the change. | |
| 27 | deixar (alguém fazer) | let | leave | leaves, left, leaving | (allow removed) | giving permission: let + person + verb (deixa-me ajudar) | Leave is to go away from a place, or to put something somewhere. To give permission, say let: let me help you. | |
| 28 | subir (preços) | rise | raise | raises, raised, raising | go up, increase | prices, numbers or temperatures that go up BY THEMSELVES (no object after the gap) | Raise always needs an object: you raise something. When prices go up by themselves, they rise. | |
| 29 | pôr (roupa) | put on | put | puts, putting | | clothes, shoes, a coat (pôr o casaco) | Put alone is to place something somewhere. Clothes go on your body: put on your coat. | |

## false_friends: the 19 pairs already in the code + atender

| # | Portuguese | Answer | Trap | Trap forms | Why | Your review |
| --- | --- | --- | --- | --- | --- | --- |
| 30 | atualmente | currently | actually | | Actually means "na verdade". For something true now, at the present time, say currently. | |
| 31 | assistir a | attend | assist | assists, assisted, assisting | Assist means to help. To be present at a meeting, a class or a conference, say attend. | |
| 32 | assistir a | watch | assist | assists, assisted, assisting | Assist means to help. For a film, a match or a show, say watch. | |
| 33 | pretender | intend | pretend | pretends, pretended, pretending | Pretend means "fingir". To have a plan to do something, say intend: I intend to stay. | |
| 34 | realizar | carry out | realize | realizes, realized, realizing, realise, realises, realised, realising | Realize means "perceber, dar-se conta". To do a project, a study or a test, say carry out. | |
| 35 | puxar | pull | push | pushes, pushed, pushing | Push is "empurrar". To move something toward you is pull: pull the door. | |
| 36 | eventualmente | possibly | eventually | | Eventually means "finalmente, no fim". For something that may happen, or not, say possibly. | |
| 37 | livraria | bookshop | library | libraries | A library lends books for free ("biblioteca"). A shop that sells books is a bookshop. ⚠️ | |
| 38 | constipação | cold | constipation | | Constipation is a problem of the stomach ("prisão de ventre"). A small illness with a runny nose is a cold. | |
| 39 | sensível | sensitive | sensible | | Sensible means "sensato". A person who is easily hurt, or skin that reacts easily, is sensitive. | |
| 40 | parentes | relatives | parents | | Parents are only your mother and father ("pais"). Uncles, cousins and grandparents are relatives. | |
| 41 | compromisso | appointment | compromise | compromises | A compromise is an agreement where each side gives a little ("cedência"). A meeting at a fixed time is an appointment. | |
| 42 | resumir | summarize | resume | resumes, resumed, resuming | Resume means to start again after a pause ("retomar"). To say the main points in a few words, say summarize. ⚠️ | |
| 43 | data | date | data | | Data means information and numbers ("dados"). The day of the month is the date. | |
| 44 | pasta | folder | pasta | | Pasta is food ("massa"). A place for files on a computer is a folder. | |
| 45 | costume | habit | costume | costumes | A costume is clothes for a party or a play ("fantasia"). Something you usually do is a habit. ⚠️ | |
| 46 | esquisito | strange | exquisite | | Exquisite means very beautiful and delicate ("requintado"). Unusual or odd is strange. | |
| 47 | fábrica | factory | fabric | fabrics | Fabric is cloth ("tecido"). A building where things are made is a factory. | |
| 48 | discussão | argument | discussion | discussions | A discussion is a calm talk about a topic. When people are angry and shout, it is an argument. | |
| 49 | atender (o telefone) | answer | attend | attends, attended, attending | Attend means to be present at an event ("assistir a"). To pick up a phone that rings, say answer: answer the phone. | |

New `used_for` for #49: "a phone that rings (atender o telefone, atender uma chamada)".

## make_do: the 16 pairs of make_do_pairs.md

Trap forms for every MAKE pair (trap do): does, did, doing, done.
Trap forms for every DO pair (trap make): makes, made, making.

| # | Portuguese | Answer | Trap | Why | Your review |
| --- | --- | --- | --- | --- | --- |
| 50 | fazer (um erro) | make | do | With a mistake, English uses make: make a mistake. Do is for tasks and work. | |
| 51 | fazer (uma chamada) | make | do | With a phone call, English uses make: make a call. Do is for tasks and work. | |
| 52 | fazer (barulho) | make | do | With noise, English uses make: make noise. Make is for things we cause or create. | |
| 53 | fazer (planos) | make | do | With plans, English uses make: make plans. Make is for things we create. | |
| 54 | fazer (a cama) | make | do | With the bed, English uses make: make the bed. It is a fixed expression. | |
| 55 | fazer (uma promessa) | make | do | With a promise, English uses make: make a promise. | |
| 56 | fazer (progressos) | make | do | With progress, English uses make: make progress. | |
| 57 | fazer (uma reclamação) | make | do | With a complaint, English uses make: make a complaint. | |
| 58 | fazer (os trabalhos de casa) | do | make | With homework, English uses do: do your homework. Do is for tasks and work. | |
| 59 | fazer (exercício) | do | make | With exercise and sport, English uses do: do exercise, do yoga. | |
| 60 | fazer (as compras) | do | make | With the shopping, English uses do: do the shopping. Do is for jobs at home. | |
| 61 | fazer (a loiça) | do | make | With the dishes, English uses do: do the dishes. Do is for jobs at home. | |
| 62 | fazer (um favor) | do | make | With a favour, English uses do: do someone a favour. | |
| 63 | fazer (o seu melhor) | do | make | With your best, English uses do: do your best. | |
| 64 | fazer (negócio) | do | make | With business, English uses do: do business with a company. | |
| 65 | fazer (uma pesquisa) | do | make | With research, English uses do: do research. Do is for work and study. | |

---

## ⚠️ My doubts

**also_right words that need a different structure (your point 1).** The danger: Gemini puts the word in
`accepted_answers`, and then the code accepts it as an exact match even when the sentence does not allow it.

- **deixar → allow: removed** (let me go / allow me TO go).
- **#17 pedir → "ask for":** fine with a noun after the gap ("I ___ a coffee"), but wrong when nothing follows
  ("Are you ready to ___?": "ask for" needs an object). I wrote "with the food AFTER the gap" in used_for. Keep
  it, or remove "ask for" to be safe?
- **#19 adormecer → "go to sleep":** same structure, but a different MEANING: "go to sleep" is a decision
  (I went to sleep at 11), "fall asleep" can happen without wanting it (I fell asleep during the film).
  In "during the film", "went to sleep" is odd. I propose to remove it from also_right; the AI grader can still
  accept it when it fits.
- **#45 costume → "custom" (already in the code):** "tenho o costume de" → "I have a habit of ...ing", but
  "I have a custom of ..." is not natural; "custom" fits only "It is my custom to ..." (formal) or a custom of a
  country. I propose to remove "custom" from also_right.
- **#61 a loiça → "wash"** (in make_do_pairs.md): "wash the dishes" is fine, but "wash the washing-up" is not.
  If you keep "wash", used_for must say "the dishes" only (I already removed "the washing-up" from it here).
- Checked and fine (same structure): marcar → book, schedule; conta → check; nota → mark;
  subir → go up, increase; exercício → get; pesquisa → carry out.

**Other doubts**

- **#37 livraria:** "bookstore" (American) is also right and is not in also_right. Add it?
- **#42 resumir:** "summarise" (British spelling) should be accepted too. The grader will accept it, but the
  code would not see it as an exact match. Add "summarise" to also_right?
- **Trap forms of nouns** (#20–#23, #41, #45, #47, #48): I added the plural, because a sentence can need it
  ("two seats"). If you prefer, verbs only.
- **#28 subir:** "raise" with no object is clearly wrong, but "raised" can be right in a passive sentence
  ("prices were raised"). used_for says "no object after the gap" and "by themselves", which should avoid it.
- **#16 ainda → yet:** needs the new `gap_at_end` code check (the gap is the last word before the final
  punctuation). The pair will have `"gap_at_end": True`.
- **The make_do whys are repetitive** ("With X, English uses make"). On purpose: for make/do there is no deep
  rule, the noun decides. Tell me if you want a short general line added to each ("Make is often for things we
  create; do is for tasks").
