# Fixed bank: questions_negatives (40 items, for review)

Written by Claude on 2026-12-04 for review. **Not reviewed yet, and not in the code.** After the review (a reviewer
checks the English, then your OK), the items go into `tutor/fixed_bank.py`, `questions_negatives` joins
`FIXED_BANK_SKILL_IDS`, and Practice takes it from the bank with no Gemini request, like possessives and adjectives.

**Why a bank:** Gemini's sentences for this skill were 5 bad of 5 in your reports. Experiment B (the rule card) gave
6 good of 15, and option (a) (the time-word rule) gave 3 good of 10: open tenses, misplaced adverbs, half answers.

**Your answers to the two questions (2026-12-04):**

1. **40 items, with the 6 "no do" items: kept.**
2. **The formal full negative question is ACCEPTED as correct** ("did you not go", "do you not like"), with the
   note: "Correct, but formal. People usually say: didn't you go." Your rule: never grade correct English as wrong.
   Today every question in the bank is positive ("did you go"), so no item needs it yet; it is a rule for every
   negative question added later. Negatives also accept the full forms ("does not drink", "did not see").

**Your bank fixes (2026-12-04), done:** item 38 also accepts "Could you help"; the negative traps are now the
mistake after do / does / did ("doesn't drinks", "didn't saw"), so the present negatives all have he / she / it
(items 24, 26 and 28 changed their subject: with I / we / they there is no wrong -s to add). **Not done:** "items 34
and 35 are the same sentence": in this file they are different (34 "My brother ___ (not / call) me on my birthday
last year.", 35 "___ (you / be) tired after work every day?"), and no two items are close (Claude checked the word
overlap of every pair). Which item did you mean? Question 7 at the end.

**The rules Claude followed for every item**

- Exactly one answer fits: a time word or the situation fixes the tense (every day, on Sundays, yesterday, last
  week…). No "now", "today" or "this week" (they allow two tenses), except in item 37, where the clue gives "be".
- The clue is the words in their base form, in the order of a normal sentence, separated by " / ", like the
  Gemini exercises: the learner adds do / does / did and puts the words in order.
- The answer is the WHOLE gap ("does your brother go", never only "does").
- No adverb in a wrong place: the only adverb ("usually", items 4 and 12) is inside the clue, so its position is
  part of the answer.
- The trap is the Portuguese-speaker mistake on the card, and it belongs to THIS skill: a question with no do and no
  inversion ("you went"), or a negative with the wrong verb form after don't / doesn't / didn't ("doesn't drinks",
  "didn't saw": the base-verb rule is part of this card).
- The hint is about the situation, never the rule, and never with do, does, did or the answer words.
- Level A2 for all. Traps confirmed from the start (graded by code, no AI).

**The why, by kind of item** (shown when I write the trap):

- **Q-present** (items 1-12): "In Portuguese a question has the same words as a normal sentence; only the voice
  changes. So "{trap}" feels right. In English, a question with no other helper verb needs do or does before the
  subject: {answer}."
- **Q-past** (items 13-22): "In Portuguese a question has the same words as a normal sentence; only the voice
  changes. So "{trap}" feels right. In English, a past question needs did before the subject, and the verb goes
  back to its base form: {answer}."
- **N-present** (items 23-28): "In Portuguese the verb keeps its form after não (ela não bebe), so "{trap}" feels
  right. In English, doesn't already shows he / she / it, so the verb goes back to its base form, with no -s:
  {answer}."
- **N-past** (items 29-34): "In Portuguese the verb keeps its past form after não (não vi), so "{trap}" feels
  right. In English, didn't already shows the past, so the verb goes back to its base form: {answer}."
- **No do** (items 35-40): "With be and with modals (can, should…), English needs no do: the verb itself goes
  before the subject. "{trap}" keeps the order of a normal sentence. The question is: {answer}."

---

## Part 1 - questions in the present simple (12 items)

| # | Sentence | Answer | Trap | Hint |
| --- | --- | --- | --- | --- |
| 1 | What time ___ (you / start) work every morning? | do you start | you start | Your routine before the office |
| 2 | How often ___ (your brother / go) to the gym? | does your brother go | your brother goes | Exercise habits |
| 3 | ___ (you / drink) coffee every morning? | Do you drink | You drink | A habit at breakfast |
| 4 | What ___ (she / usually / eat) for lunch? | does she usually eat | she usually eats | Her midday meal |
| 5 | ___ (the shop / open) on Sundays? | Does the shop open | The shop opens | Planning to buy something at the weekend |
| 6 | How many hours ___ (your team / work) every week? | does your team work | your team works | The length of a normal working week |
| 7 | Where ___ (your parents / spend) every summer? | do your parents spend | your parents spend | Family holidays each year |
| 8 | ___ (your manager / check) the reports every Friday? | Does your manager check | Your manager checks | A weekly task at the office |
| 9 | Why ___ (you / take) the train to work every day? | do you take | you take | Asking about a daily choice of transport |
| 10 | How ___ (your children / get) to school every morning? | do your children get | your children get | The way to school |
| 11 | When ___ (the museum / close) on weekdays? | does the museum close | the museum closes | Planning a visit after work |
| 12 | Which bus ___ (you / usually / take) to the airport? | do you usually take | you usually take | Travelling to catch a flight |

## Part 2 - questions in the past simple (10 items)

