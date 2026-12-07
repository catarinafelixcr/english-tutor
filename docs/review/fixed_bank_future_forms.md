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
| 3 | It's cold in here. I ___ (close) the window. | will close | 'll close | close | decision | A sudden idea in a cold room |
| 4 | Don't worry about the report. I ___ (send) it to you tonight, I promise. | will send | 'll send | send | decision | A promise to a colleague |
| 5 | I'm thirsty. I think I ___ (have) a glass of water. | will have | 'll have | have | decision | A choice made right now |
| 6 | We forgot to buy bread! No problem, I ___ (get) some on my way home. | will get | 'll get | get | decision | Solving a small problem at once |
| 7 | You look tired. I ___ (cook) dinner tonight. | will cook | 'll cook | cook | decision | An offer at home |
| 8 | Thank you for the invitation. I ___ (come) to your party on Saturday. | will come | 'll come, am coming, 'm coming | come | decision | Saying yes to a friend |
| 9 | I've already bought the paint: I ___ (paint) the kitchen this weekend. | am going to paint | 'm going to paint, am painting, 'm painting | paint | plan | A home project with everything ready |
| 10 | She has decided: she ___ (study) medicine at university next year. | is going to study | 's going to study, will study | studies | plan | A choice about her future |
| 11 | We have saved money all year because we ___ (buy) a new car in the summer. | are going to buy | 're going to buy | buy | plan | A big purchase planned for months |
| 12 | I have my running shoes ready: I ___ (start) running next Monday. | am going to start | 'm going to start | start | plan | A new healthy habit |
| 13 | My brother has found a flat in Lisbon, so he ___ (move) there next month. | is going to move | 's going to move, is moving, 's moving | moves | plan | A new home in the capital |
| 14 | Why are you wearing your coat? — I ___ (walk) the dog before it gets dark. | am going to walk | 'm going to walk | walk | plan | Getting ready to go out |
| 15 | They have booked a teacher because they ___ (learn) Spanish this year. | are going to learn | 're going to learn | learn | plan | A new language |
| 16 | I've written a list: I ___ (clean) the whole flat tomorrow. | am going to clean | 'm going to clean | clean | plan | A busy day at home |
| 17 | Look at those dark clouds: it ___ (rain) soon. | is going to rain | 's going to rain, will rain, 'll rain | rains | evidence | The sky before a storm |
| 18 | Be careful! That glass is at the edge of the table, it ___ (fall). | is going to fall | 's going to fall | falls | evidence | Something about to happen in the kitchen |
| 19 | The bus is very late: we ___ (miss) the start of the film. | are going to miss | 're going to miss, will miss, 'll miss | miss | evidence | Running late for the cinema |
| 20 | Look at the score: our team ___ (win) the match. | is going to win | 's going to win, will win, 'll win | wins | evidence | The last minutes of a game |
| 21 | She is very pale and she feels sick: I think she ___ (faint). | is going to faint | 's going to faint | faints | evidence | Someone who does not feel well |
| 22 | The battery is at two percent: my phone ___ (die) in a minute. | is going to die | 's going to die, will die, 'll die | dies | evidence | A device with no power left |
| 23 | I ___ (meet) Ana at six tonight. We arranged it yesterday. | am meeting | 'm meeting, am going to meet, 'm going to meet | meet | arrangement | A plan with a friend |
| 24 | We ___ (fly) to Madeira on Friday morning: the tickets are on my phone. | are flying | 're flying, are going to fly, 're going to fly | fly | arrangement | A holiday with tickets already bought |
| 25 | My parents ___ (visit) us next weekend. They are arriving on Saturday at noon. | are visiting | 're visiting, are going to visit, 're going to visit | visit | arrangement | Family coming to stay |
| 26 | I can't go to the gym tomorrow: I ___ (see) the doctor at ten. | am seeing | 'm seeing, am going to see, 'm going to see | see | arrangement | An appointment in the morning |
| 27 | Sorry, I can't have lunch with you on Thursday: I ___ (have) lunch with a client. | am having | 'm having, am going to have, 'm going to have | have | arrangement | A busy day at work |
| 28 | Our team ___ (present) the results to the director at three this afternoon. | is presenting | 's presenting, is going to present, 's going to present | presents | arrangement | A meeting in the calendar |
| 29 | My sister ___ (get) married in June: the wedding is already booked. | is getting | 's getting, is going to get, 's going to get | gets | arrangement | A family celebration |
| 30 | She ___ (start) her new job on Monday: she signed the contract last week. | is starting | 's starting, is going to start, 's going to start | starts | arrangement | A first day at a new company |

## Review

(The subagent's findings and Claude's fixes go here.)
