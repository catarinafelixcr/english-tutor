# Bold key words in the rule cards (Q7, 2026-12-04)

Your rule: only bold, no word of the reviewed text changes. The card text in `tutor/rule_cards.py` is not edited:
the key forms of each skill are listed in `tutor/card_bold.py`, and the app adds the bold when it draws the card,
in WHAT IT IS, WHEN and EXAMPLES. PORTUGUESE and TYPICAL MISTAKE have no bold (the mistake already has the red and
green marks). A test proves that each card without the bold is exactly the reviewed text.

In a Portuguese card, the forms that are also Portuguese words (a, do, as, no) are never bold.

What to check: is each bold word a key word of the rule? A word that should not be bold, or a missing one: write it
next to the card, and I change the list (never the card).

Made by `python -m scripts.list_card_bold`.

## Verb to be (`to_be`)

Key forms: am · is · are

- English
  - WHAT IT IS: am, is, are
  - WHEN: am, am, am, is, is
  - EXAMPLES: am, are
- Portuguese
  - WHAT IT IS: am, is, are
  - WHEN: am, am, am
  - EXAMPLES: am, are

## There is / there are (`there_is_are`)

Key forms: there is · there are · there was · there were

- English
  - WHAT IT IS: There is, there are
  - WHEN: There is, there is, there is, There are, there are, there was, there were
  - EXAMPLES: There is, There are
- Portuguese
  - WHAT IT IS: There is, there are
  - WHEN: There is, there is, there is, There are, there are, there was, there were
  - EXAMPLES: There is, There are

## Present simple (he/she/it + s) (`present_simple`)

Key forms: -s · -es · works · goes · finishes · checks · always · usually · often · every day

- English
  - WHAT IT IS: always
  - WHEN: always, usually, often, every day, -s, -es, works, goes, finishes
  - EXAMPLES: works, usually, checks
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: always, usually, often, every day, -s, -es, works, goes, finishes
  - EXAMPLES: works, usually, checks

## Present continuous (`present_continuous`)

Key forms: am / is / are + verb-ing · now · at the moment · am meeting · am working · are testing

- English
  - WHAT IT IS: am / is / are + verb-ing, now, now
  - WHEN: now, at the moment, am meeting
  - EXAMPLES: am working, now, are testing
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: now, at the moment, am meeting
  - EXAMPLES: am working, now, are testing

## Past simple (`past_simple`)

Key forms: -ed · did · went · worked · finished · yesterday · last week · last Friday

- English
  - WHAT IT IS: finished, finished
  - WHEN: yesterday, last week, -ed, worked, went, did, Did
  - EXAMPLES: Yesterday, went, finished, last Friday
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: yesterday, last week, -ed, worked, went, did, Did
  - EXAMPLES: Yesterday, went, finished, last Friday

## A / an (jobs and single things) (`articles_a_an`)

Key forms: A and an · A e an · consonant sound · vowel sound · an engineer · a question · an hour · a university · a new laptop

- English
  - WHAT IT IS: A and an, consonant sound, vowel sound
  - WHEN: an engineer, a question, an hour, a university
  - EXAMPLES: an engineer, a new laptop
- Portuguese
  - WHAT IT IS: A e an
  - WHEN: an engineer, a question, an hour, a university
  - EXAMPLES: an engineer, a new laptop

## Prepositions of time (in / on / at / none) (`prepositions_time`)

Key forms: at · on · in

- English
  - WHAT IT IS: In, on, at
  - WHEN: at, at, at, on, on, on, in, in, in, in
  - EXAMPLES: on, at, in
- Portuguese
  - WHAT IT IS: In, on, at
  - WHEN: at, at, at, on, on, on, in, in, in, in
  - EXAMPLES: on, at, in

## Subject pronouns (no missing subject) (`subject_pronouns`)

Key forms: it

- English
  - WHAT IT IS: it
  - WHEN: it, It, It, it
  - EXAMPLES: It, it
