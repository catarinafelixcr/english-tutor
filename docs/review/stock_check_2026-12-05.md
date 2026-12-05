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

Every other sentence. Skills with all sentences good: dependent_prepositions, make_do, much_many (8 of 8),
past_simple (8 of 8), present_simple, word_choice (7 of 8), articles_a_an.

### How to report them (only if you agree)

The script that already exists can report a list of ids (it saves `bad_sentence` reports, the sentence leaves the
stock): `python -m scripts.report_bad_sentences 79 84 ... --comment "Stock check 2026-12-05"`. I did not run it: your order was "do not change the
database". All 28 ids: 79 84 85 122 32 34 58 102 104 144 7 10 48 50 96 98 99 40 121 123 29 33 19 20 150 9 116 51.
