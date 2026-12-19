"""The small parts of Review that the Practice, Listening and Translate pages draw in review mode (Step 7).

A review runs on the page of its exercise, with the same screen and grading. The page keeps the id of the review in its
memory (memory_key: "practice_review_id", "listening_review_id" or "translate_review_id"); None = normal practice.
Review opens the next one.
"""

import streamlit as st

from tutor import db, srs

REVIEW_PAGE = "pages/review.py"


def draw_review_header(memory_key, forget_the_exercise):
    # In place of the choices: where I am, and the way out.
    srs.refresh_reviews(db.DEFAULT_DATABASE_PATH)
    due_count = len(srs.get_due_exercise_ids(db.DEFAULT_DATABASE_PATH))
    text_column, later_column, stop_column = st.columns([4, 1, 1])
    text_column.markdown("**Review** · " + srs.make_due_text(due_count))

    # Not for a review that is already answered: its "Next" button does the same.
    exercise_result = st.session_state.get(memory_key.replace("_review_id", "_result"))

    if exercise_result is None and later_column.button("Later", key=memory_key + "_later"):
        leave_for_later(memory_key, forget_the_exercise)

    if stop_column.button("Stop", key=memory_key + "_stop"):
        forget_the_exercise()
        stop_the_reviews(memory_key)
        st.switch_page(REVIEW_PAGE)


def draw_moved_line(review_id):
    # After the answer: when this sentence comes back.
    if review_id is None:
        return

    srs.refresh_reviews(db.DEFAULT_DATABASE_PATH)
    st.caption(srs.make_moved_text(review_id, db.DEFAULT_DATABASE_PATH))


def leave_for_later(memory_key, forget_the_exercise):
    # Nothing is saved: the sentence stays due. It only waits until the other reviews of this visit are done, so one
    # sentence the busy AI cannot check never blocks the others.
    later_ids = st.session_state.get("review_later_ids", [])
    st.session_state.review_later_ids = later_ids + [st.session_state[memory_key]]
    forget_the_exercise()
    go_to_the_next_review(memory_key)


def stop_the_reviews(memory_key):
    st.session_state[memory_key] = None


def go_to_the_next_review(memory_key):
    # In review mode, back to the Review page, which opens the next one at once. In normal practice: nothing.
    if st.session_state[memory_key] is None:
        return

    stop_the_reviews(memory_key)
    st.session_state.review_continue = True
    st.switch_page(REVIEW_PAGE)