- Portuguese
  - WHAT IT IS: it
  - WHEN: it, It, It, it
  - EXAMPLES: It, it

## Much / many / a lot of (`much_many`)

Key forms: much · many · a lot of · How many · How much

- English
  - WHAT IT IS: Much, many, A lot of
  - WHEN: many, many, many, much, much, much, How many, How much, a lot of, a lot of
  - EXAMPLES: How many, much
- Portuguese
  - WHAT IT IS: Much, many, A lot of
  - WHEN: many, many, many, much, much, much, How many, How much, a lot of, a lot of
  - EXAMPLES: How many, much

## Questions and negatives (word order, do / does / did) (`questions_negatives`)

Key forms: do / does / did · do · does · did · don't · doesn't · didn't

- English
  - WHAT IT IS: do, do, does, did
  - WHEN: don't, doesn't, didn't, do / does / did, do, do
  - EXAMPLES: don't, do
- Portuguese
  - WHAT IT IS: does, did
  - WHEN: don't, doesn't, didn't, do / does / did
  - EXAMPLES: don't

## Irregular verb forms (`irregular_verbs`)

Key forms: past form · past participle · went · gone · wrote · written

- English
  - WHAT IT IS: past form, past participle, went, gone, wrote, written
  - WHEN: past form, wrote, past participle, written, written
  - EXAMPLES: wrote, gone
- Portuguese
  - WHAT IT IS: went, gone, wrote, written
  - WHEN: wrote, written, written
  - EXAMPLES: wrote, gone

## Modal + base verb (can, could, should, must) (`modals_base_verb`)

Key forms: base verb · no to · can speak · should rest · must go

- English
  - WHAT IT IS: base verb, no to
  - WHEN: base verb, can speak, should rest, must go
  - EXAMPLES: can speak, should rest
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: can speak, should rest, must go
  - EXAMPLES: can speak, should rest

## Uncountable nouns (`uncountable_nouns`)

Key forms: no plural · no a / an · information · advice · news · a piece of

- English
  - WHAT IT IS: no plural, no a / an, information, advice, news
  - WHEN: information, a piece of, a piece of, advice, advice, News, news
  - EXAMPLES: information, advice
- Portuguese
  - WHAT IT IS: information, advice, news
  - WHEN: information, a piece of, a piece of, advice, advice, News, news
  - EXAMPLES: information, advice

## Prepositions of place (in / on / at) (`prepositions_place`)

Key forms: at · on · in

- English
  - WHAT IT IS: In, on, at
  - WHEN: in, in, in, on, on, on, on, at, at, at, at, at, on, on, on, on, in, in, in
  - EXAMPLES: at, on
- Portuguese
  - WHAT IT IS: In, on, at
  - WHEN: in, in, in, on, on, on, on, at, at, at, at, at, on, on, on, on, in, in, in
  - EXAMPLES: at, on

## Possessives (his / her / their) (`possessive_pronouns`)

Key forms: OWNER · his · her · its · their

- English
  - WHAT IT IS: His, her, its, their, OWNER
  - WHEN: his, his, her, her, its, its, their, their
  - EXAMPLES: his, her
- Portuguese
  - WHAT IT IS: His, her, its, their
  - WHEN: his, his, her, her, its, its, their, their
  - EXAMPLES: his, her

## Comparatives and superlatives (`comparatives_superlatives`)

Key forms: -er / the -est · more / the most · than · easier · the most important · better · the best · worse · the worst

- English
  - WHAT IT IS: easier
  - WHEN: -er / the -est, easier, more / the most, better, the best, worse, the worst, than
  - EXAMPLES: easier, than, the most important
- Portuguese
  - WHAT IT IS: easier
  - WHEN: -er / the -est, easier, more / the most, better, the best, worse, the worst, than
  - EXAMPLES: easier, than, the most important

