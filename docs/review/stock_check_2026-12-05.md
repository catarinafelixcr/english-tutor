# Stock check (2026-12-05)

Claude read every unanswered sentence in your real stock and judged it against three rules: **one natural answer
only**, **the right skill**, **natural English**. No AI request. The database was opened read-only: nothing changed.

Your rule (2026-12-04): **when in doubt, drop.** So there are two lists: "bad" (I am sure) and "doubtful" (another
answer is possibly natural, or the English is a little odd). Both are recommended for a `bad_sentence` report.

## Part 1: the stock before the refill

- **96 unanswered sentences** in the stock (the two bank skills and the reported sentences are not counted).
- Most of them (#1 to #124) were made on 2026-12-03, before the blind solver ran on every batch, and went through
  one hand review that day (27 reported then). Today's check is stricter on "one answer only" (an open tense, a
  second word that also fits).
- **Bad: 14. Doubtful: 14. Good: 68.**

### Bad (I am sure)

| # | Skill | Sentence → expected | Why it is bad |
| --- | --- | --- | --- |
| 79 | adverb_position (C1) | Express transit passes ___ (require / always) for this high-speed rail route. → are always required | Tests the passive voice too (the learner must add "are" and the past participle), and the sentence is unnatural. |
| 84 | comparatives_superlatives | That hotel is in ___ (far) part of the city centre. → the furthest | No signal for a superlative, and "the furthest part of the city centre" is odd (the centre is small). |
| 85 | comparatives_superlatives | This old museum is ___ (interesting) place in the town. → the most interesting | "an interesting place in the town" is natural too: two answers. |
| 122 | conditional_first (C1) | If anyone encounters a blocker ..., they ___ (notify) the scrum master right after the meeting. → will notify | It reads as an instruction: "should notify" is the natural answer. |
| 32 | modals_base_verb | My bag is not here, so I ___ (can / find) it. → cannot find | The clue has no "not" (the clue rule says to write it), so the learner must guess the negative. |
| 34 | modals_base_verb | Our plane is two hours late, and we ___ (could / wait) in the airport. → could wait | Unnatural: "and we could wait in the airport" (people say "so we can wait at the airport"). |
| 58 | prepositions_time | We can check in ___ (noon). → at noon | "from noon", "after noon" and "before noon" are all natural, and "from noon" is the most likely at a hotel. |
| 102 | spelling | The flight is ___ (tarde) by two hours today. → late | "delayed" is just as natural. |
| 104 | spelling | Go ___ (em frente) at the big traffic lights. → straight | "straight on" and "straight ahead" are the usual answers; "straight" alone is less natural. |
| 144 | subject_pronouns | My aunt works late today because ___ finishes the report. → she | "finishes" with "today" is unnatural ("she is finishing" / "she has to finish"). |
| 7 | there_is_are | Look at this weekly graph, ___ a big rise in user visits on Tuesday. → there is | "there was" is natural too (Tuesday is past). |
| 10 | there_is_are | I checked the log files and ___ a strange error in the output. → there is | "there was" is more natural after "I checked". |
| 48 | uncountable_nouns | Could you please give me some ___ (weather) updates for tomorrow? → weather | Does not test the skill: "weather" works as an adjective here; the real noun is "updates". |
| 50 | uncountable_nouns | My teeth hurt, so the doctor gave me some good ___ (news) today. → news | The meaning does not fit ("my teeth hurt, so ... good news"). |

### Doubtful (when in doubt, drop)

