# The gold file: where the two labels disagree (2026-12-07)

For you and your reviewer. No Groq key, so each row has only two labels, both from Claude:

- **design label**: the verdict Claude chose when it wrote the row (the kind of answer it built on purpose);
- **judge A**: a new Claude, with a fresh context, that saw only the rules and the rows (not the design label).

Both come from the same model family, so they may share blind spots. Judge B (another family) can run later.

## The numbers

| | Rows | Agreement | Cohen's kappa |
| --- | --- | --- | --- |
| 3 verdicts (correct, partial, wrong) | 50 | 43 of 50 (86%) | 0.75 |
| partial counted as wrong | 50 | 48 of 50 (96%) | 0.90 |
| detected skill | 50 | 50 of 50 | |

Verdict counts: design 14 correct, 9 partial, 27 wrong; judge A 14 correct, 4 partial, 32 wrong.

**7 rows disagree** (under your limit of 15). I did **not** replace them yet: see "Your decision" at the end.

## The 7 rows

### A. "Partial" or "wrong"? (5 rows: the same question each time)

The rule in PLAN.md: partial = "I applied **half** of the tested rule and did not try the other half" (example:
"has finish": *has* is there, the past participle is missing). The design label used a wider idea: "the learner used
the right family of form, but got one part wrong". Judge A used the strict idea: "one part is wrong, so the rule was
not applied".

| Row | Sentence | Learner wrote | Design | Judge A |
| --- | --- | --- | --- | --- |
| g05 (there is/are, A2) | ___ a problem with the printer again. (expected: There is) | There are | **partial**: "there" is right, only the verb does not agree with "a problem" | **wrong**: "a problem" is one thing, so it must be "There is" |
| g09 (a/an, A2) | My sister is ___ engineer at a big company. (expected: an) | a | **partial**: an article is there, but "engineer" starts with a vowel sound | **wrong**: the a/an rule IS the vowel sound, so "a" breaks it |
| g23 (for/since, B1) | We ___ (know) each other for ten years. (expected: have known) | have been knowing | **partial**: the present perfect with "for" is right; only "know" cannot be continuous | **wrong**: "have been knowing" is not natural English |
| g36 (third conditional, B2) | If we had left earlier, we ___ (not / miss) the train. (expected: wouldn't have missed) | wouldn't miss | **partial**: "would" is there, "have + past participle" is missing | **wrong**: "wouldn't miss" is the second conditional, another form |
| g44 (mixed conditionals, C1) | If she weren't so stubborn, she ___ (accept) the offer last year. (expected: would have accepted) | would accept | **partial**: same as g36 | **wrong**: "last year" needs "would have accepted" |

My view: **judge A follows your written rule more closely**. "has finish" is half the rule (two parts, one missing).
"a" for "an" or "are" for "is" is one part, and it is wrong. g36 and g44 are the closest to "half": the learner
wrote *would* and left out *have + past participle*, like "has finish" leaves out the participle.

### B. Is the learner's answer also right? (2 rows)

| Row | Sentence | Learner wrote | Design | Judge A |
| --- | --- | --- | --- | --- |
| g26 (future forms, B1) | I ___ (see) the dentist tomorrow at 10. I booked it last week. (expected: am seeing) | will see | **correct**: many speakers say "I'll see the dentist tomorrow" | **wrong**: a booked appointment takes the present continuous or "going to" |
| g49 (wish, C1) | I wish you ___ (stop) interrupting me during meetings. (expected: would stop) | stopped | **wrong**: a wish about someone's annoying habit takes "would" | **correct**: "I wish you stopped" is grammatical and natural, "would stop" is only more usual |

These two are real doubts about English. Rows like this must never stay in the gold file, because Gemini would be
punished for an answer that may also be right. **They are replaced in every case.**

## Your decision (before I replace anything)

1. **The meaning of "partial"** (group A). All 7 rows are replaced in any case (your rule: kept only when both
   labels agree). The choice decides how the NEW rows are written:
   - Option 1 (my recommendation): the strict rule, as written in PLAN.md. The new partial rows are clearly "half
     the rule": two parts, one of them missing ("has finish", "would" with no "have + past participle").
   - Option 2: the wider rule ("the right family of form, one part wrong"). Then the grader prompt and PLAN.md
     change too. That changes what you decided, so I did not do it.
2. **A second judge A run** for the 7 new rows: one more subagent, 0 API requests. You allowed one subagent; this
   would be the second.

After the replacement, the gold file still needs about 8 partial rows (PLAN.md): today 4 of the kept rows are partial
(both labels agree), so the new rows should be mostly partial.

## Round 2 (same day, after your answers)

Your decisions: the strict "partial" rule (as in PLAN.md), and yes to a second judge A subagent.

The 7 rows were replaced by g51 to g57: the same skill and level each, written with the strict rule (the old rows
are kept in `eval/judges/replaced_rows_2026-12-07.csv`). A second judge A (a new subagent, fresh context, 0 API
requests) saw only these 7 rows (`eval/judges/gap_judge_a_input_round2.md`).

| New row | Replaces | Learner wrote | Design | Judge A |
| --- | --- | --- | --- | --- |
| g51 | g05 | "Have two banks on this street." | wrong | wrong |
| g52 | g09 | "a hour" | wrong | wrong |
| g53 | g23 | "has live" (since 2019) | partial | partial |
| g54 | g26 | "am meet" (an arrangement) | partial | partial |
| g55 | g36 | "would have help" | partial | partial |
| g56 | g44 | "would have lived there now" | wrong | wrong |
| g57 | g49 | "I wish I have more time" | wrong | wrong |

**All 7 agree.** `python -m eval.run_judges finalize` wrote the gold verdicts: 50 rows kept, 0 to replace
(30 wrong, 13 correct, 7 partial; 8 rows with a detected skill). Round 1 of judge A is kept in
`eval/judges/gap_judge_a_round1.csv`; `gap_judge_a.csv` = its 43 kept rows + round 2.

Remember: both labels come from Claude. Judge B (another family) can still check the file later.