## Adjective before the noun (`adjective_position`)

Key forms: before the noun · red car · new laptop

- English
  - WHAT IT IS: before the noun, red car, new laptop
  - WHEN: (none)
  - EXAMPLES: red car, new laptop
- Portuguese
  - WHAT IT IS: red car, new laptop
  - WHEN: (none)
  - EXAMPLES: red car, new laptop

## Position of adverbs (always, often, never) (`adverb_position`)

Key forms: before the main verb · after be · always · usually · often · sometimes · never

- English
  - WHAT IT IS: always, usually, often, sometimes, never, before the main verb, after be
  - WHEN: Before the main verb, always, never, After be, always, never, Sometimes
  - EXAMPLES: always, often
- Portuguese
  - WHAT IT IS: always, usually, often, sometimes, never
  - WHEN: always, never, always, never, Sometimes
  - EXAMPLES: always, often

## Spelling (`spelling`)

Key forms: -ed · -ing · -ies · finished · writing · studies · stopped · running · beginning · know · Wednesday · which

- English
  - WHAT IT IS: know
  - WHEN: -ed, finished, -ing, writing, -ies, studies, stopped, running, beginning, know, Wednesday, which
  - EXAMPLES: finished, writing
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: -ed, finished, -ing, writing, -ies, studies, stopped, running, beginning, know, Wednesday, which
  - EXAMPLES: finished, writing

## Capital letters (`capitalization`)

Key forms: I · Monday · May · English · Portuguese

- English
  - WHAT IT IS: (none)
  - WHEN: I, Monday, May, English, Portuguese
  - EXAMPLES: Monday, I, English, Portuguese
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: I, Monday, May, English, Portuguese
  - EXAMPLES: Monday, I, English, Portuguese

## Past continuous (`past_continuous`)

Key forms: was / were + verb-ing · while · was writing · were still waiting · was cooking · was driving

- English
  - WHAT IT IS: was / were + verb-ing
  - WHEN: was cooking, was driving, while, while
  - EXAMPLES: was writing, were still waiting
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: was cooking, was driving, while, while
  - EXAMPLES: was writing, were still waiting

## Present perfect vs past simple (`present_perfect`)

Key forms: have / has + past participle · already · yet · just · ever · have already sent · Have you ever been

- English
  - WHAT IT IS: have / has + past participle
  - WHEN: ever, already, yet, just
  - EXAMPLES: have already sent, Have you ever been
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: ever, already, yet, just
  - EXAMPLES: have already sent, Have you ever been

## Present perfect with for / since (`present_perfect_for_since`)

Key forms: for three years · for two hours · for two months · since 2020 · since Monday · How long · have lived · have been working

- English
  - WHAT IT IS: (none)
  - WHEN: for three years, for two hours, since 2020, since Monday, How long, have been working
  - EXAMPLES: have lived, since 2020, have been working, for two months
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: for three years, for two hours, since 2020, since Monday, How long, have been working
  - EXAMPLES: have lived, since 2020, have been working, for two months

## Future: will / going to / present continuous (`future_forms`)

Key forms: will · going to · Present continuous · Present simple · having dinner

- English
  - WHAT IT IS: (none)
  - WHEN: will, will, going to, going to, going to, Present continuous, Present simple
  - EXAMPLES: going to, having dinner
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: will, will, going to, going to, going to, Present continuous, Present simple
  - EXAMPLES: going to, having dinner

## Used to / be used to (`used_to`)

Key forms: used to · be used to · get used to · didn't use to · use to

- English
  - WHAT IT IS: used to, be used to, get used to, used to
  - WHEN: used to, used to, didn't use to, use to, be used to, get used to, used to, get used to
  - EXAMPLES: used to, used to
- Portuguese
  - WHAT IT IS: used to, be used to, get used to
  - WHEN: used to, used to, didn't use to, use to, be used to, get used to, used to, get used to
  - EXAMPLES: used to, used to

