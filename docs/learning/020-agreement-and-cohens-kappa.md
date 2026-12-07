# 020 - agreement between two judges, and Cohen's kappa

- **Date:** 2026-12-07
- **Step of the plan:** Step 2, Part 4 (test the grader)
- **Files where I used it:** `tutor/evaluation.py`, `tutor/judging.py`, `eval/run_judges.py`

## what it is

**Agreement** is the share of rows where two judges give the same label: 43 of 50 = 86%.
**Cohen's kappa** is the same agreement, corrected for the agreement you would get **by luck**. It is 1 when the
judges always agree, 0 when they agree only as often as two people choosing at random with the same habits,
and below 0 when they agree less than luck.

```text
kappa = (observed agreement - agreement by luck) / (1 - agreement by luck)
```

"Agreement by luck" uses how often each judge uses each label: for each label, multiply the two shares, then add.

## why I needed it

I cannot judge English yet, so the gold verdicts come from two labels (the design label and judge A, both from
Claude), and later Gemini is compared with them. A plain % can look good when one label is very common: if 90% of
rows were "wrong" and both judges always said "wrong", they would agree 90% of the time without thinking at all.
Kappa says how much of the agreement is real.

## how I used it here

The design label and judge A on the 50 gold rows (2026-12-07):

```text
design:  14 correct,  9 partial, 27 wrong
judge A: 14 correct,  4 partial, 32 wrong

observed agreement = 43 / 50 = 0.86
by luck = (14/50 * 14/50) + (9/50 * 4/50) + (27/50 * 32/50) = 0.078 + 0.014 + 0.346 = 0.438
kappa   = (0.86 - 0.438) / (1 - 0.438) = 0.75
```

With "partial counted as wrong" (only 2 labels), they agree on 48 of 50 (96%), kappa 0.90. So almost all the
disagreement is **partial vs wrong**: the two labels used different ideas of "partial", not different English.
`docs/review/gold_disagreements_2026-12-07.md` lists the 7 rows.

In the code, `evaluation.compare_two_graders()` returns both numbers, and `run_judges compare` prints them for
every pair of judges.

A rough guide (Landis and Koch, often quoted): 0.61–0.80 is "substantial", above 0.80 "almost perfect". It is only a
guide: what matters here is the rule that a row stays in the gold file only when the labels agree.

## mistakes I made and how I fixed them

- Two labels from the same model family can agree for the wrong reason (the same blind spot). Kappa cannot see
  that: it measures agreement, not truth. That is why judge B (another family, Groq) is still in the plan.

## links

- Cohen's kappa: https://en.wikipedia.org/wiki/Cohen%27s_kappa
