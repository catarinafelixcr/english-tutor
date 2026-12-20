"""Settings (Step 10): my starting choices, the level test, the voice and a copy of the database. It only draws."""

import streamlit as st

from tutor import app_settings, audio, backup, daily, db, exercises, level_test, practice_view, skills, style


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
        spelling_on = st.toggle("Save spelling slips", key="settings_check_spelling",
                                value=app_settings.is_check_on("spelling", db.DEFAULT_DATABASE_PATH),
                                help="Off: a small spelling slip is still shown, but not saved as a mistake "
                                     "(for example when you type fast on a phone).")
        capitalization_on = st.toggle("Save capital letter slips", key="settings_check_capitalization",
                                      value=app_settings.is_check_on("capitalization", db.DEFAULT_DATABASE_PATH),
                                      help="Off: monday for Monday is still shown, but not saved as a mistake.")
        save_clicked = st.form_submit_button("Save", type="primary", key="settings_save")

    if not save_clicked:
        return

    app_settings.save_starting_choices(level, language, db.DEFAULT_DATABASE_PATH)
    daily.save_daily_goal(int(goal), db.DEFAULT_DATABASE_PATH)
    audio.save_voice(voice, db.DEFAULT_DATABASE_PATH)
    app_settings.save_check("spelling", spelling_on, db.DEFAULT_DATABASE_PATH)
    app_settings.save_check("capitalization", capitalization_on, db.DEFAULT_DATABASE_PATH)

    # This visit follows the new choices at once.
    st.session_state.practice_level = level
    st.session_state.chosen_explanation_language = language
    st.caption("Saved.")


def draw_backup():
    st.subheader("Copy of my data")

    if st.session_state.get("restore_message", "") != "":
        st.caption(st.session_state.restore_message)
    backup_folder = backup.read_backup_folder()

    if backup_folder is None:
        st.markdown(style.attention("No backup folder yet: write BACKUP_FOLDER in the file .env."))
        return

    copies = backup.list_backups(backup_folder)
    st.caption("The app makes one copy a day. Copies in the folder: " + str(len(copies)) + ".")
    draw_restore(copies)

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


def make_copy_label(copy_path):
    copy_moment = backup.read_backup_time(copy_path.name).astimezone(backup.LOCAL_TIME_ZONE)

    return copy_moment.strftime("%d %b %Y, %H:%M")


def draw_restore(copies):
    # In the test database too: there it puts a real copy into the test copy, which is a safe way to try it.
    if len(copies) == 0:
        return

    newest_first = list(reversed(copies))

    with st.expander("Put an old copy back"):
        st.caption("Your data as it is now is saved first in data/backups, so nothing is lost. "
                   "Answers given after the copy was made are not in it.")
        chosen_copy = st.selectbox("Copy", newest_first, format_func=make_copy_label, key="settings_restore_copy")
        understood = st.checkbox("I understand: the app goes back to the day of this copy",
                                 key="settings_restore_understood")
        restore_clicked = st.button("Put this copy back", disabled=not understood, key="settings_restore")

        if not restore_clicked:
            return

        try:
            safety_path = backup.restore_database(chosen_copy, db.DEFAULT_DATABASE_PATH, db.SCHEMA_VERSION)
            db.init_db(db.DEFAULT_DATABASE_PATH)
        except (backup.BackupError, OSError) as error:
            st.markdown(style.attention("The copy was not put back: " + str(error)))
            return

        # Pages remember exercises of the old data: start this visit fresh.
        st.session_state.clear()
        st.session_state.restore_message = "Done. Your data before it: " + str(safety_path)
        st.rerun()


# ---------- the level test ----------

def start_level(level):
    sentences = level_test.choose_sentences(level, db.DEFAULT_DATABASE_PATH)
    submission_ids = []

    for sentence in sentences:
        submission_ids.append(db.new_submission_id())

    st.session_state.level_test = {"level": level, "sentences": sentences, "submission_ids": submission_ids}


def finish_test(level):
    app_settings.save_starting_choices(level, app_settings.get_explanation_language(db.DEFAULT_DATABASE_PATH),
                                       db.DEFAULT_DATABASE_PATH)
    st.session_state.practice_level = level
    st.session_state.level_test_result = level_test.make_result_text(level, st.session_state.level_test_counts)
    st.session_state.level_test = None
    # The Level box above keeps its old value in the memory: forget it, so it shows the new level.
    st.session_state.pop("settings_level", None)


def check_the_level(my_answers):
    running_test = st.session_state.level_test
    level = running_test["level"]
    right_count = level_test.check_level(running_test["sentences"], my_answers, running_test["submission_ids"],
                                         db.DEFAULT_DATABASE_PATH)
    st.session_state.level_test_counts[level] = right_count
    next_level = level_test.get_next_level(level)

    if level_test.passes(right_count, len(running_test["sentences"])) and next_level is not None:
        start_level(next_level)
    else:
        finish_test(level)


def draw_level_test_start():
    st.subheader("Find my level")

    if st.session_state.get("level_test_result", "") != "":
        st.markdown(st.session_state.level_test_result)

    st.caption("5 to 20 sentences, about 5 to 10 minutes. It sets the level above and does not change your scores.")

    if st.button("Start the test", key="settings_start_test"):
        st.session_state.level_test_counts = {}
        start_level(skills.VALID_LEVELS[0])
        st.rerun()


def draw_running_test():
    running_test = st.session_state.level_test
    st.subheader("Find my level · " + running_test["level"])
    st.caption("Write the missing words. Leave the box empty when you do not know. The answers are not shown.")
    my_answers = []

    # The keys change with each level, so the boxes start empty.
    with st.form("level_test_" + running_test["level"], border=False):
        for (exercise_id, exercise), submission_id in zip(running_test["sentences"], running_test["submission_ids"],
                                                          strict=True):
            st.markdown(practice_view.make_sentence_markdown(exercise))
            my_answers.append(st.text_input(exercises.choose_gap_instruction(exercise), autocomplete="off",
                                            key="level_test_" + submission_id))

        next_clicked = st.form_submit_button("Next", type="primary", key="level_test_next")

    if next_clicked:
        check_the_level(my_answers)
        st.rerun()

    if st.button("Stop the test", type="tertiary", key="level_test_stop"):
        st.session_state.level_test = None
        st.rerun()


# ---------- the page ----------

st.title("Settings")

# One main thing per screen: during the test, only the test.
if st.session_state.get("level_test") is not None:
    draw_running_test()
else:
    draw_choices_form()
    draw_level_test_start()
    draw_backup()
