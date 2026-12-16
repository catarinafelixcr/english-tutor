# Fixed bank: to_be (30 items, A2)

Written by Claude on 2026-12-16, reviewed by one subagent, fixed, in the code (`tutor/fixed_bank_more.py`). Nothing for
you to do here.

**Why:** your browser test needs about 11 sentences and the stock had 6. Gemini's sentences almost always had a second
right answer ("My sister ___ a doctor": is, was, became), so the blind solver dropped them.

**Rules:** the clue is the Portuguese verb, "(ter)", "(ser)", "(estar)", "(fazer)" or "(nascer)" (before: no clue). It leads to
the typical mistake ("I have 32 years old") and shows the meaning, so "became" does not fit. "feel" is accepted where it is
natural (hungry, cold, thirsty, sleepy, jealous). The trap is always wrong, so the code grades it, with no AI.

**The review:** 25 of 30 items fine, 5 changed (Everybody's, the shop, the weather, patient, left home). It also found that
two explanation texts read badly ("So it is is"): fixed for every item.

| # | Sentence | Answer | Also accepted | Trap | Hint |
| --- | --- | --- | --- | --- | --- |
| 1 | My sister ___ (ter) 25 years old, and she still lives with our parents. | is |  | has | The number of candles on her cake |
| 2 | I ___ (ter) very hungry: can we have lunch now? | am | 'm, feel | have | Time to eat |
| 3 | My parents ___ (estar) on holiday this week, so their house is empty. | are |  | is | Nobody will open the door |
| 4 | I ___ (ter) 32 years old, and my birthday is in May. | am | 'm | have | The number of candles on my last cake |
| 5 | My son ___ (ter) afraid of dogs, so we never go to that park. | is |  | has | Big animals make him cry |
| 6 | I ___ (nascer) in Lisbon, but I grew up in Faro. | was born |  | born | The first day of my life |
| 7 | How old ___ (ter) your daughter? She looks very young. | is |  | has | A question about a child's age |
| 8 | I ___ (ter) very cold, so please close the window. | am | 'm, feel | have | A jacket would help |
| 9 | You ___ (ter) right about the price: it is cheaper online. | are | 're, were | have | I agree with you |
| 10 | My brother and I ___ (ser) very different: he loves sport, but I hate it. | are |  | am | Two people with opposite tastes |
| 11 | The children ___ (ter) thirsty: can you give them some water? | are | feel | have | They played in the sun all morning |
| 12 | The tower ___ (ter) 50 metres high, and you can see the sea from the top. | is |  | has | A lot of stairs |
| 13 | I can't talk now because I ___ (ter) in a hurry. | am | 'm | have | The train leaves in five minutes |
| 14 | Where ___ (estar) my glasses? I can't read the menu without them. | are |  | is | Maybe on your head |
| 15 | I ___ (não ter) hungry, thank you: I had a big lunch. | am not | 'm not, don't feel, do not feel | don't have | A polite no to more food |
| 16 | I ___ (ter) only 18 years old when I left home. | was |  | had | Living alone very early |
| 17 | It ___ (fazer) very cold today, so take your coat. | is | 's | makes | Winter weather |
| 18 | It is late, and the baby ___ (ter) sleepy. | is | feels | has | Time for bed |
| 19 | My parents ___ (nascer) in Angola, but now they live in Portugal. | were born |  | born | Their first country |
| 20 | My grandparents ___ (ter) both 80 years old, and they still dance every Saturday. | are |  | have | An active old couple |
| 21 | You ___ (ter) lucky: this is the last ticket. | are | 're, were | have | One minute later, and no concert |
| 22 | Everybody ___ (estar) here now, so we can start the meeting. | is | 's | are | No empty chairs |
| 23 | She ___ (não ter) afraid of flying: she takes a plane every month. | isn't | is not, 's not | doesn't have | A relaxed traveller |
| 24 | Please ___ (ter) careful: the floor is wet. | be |  | have | A sign in a supermarket |
| 25 | How old ___ (ter) you when you got your first job? | were |  | had | A question about the past |
| 26 | Our new table ___ (ter) two metres long, so eight people can sit at it. | is |  | has | Big dinners at home |
| 27 | She explains everything twice: she ___ (ter) very patient. | is | 's | has | A good teacher never gets angry |
| 28 | This house ___ (ter) 200 years old, so the walls are very thick. | is |  | has | A place with a long history |
| 29 | He never shares his toys: he ___ (ter) jealous of his new baby sister. | is | 's, feels | has | A small boy who wants all the attention |
| 30 | Her shop ___ (ter) very successful: there is always a queue at the door. | is | has been | has | A lot of happy customers |
