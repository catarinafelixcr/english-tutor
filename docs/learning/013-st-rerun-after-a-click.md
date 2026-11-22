# 013 - st.rerun() after a click, and a value chosen once (the help ladder)

- **Date:** 2026-11-22
- **Step of the plan:** Step 2 (Part 3c)
- **Files where I used it:** `pages/practice.py`, `tutor/help_ladder.py`, `tests/test_practice_page.py`

## what it is

Note 012 explains the basics: Streamlit runs the whole page again after every click, and `st.session_state` is the
memory that survives. This note is about two patterns on top of that:

1. **`st.rerun()` right after changing the memory**, so everything ABOVE the button is drawn again with the new value.
2. **A random value chosen once and kept in the memory**, so it does not change at every rerun.

> Update, same day: the options step was removed after my browser test (2 options gave the answer away), so the
> code of pattern 2 is no longer in `pages/practice.py` (it is in commit `83cd521`). The pattern is still the right
> one for any value that must not change at each rerun.

## why I needed it

The help ladder has one button whose label names the NEXT step: "More help: the hint", then "More help: what rule is
this?"... Streamlit draws the page from top to bottom, and `st.button()` returns `True` in the run AFTER the click.
In that run, the button's label is already on the screen when my code learns about the click. Without a rerun, I
would see the OLD label ("the hint") after the hint was already shown.

The 2 options of step 4 (the right answer and the trap) come in a random order. If the page shuffled them at each
run, the buttons would swap places every time I typed in the box or clicked anything.

## how I used it here

**1. The memory holds the level, not "which button was clicked".** One number, `practice_help_level` (1 to 5), says
everything the page needs. The page asks `tutor/help_ladder.py` for the next step and for the steps I reached:

```python
next_help_step = help_ladder.get_next_help_step(exercise, st.session_state.practice_help_level)

for help_step in help_ladder.get_steps_reached(exercise, st.session_state.practice_help_level):
    draw_help_step(help_step, exercise)
```

The page stays thin: which steps exist (no hint → no step 2, no confirmed trap → no step 4) is decided in
`tutor/help_ladder.py`, which has its own tests with no Streamlit at all.

**2. Change the memory, then `st.rerun()`:**

```python
def go_up_one_help_step(next_help_step):
    st.session_state.practice_help_level = next_help_step

    # The order of the options is chosen once, when step 4 opens.
    if next_help_step == help_ladder.OPTIONS:
        st.session_state.practice_answer_options = help_ladder.make_answer_options(st.session_state.practice_exercise)

    # Draws the page again, so the button shows the NEXT step and the new help appears.
    st.rerun()
```

`st.rerun()` stops this run at once (no line after it runs) and starts a new one. The new run reads the new level
from the memory, so the label and the help are right.

**3. Chosen once.** The shuffle happens only inside `go_up_one_help_step()`, the moment step 4 opens. Every later run
reads `practice_answer_options` from the memory. When I click "Next sentence", `forget_current_exercise()` puts it
back to `None` (and the level back to 1), so the next exercise starts with no help.

**4. Testing it with AppTest.** A click in the test also runs the page again, including the `st.rerun()`:

```python
page.button(key="practice_more_help").click().run()

assert page.button(key="practice_more_help").label == "More help: what rule is this?"
assert page.session_state["practice_answer_options"] == option_labels
```

## mistakes I made and how I fixed them

- **A random test can pass by luck.** To check that the right answer is not always the first option, the test
  calls `make_answer_options()` 30 times after `random.seed(7)`. The seed makes the result the same at every run, so
  the test never fails or passes by chance.
- **A memory key that is renamed must change everywhere.** `practice_hint_used` (True/False) became
  `practice_help_level` (1–5). The old page test clicked a button key that no longer existed (`practice_hint`); the
  test failed at once, which is good: the test found the rename.
- **A helper written twice.** I wrote a second `get_markdown_text()` in the page test; ruff found it (F811,
  "redefinition"). One helper is enough.

## links

- Note 012: reruns and session_state (the basics).
- Streamlit, `st.rerun`: https://docs.streamlit.io/develop/api-reference/execution-flow/st.rerun
- Streamlit, button behaviour: https://docs.streamlit.io/develop/concepts/design/buttons
