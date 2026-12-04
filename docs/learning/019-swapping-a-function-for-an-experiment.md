# 019 - Swapping a function for one experiment (without changing the real code)

- **Date:** 2026-12-04
- **Step of the plan:** Step 2 (experiments B and "time words"), Step 3b
- **Files where I used it:** `scripts/arm_experiment.py`, `scripts/cards_experiment.py`, `scripts/time_words_experiment.py`, `tests/test_arm_experiment.py`

## what it is

In Python, a function inside a module is just a name that points to a function object. A script can make that name
point to ANOTHER function for a while, and then put the original back. Every code that calls `module.function(...)`
in that time uses the new one. Tests call this "monkeypatching"; pytest's `monkeypatch` fixture does the same thing.

## why I needed it

I wanted to test a different creation prompt (the rule card, then the time-word rule) with the REAL creation code:
the same checks, the same blind solver, the same saving. But my rule says an experiment never changes the real
prompt in `tutor/prompts.py`. So the experiment script swaps only the prompt builder, only during one batch.

## how I used it here

`tutor/exercises.py` calls `prompts.build_gap_exercise_batch_prompt(...)`. The experiment keeps the real function,
puts its own one in its place for one batch, and always puts the real one back:

```python
real_build_prompt = prompts.build_gap_exercise_batch_prompt   # keep the original

if builder is not None:
    prompts.build_gap_exercise_batch_prompt = builder          # the experiment arm

try:
    saved_exercises = exercises.create_gap_exercises(skill_id, level, topic, database_path)
finally:
    prompts.build_gap_exercise_batch_prompt = real_build_prompt   # always back, even after an error
```

The new builder calls the REAL builder first, then adds its block and a different version label
(`gap_exercise_batch@23a676+time_words_a`), so its exercises are never counted as the real prompt's.

A test checks that after the import nothing was left swapped:

```python
assert prompts.build_gap_exercise_batch_prompt is arm_experiment.real_build_prompt
```

## mistakes I made and how I fixed them

- Without `finally`, an AI error in the middle of a batch would leave the experiment's prompt in place for the
  next "plain" batch, and the two arms would be mixed. `try / finally` puts the real function back in every case.
- It works only because `exercises.py` writes `prompts.build_gap_exercise_batch_prompt(...)` (it looks the name up
  in the module at each call). With `from tutor.prompts import build_gap_exercise_batch_prompt`, exercises.py would
  keep its own copy of the old name, and the swap would change nothing.

## links

- pytest monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