## Gerund or infinitive (`gerund_infinitive`)

Key forms: -ing · to + base verb · to + verb · reading · to change

- English
  - WHAT IT IS: -ing, to + base verb
  - WHEN: -ing, to + verb, -ing
  - EXAMPLES: reading, to change
- Portuguese
  - WHAT IT IS: -ing
  - WHEN: -ing, -ing
  - EXAMPLES: reading, to change

## Must / have to / don't have to (`modals_obligation`)

Key forms: must · have to · mustn't · don't have to · had to

- English
  - WHAT IT IS: must, have to, mustn't, don't have to
  - WHEN: have to, have to, must, must, must, must, had to, had to, mustn't, don't have to
  - EXAMPLES: don't have to, mustn't
- Portuguese
  - WHAT IT IS: must, have to, mustn't, don't have to
  - WHEN: have to, have to, must, must, must, must, had to, had to, mustn't, don't have to
  - EXAMPLES: don't have to, mustn't

## Zero and first conditional (`conditional_first`)

Key forms: Zero conditional · First conditional · if + present · will + verb · never will · stops · will start

- English
  - WHAT IT IS: Zero conditional, if + present, First conditional, if + present, will + verb
  - WHEN: never will
  - EXAMPLES: stops, will start
- Portuguese
  - WHAT IT IS: Zero conditional, First conditional
  - WHEN: (none)
  - EXAMPLES: stops, will start

## Second conditional (`conditional_second`)

Key forms: if + past simple · would + base verb · were · had more time · would learn · would talk

- English
  - WHAT IT IS: if + past simple, would + base verb
  - WHEN: had more time, would learn, were, were, were
  - EXAMPLES: had more time, would learn, were, would talk
- Portuguese
  - WHAT IT IS: if + past simple
  - WHEN: had more time, would learn, were, were, were
  - EXAMPLES: had more time, would learn, were, would talk

## Passive voice (present and past) (`passive_voice`)

Key forms: be + past participle · by · is updated · was written

- English
  - WHAT IT IS: be + past participle
  - WHEN: by, by
  - EXAMPLES: is updated, was written, by
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: by, by
  - EXAMPLES: is updated, was written, by

## No article: general ideas, possessives, names (`articles_no_article`)

Key forms: no article · Life · my brother

- English
  - WHAT IT IS: no article
  - WHEN: Life, my brother, my brother, life
  - EXAMPLES: Life, my brother
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: Life, my brother, my brother, life
  - EXAMPLES: Life, my brother

## Verb or adjective + preposition (`dependent_prepositions`)

Key forms: depends on · depend on · listen to · wait for · look for · agree with · think about · pay for · interested in · good at · afraid of · married to · different from

- English
  - WHAT IT IS: (none)
  - WHEN: depend on, listen to, wait for, look for, agree with, think about, pay for, interested in, good at, afraid of, married to, different from
  - EXAMPLES: depends on, good at
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: depend on, listen to, wait for, look for, agree with, think about, pay for, interested in, good at, afraid of, married to, different from
  - EXAMPLES: depends on, good at

## Relative pronouns (who / which / that / whose) (`relative_pronouns`)

Key forms: who · which · that · whose

- English
  - WHAT IT IS: who, which, that, whose, which
  - WHEN: who, which, that, which, whose, whose, who, which, that, which, that
  - EXAMPLES: who, that
- Portuguese
  - WHAT IT IS: who, which, that, whose
  - WHEN: who, which, that, whose, whose, who, which, that, which, that
  - EXAMPLES: who, that

## Too / enough / as ... as (`too_enough`)

Key forms: too · enough · as ... as · not as ... as · too slow · big enough

- English
  - WHAT IT IS: too, enough, as ... as
  - WHEN: too, too, too, too, too, enough, enough, enough, enough, enough, not as ... as
  - EXAMPLES: too slow, big enough