| # | Skill | Sentence → expected | The doubt |
| --- | --- | --- | --- |
| 96 | adverb_position | This computer program ___ (find / always) wrong numbers in our work. → always finds | No time signal: "always found" is natural too (open tense). |
| 98 | adverb_position | The team manager ___ (ask / often) for our project reports on Friday. → often asks | "often" with "on Friday" (not "on Fridays") is odd; "often asked" fits too. |
| 99 | adverb_position | You ___ (show / usually) the best slides to our office boss. → usually show | "our office boss" is not natural; "usually showed" fits too. |
| 40 | conditional_first | If it is sunny on Saturday, we ___ (go) to the beach. → will go | "are going" (a plan) is very natural. |
| 121 | conditional_first (C1) | ..., the team ___ (start) development on Monday. → will start | "can start" is natural. |
| 123 | conditional_first (C1) | If you provide constructive feedback ..., I ___ (implement) your suggestions right away. → will implement | "can implement" is natural. |
| 29 | irregular_verbs | This morning, I ___ (find) a big error in our sales chart. → found | "have found" fits while it is still morning. |
| 33 | modals_base_verb | This train goes to Lisbon, so you ___ (must / buy) a ticket here. → must buy | The reason ("goes to Lisbon, so ...") does not make sense. |
| 19 | present_continuous | Listen everyone, I ___ (update) my tasks for this week. → am updating | "have updated" / "will update" fit too. |
| 20 | present_continuous | Please wait a moment, the director ___ (join) the call at the moment. → is joining | "a moment ... at the moment" is clumsy; "will join" fits "please wait". |
| 150 | subject_pronouns | Today is Sunday and ___ is very quiet in the old town center. → it | "everything is very quiet" is natural too. |
| 9 | there_is_are | Remember that ___ only two days left to finish the report before Friday. → there are | "we have" is natural English too (the gap has no clue). |
| 116 | word_choice | ... the local musicians will ___ (tocar) traditional folk melodies ... → play | "perform" is natural too. |
| 51 | uncountable_nouns | We need to pack some ___ (luggage) before we leave for the trip. → luggage | "pack some luggage" is odd ("pack our luggage" / "pack our bags"). |

### Good (68)

Every other sentence. Skills with every sentence good: articles_a_an, dependent_prepositions, make_do, much_many
(8 of 8), past_simple (8 of 8), present_simple. word_choice: 7 of 8.

## Part 2: the refill (task 3) and the new sentences

