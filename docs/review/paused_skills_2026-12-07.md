# The 13 skills paused by rule d: causes, fixes and costs (2026-12-07)

Your order: rule d stays as it is, but the 13 skills cannot stay paused forever. Grouped by cause, from the 45
sentences reported as bad on these skills (their report comments and `docs/review/stock_check_2026-12-05.md`).
**No request was made for this file.** You decide which experiments run.

## Two facts first

**1. Most pauses come from sentences made before the blind solver.** The solver (it drops a sentence when a careful
reader finds a second natural answer) joins every Practice batch since 2026-12-04, session 2. The refill of
2026-12-05 (#189 to #269) went through it. For **10 of the 13 skills, every bad sentence is older** (#7 to #150).
Only future_forms (#200–#202), past_perfect (#209, #210, #212) and conditional_third (#225–#229) were paused by
sentences the solver let through. So for the 10 others, the cheapest first test is: the prompt of today + the
solver, with no change.

**2. How a skill comes back.** Rule d counts only the current prompt version, and only exercises made after the date
in `quality.SKILLS_CHECKED_AFTER_PAUSE`. So a skill comes back (a) when its prompt changes (a new version starts from
zero), or (b) when you write a date for it in that list after an experiment passes. A code check alone does not change
the prompt version: it needs (b). All experiments follow rule 11: a copy of the database, a request cap, a blind hand
check (`scripts/blind_check.py`).

**The cost of one experiment batch:** 5 sentences = 1 create request + 1 solver request = **2 requests** (up to 4 with
retries). "3 batches" = 15 sentences = 6 requests, cap 12.

## The groups

### Group 1. Open tense: no word in the sentence fixes the tested form (4 skills)

| Skill | Bad / made | Typical bad sentence | The second answer |
| --- | --- | --- | --- |
| present_simple | 3 / 5 | The guide ___ (show) the old paintings in the museum. | showed, is showing |
| present_continuous | 3 / 5 | Listen everyone, I ___ (update) my tasks for this week. | have updated, will update |
| there_is_are | 3 / 5 | I checked the log files and ___ a strange error. | there was |
| adverb_position | 6 / 10 | This computer program ___ (find / always) wrong numbers. | always found (the tense is open; the skill is the position) |

**Proposed fix**, in two steps:

1. **Baseline with the solver** (no change): the solver is made to catch exactly this. 3 batches per skill =
   **24 requests** (cap 48). If the bad rate is under 30%, write the date in `SKILLS_CHECKED_AFTER_PAUSE`: done.
2. Only for a skill that is still bad:
   - present_simple, present_continuous, there_is_are: a **code check**: the AI's `signal` must contain a word from a
     short list per skill (present_simple: every, usually, always, on Mondays...; present_continuous: now, right now,
     at the moment, Look, Listen; there_is_are: now, today, at the moment...). 3 batches, the check applied after the
     blind labels: **6 requests per skill**.
   - adverb_position: a **clue rule**: the brackets give the verb already in the right tense ("(finds / always)"),
     so the learner tests only the position; a code check that the verb of the answer is the verb in brackets.
     A prompt change: 2 arms × 3 batches = **12 requests** (cap 24).

### Group 2. Another form is also right (4 skills)

| Skill | Bad / made | Typical bad sentence | The other right answer |
| --- | --- | --- | --- |
| conditional_first | 4 / 10 | If it is sunny on Saturday, we ___ (go) to the beach. | are going, can go |
| conditional_third | 5 / 5 | If you had shared your report earlier, I ___ (review) it... | could have reviewed |
| past_perfect | 3 / 5 | Before I asked my manager, she ___ (review) my report. | reviewed (before already gives the order) |
| future_forms | 3 / 3 | Look at those dark clouds. It ___ (rain)... | will rain |

Three of these four were paused by sentences the solver let through: the solver does not see these second answers.

**Proposed fixes:**

- conditional_first and conditional_third: **the code adds the other modals to the accepted answers** (can / could /
  may / might + verb; could have / might have + past participle). This follows your rule of 2026-12-07 ("keep the
  sentence only if the other modal is in its accepted answers"). No prompt change, no new request in Practice.
  Experiment: 3 batches each, blind labels with the accepted answers shown: **12 requests** (cap 24).
- past_perfect: a **code check**: refuse a sentence where "before" or "after" comes before the gap (the past simple is
  right there); the signal must be "by the time", "already", "never ... before" or "when + past" with a finished
  action. 3 batches: **6 requests** (cap 12).
- future_forms: a **fixed bank** (like possessive_pronouns). Will / going to / present continuous are often all
  natural; even the two Claude judges disagreed on gold row g26 ("I'll see the dentist tomorrow"). Claude writes about
  30 items with one clear signal each (a decision now → will; evidence now → going to; an arrangement → present
  continuous); you review them. **0 requests**.

### Group 3. The clue and the answer do not fit, or the sentence tests another skill (2 skills)

| Skill | Bad / made | Bad sentences |
| --- | --- | --- |
| irregular_verbs | 3 / 5 | "(be)" in brackets, answer "brought"; "a new software"; "This morning, I ___ (find)" (have found fits) |
| modals_base_verb | 3 / 5 | "(can / find)" for "cannot find" (no "not" in the clue); 2 sentences whose meaning does not work |

**Proposed fixes** (code checks, no prompt change):

- irregular_verbs: a **table of about 80 irregular verbs in code** (base, past, past participle: plain data, no new
  library). The answer must be the past or the participle of the verb in brackets, and the trap becomes the "-ed" form
  automatically ("finded"). It catches the "(be) → brought" kind at once. 3 batches: **6 requests**.
- modals_base_verb: the **"not" check** (a negative answer needs "not" in the clue: it also caught #229 and #32 in the
  stock check). The 2 meaning problems stay for the solver and the hand check. 3 batches: **6 requests**.

### Group 4. The AI keeps writing odd sentences around a small closed set of answers: a fixed bank (3 skills)

| Skill | Bad / made | Why a bank |
| --- | --- | --- |
| questions_negatives | 5 / 5 | Open tense in questions. A bank of 40 items is already written (`docs/review/fixed_bank_questions_negatives.md`) and waits for your review. |
| subject_pronouns | 4 / 10 | Already on frames since 2026-12-04, and still bad: "because ___ rains outside", "Today is Sunday and ___ is very quiet" (everything fits). The answers are only I / you / he / she / it / we / they. |
| uncountable_nouns | 4 / 5 | Meaning problems the solver cannot see ("buy some advice", "pack some luggage", "weather updates", where weather is an adjective). The nouns are a closed list. |

**Proposed fix:** a fixed bank each, like possessive_pronouns: Claude writes about 30 items, you (and your reviewer)
review them. **0 requests.** The cost is your review time: about 30 items per skill.

## Summary of the costs

| Group | Skills | Fix | Requests (cap) |
| --- | --- | --- | --- |
| 1 | present_simple, present_continuous, there_is_are, adverb_position | baseline with the solver first | 24 (48) |
| 1, step 2 | only the ones still bad | signal-word check; clue rule for adverb_position | 6–12 each |
| 2 | conditional_first, conditional_third | modals added to the accepted answers (code) | 12 (24) |
| 2 | past_perfect | before / after check (code) | 6 (12) |
| 2 | future_forms | fixed bank | 0 |
| 3 | irregular_verbs, modals_base_verb | verb table; "not" check (code) | 12 (24) |
| 4 | questions_negatives, subject_pronouns, uncountable_nouns | fixed bank | 0 |
| **All the experiments** | | | **54 (108)**, plus step 2 if needed |

**My recommendation:** start with group 1, step 1 (24 requests, no code change), and with the questions_negatives
bank, which is already written. Together they can bring back 5 skills for 24 requests and one review.