| # | Sentence | Answer | Trap | Hint |
| --- | --- | --- | --- | --- |
| 13 | Where ___ (you / go) on holiday last summer? | did you go | you went | A trip some months ago |
| 14 | What time ___ (the meeting / start) yesterday? | did the meeting start | the meeting started | A work event the day before |
| 15 | ___ (you / see) the email from the client yesterday? | Did you see | You saw | A message that arrived the day before |
| 16 | Why ___ (Ana / leave) the party so early last night? | did Ana leave | Ana left | She went home before everyone else |
| 17 | How much ___ (your new phone / cost) when you bought it? | did your new phone cost | your new phone cost | The price in the shop |
| 18 | Who ___ (you / meet) at the conference last week? | did you meet | you met | New people at a work event |
| 19 | ___ (your team / finish) the project on time last month? | Did your team finish | Your team finished | A deadline in the past |
| 20 | What ___ (you / have) for dinner yesterday? | did you have | you had | The last meal of the day before |
| 21 | Where ___ (they / buy) their car two years ago? | did they buy | they bought | A big purchase some time ago |
| 22 | How long ___ (the flight / take) last Friday? | did the flight take | the flight took | The hours in the air |

## Part 3 - negatives in the present simple (6 items)

Accepted too: the full form (does not drink, does not like…). All 6 have he / she / it, so the trap can show the wrong -s.

| # | Sentence | Answer | Trap | Hint |
| --- | --- | --- | --- | --- |
| 23 | My sister ___ (not / drink) coffee after six o'clock: she can't sleep. | doesn't drink | doesn't drinks | A problem with sleep |
| 24 | My boss ___ (not / like) cold weather, so he loves the summer in Portugal. | doesn't like | doesn't likes | A favourite season |
| 25 | Our office ___ (not / open) on Saturdays. | doesn't open | doesn't opens | The weekend at work |
| 26 | My father ___ (not / watch) TV during dinner. It is a family rule. | doesn't watch | doesn't watches | A rule at the table |
| 27 | He ___ (not / work) on Fridays, so he is at home today. | doesn't work | doesn't works | A free day every week |
| 28 | My sister ___ (not / have) a car because she lives in the city centre. | doesn't have | doesn't has | Life without driving |

## Part 4 - negatives in the past simple (6 items)

Accepted too: the full form (did not see…).

| # | Sentence | Answer | Trap | Hint |
| --- | --- | --- | --- | --- |
| 29 | I ___ (not / see) the film last night because I was tired. | didn't see | didn't saw | An evening on the sofa |
| 30 | She ___ (not / come) to the meeting yesterday. | didn't come | didn't came | An empty chair at work |
| 31 | We ___ (not / go) out last weekend: it rained all the time. | didn't go | didn't went | Bad weather on Saturday and Sunday |
| 32 | The client ___ (not / answer) my email last week. | didn't answer | didn't answered | Waiting for a reply |
| 33 | They ___ (not / finish) the report on Friday, so they worked on Saturday. | didn't finish | didn't finished | Extra work at the weekend |
| 34 | My brother ___ (not / call) me on my birthday last year. | didn't call | didn't called | A forgotten special day |

## Part 5 - questions with be or a modal: no do (6 items)

| # | Sentence | Answer | Trap | Hint |
| --- | --- | --- | --- | --- |
| 35 | ___ (you / be) tired after work every day? | Are you | You are | Your energy at the end of the day |
| 36 | Where ___ (he / be) from? | is he | he is | A new colleague from another country |
| 37 | What ___ (she / be / ask) about the report at the moment? | is she asking | she is asking | A question in the middle of a meeting |
| 38 | ___ (you / can / help) me with this form, please? | Can you help (also: Could you help) | You can help | Asking a favour with some paperwork |
| 39 | ___ (we / should / book) the hotel today or wait? | Should we book | We should book | Deciding when to reserve a room |
| 40 | Why ___ (the trains / be) so slow these days? | are the trains | the trains are | A problem with public transport |

---

## Doubts Claude found while writing

1. **Item 3** "Do you drink coffee every morning?": "Did you drink coffee every morning (when you lived in Porto)?"
   is possible with another context, but this sentence has none, so the present is the natural reading. Keep?
2. **Item 17** "How much did your new phone cost…": the trap "your new phone cost" has the same verb form as the
   past (cost → cost). It is still clearly wrong (no did), but the why's "the verb goes back to its base form" says
   nothing new here. Keep, or change the verb (for example "pay": "How much did you pay for your new phone?")?
3. **Item 35** trap: a Portuguese speaker may write "You are" (no inversion) or "Do you are" (do with be). The
   bank has ONE trap per item; I chose "You are", because it is the mistake on the card ("What he is asking?").
   "Do you are" would go to the AI grader.
4. **Item 37** uses "at the moment", the only time word I avoided elsewhere. Here the clue gives "be", so only
   "is she asking" fits ("was she asking" does not go with "at the moment").
5. **Item 38** "Could you help": accepted (your answer, 2026-12-04).
6. **Items 23-34**, the negative traps: changed to the mistake after don't / doesn't / didn't ("doesn't drinks",
   "didn't saw"), your answer of 2026-12-04.
7. **Items 34 and 35** (your note "the same sentence"): they are different in this file, and no pair of items is
   close. Which item should be replaced?
