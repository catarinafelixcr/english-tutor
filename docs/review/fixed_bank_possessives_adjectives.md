# Fixed bank: possessive_pronouns and adjective_position

Written by Claude on 2026-12-04 for my review. **Reviewed on 2026-12-04 (by me and a reviewer) and in the code
(`tutor/fixed_bank.py`).** A change here must be copied to `tutor/fixed_bank.py` (it then
gets a new bank version). Practice takes these 2 skills from the bank, with no Gemini request.

**Why a bank:** after 4 tries with Gemini, each fix moved the problem somewhere else (wrong owner, "the" also fits,
missing article, strange situations). A fixed list written once and reviewed has none of these problems.

**The rules Claude followed for every item**

- Exactly one answer fits. No other word is natural in the gap.
- The trap is the mistake a Portuguese speaker makes, and it is clearly wrong (not "also possible").
- possessive_pronouns: only body parts and fixed expressions (do your best). No clothes: "put on the coat" is
  correct English when it is a specific coat, so "the" would not be clearly wrong. No other possessive word in the
  sentence (it would give the answer away). The owner is clear: a name, a family word or a pronoun, never "my
  neighbour" (man or woman?).
- adjective_position: the brackets have the noun first (the Portuguese order); the answer is adjective + noun. The
  sentences speak about things in general (plural or uncountable nouns), so no "the" is missing. Most adjectives
  are ones Portuguese puts AFTER the noun (colours, nationalities, água fria), where the trap is strongest.
- The hint is about the situation, never about the rule and never with the answer words.
- Level A2 for all. Trap confirmed from the start (graded by code, no AI), because the traps are clear and
  reviewed.

---

## Part 1 - possessive_pronouns (30 items)

The why follows one pattern: "In English, body parts take a possessive: {owner} → {answer} {thing}. Portuguese
uses the article ({portuguese}), so "the" feels right, but English says {answer} {thing}." Items 13 and 15
(voice, breath) use "In English, your body and things like your voice or breath take a possessive: ...", and items
16 and 23 (do your best) have their own why. "(also: a)" = an accepted answer: "broke a leg skiing" is natural
English too, so it is never graded wrong.

