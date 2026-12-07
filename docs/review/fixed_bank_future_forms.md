# Fixed bank: future_forms (30 items, for review)

Written by Claude on 2026-12-07 (queue task 3, group 2 of `docs/review/paused_skills_2026-12-07.md`). Reviewed by
one subagent, then fixed, then put into `tutor/fixed_bank.py`. Level B1.

**Why a bank:** will / going to / the present continuous are often all natural; Gemini wrote 3 bad of 3, and even the
two Claude judges disagreed on gold row g26.

**Rules for every item**

- The context fixes ONE use: a decision or offer made now (will), a plan decided before (going to), evidence now
  (going to), an arrangement with a time or another person (the present continuous).
- Every other future form that is ALSO natural in the sentence is accepted (so the grader never punishes a right
  answer). The trap is the Portuguese-speaker mistake: the present simple for the future ("Amanhã vejo o médico" →
  "I see the doctor tomorrow"). It is clearly wrong in every item, so the code grades it.
- Clue type "base_word". The hint is about the situation and never contains the answer.

| # | Sentence | Answer | Also accepted | Trap | Use | Hint |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | The phone is ringing. Stay there, I ___ (answer) it. | will answer | 'll answer | answer | decision | A call during dinner |
| 2 | This bag looks heavy. I ___ (help) you with it. | will help | 'll help | help | decision | An offer to a neighbour |
| 3 | It's cold in here. I ___ (close) the window. | will close | 'll close, am going to close, 'm going to close | close | decision | A sudden idea in a cold room |
| 4 | Don't worry about the report. I ___ (send) it to you tonight, I promise. | will send | 'll send | send | decision | A promise to a colleague |
| 5 | I'm thirsty. I think I ___ (have) a glass of water. | will have | 'll have, am going to have, 'm going to have | have | decision | A choice made right now |
| 6 | We forgot to buy bread. No problem, I ___ (get) some on my way home. | will get | 'll get | get | decision | Solving a small problem at once |
| 7 | You look tired. I ___ (cook) dinner tonight. | will cook | 'll cook, am going to cook, 'm going to cook | cook | decision | An offer at home |
| 8 | Thank you for the invitation. I ___ (come) to your party on Saturday. | will come | 'll come, am coming, 'm coming | come | decision | Saying yes to a friend |
| 9 | I've already bought the paint: I ___ (paint) the kitchen this weekend. | am going to paint | 'm going to paint, am painting, 'm painting | paint | plan | A home project with everything ready |
| 10 | She has decided: she ___ (study) medicine at university next year. | is going to study | 's going to study, will study, is studying, 's studying | studies | plan | A choice about her future |
| 11 | We have been saving money all year because we ___ (buy) a new car in the summer. | are going to buy | 're going to buy, are buying, 're buying | buy | plan | A big purchase planned for months |
| 12 | I have my running shoes ready: I ___ (start) running next Monday. | am going to start | 'm going to start, am starting, 'm starting | start | plan | A new healthy habit |
| 13 | My brother has found a flat in Lisbon, so he ___ (move) there next month. | is going to move | 's going to move, is moving, 's moving | moves | plan | A new home in the capital |
| 14 | Why are you wearing your coat? — I ___ (walk) the dog before it gets dark. | am going to walk | 'm going to walk | walk | plan | Time outside with a pet |
| 15 | They have found a teacher because they ___ (learn) Spanish this year. | are going to learn | 're going to learn, are learning, 're learning | learn | plan | A new language |
| 16 | I've written a list: I ___ (clean) the whole flat tomorrow. | am going to clean | 'm going to clean, am cleaning, 'm cleaning | clean | plan | A busy day at home |
| 17 | Look at those dark clouds: it ___ (rain) soon. | is going to rain | 's going to rain, will rain, 'll rain | rains | evidence | The sky before a storm |
| 18 | Be careful. That glass is at the edge of the table: it ___ (fall). | is going to fall | 's going to fall, will fall, 'll fall | falls | evidence | A small accident in the kitchen soon |
| 19 | The bus is very late: we ___ (miss) the start of the film. | are going to miss | 're going to miss, will miss, 'll miss | miss | evidence | Running late for the cinema |
| 20 | Look at the score: our team ___ (win) the match. | is going to win | 's going to win, will win, 'll win | wins | evidence | The last minutes of a game |
| 21 | She is very pale and she feels sick: I think she ___ (faint). | is going to faint | 's going to faint, will faint, 'll faint | faints | evidence | Someone who does not feel well |
| 22 | The battery is at two percent: my phone ___ (die) in a minute. | is going to die | 's going to die, will die, 'll die | dies | evidence | A device with no power left |
| 23 | I ___ (meet) Ana at six tonight. We arranged it yesterday. | am meeting | 'm meeting, am going to meet, 'm going to meet | meet | arrangement | A plan with a friend |
| 24 | I ___ (go) to the dentist tomorrow afternoon: I made the appointment last week. | am going | 'm going, am going to go, 'm going to go | go | arrangement | An appointment you booked |
| 25 | My parents ___ (visit) us next weekend. They are arriving on Saturday at noon. | are visiting | 're visiting, are going to visit, 're going to visit, will visit, 'll visit | visit | arrangement | Family coming to stay |
| 26 | I can't go to the gym tomorrow: I ___ (see) the doctor at ten. | am seeing | 'm seeing, am going to see, 'm going to see | see | arrangement | An appointment in the morning |
| 27 | Sorry, I can't have lunch with you on Thursday: I ___ (have) lunch with a client. | am having | 'm having, am going to have, 'm going to have | have | arrangement | A busy day at work |
| 28 | I ___ (have) dinner with Marta tonight: she booked a table for eight. | am having | 'm having, am going to have, 'm going to have | have | arrangement | An evening out with a friend |
| 29 | Ana ___ (come) for dinner tonight: I invited her on Monday. | is coming | 's coming, is going to come, 's going to come | comes | arrangement | A guest at home this evening |
| 30 | We ___ (play) tennis with Rui after work today: he booked the court. | are playing | 're playing, are going to play, 're going to play | play | arrangement | Sport with a friend later today |

## Review

One subagent (fresh context, 2026-12-07) checked the 30 items. **18 problems, all fixed** (the table above is the
fixed version):

- **4 traps were correct English** (the code would have graded a right answer wrong), so the items were replaced:
  24 "We fly to Madeira on Friday" (a travel timetable takes the present simple), 29 "My sister gets married in June",
  30 "She starts her new job on Monday" (a start date on a schedule), 28 "Our team presents the results at three"
  (a calendar entry; a doubt, so replaced). The new items are personal arrangements, where the present simple is
  wrong: 24 the dentist, 28 dinner with Marta, 29 Ana comes for dinner, 30 tennis with Rui.
- **11 items were missing a natural answer**, now accepted: 3, 5, 7 (going to for an action about to happen), 10, 11,
  12, 15, 16 (the present continuous for a fixed plan), 18 and 21 (will for a prediction), 25 (will visit).
- **3 wording fixes**: 11 "We have been saving money", 15 "They have found a teacher", 18 a colon before "it".

All other items: no problem.
