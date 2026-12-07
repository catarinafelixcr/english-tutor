# Fixed bank: uncountable_nouns (30 items, for review)

Written by Claude on 2026-12-07 (queue task 3, group 4 of `docs/review/paused_skills_2026-12-07.md`). Reviewed by
one subagent, then fixed, then put into `tutor/fixed_bank.py`.

**Why a bank:** Gemini wrote 4 bad of 5 ("buy some advice", "pack some luggage", "weather updates" where weather
is an adjective): meaning problems the solver cannot see. The nouns are a closed list.

**Rules for every item**

- Items 1–20: the noun in brackets stays uncountable (no -s). The trap is the plural a Portuguese speaker writes
  (informações → "informations", conselhos → "advices"). Only nouns that are uncountable in this meaning.
- Items 21–30: the verb agrees with an uncountable noun (is / needs, never are / need). Each sentence has a present
  signal (every, now, a general fact), so "was" does not fit.
- Clue type "base_word": the word in brackets. The trap is confirmed from the start (graded by code).
- The hint is about the situation and never contains the answer. Level A2.

| # | Sentence | Answer | Trap | Hint |
| --- | --- | --- | --- | --- |
| 1 | Can you give me some ___ (advice) about my CV? | advice | advices | Help before a job interview |
| 2 | My teacher always gives me good ___ (advice) before an exam. | advice | advices | Help from someone who knows more |
| 3 | I need more ___ (information) about the train times. | information | informations | Planning a trip |
| 4 | The website has a lot of useful ___ (information) for tourists. | information | informations | Reading before a holiday |
| 5 | We bought some new ___ (furniture) for the living room. | furniture | furnitures | Making a home more comfortable |
| 6 | There is too much ___ (furniture) in this small office. | furniture | furnitures | A room with no space to walk |
| 7 | How much ___ (luggage) can I take on the plane? | luggage | luggages | Rules at the airport |
| 8 | She always travels with a lot of ___ (luggage). | luggage | luggages | Packing for a trip |
| 9 | The children have a lot of ___ (homework) tonight. | homework | homeworks | Work for school after class |
| 10 | Our team got some very good ___ (feedback) from the client. | feedback | feedbacks | Comments after a presentation |
| 11 | Thank you for all your ___ (feedback) on my report. | feedback | feedbacks | Comments on a document |
| 12 | We need some new ___ (software) for the data analysis. | software | softwares | Programs for the computer |
| 13 | The gym has a lot of modern ___ (equipment). | equipment | equipments | Machines for exercise |
| 14 | I listen to a lot of ___ (music) when I work. | music | musics | Sounds that help to concentrate |
| 15 | She has a lot of ___ (knowledge) about statistics. | knowledge | knowledges | An expert in numbers |
| 16 | The police found new ___ (evidence) against the thief. | evidence | evidences | A crime investigation |
| 17 | You are making good ___ (progress) with your English. | progress | progresses | Getting better at a language |
| 18 | There is a lot of ___ (traffic) in the city centre every morning. | traffic | traffics | Cars on the road at rush hour |
| 19 | She is doing ___ (research) on climate change at the university. | research | researches | Work as a scientist |
| 20 | I don't have much ___ (money) left at the end of the month. | money | moneys | A small salary |
| 21 | The news ___ (be) on TV every evening at eight o'clock. | is | are | A programme at the same time each day |
| 22 | The information on this page ___ (be) wrong, so please check it again. | is | are | A mistake on a website |
| 23 | Your luggage ___ (be) too heavy for this flight. | is | are | A problem at the check-in desk |
| 24 | The furniture in our new flat ___ (be) very modern. | is | are | A home that looks new |
| 25 | The advice in this book ___ (be) very useful for beginners. | is | are | A guide for people who are starting |
| 26 | My hair ___ (be) too long, so I need a haircut. | is | are | A visit to the hairdresser soon |
| 27 | The traffic in Lisbon ___ (be) terrible every morning. | is | are | Driving to work in the capital |
| 28 | The equipment in this hospital ___ (be) very expensive. | is | are | Machines that cost a lot |
| 29 | This software ___ (need) an update every month. | needs | need | Keeping a program safe |
| 30 | All the money in this box ___ (belong) to the school. | belongs | belong | Money collected for a good cause |

## Review

(The subagent's findings and Claude's fixes go here.)
