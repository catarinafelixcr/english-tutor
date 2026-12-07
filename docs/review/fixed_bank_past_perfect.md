# Fixed bank: past_perfect (30 items, for review)

Written by Claude on 2026-12-07 (queue task 3). Reviewed by one subagent, then fixed, then put into
`tutor/fixed_bank.py`. Level B2.

**Why a bank:** with the code checks, Gemini's batches kept 2 of 10 ("before" / "after" sentences, where the past
simple is right too, and second answers found by the solver), and 1 of the 2 kept was bad ("By the moment...").

**Rules for every item**

- A strong signal makes the past perfect the natural answer: "by the time + past" (the action was finished BEFORE
  that moment), "never ... before" in a past story, or "already" with a "when" clause in the past.
- The trap is the present perfect ("has started") inside a past story: always wrong, so the code can grade it.
  The past simple is NOT the trap (it is sometimes heard in speech): a past simple answer goes to the AI grader.
- Also accepted: the short form "'d" + participle, and "had already" where "already" is not in the clue.
- Clue type "base_word" (with "never" or "already" in the clue when the answer has it). The hint never contains
  the answer.

| # | Sentence | Answer | Also accepted | Trap | Kind | Hint |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | By the time we arrived at the cinema, the film ___ (start). | had started | 'd started, had already started | has started | by_the_time | Late for a film |
| 2 | By the time I got to the station, the last train ___ (leave). | had left | 'd left, had already left | has left | by_the_time | Missing the transport home |
| 3 | By the time the meeting began, the director ___ (read) all the reports. | had read | 'd read, had already read | has read | by_the_time | A well-prepared boss |
| 4 | By the time the client called back, we ___ (fix) the bug. | had fixed | 'd fixed, had already fixed | have fixed | by_the_time | A problem solved in time |
| 5 | By the time she finished university, she ___ (learn) four languages. | had learned | 'd learned, had already learned, had learnt, 'd learnt, had already learnt | has learned | by_the_time | A student with many skills |
| 6 | By the time the police arrived, the thief ___ (escape). | had escaped | 'd escaped, had already escaped | has escaped | by_the_time | A crime with a quick exit |
| 7 | By the time I woke up, my parents ___ (go) to work. | had gone | 'd gone, had already gone | have gone | by_the_time | An empty house in the morning |
| 8 | By the time we reached the beach, the rain ___ (stop). | had stopped | 'd stopped, had already stopped | has stopped | by_the_time | Better weather at the coast |
| 9 | By the time the guests came, my mother ___ (cook) dinner for ten people. | had cooked | 'd cooked, had already cooked | has cooked | by_the_time | A big family meal ready |
| 10 | By the time I found my keys, the taxi ___ (drive) away. | had driven | 'd driven, had already driven | has driven | by_the_time | A lost ride |
| 11 | By the time the shop opened, a long queue ___ (form) outside. | had formed | 'd formed, had already formed | has formed | by_the_time | A sale that many people wanted |
| 12 | By the time the report was ready, the manager ___ (leave) for the airport. | had left | 'd left, had already left | has left | by_the_time | A document that came too late |
| 13 | She was nervous because she ___ (never / fly) before. | had never flown | 'd never flown | has never flown | never_before | A first trip by plane |
| 14 | I ___ (never / see) snow before I moved to Canada. | had never seen | 'd never seen | have never seen | never_before | A new country with a cold winter |
| 15 | He didn't know the city because he ___ (never / be) there before. | had never been | 'd never been | has never been | never_before | A visitor without a map |
| 16 | We ___ (never / try) Indian food before that dinner. | had never tried | 'd never tried | have never tried | never_before | A new kind of meal |
| 17 | They were surprised because they ___ (never / meet) a famous actor before. | had never met | 'd never met | have never met | never_before | A special guest at a party |
| 18 | I felt lost on the first day because I ___ (never / work) in a big company before. | had never worked | 'd never worked | have never worked | never_before | A new job in a large office |
| 19 | When I arrived at the party, most of my friends ___ (already / go) home. | had already gone | 'd already gone | have already gone | already_when | Arriving very late |
| 20 | When we got to the restaurant, they ___ (already / close) the kitchen. | had already closed | 'd already closed | have already closed | already_when | A late dinner plan |
| 21 | When I called Ana, she ___ (already / hear) the news. | had already heard | 'd already heard | has already heard | already_when | Information that travelled fast |
| 22 | When the teacher came in, the students ___ (already / finish) the test. | had already finished | 'd already finished | have already finished | already_when | A fast class |
| 23 | When I opened the email, my colleague ___ (already / solve) the problem. | had already solved | 'd already solved | has already solved | already_when | A helpful teammate |
| 24 | When my brother got home, we ___ (already / eat) all the cake. | had already eaten | 'd already eaten | have already eaten | already_when | Nothing left for him |
| 25 | By the time the plane landed, I ___ (watch) three films. | had watched | 'd watched, had already watched | have watched | by_the_time | A long flight |
| 26 | By the time the doctor saw me, the nurse ___ (take) my blood pressure twice. | had taken | 'd taken, had already taken | has taken | by_the_time | A long wait at the hospital |
| 27 | By the time we sold the house, we ___ (paint) every room. | had painted | 'd painted, had already painted | have painted | by_the_time | A home ready for new owners |
| 28 | By the time the office closed, the team ___ (answer) every email. | had answered | 'd answered, had already answered | has answered | by_the_time | A productive afternoon |
| 29 | When the ambulance arrived, the man ___ (already / wake) up. | had already woken | 'd already woken | has already woken | already_when | Help that came a little late |
| 30 | By the time I understood the joke, everybody else ___ (stop) laughing. | had stopped | 'd stopped, had already stopped | has stopped | by_the_time | Being slow to laugh |

## Review

One subagent (fresh context, 2026-12-07) checked the 30 items. **4 problems, all fixed:**

- 26 "By the time the doctor saw me, I ___ (wait) for two hours": with a duration, "had been waiting" is the most
  natural form. Replaced by "the nurse ___ (take) my blood pressure twice" (had taken).
- 27 "we ___ (live) there for twenty years": the same (had been living), and "had already lived" was unnatural.
  Replaced by "By the time we sold the house, we ___ (paint) every room" (had painted).
- 28 "By the end of the day, the team ___ (answer) every email": nothing placed it in the past, so "will have
  answered" fitted too. Now "By the time the office closed, ...".
- 5: "had learnt" (British, common in Europe) added to the accepted answers.

All other items: no problem.
