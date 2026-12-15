# Fixed banks: used_to (30 items, B1) and passive_reporting (24 items, C1)

Written by Claude on 2026-12-15, reviewed by one subagent, fixed, in the code (`tutor/fixed_bank_more.py`). Nothing for
you to do here.

**Rules:** the used_to clue has "use" in it (with only "(live)", "lived" would be right too). "didn't used to" is never
a trap (many native speakers write it). "It says that..." is never a trap (right for a newspaper): the trap has no subject.

**Known limit:** in Fix the error, "they say that..." is also a good correction of passive_reporting 1 to 10. It is not in
the lists, so the code never calls it wrong: the AI grades it, and that answer does not count for the score yet.

## used_to

| # | Sentence | Answer | Also accepted | Trap | Hint |
| --- | --- | --- | --- | --- | --- |
| 1 | I ___ (use / live) in Porto, but I moved to Lisbon five years ago. | used to live |  | use to live | An old address |
| 2 | My father ___ (use / smoke), but he stopped when I was born. | used to smoke |  | uses to smoke | A bad habit that ended |
| 3 | We ___ (use / have) a dog, but it died last year. | used to have |  | use to have | A pet the family misses |
| 4 | She ___ (use / play) tennis every weekend, but now she has no time. | used to play |  | uses to play | A hobby before life got busy |
| 5 | There ___ (use / be) a cinema in this street, but it closed in 2015. | used to be |  | use to be | The street has changed |
| 6 | When I was a child, I ___ (use / spend) every summer at my grandmother's house. | used to spend |  | use to spend | Happy holidays long ago |
| 7 | This building ___ (use / be) a school, but now it is a hotel. | used to be |  | uses to be | Guests sleep in the old classrooms |
| 8 | He ___ (use / work) in a bank before he became a teacher. | used to work |  | uses to work | A change of career |
| 9 | They ___ (use / go) to the office by car, but now they take the train. | used to go |  | use to go | A new way of travelling |
| 10 | People ___ (use / write) more letters before email existed. | used to write |  | use to write | Paper, envelopes and stamps |
| 11 | I ___ (not / use / like) olives, but now I love them. | didn't use to like | did not use to like, used not to like, never used to like, used to not like | don't use to like | A change of taste |
| 12 | My sister ___ (not / use / drink) coffee, but now she has three cups a day. | didn't use to drink | did not use to drink, used not to drink, never used to drink, used to not drink | doesn't use to drink | A new morning habit |
| 13 | We ___ (not / use / eat) out much, but now we go to a restaurant every Friday. | didn't use to eat | did not use to eat, used not to eat, never used to eat, used to not eat | don't use to eat | Dinner was usually at home |
| 14 | He ___ (not / use / speak) English at work, but now he has meetings in English every day. | didn't use to speak | did not use to speak, used not to speak, never used to speak, used to not speak | doesn't use to speak | His job has become more international |
| 15 | Where ___ (you / use / live) before you came to Lisbon? | did you use to live |  | do you use to live | The old address |
| 16 | What games ___ (you / use / play) when you were a child? | did you use to play |  | do you use to play | Childhood fun |
| 17 | How ___ (people / use / find) their way before phones had maps? | did people use to find |  | do people use to find | Travelling without GPS |
| 18 | I have lived in London for ten years, so I ___ (be / use / drive) on the left now. | am used to driving | 'm used to driving | am used to drive | It no longer feels strange |
| 19 | She is a nurse, so she ___ (be / use / get) up at five, and it is not hard for her now. | is used to getting | 's used to getting | is used to get | Early mornings feel normal |
| 20 | My parents sold their car two years ago, and now they ___ (be / use / take) the bus. | are used to taking | 're used to taking | are used to take | Public transport feels normal |
| 21 | After a month in the new office, he still ___ (not / be / use / share) a desk. | isn't used to sharing | is not used to sharing, 's not used to sharing | isn't used to share | He always had his own space |
| 22 | I am Portuguese, so I ___ (not / be / use / eat) dinner at six: it feels too early. | am not used to eating | 'm not used to eating | am not used to eat | A strange time for a meal |
| 23 | After three years in this flat, we ___ (be / use / hear) the trains at night, so we sleep well. | are used to hearing | 're used to hearing | are used to hear | The noise is normal for us |
| 24 | After ten years as a lawyer, I ___ (be / use / read) long reports. | am used to reading | 'm used to reading | am used to read | Many pages feel normal |
| 25 | It was her first time on stage, and she was nervous because she ___ (not / be / use / speak) in front of so many people. | wasn't used to speaking | was not used to speaking | wasn't used to speak | A big audience was new for her |
| 26 | The new keyboard feels strange, but you will ___ (get / use / type) on it soon. | get used to typing |  | get used to type | It will feel normal |
| 27 | When I moved to Berlin, I slowly ___ (get / use / speak) German at work. | got used to speaking |  | got used to speak | It became normal after some time |
| 28 | I can't ___ (get / use / wake) up so early: I am always tired. | get used to waking |  | get used to wake | It still feels hard |
| 29 | After a few months in Japan, he finally ___ (get / use / eat) with chopsticks. | got used to eating |  | got used to eat | It became easy for him |
| 30 | It takes time to ___ (get / use / live) alone. | get used to living |  | get used to live | An empty flat feels strange at first |

