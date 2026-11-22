# 014 - Linking the tries of one exercise (a self-referencing id)

- **Date:** 2026-11-22
- **Step of the plan:** Step 2 (Part 3d, "try again" mode)
- **Files where I used it:** `tutor/db.py`, `tutor/schemas.py`, `tutor/grading.py`, `pages/practice.py`

## what it is

A way to group several rows that belong together. Each row keeps its own id, and one extra column holds the id
of the FIRST row of the group. The first row points to itself, so one query always finds the whole group.

## why I needed it

In "try again" mode, I can answer the same exercise up to 3 times. I wanted:

- every try saved (to see later how often I get it right on the second try);
- only the first try counted for mastery;
- the old protection kept: one submission is never saved twice (a double click, a rerun while the AI grades).

If all 3 tries used the SAME submission_id, the protection would refuse try 2 ("already saved"). So each try gets
its own submission_id, and a new column links them.

## how I used it here

Two columns in `attempts` (database version 5):

| submission_id | try_number | first_submission_id | your_answer | verdict |
| --- | --- | --- | --- | --- |
| a1 | 1 | a1 | is | wrong |
| b2 | 2 | a1 | are | wrong |
| c3 | 3 | a1 | am | correct |

- Try 1 points to itself (`a1 → a1`). `db.make_attempt_values()` does it: `attempt.first_submission_id or
  attempt.submission_id`.
- All tries of one exercise: one query, the same for one try or three.

```sql
SELECT try_number, your_answer, verdict FROM attempts
WHERE first_submission_id = 'a1' AND source = 'targeted'
ORDER BY try_number
```

- Mastery (Step 3) will read only `WHERE try_number = 1`.
- A pandas idea for Step 8, "right at the second try": keep the targeted rows, group by `first_submission_id`, and look
  at the verdict of try 2.
- The migration gave every old row `try_number = 1` and its own id:
  `UPDATE attempts SET first_submission_id = submission_id WHERE first_submission_id IS NULL`.
- `Attempt` (Pydantic) refuses a wrong link: try 2 with no `first_submission_id`, try 2 with the SAME submission_id as
  try 1, or a try 4.

## mistakes I made and how I fixed them

- A page test with 3 wrong tries used 4 AI requests, not 3. The fake grade quoted "I is" for my answer "are", so the
  quote check asked the AI again. The fix was in the test (one grade per try), and the lesson is real: in daily use, a
  quote retry can add one request per try.

## links

- [SQLite ALTER TABLE ADD COLUMN](https://www.sqlite.org/lang_altertable.html)
- Learning note 009 (database migrations) and 010 (transactions)
