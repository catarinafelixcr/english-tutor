"""My starting choices (Step 10): the level and the language of the rule cards, saved in the settings table.

They are only where a new visit starts: a choice made on a page still wins until I leave the app.
"""

from tutor import db, prompts, skills

EXPLANATION_LANGUAGES = ["English", "Portuguese"]

LEVEL_KEY = "starting_level"
LANGUAGE_KEY = "explanation_language"


def get_starting_level(database_path=db.DEFAULT_DATABASE_PATH):
    saved_level = db.get_setting(LEVEL_KEY, skills.VALID_LEVELS[0], database_path)

    # An old or damaged value must never stop the app.
    if saved_level not in skills.VALID_LEVELS:
        return skills.VALID_LEVELS[0]

    return saved_level


def get_explanation_language(database_path=db.DEFAULT_DATABASE_PATH):
    saved_language = db.get_setting(LANGUAGE_KEY, prompts.DEFAULT_EXPLANATION_LANGUAGE, database_path)

    if saved_language not in EXPLANATION_LANGUAGES:
        return prompts.DEFAULT_EXPLANATION_LANGUAGE

    return saved_language


def save_starting_choices(level, language, database_path=db.DEFAULT_DATABASE_PATH):
    if level not in skills.VALID_LEVELS:
        raise ValueError("unknown level: " + str(level))

    if language not in EXPLANATION_LANGUAGES:
        raise ValueError("unknown language: " + str(language))

    db.save_setting(LEVEL_KEY, level, database_path)
    db.save_setting(LANGUAGE_KEY, language, database_path)


def is_check_on(skill_id, database_path=db.DEFAULT_DATABASE_PATH):
    # The spelling and capitalization switches (db.SLIP_CHECK_KEYS). Default: on.
    return skill_id not in db.get_switched_off_skill_ids(database_path)


def save_check(skill_id, is_on, database_path=db.DEFAULT_DATABASE_PATH):
    if skill_id not in db.SLIP_CHECK_KEYS:
        raise ValueError("no switch for this skill: " + str(skill_id))

    value = "off"

    if is_on:
        value = "on"

    db.save_setting(db.SLIP_CHECK_KEYS[skill_id], value, database_path)