- Portuguese
  - WHAT IT IS: too, enough, as ... as
  - WHEN: too, too, too, too, too, enough, enough, enough, enough, enough, not as ... as
  - EXAMPLES: too slow, big enough

## Common phrasal verbs (`phrasal_verbs_common`)

Key forms: fill in · found out · find out · give up · look after · turn on · turn off · carry on · set up

- English
  - WHAT IT IS: (none)
  - WHEN: find out, give up, look after, fill in, turn on, turn off, carry on, set up
  - EXAMPLES: fill in, found out
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: find out, give up, look after, fill in, turn on, turn off, carry on, set up
  - EXAMPLES: fill in, found out

## Make vs do (`make_do`)

Key forms: make · made a mistake · do homework · do the dishes · do the shopping · do exercise · do your best · do someone a favour · do research · do me a favour

- English
  - WHAT IT IS: make
  - WHEN: make, make, make, make, make, make, make, make, make, do homework, do the dishes, do the shopping, do exercise, do your best, do someone a favour, do research, make
  - EXAMPLES: made a mistake, do me a favour
- Portuguese
  - WHAT IT IS: make
  - WHEN: make, make, make, make, make, make, make, make, make, do homework, do the dishes, do the shopping, do exercise, do your best, do someone a favour, do research, make
  - EXAMPLES: made a mistake, do me a favour

## Word choice (`word_choice`)

Key forms: miss · missed · lose · remember · remind · lend · borrow · meet · know

- English
  - WHAT IT IS: (none)
  - WHEN: miss, lose, remember, remind, remember, lend, borrow, meet, know
  - EXAMPLES: missed, lend
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: miss, lose, remember, remind, lend, borrow, meet, know
  - EXAMPLES: missed, lend

## False friends (Portuguese / English) (`false_friends`)

Key forms: actually · pretend · assist · push · currently · attend · attended

- English
  - WHAT IT IS: (none)
  - WHEN: actually, currently, pretend, assist, attend, push
  - EXAMPLES: Currently, attended
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: actually, currently, pretend, assist, attend, push
  - EXAMPLES: Currently, attended

## Past perfect (`past_perfect`)

Key forms: had + past participle · had already started · had already finished · had never used

- English
  - WHAT IT IS: had + past participle
  - WHEN: had already started
  - EXAMPLES: had already finished, had never used
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: had already started
  - EXAMPLES: had already finished, had never used

## Reported speech (say / tell) (`reported_speech`)

Key forms: tell · told · say · said · one step back

- English
  - WHAT IT IS: said, say, tell
  - WHEN: tell, told, say, say, said, said, one step back, said, said, said
  - EXAMPLES: told, said
- Portuguese
  - WHAT IT IS: say, tell
  - WHEN: tell, told, say, say, said, said, said, said, said
  - EXAMPLES: told, said

## Must / might / can't have (deduction) (`modals_deduction`)

Key forms: must be · might / may / could be · can't be · must have gone · might be · must have forgotten · might have missed · can't have been · can't

- English
  - WHAT IT IS: can't
  - WHEN: must be, might / may / could be, can't be, must have forgotten, might have missed, can't have been, can't
  - EXAMPLES: must have gone, might be
- Portuguese
  - WHAT IT IS: can't
  - WHEN: must be, might / may / could be, can't be, must have forgotten, might have missed, can't have been, can't
  - EXAMPLES: must have gone, might be

## Third conditional (`conditional_third`)

Key forms: if + past perfect · would have + past participle · had known · would have come · had tested · would have found

- English
  - WHAT IT IS: if + past perfect, would have + past participle
  - WHEN: had known, would have come
  - EXAMPLES: had known, would have come, had tested, would have found
- Portuguese
  - WHAT IT IS: if + past perfect
  - WHEN: had known, would have come
  - EXAMPLES: had known, would have come, had tested, would have found

## Wish / if only (`wish`)

