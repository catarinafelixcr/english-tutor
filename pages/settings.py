"""Settings (Step 10): my starting choices, the daily goal, the voice and a copy of the database. It only draws."""

import streamlit as st

from tutor import app_settings, audio, backup, daily, db, skills, style


def draw_choices_form():
    # One form, one Save button: nothing changes until I press it.
    voices = list(audio.VOICE_LANGUAGE_CODES)
    languages = app_settings.EXPLANATION_LANGUAGES

    with st.form("settings_form", border=False):
        level = st.selectbox("Level", skills.VALID_LEVELS, key="settings_level",
                             index=skills.VALID_LEVELS.index(app_settings.get_starting_level(db.DEFAULT_DATABASE_PATH)),
                             help="Where every section starts. You can still change it on each page.")
        goal = st.number_input("Daily goal (answers)", min_value=daily.MINIMUM_DAILY_GOAL,
                               max_value=daily.MAXIMUM_DAILY_GOAL, value=daily.get_daily_goal(db.DEFAULT_DATABASE_PATH),
                               step=1, key="settings_goal")
        language = st.radio("Language of the rule cards", languages, horizontal=True, key="settings_language",
                            index=languages.index(app_settings.get_explanation_language(db.DEFAULT_DATABASE_PATH)))
        voice = st.radio("Voice of the Listen buttons", voices, horizontal=True, key="settings_voice",
                         index=voices.index(audio.get_voice(db.DEFAULT_DATABASE_PATH)))
        save_clicked = st.form_submit_button("Save", type="primary", key="settings_save")

    if not save_clicked:
        return

    app_settings.save_starting_choices(level, language, db.DEFAULT_DATABASE_PATH)
    daily.save_daily_goal(int(goal), db.DEFAULT_DATABASE_PATH)
    audio.save_voice(voice, db.DEFAULT_DATABASE_PATH)

    # This visit follows the new choices at once.
    st.session_state.practice_level = level
    st.session_state.chosen_explanation_language = language
    st.caption("Saved.")


def draw_backup():
    st.subheader("Copy of my data")
    backup_folder = backup.read_backup_folder()

    if backup_folder is None:
        st.markdown(style.attention("No backup folder yet: write BACKUP_FOLDER in the file .env."))
        return

    copies = backup.list_backups(backup_folder)
    st.caption("The app makes one copy a day. Copies in the folder: " + str(len(copies)) + ".")

    # The folder keeps only the last copies, so a copy of test data would push out a real one.
    if db.is_test_database():
        st.caption("This is the test database, so no copy is made here.")
        return

    if not st.button("Make a copy now", key="settings_backup"):
        return

    try:
        backup_path, removed_paths = backup.back_up_database(db.DEFAULT_DATABASE_PATH, backup_folder)
    except (backup.BackupError, OSError) as error:
        st.markdown(style.attention("The copy failed: " + str(error)))
        return

    st.caption("Saved: " + backup_path.name)


st.title("Settings")
draw_choices_form()
draw_backup()
