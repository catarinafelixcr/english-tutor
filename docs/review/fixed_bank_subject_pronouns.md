# Fixed bank: subject_pronouns (30 items, for review)

Written by Claude on 2026-12-07 (queue task 3, group 4 of `docs/review/paused_skills_2026-12-07.md`). Reviewed by
one subagent, then fixed, then put into `tutor/fixed_bank.py`.

**Why a bank:** with frames, Gemini still wrote 4 bad of 10 ("because ___ rains outside", "Today is Sunday and ___ is
very quiet": everything fits).

**Rules for every item**

- The gap is the subject of the SECOND part of the sentence; the first part names exactly one person, group or thing
  it refers to, or the situation needs "it" (weather, time, distance, "it is + adjective + to").
- No other word fits naturally (not "everything", "this", "that", "there", a name, or another pronoun).
- No clue in brackets (the clue type of this skill is "none", my decision of 2026-12-03).
- **No trap** (skills.NO_TRAP_SKILL_IDS, my decision of 2026-12-04): a wrong answer goes to the AI grader.
- The hint is about the situation, with no pronoun. Level A2.
- The main mistakes of a Portuguese speaker: no subject at all ("is raining"), and "he" / "she" for a thing (o museu →
  ele). Items 1–10 test "it" for a thing whose Portuguese noun is masculine or feminine; 11–15 the "it" Portuguese leaves
  out (weather, time, distance, "it is + adjective + to"); 16–30 people.

| # | Sentence | Answer | Hint |
| --- | --- | --- | --- |
| 1 | I bought a new laptop last week, and ___ is already very slow. | it | A computer that disappoints |
| 2 | We visited the castle on Saturday, but ___ was closed for repairs. | it | A trip to an old building |
| 3 | My sister lost her bag on the train, but ___ was found the next day. | it | Something left on public transport |
| 4 | Don't eat that soup now, because ___ is still very hot. | it | A meal that needs to cool down |
| 5 | I can't use my phone today because ___ has no battery. | it | A device that needs charging |
| 6 | We love this restaurant because ___ has a beautiful view of the river. | it | A favourite place to eat |
| 7 | Please don't sit on that chair, because ___ is broken. | it | A piece of furniture with a problem |
| 8 | I read your report yesterday, and ___ was very clear. | it | Feedback on a document |
| 9 | I took the bus this morning, but ___ was full, so I waited for the next one. | it | A busy morning on public transport |
| 10 | This old printer is slow, but ___ still prints very well. | it | Office equipment that is many years old |
| 11 | Take an umbrella with you, because ___ is raining outside. | it | The weather now |
| 12 | Let's go home now, because ___ is very late. | it | The time at night |
| 13 | I don't want to walk to the station, because ___ is too far from here. | it | The distance to the trains |
| 14 | Wear a warm coat today, because ___ is very cold outside. | it | The weather in winter |
| 15 | I like learning English, but ___ is not easy to remember all the irregular verbs. | it | An opinion about studying |
| 16 | My brother can't come to the party, because ___ has to work on Saturday. | he | A family member with a busy weekend |
| 17 | My mother called me at lunch, because ___ wanted to talk about the holidays. | she | A phone call from home |
| 18 | Our neighbours are very kind, and ___ always help us with the garden. | they | People who live next door |
| 19 | My aunt is on holiday this week, so ___ is not answering any calls. | she | A relative who is away |
| 20 | Ana and I work in the same office, and ___ have lunch together every day. | we | Two colleagues and their routine |
| 21 | You look tired today. Did ___ sleep well last night? | you | A question to a friend in the morning |
| 22 | I was hungry after the meeting, so ___ ate a sandwich. | I | A late lunch |
| 23 | Pedro is my best friend, and ___ lives near my house. | he | A friendship |
| 24 | The children were tired after school, so ___ went to bed early. | they | The end of a long day |
| 25 | My parents are retired, so ___ have a lot of free time now. | they | Life after work |
| 26 | My sister is a nurse, and ___ works at night three times a week. | she | A job in a hospital |
| 27 | My brother and I are twins, so ___ have the same birthday. | we | Two people born on the same day |
| 28 | Your English is very good. Where did ___ learn it? | you | A compliment and a question |
| 29 | I called my uncle this morning, but ___ was still asleep. | he | An early phone call |
| 30 | My cousins visited us in May, and ___ stayed for two weeks. | they | A family visit |

## Review

One subagent (fresh context, 2026-12-07) checked the 30 items: exactly one natural answer, natural English, a hint
with no pronoun, the right answer. **2 problems, both fixed** (the table above has the new items):

- 25 "My parents live in Porto, but ___ want to move to the coast": "I" and "we" fit too ("but" sets up a
  contrast). Now: "My parents are retired, so ___ have a lot of free time now." (they)
- 27 "When my friends and I go to the beach, ___ always take a lot of food": "I" fits too. Now: "My brother and I
  are twins, so ___ have the same birthday." (we)

All other items: no problem.