| # | Sentence | Answer | Trap | Why (shown when I write the trap) | Hint |
| --- | --- | --- | --- | --- | --- |
| 1 | My brother broke ___ arm playing football. | his (also: an) | the | In English, body parts take a possessive: my brother → his arm. Portuguese uses the article (partiu o braço), so "the" feels right, but English says his arm. | An accident during a game |
| 2 | Ana slipped on the ice and broke ___ leg. | her (also: a) | the | In English, body parts take a possessive: Ana → her leg. Portuguese uses the article (partiu a perna), so "the" feels right, but English says her leg. | A fall in winter |
| 3 | My father cut ___ finger while he was making dinner. | his (also: a) | the | In English, body parts take a possessive: my father → his finger. Portuguese uses the article (cortou o dedo), so "the" feels right, but English says his finger. | A small accident with a knife |
| 4 | My sister hurt ___ back when she moved the sofa. | her | the | In English, body parts take a possessive: my sister → her back. Portuguese uses the article (magoou as costas), so "the" feels right, but English says her back. | Carrying something very heavy |
| 5 | The children washed ___ hands before lunch. | their | the | In English, body parts take a possessive: the children → their hands. Portuguese uses the article (lavaram as mãos), so "the" feels right, but English says their hands. | Getting ready to eat |
| 6 | Every night, my son brushes ___ teeth before bed. | his | the | In English, body parts take a possessive: my son → his teeth. Portuguese uses the article (lava os dentes), so "the" feels right, but English says his teeth. | A habit in the bathroom |
| 7 | The students raised ___ hands to answer the question. | their | the | In English, body parts take a possessive: the students → their hands. Portuguese uses the article (levantaram a mão), so "the" feels right, but English says their hands. | In class, wanting to speak |
| 8 | My grandmother closed ___ eyes and listened to the music. | her | the | In English, body parts take a possessive: my grandmother → her eyes. Portuguese uses the article (fechou os olhos), so "the" feels right, but English says her eyes. | Relaxing with a song |
| 9 | Pedro twisted ___ ankle during the football game. | his (also: an) | the | In English, body parts take a possessive: Pedro → his ankle. Portuguese uses the article (torceu o tornozelo), so "the" feels right, but English says his ankle. | A sports injury |
| 10 | My mother brushes ___ hair every morning. | her | the | In English, body parts take a possessive: my mother → her hair. Portuguese uses the article (escova o cabelo), so "the" feels right, but English says her hair. | Getting ready in front of the mirror |
| 11 | The baby is crying because she hit ___ head on the table. | her | the | In English, body parts take a possessive: the baby (she) → her head. Portuguese uses the article (bateu com a cabeça), so "the" feels right, but English says her head. | A small accident at home |
| 12 | My boss shook ___ head: he did not like the idea. | his | the | In English, body parts take a possessive: my boss → his head. Portuguese uses the article (abanou a cabeça), so "the" feels right, but English says his head. | Saying no without words |
| 13 | Maria lost ___ voice after singing all night at the party. | her | the | In English, your body and things like your voice or breath take a possessive: Maria → her voice. Portuguese uses the article (perdeu a voz), so "the" feels right, but English says her voice. | Too much singing |
| 14 | My uncle burned ___ hand on the hot pan. | his | the | In English, body parts take a possessive: my uncle → his hand. Portuguese uses the article (queimou a mão), so "the" feels right, but English says his hand. | An accident in the kitchen |
| 15 | The swimmers held ___ breath underwater. | their | the | In English, your body and things like your voice or breath take a possessive: the swimmers → their breath. Portuguese uses the article (sustiveram a respiração), so "the" feels right, but English says their breath. | Staying under the water |
| 16 | João always does ___ best at work. | his | the | English says do + possessive + best: João → his best. Portuguese says dar o (seu) melhor, so "the" feels right, but English says do his best. | Trying very hard |
| 17 | We crossed ___ fingers and waited for the results. | our | the | In English, body parts take a possessive: we → our fingers. Portuguese uses the article (cruzámos os dedos), so "the" feels right, but English says our fingers. | Hoping for good news |
| 18 | I washed ___ face with cold water to wake up. | my | the | In English, body parts take a possessive: I → my face. Portuguese uses the article (lavei a cara), so "the" feels right, but English says my face. | Early in the morning |
| 19 | My father hurt ___ knee when he was running. | his | the | In English, body parts take a possessive: my father → his knee. Portuguese uses the article (magoou o joelho), so "the" feels right, but English says his knee. | A problem during exercise |
| 20 | The kids are brushing ___ teeth in the bathroom. | their | the | In English, body parts take a possessive: the kids → their teeth. Portuguese uses the article (estão a lavar os dentes), so "the" feels right, but English says their teeth. | Before going to sleep |
| 21 | Sofia blew ___ nose because she had a cold. | her | the | In English, body parts take a possessive: Sofia → her nose. Portuguese uses the article (assoou o nariz), so "the" feels right, but English says her nose. | Being ill in winter |
| 22 | My parents shook ___ heads when they saw the price. | their | the | In English, body parts take a possessive: my parents → their heads. Portuguese uses the article (abanaram a cabeça), so "the" feels right, but English says their heads. | Something too expensive |
| 23 | Rita did ___ best in the exam, but it was very difficult. | her | the | English says do + possessive + best: Rita → her best. Portuguese says dar o (seu) melhor, so "the" feels right, but English says do her best. | A hard test |
| 24 | Tiago broke ___ leg skiing last winter. | his (also: a) | the | In English, body parts take a possessive: Tiago → his leg. Portuguese uses the article (partiu a perna), so "the" feels right, but English says his leg. | A holiday in the snow |
| 25 | The players lifted ___ arms to celebrate the goal. | their | the | In English, body parts take a possessive: the players → their arms. Portuguese uses the article (levantaram os braços), so "the" feels right, but English says their arms. | A happy moment in a match |
| 26 | Mr Silva cut ___ hand on a broken glass. | his | the | In English, body parts take a possessive: Mr Silva → his hand. Portuguese uses the article (cortou a mão), so "the" feels right, but English says his hand. | Cleaning up after an accident |
| 27 | The cooks wash ___ hands before they touch the food. | their | the | In English, body parts take a possessive: the cooks → their hands. Portuguese uses the article (lavam as mãos), so "the" feels right, but English says their hands. | Rules in a restaurant kitchen |
| 28 | Ana opened ___ eyes when the alarm rang. | her | the | In English, body parts take a possessive: Ana → her eyes. Portuguese uses the article (abriu os olhos), so "the" feels right, but English says her eyes. | Waking up |
| 29 | My grandfather hurt ___ shoulder in the garden. | his | the | In English, body parts take a possessive: my grandfather → his shoulder. Portuguese uses the article (magoou o ombro), so "the" feels right, but English says his shoulder. | Working outside |
| 30 | Inês dried ___ hair after the shower. | her | the | In English, body parts take a possessive: Inês → her hair. Portuguese uses the article (secou o cabelo), so "the" feels right, but English says her hair. | After washing |

Answers: his 11, her 10, their 7, plus our (item 17) and my (item 18), so I also practise the other possessives.

