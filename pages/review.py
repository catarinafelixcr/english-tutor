"""Review (Step 7): the sentences I got wrong come back after 1, 3, 7, 14 and 30 days.

This page only says what is due and opens it: each review runs on the page of its exercise (Practice, Listening or
Translate), with the same screen and grading. The schedule lives in tutor/srs.py.
"""

import streamlit as st

from tutor import db, srs


def open_the_next_review(due_exercise_ids):
    exercise_id = due_exercise_ids[0]

    # A review opens on the page of its exercise: practice, listening or translate.
    section = db.get_exercise(exercise_id, db.DEFAULT_DATABASE_PATH).section
    st.session_state[section + "_review_id"] = exercise_id

    # The page may still have this same sentence with its old result (the app stayed open since yesterday): start fresh.
    if section + "_exercise_id" in st.session_state:
        st.session_state[section + "_exercise_id"] = None

    st.switch_page("pages/" + section + ".py")


st.title("Review")
srs.refresh_reviews(db.DEFAULT_DATABASE_PATH)
due_exercise_ids = srs.get_due_exercise_ids(db.DEFAULT_DATABASE_PATH)
continue_at_once = st.session_state.pop("review_continue", False)
later_ids = st.session_state.get("review_later_ids", [])
next_exercise_ids = [exercise_id for exercise_id in due_exercise_ids if exercise_id not in later_ids]

# When only the ones I left for later remain, the page stops here and I choose.
if len(next_exercise_ids) > 0 and continue_at_once:
    open_the_next_review(next_exercise_ids)

st.markdown("### " + srs.make_due_text(len(due_exercise_ids)))

if len(due_exercise_ids) > 0:
    if st.button("Start reviews", type="primary", key="review_start"):
        st.session_state.review_later_ids = []
        open_the_next_review(due_exercise_ids)
else:
    st.markdown(srs.make_next_review_text(db.get_next_due_date(db.DEFAULT_DATABASE_PATH)))

done_count = srs.count_reviews_done_today(db.DEFAULT_DATABASE_PATH)

if done_count > 0:
    st.caption("Reviews done today: " + str(done_count))

st.caption("A right answer comes back later each time: after 3, 7, 14 and 30 days. A wrong one starts again tomorrow.")