Key forms: wish + past simple · wish + past perfect · wish + would · if only · could speak · had started

- English
  - WHAT IT IS: if only
  - WHEN: wish + past simple, could speak, wish + past perfect, wish + would
  - EXAMPLES: could speak, had started
- Portuguese
  - WHAT IT IS: if only
  - WHEN: wish + past simple, could speak, wish + past perfect, wish + would
  - EXAMPLES: could speak, had started

## Have something done (`have_something_done`)

Key forms: have + object + past participle · had my hair cut · have the laptop repaired · get something done

- English
  - WHAT IT IS: have + object + past participle
  - WHEN: had my hair cut, get something done
  - EXAMPLES: had my hair cut, have the laptop repaired
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: had my hair cut, get something done
  - EXAMPLES: had my hair cut, have the laptop repaired

## Indirect questions (`indirect_questions`)

Key forms: where the station is · what time it starts · if she is coming · if the meeting has started · whether

- English
  - WHAT IT IS: (none)
  - WHEN: where the station is, what time it starts, whether, if she is coming
  - EXAMPLES: where the station is, if the meeting has started
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: where the station is, what time it starts, whether, if she is coming
  - EXAMPLES: where the station is, if the meeting has started

## Phrasal verbs with pronouns (turn it off) (`phrasal_verbs_separable`)

Key forms: turn it down · filled it in · turn it off · pick her up · fill it in · throw them away · put it on · give it back · in the middle

- English
  - WHAT IT IS: in the middle
  - WHEN: turn it off, pick her up, fill it in, throw them away, put it on, give it back
  - EXAMPLES: turn it down, filled it in
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: turn it off, pick her up, fill it in, throw them away, put it on, give it back
  - EXAMPLES: turn it down, filled it in

## Common collocations (`common_collocations`)

Key forms: ask a question · take a photo · take a break · take a short break · pay attention · have a shower · catch a cold · heavy traffic · strong coffee · a high price · heavy rain

- English
  - WHAT IT IS: ask a question, take a photo, heavy rain
  - WHEN: ask a question, take a photo, take a break, pay attention, have a shower, catch a cold, heavy traffic, strong coffee, a high price
  - EXAMPLES: ask a question, take a short break
- Portuguese
  - WHAT IT IS: ask a question, take a photo, heavy rain
  - WHEN: ask a question, take a photo, take a break, pay attention, have a shower, catch a cold, heavy traffic, strong coffee, a high price
  - EXAMPLES: ask a question, take a short break

## Mixed conditionals (`mixed_conditionals`)

Key forms: if + past perfect, would + base verb · if + past simple, would have + past participle · had studied · would be · were · wouldn't have made

- English
  - WHAT IT IS: (none)
  - WHEN: if + past perfect, would + base verb, would be, if + past simple, would have + past participle
  - EXAMPLES: had studied, would be, were, wouldn't have made
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: would be
  - EXAMPLES: had studied, would be, were, wouldn't have made

## Reporting passive (it is said that) (`passive_reporting`)

Key forms: It is said that · It is expected that · is said to be · is believed to

- English
  - WHAT IT IS: It is said that, is believed to
  - WHEN: It is said that, is said to be, is believed to
  - EXAMPLES: It is expected that, is said to be
- Portuguese
  - WHAT IT IS: It is said that, is believed to
  - WHEN: It is said that, is said to be, is believed to
  - EXAMPLES: It is expected that, is said to be

## Inversion after negative adverbs (`inversion`)

Key forms: Never have I · Rarely do we · Not only did she

- English
  - WHAT IT IS: (none)
  - WHEN: Never have I, Rarely do we, Not only did she
  - EXAMPLES: Never have I, Not only did she
- Portuguese
  - WHAT IT IS: (none)
  - WHEN: Never have I, Rarely do we, Not only did she
  - EXAMPLES: Never have I, Not only did she