My review (2026-12-04, with a reviewer): done. Changed: items 1, 2, 3, 9, 24 accept a / an; items 13 and 15 get the voice-or-breath why; item 15 says underwater; items 16 and 23 say dar o (seu) melhor.

---

## Part 2 - adjective_position (30 items)

The brackets show the Portuguese order (noun / adjective); I write the English order. The why follows one pattern:
"In English the adjective comes before the noun: {answer}. Portuguese usually puts it after ({portuguese}), so
{trap} feels right, but English says {answer}."

| # | Sentence | Answer | Trap | Why (shown when I write the trap) | Hint |
| --- | --- | --- | --- | --- | --- |
| 1 | I always buy ___ (peppers / red) for my salad. | red peppers | peppers red | In English the adjective comes before the noun: red peppers. Portuguese usually puts it after (pimentos vermelhos), so "peppers red" feels right, but English says red peppers. | Vegetables of one colour |
| 2 | We drink ___ (water / cold) when it is very hot. | cold water | water cold | In English the adjective comes before the noun: cold water. Portuguese usually puts it after (água fria), so "water cold" feels right, but English says cold water. | A drink on a summer day |
| 3 | My father loves ___ (food / Italian). | Italian food | food Italian | In English the adjective comes before the noun: Italian food. Portuguese usually puts it after (comida italiana), so "food Italian" feels right, but English says Italian food. | Pizza and pasta |
| 4 | In winter I wear ___ (clothes / warm). | warm clothes | clothes warm | In English the adjective comes before the noun: warm clothes. Portuguese usually puts it after (roupa quente), so "clothes warm" feels right, but English says warm clothes. | What you put on when it is cold |
| 5 | She prefers ___ (wine / white) with fish. | white wine | wine white | In English the adjective comes before the noun: white wine. Portuguese usually puts it after (vinho branco), so "wine white" feels right, but English says white wine. | A drink with dinner |
| 6 | The supermarket sells ___ (bread / fresh) every morning. | fresh bread | bread fresh | In English the adjective comes before the noun: fresh bread. Portuguese usually puts it after (pão fresco), so "bread fresh" feels right, but English says fresh bread. | Baked today |
| 7 | I can't sleep because my neighbours play ___ (music / loud). | loud music | music loud | In English the adjective comes before the noun: loud music. Portuguese usually puts it after (música alta), so "music loud" feels right, but English says loud music. | Too much noise at night |
| 8 | In Lisbon you can use ___ (transport / public) to get around. | public transport | transport public | In English the adjective comes before the noun: public transport. Portuguese usually puts it after (transportes públicos), so "transport public" feels right, but English says public transport. | Buses, trams and the metro |
| 9 | My team writes ___ (emails / short) to save time. | short emails | emails short | In English the adjective comes before the noun: short emails. Portuguese usually puts it after (emails curtos), so "emails short" feels right, but English says short emails. | Messages with few words |
| 10 | He drinks ___ (tea / green) every afternoon. | green tea | tea green | In English the adjective comes before the noun: green tea. Portuguese usually puts it after (chá verde), so "tea green" feels right, but English says green tea. | A hot drink from Asia |
| 11 | We always look for ___ (flights / cheap) to London. | cheap flights | flights cheap | In English the adjective comes before the noun: cheap flights. Portuguese usually puts it after (voos baratos), so "flights cheap" feels right, but English says cheap flights. | Travelling with little money |
| 12 | Do you like ___ (food / spicy)? | spicy food | food spicy | In English the adjective comes before the noun: spicy food. Portuguese usually puts it after (comida picante), so "food spicy" feels right, but English says spicy food. | Meals that burn your mouth |
| 13 | For long walks you need ___ (shoes / comfortable). | comfortable shoes | shoes comfortable | In English the adjective comes before the noun: comfortable shoes. Portuguese usually puts it after (sapatos confortáveis), so "shoes comfortable" feels right, but English says comfortable shoes. | Walking for hours |
| 14 | I don't like ___ (meetings / long) on Friday afternoons. | long meetings | meetings long | In English the adjective comes before the noun: long meetings. Portuguese usually puts it after (reuniões longas), so "meetings long" feels right, but English says long meetings. | Work that never ends before the weekend |
| 15 | Our manager has ___ (ideas / interesting) for the new project. | interesting ideas | ideas interesting | In English the adjective comes before the noun: interesting ideas. Portuguese usually puts it after (ideias interessantes), so "ideas interesting" feels right, but English says interesting ideas. | Good thoughts for work |
| 16 | The model needs ___ (data / clean) to work well. | clean data | data clean | In English the adjective comes before the noun: clean data. Portuguese usually puts it after (dados limpos), so "data clean" feels right, but English says clean data. | Information with no errors |
| 17 | She listens to ___ (music / Brazilian) when she cooks. | Brazilian music | music Brazilian | In English the adjective comes before the noun: Brazilian music. Portuguese usually puts it after (música brasileira), so "music Brazilian" feels right, but English says Brazilian music. | Songs from South America |
| 18 | There are ___ (dishes / dirty) in the sink again. | dirty dishes | dishes dirty | In English the adjective comes before the noun: dirty dishes. Portuguese usually puts it after (loiça suja), so "dishes dirty" feels right, but English says dirty dishes. | Nobody washed up |
| 19 | This blog gives ___ (tips / useful) for travellers. | useful tips | tips useful | In English the adjective comes before the noun: useful tips. Portuguese usually puts it after (dicas úteis), so "tips useful" feels right, but English says useful tips. | Good advice for a trip |
| 20 | We work with ___ (colleagues / friendly). | friendly colleagues | colleagues friendly | In English the adjective comes before the noun: friendly colleagues. Portuguese usually puts it after (colegas simpáticos), so "colleagues friendly" feels right, but English says friendly colleagues. | Nice people at the office |
| 21 | There were ___ (seats / empty) in the cinema last night. | empty seats | seats empty | In English the adjective comes before the noun: empty seats. Portuguese usually puts it after (lugares vazios), so "seats empty" feels right, but English says empty seats. | Not many people came |
| 22 | I never answer ___ (emails / important) on my phone. | important emails | emails important | In English the adjective comes before the noun: important emails. Portuguese usually puts it after (emails importantes), so "emails important" feels right, but English says important emails. | Work messages that need care |
| 23 | My grandmother makes ___ (cakes / delicious). | delicious cakes | cakes delicious | In English the adjective comes before the noun: delicious cakes. Portuguese usually puts it after (bolos deliciosos), so "cakes delicious" feels right, but English says delicious cakes. | Sweet food from the oven |
| 24 | Portugal has ___ (beaches / beautiful). | beautiful beaches | beaches beautiful | In English the adjective comes before the noun: beautiful beaches. Portuguese often puts it after (praias bonitas), so "beaches beautiful" feels right, but English says beautiful beaches. | Sand and sea |
| 25 | At the market they sell ___ (fruit / local). | local fruit | fruit local | In English the adjective comes before the noun: local fruit. Portuguese usually puts it after (fruta local), so "fruit local" feels right, but English says local fruit. | Food grown near here |
| 26 | I prefer ___ (coffee / strong) in the morning. | strong coffee | coffee strong | In English the adjective comes before the noun: strong coffee. Portuguese usually puts it after (café forte), so "coffee strong" feels right, but English says strong coffee. | A drink to wake up |
| 27 | The company is looking for ___ (people / creative). | creative people | people creative | In English the adjective comes before the noun: creative people. Portuguese usually puts it after (pessoas criativas), so "people creative" feels right, but English says creative people. | New workers with ideas |
| 28 | We had ___ (weather / sunny) all week. | sunny weather | weather sunny | In English the adjective comes before the noun: sunny weather. Portuguese usually puts it after (tempo soalheiro), so "weather sunny" feels right, but English says sunny weather. | A week with no rain |
| 29 | My son reads ___ (books / funny) before bed. | funny books | books funny | In English the adjective comes before the noun: funny books. Portuguese usually puts it after (livros engraçados), so "books funny" feels right, but English says funny books. | Stories that make you laugh |
| 30 | Big cities have ___ (streets / busy). | busy streets | streets busy | In English the adjective comes before the noun: busy streets. Portuguese usually puts it after (ruas movimentadas), so "streets busy" feels right, but English says busy streets. | Many cars and people |

My review (2026-12-04, with a reviewer): done. Changed: item 8 (to get around), item 13 (hint), item 22 (new sentence: the old one needed "the important emails").

---

## Doubts Claude found while writing

1. **Possessive item 15 (held their breath):** "breath" is not a body part, but it works the same way (suster a
   respiração). Keep, or replace with another body part?
2. **Possessive items 16 and 23 (do your best):** not a body part, but the same mistake with the article ("dar o
   melhor" → "did the best"). Keep both, one, or none?
3. **Adjective item 24 (praias bonitas):** Portuguese can also say "belas praias", so the trap is a little weaker
   here. Keep or replace?
4. **Adjective item 18 (loiça suja):** in Portuguese "loiça" is one word for all the dishes; the English noun is
   plural. Fine for the exercise, I think.

**My answers (2026-12-04):** 1 keep, with the new why; 2 keep both; 3 keep; 4 fine.
