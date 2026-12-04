# 018 - A weighted random choice (the any-skill mix)

- **Date:** 2026-12-04
- **Step of the plan:** Step 3 (Part 4)
- **Files where I used it:** `tutor/exercises.py`, `tests/test_any_skill_mix.py`

## what it is

A normal random choice gives each option the same chance. A **weighted** random choice gives each option its own share: here weak 60%, learning 30%, other 10%.

The idea: put the shares one after the other on a line from 0 to 1, draw a random point on the line, and see in which piece it falls.

```text
0 ------------ 0.6 ------ 0.9 -- 1.0
     weak         learning   other
random 0.42 → weak · random 0.75 → learning · random 0.95 → other
```

## why I needed it

My rule for "Any skill": about 60% of the sentences on weak skills, 30% on learning skills, 10% on new or strong ones. A tutor spends most of the time on what I do not know yet, but not all of it.

## how I used it here

**1. Add the weights one by one, and stop at the first piece that passes the random point** (`choose_mix_group()`):

```python
random_point = random.random() * total_weight
cumulative_weight = 0.0

for group, weight in available_groups:
    cumulative_weight = cumulative_weight + weight

    if random_point < cumulative_weight:
        return group
```

`cumulative_weight` is 0.6 after weak, 0.9 after learning, 1.0 after other: the ends of the pieces of the line.

**2. An empty group gives its share to the others.** At the start I have no weak skill. If "weak" kept its 60%, 6 times in 10 there would be nothing to choose. So only the groups with skills go on the line, and the line is as long as their weights together (`total_weight`):

```text
no weak skill:  0 ---------- 0.3 -- 0.4      (learning 0.3, other 0.1)
random 0.5 × 0.4 = 0.2 → learning   →   learning gets 75%, other 25%
```

Multiplying `random.random()` (0 to 1) by `total_weight` stretches the random point over the shorter line.

**3. Two steps: first the group, then a skill inside it.** If the choice were by skill, a group with many skills (all the "new" ones at the start) would win often, whatever the weights.

**4. Testing something random:** a test cannot wait for "about 60%". Instead it replaces `random.random` with a fixed value and checks the piece:

```python
monkeypatch.setattr(exercises.random, "random", lambda: 0.61)
assert exercises.choose_mix_group({"weak": ["to_be"], "learning": ["past_simple"], "other": ["present_simple"]}) == "learning"
```

The values next to the borders (0.59 and 0.61, 0.89) are the important ones: they catch a `<` written as `<=`, or a weight in the wrong order.

## mistakes I made and how I fixed them

- None in the formula. But the first version of the mix could show an error when it chose a skill with no saved sentence while the AI was busy. Fixed with a fallback to the other saved sentences (Journal, 2026-12-04).

## links

- Python's ready-made version: `random.choices(options, weights=[0.6, 0.3, 0.1])`. I wrote the loop myself because I also need to drop the empty groups first, and to see the steps.
