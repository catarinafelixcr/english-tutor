"""English Tutor: the main file. It sets the browser tab and builds the menu on the left."""

from datetime import datetime, timezone

import streamlit as st

from tutor import app_settings, backup, daily, db, llm, srs, style

st.set_page_config("English Tutor", ":material/school:")


# Streamlit runs this file again after every click. @st.cache_resource runs the function only ONCE per app start,
# so the database is created (or upgraded) once, not on every click. init_db() is safe to run many times anyway.
# The path is written explicitly and is the cache key: the test copy (scripts/run_test_app.py) is prepared on its own.
@st.cache_resource
def prepare_database(database_path_text):
    db.init_db(database_path_text)

    return True


prepare_database(str(db.DEFAULT_DATABASE_PATH))


# My starting level and card language (Settings). Only when this visit has no choice yet: a choice on a page wins.
if "practice_level" not in st.session_state:
    last_level = st.session_state.get("practice_last_choices", {}).get("practice_level")
    st.session_state.practice_level = last_level or app_settings.get_starting_level(db.DEFAULT_DATABASE_PATH)

if "chosen_explanation_language" not in st.session_state:
    st.session_state.chosen_explanation_language = app_settings.get_explanation_language(db.DEFAULT_DATABASE_PATH)


# A browser test runs on a copy (scripts/run_test_app.py). It must be impossible to miss: a banner on every page.
using_test_database = db.is_test_database()

# Orange = attention about the app itself (docs/DESIGN.md, section 4); red keeps only "the wrong form".
if using_test_database:
    with st.container(border=True):
        st.markdown(":orange[:material/science: **TEST DATABASE**] " + style.attention(
            "(" + db.DEFAULT_DATABASE_PATH.name + "): these answers are not in your real data."))

    st.sidebar.markdown(":orange[**:material/science: TEST**]")


# Automatic backup of the database (tutor/backup.py). The day text is the cache key, so this runs at most once
# per day while the app stays open; the files in the backup folder also stop a second copy after a restart.
# It never raises: a missing folder or a failed copy is only a small note in the menu, never an error page.
@st.cache_resource
def make_daily_backup(day_text):
    backup_folder = backup.read_backup_folder()

    return backup.run_automatic_backup(db.DEFAULT_DATABASE_PATH, backup_folder)


# No backup of the test copy: the backup folder keeps only the last 10 copies, so test copies would push out the
# real ones.
if not using_test_database:
    today_text = backup.to_local_day(datetime.now(timezone.utc)).isoformat()
    backup_status, backup_message = make_daily_backup(today_text)

    if backup_status in ["not_set", "failed"]:
        st.sidebar.caption(style.attention(backup_message))


# one st.Page per section. "title" and "icon" must be written by name: st.Page does not accept them by position
home_page = st.Page("pages/home.py", title="Home", icon=":material/home:", default=True)

learn_page = st.Page("pages/learn.py", title="Learn", icon=":material/menu_book:")
practice_page = st.Page("pages/practice.py", title="Practice", icon=":material/edit_note:")
writing_page = st.Page("pages/writing.py", title="Writing", icon=":material/draw:")
listening_page = st.Page("pages/listening.py", title="Listening", icon=":material/headphones:")
translate_page = st.Page("pages/translate.py", title="Translate", icon=":material/translate:")
speaking_page = st.Page("pages/speaking.py", title="Speaking", icon=":material/mic:")

# The number of reviews due, next to the menu item (Step 7). url_path keeps the address the same.
# The schedule is computed again on every run (about 0.03 seconds), so the number is right just after an answer too.
srs.refresh_reviews(db.DEFAULT_DATABASE_PATH)
review_count = len(srs.get_due_exercise_ids(db.DEFAULT_DATABASE_PATH))
review_title = "Review"

if review_count > 0:
    review_title = "Review (" + str(review_count) + ")"

review_page = st.Page("pages/review.py", title=review_title, icon=":material/replay:", url_path="review")
progress_page = st.Page("pages/progress.py", title="Progress", icon=":material/monitoring:")
settings_page = st.Page("pages/settings.py", title="Settings", icon=":material/settings:")


# the menu is split into three groups: each key of the dictionary is a group title
menu_sections = {
    "Today": [home_page],
    "Study": [learn_page, practice_page, writing_page, listening_page, translate_page, speaking_page],
    "Track": [review_page, progress_page],
    "App": [settings_page],
}

# The AI requests of today against the REAL stop point (the limit minus the margin), Step 3 Part 4. Hidden when .env
# has no model or no limit. A quiet grey line with no icon (docs/DESIGN.md, section 9); orange near the stop point.
ai_usage_text = daily.make_ai_usage_text(llm.describe_usage_today())

if ai_usage_text is not None:
    usage_text, near_the_limit = ai_usage_text

    if near_the_limit:
        st.sidebar.caption(style.attention(usage_text))
    else:
        st.sidebar.caption(usage_text)

selected_page = st.navigation(menu_sections)
selected_page.run()