**The run.** `python -m scripts.refill_stock --max-requests 80`, then `--max-requests 10` for the rest of the cap
(the first round stopped after 3 "busy" answers in a row, Gemini's per-minute limit). The normal Practice path:
one create request per batch of 5, then the blind solver; only the kept items are saved.

- **Requests: 78 of the 80 allowed** (70 + 8). Gemini today: 78 of 480.
- **81 new sentences** (#189 to #269), in 21 skills. The stock went from 90 to 171 sentences (before reports).
- Left out: the 2 bank skills, and 2 skills paused by rule d: `questions_negatives` and `present_simple`.
- **The blind solver dropped 80 items** (the code checks 4 more). 6 skills kept nothing, because the solver found a
  second natural answer in every one of their sentences: used_to and modals_obligation (2 batches each),
  articles_no_article, have_something_done, passive_reporting and indirect_questions. phrasal_verbs_common and
  false_friends kept 1 each (their second batch kept nothing). See "What I recommend".

**My hand check of the 81: bad 13, doubtful 10, good 58.** The solver lets through what it cannot see: a trap that
is correct English, a sentence about another skill, an unnatural word pair.

### Bad (I am sure)

| # | Skill | Sentence → expected | Why it is bad |
| --- | --- | --- | --- |
| 198 | present_perfect_for_since | We ___ (write) this complex SQL query for three hours. → have written | "have written ... for three hours" is unnatural: only "have been writing" fits (it is in accepted, but the expected answer teaches a wrong form). |
| 199 | present_perfect_for_since | I ___ (explain) this data chart to our manager since two o'clock. → have explained | The same: only "have been explaining" is natural. |
| 201 | future_forms | Hold on a minute, I ___ (forget) my wallet in the car ... → have forgotten | Not a future form (wrong skill), and "left" / "forgot" are natural too. |
| 202 | future_forms | According to the official schedule, the rubbish collection ___ (start) at eight tomorrow morning. → starts | "will start" and "is starting" are natural too. |
| 209 | past_perfect | Before I asked my manager for feedback, she ___ (review) my latest report. → had reviewed | The trap "reviewed" is correct English: "before" already shows the order. |
| 212 | past_perfect | After the team ___ (discuss) the previous tasks, we planned the next sprint. → had discussed | The same: "discussed" is correct after "after". |
| 218 | too_enough | These apples are ___ (expensive / as) those ones, so I will buy the cheaper bag. → as expensive as | Wrong skill (as ... as is a comparison, not too / enough), and the meaning does not work. |
| 219 | too_enough | My garden flowers are not ___ (beautiful / as) the ones growing next door. → as beautiful as | Wrong skill (as ... as). |
| 229 | conditional_third | If the logistics team had booked the venue sooner, we ___ (face) these delays. → would not have faced | The clue has no "not" (the clue rule says to write it): the negative must be guessed. |
| 248 | phrasal_verbs_separable | ... a local police officer kindly offered to ___ (look / over) for me. → look it over | Unnatural: "it" (the map) is far away, and "look it over" does not fit the situation. |
| 251 | common_collocations | ... we need to ___ (limpar) the missing values from the customer table. → clean | "clean the missing values" is not a natural pair ("remove" / "handle" / "drop"). |
| 253 | common_collocations | The predictive model began to ___ (produzir) strange results ... → yield | The trap "give" is natural English ("the model gave strange results" is even in your stock, #2). |
| 268 | modals_deduction | The departure board shows our flight left an hour ago, so the crew ___ (miss / must) their connection. → must have missed | The meaning does not work (our flight left → the crew missed a connection?). |

### Doubtful (when in doubt, drop)

| # | Skill | Sentence → expected | The doubt |
| --- | --- | --- | --- |
| 191 | past_continuous | At 3 PM yesterday, our team ___ (test) the new tool at work. → was testing | British English also says "our team were testing" (not accepted). |
| 200 | future_forms | Look at those dark clouds! It ___ (rain) on our weekend trip. → is going to rain | "will rain" is common too. Also an exclamation mark in a sentence the learner sees. |
| 210 | past_perfect | When we showed the final numbers to the client, our designer ___ (update) the slides. → had updated | No "already": "was updating" / "updated" also make sense (with another meaning). |
| 225 | conditional_third | If you had shared your report earlier, I ___ (review) it before the meeting ... → would have reviewed | "could have reviewed" is just as natural (see the pattern below). |
| 226 | conditional_third | We ___ (finish) the sprint backlog on time if the client had approved the wireframes yesterday. → would have finished | "could have finished" (pattern). |
| 227 | conditional_third | If everybody had updated their status on the board, we ___ (spend) less time on this blocker. → would have spent | "could have spent" (pattern). |
| 228 | conditional_third | The stakeholder ___ (approve) the budget if we had shown higher conversion rates ... → would have approved | "might have approved" (pattern). |
| 235 | mixed_conditionals | If the algorithm ___ (be) properly calibrated ..., it wouldn't produce such strange results currently. → had been | "currently" at the end is unnatural ("now"). |
| 260 | to_be | Our new office software ___ very fast today. → is | "runs" is more natural with "today". |
| 267 | modals_deduction | We walked down this exact street three times and found no museum, so we ___ (walk / might) in the wrong direction. → might have walked | "might have been walking" is natural too (not accepted). |

**A pattern, for your decision (not a per-sentence problem).** In the main clause of a conditional, a modal is often
as natural as "will" / "would": "can start", "could have reviewed", "might have approved". The grader prompt already
says such an answer is correct ("If the sentence also allows another form ... it is correct"), so a learner who writes
it is not punished; the sentence only fails the strict "one answer only". I listed these rows as doubtful (here
#225 to #228; in Part 1 #40, #121, #123), to be consistent with your rule. If you prefer to keep them because the
grader handles them, remove them from the report list.

### Good (58)

Every other new sentence. All 5 reported_speech (told / said), all 5 gerund_infinitive, all 5 passive_voice, all 4
inversion, all 4 conditional_second, all 3 relative_pronouns, and 4 of the 5 to_be (all but #260).

## What I recommend

1. **Report the bad and doubtful sentences** (my rule "when in doubt, drop" says all 51; the bad ones alone are 27).
   Only with your OK, because it changes the database:
   `python -m scripts.report_bad_sentences <ids> --comment "Stock check 2026-12-05"`.
   - Part 1, bad: 79 84 85 122 32 34 58 102 104 144 7 10 48 50
   - Part 1, doubtful: 96 98 99 40 121 123 29 33 19 20 150 9 116 51
   - Part 2, bad: 198 199 201 202 209 212 218 219 229 248 251 253 268
   - Part 2, doubtful: 191 200 210 225 226 227 228 235 260 267
   Reporting may pause a skill by rule d (3 bad and over 30%): for example present_perfect_for_since, past_perfect,
   too_enough, conditional_third and future_forms would each get 2 to 4 new reports. That is the rule working.
2. **Cheap code checks** that would have caught 5 of today's bad sentences with no request:
   - too_enough: the clue must contain "too" or "enough" (#218, #219);
   - a negative expected answer ("not", "n't", "cannot") needs "not" in the clue (#229, and #32 in Part 1);
   - past_perfect: refuse a sentence with "before" or "after" before the gap, where the past simple is also right
     (#209, #212).
3. **The 6 skills with no stock** (the solver drops every sentence): a fixed bank like possessive_pronouns, or a
   frame. Not urgent, but each one costs requests: with "any skill", the mix prefers a skill with sentences ready,
   and asks the AI for an empty skill only when its group has none ready; choosing one of these skills yourself
   asks the AI every time (and the solver will likely drop the batch again).
