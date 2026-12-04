# 016 - Measuring an AI filter like a classifier

- **Date:** 2026-12-04
- **Step of the plan:** Step 2
- **Files where I used it:** `tutor/blind_solve.py` (`summarize_classifier()`), `scripts/blind_solve_all_experiment.py`, `eval/experiments/blind_solve_all_2026-12-04.csv`

## what it is

A filter that drops bad exercises is a classifier: for each exercise it says "drop" or "keep". To know if it is good, we compare its decisions with labels we trust (here: exercises checked by hand, "bad" or "good"), and count the 4 cases of a confusion matrix: bad and dropped, bad and kept, good and dropped, good and kept.

From those 4 counts come the numbers that matter:

- **recall** ("caught"): of the bad exercises, the share the filter drops.
- **false drops**: of the good exercises, the share the filter drops by mistake.
- **precision**: of the dropped exercises, the share that were really bad.
- **bad rate after**: of the exercises the filter keeps, the share that are still bad. This is what I see in Practice.
- **F1**: one number that balances precision and recall (2 × P × R / (P + R)).

## why I needed it

The blind solver (an AI that answers the new exercises without seeing the answers) should drop ambiguous sentences. There were two versions: "give your ONE best answer" and "give EVERY natural answer". To choose one, I needed numbers, not impressions.

## how I used it here

Both versions ran on the same 119 exercises with my hand labels (27 bad). Only the skills that matter now (105 exercises, 13 bad):

```text
version                 caught       good dropped   precision   bad rate after (before 12%)
one best answer          2 of 13     6 of 92 (7%)     25%          11%
every natural answer     9 of 13    17 of 92 (18%)    35%           5%
```

The trade-off: a filter that catches more bad sentences also drops more good ones. To choose, I compared the COSTS. A dropped good sentence costs about one fifth of a request. A bad sentence that reaches me teaches wrong English. So I prefer more recall, even with more false drops: the "every natural answer" version is now in every new batch.

The code that counts the 4 cases (one row per exercise, a True/False column = the filter's decision):

```python
counts = blind_solve.count_confusion(results, "rule_all")
summary = blind_solve.summarize_classifier(results, "rule_all")   # caught, false_drops, precision, bad_rate_after
```

## mistakes I made and how I fixed them

- **The labels can be wrong too.** Some "false drops" were really ambiguous sentences that the hand check had missed ("The guide ___ (show) the paintings": "showed" also fits). With those labels corrected, the precision went from 50% to 76%. A low precision can mean a bad filter OR bad labels: read the disagreements one by one before trusting the number.
- **Compare on the same rows.** The comparison is fair only when both versions see the same exercises with the same labels (`read_both_versions()` keeps only the exercises both versions solved).
- **Small samples move a lot.** 27 bad exercises: "63% caught" could really be anything from about 45% to 80%. A small difference between two versions means nothing.
- **Look at the groups behind the number.** On all 119 exercises, the first version looked better (precision 65%), but almost all its catches were 3 broken skills that are now handled another way. On the skills that matter, the second version won.

## links

- Confusion matrix, precision and recall: https://en.wikipedia.org/wiki/Precision_and_recall
- `docs/review/2026-12-04-session.md`, Task 3 (all the tables)
