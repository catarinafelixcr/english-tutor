# 021 - None and NaN in pandas

- **Date:** 2026-12-20
- **Step of the plan:** Step 8 (a "later" chart: before and after a lesson)
- **Files where I used it:** `tutor/stats.py`, `tutor/progress_charts.py`, `tests/test_stats.py`

## what it is

In plain Python, a missing value is `None`. pandas has its own missing value for numbers: `NaN` ("not a number").
When I put `None` in a column of numbers, pandas changes it to `NaN` without telling me. `NaN` is a float, it is not
`None`, and it is not even equal to itself (`NaN == NaN` is False).

## why I needed it

The chart "before and after a lesson" shows my accuracy before and after I opened a lesson. A skill with no answers
before the lesson has no "before" number. `before_and_after_lessons()` writes `None` for it, and the chart checked
`if before_accuracy is not None:` to skip the dot. But in the DataFrame the `None` had become `NaN`, so the check was
True, and the chart tried to write the percent of `NaN`: it would have crashed on the Progress page.

## how I used it here

The test that found it:

```python
lesson_table = stats.before_and_after_lessons(answers, lesson_events)
assert lesson_table.iloc[0]["before_accuracy"] is None     # failed: np.float64(nan) is None
assert pd.isna(lesson_table.iloc[0]["before_accuracy"])    # passes
```

The fix in `tutor/progress_charts.py`: one helper that accepts both kinds of "missing".

```python
def has_accuracy(accuracy):
    # The table holds NaN (not None) for a side with no answers.
    return accuracy is not None and not pd.isna(accuracy)
```

`pd.isna()` is True for `None`, `NaN` and `NaT` (a missing date), so it is the safe check for any value that comes out
of a DataFrame.

## mistakes I made and how I fixed them

- I wrote `None` into a row dict, built a DataFrame from the rows, and then checked `is not None` on a value read back
  from the DataFrame (`to_dict("records")` keeps the `NaN`). Fixed with `pd.isna()`.
- Rule for later: when a value comes out of pandas, check "missing" with `pd.isna(value)`, never with `is None` and never
  with `== None`.

## links

- pandas user guide, "Working with missing data": https://pandas.pydata.org/docs/user_guide/missing_data.html
