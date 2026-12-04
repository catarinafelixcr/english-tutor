# 017 - Moving between pages with st.switch_page, and sharing session_state

- **Date:** 2026-12-04
- **Step of the plan:** Step 3 (Parts 2, 3 and 4)
- **Files where I used it:** `pages/practice.py`, `pages/learn.py`, `pages/home.py`, `tests/test_lessons.py`

## what it is

`st.switch_page("pages/learn.py")` opens another page of the app from code, like a click in the menu. It stops the current page at once (no line after it runs).

`st.session_state` is ONE memory for the whole browser tab, shared by every page. So a page can leave a message for the next one: it writes a key, then switches page, and the other page reads the key. (Note 012 explains session_state on one page.)

## why I needed it

Three buttons must open another page WITH a choice already made:

- Practice → "Study it now" must open Learn on the weak skill, not on the list.
- Learn → "Practise 5 sentences" must open Practice in lesson mode, on that skill.
- Home → "Study now" and "Practise 5 sentences" do the same from Home.

A link cannot carry this choice; the shared memory can.

## how I used it here

**1. Write the key, then switch.** In `pages/home.py`:

```python
def open_lesson(skill_id):
    st.session_state.learn_skill_id = skill_id
    st.switch_page("pages/learn.py")
```

`pages/learn.py` reads it at the top: no skill → the list; a skill → the lesson.

```python
chosen_skill_id = st.session_state.get("learn_skill_id")

if chosen_skill_id is None or skills.get_skill(chosen_skill_id) is None:
    draw_skill_list()
else:
    draw_lesson(chosen_skill_id)
```

`.get()` and not `st.session_state.learn_skill_id`: when I open Learn from the menu, the key does not exist yet.

**2. A whole small dict as the message.** "Practise 5 sentences" writes `st.session_state.practice_lesson = {"skill_id": "to_be", "finished": 0, "filters_applied": False}`. Practice reads it to choose the skill, count the sentences and show "Lesson: sentence 2 of 5".

**3. The trap: a widget's value is NOT shared.** The language radio on Learn has `key="learn_explanation_language"`. Streamlit deletes the value of a widget when its page is not on screen, so Practice could not read it. The fix: copy the choice to a plain key (not a widget key) when it changes:

```python
def remember_language():
    st.session_state.chosen_explanation_language = st.session_state.learn_explanation_language

st.radio("Explanation language", EXPLANATION_LANGUAGES, key="learn_explanation_language",
         on_change=remember_language, index=EXPLANATION_LANGUAGES.index(saved_language))
```

Plain keys survive on every page; Practice reads `chosen_explanation_language`.

**4. A widget value set from code must be set BEFORE the widget is drawn.** The lesson sets the Practice skill selector (`st.session_state.practice_skill_id = "to_be"`) in `apply_lesson_filters()`, called before `st.selectbox(...)`. After the selectbox is on the page, Streamlit refuses the change. `filters_applied` makes it happen only once, so I can still change the skill myself (which ends the lesson).

**5. In the tests**, AppTest opens ONE page file, so I put the message in the memory before the first run, as the other page would:

```python
page = AppTest.from_file(PAGE_PATH, default_timeout=15)
page.session_state["practice_lesson"] = lessons.start_lesson("to_be")
page.run()
```

## mistakes I made and how I fixed them

- The language radio's value disappeared on Practice → copied to a plain key with `on_change` (point 3).
- `AppTest.from_file("pages/learn.py")` failed: a relative path is read from the TEST file's folder (`tests/pages/learn.py`). Fixed with a full path built from the project folder.

## links

- https://docs.streamlit.io/develop/api-reference/navigation/st.switch_page
- https://docs.streamlit.io/develop/concepts/multipage-apps/widgets (why widget values are deleted between pages)