## passive_reporting

| # | Sentence | Answer | Also accepted | Trap | Hint |
| --- | --- | --- | --- | --- | --- |
| 1 | In my village ___ (it / say) that the old castle has a ghost. | it is said | it's said | says | A story that everybody tells |
| 2 | Nowadays ___ (it / think) that too much sugar is bad for the heart. | it is thought | it's thought | thinks | The general opinion about food |
| 3 | At work ___ (it / expect) that the director will leave soon. | it is expected | it's expected | expects | Nobody will be surprised |
| 4 | In many countries ___ (it / believe) that the number 13 brings bad luck. | it is believed | it's believed | believes | A common superstition |
| 5 | Today ___ (it / know) that smoking causes cancer. | it is known | it's known | knows | A fact from medicine |
| 6 | On the radio this morning ___ (it / report) that two climbers are missing. | it was reported | it has been reported, it's been reported | reported | Bad news from the mountains |
| 7 | In Portugal ___ (it / say) that Saint Martin brings good weather in November. | it is said | it's said | says | A tradition about a warm autumn week |
| 8 | In this region ___ (it / estimate) that one house in five is empty. | it is estimated | it's estimated, it has been estimated, it's been estimated | estimates | Not an exact number |
| 9 | At the moment ___ (it / hope) that the new bridge will open in May. | it is hoped | it's hoped | hopes | Everybody wants this date |
| 10 | In football ___ (it / say) that the best team does not always win. | it is said | it's said | says | A popular idea about sport |
| 11 | The new hospital ___ (say / be) the best in the country today. | is said to be |  | is said that is | A very good reputation |
| 12 | The stolen painting ___ (believe / be) in a private house now. | is believed to be |  | is believed that is | A mystery about art |
| 13 | This restaurant ___ (say / have) the best fish in town. | is said to have |  | is said that has | Everybody recommends it |
| 14 | The president ___ (expect / arrive) at six this evening. | is expected to arrive | was expected to arrive | is expected that arrives | The official plan for the visit |
| 15 | The two companies ___ (think / have) the same owner now. | are thought to have |  | are thought that have | A popular opinion about two businesses |
| 16 | Prices ___ (expect / rise) again next year. | are expected to rise |  | are expected that rise | Bad news for shoppers |
| 17 | My neighbour never talks about money, but he ___ (say / be) very rich. | is said to be | 's said to be | is said that is | A rumour in the street |
| 18 | Cats ___ (know / sleep) more than twelve hours a day. | are known to sleep |  | are known that sleep | A fact about pets |
| 19 | The police are looking for the thief, who ___ (believe / leave) the country last night. | is believed to have left |  | is believed to leave | A quick escape |
| 20 | The writer ___ (say / write) her first book when she was only twelve. | is said to have written | was said to have written | is said to write | A very young talent |
| 21 | The ship ___ (think / sink) in a storm in 1650. | is thought to have sunk | was thought to have sunk, is thought to have been sunk | is thought to sink | Lost at sea |
| 22 | The old king ___ (say / die) of a broken heart in 1820. | is said to have died | was said to have died | is said to die | A sad story from history |
| 23 | The fire ___ (believe / start) in the kitchen last night. | is believed to have started | was believed to have started, is believed to have been started | is believed to start | What the firefighters think |
| 24 | The two ministers ___ (report / meet) in secret last week. | are reported to have met | were reported to have met | are reported to meet | A story in the newspapers |
