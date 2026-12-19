"""The weekly report (Step 8): the code gives the AI this week's numbers, the AI writes 5 lines.

Saved in the settings table, so opening the page again costs no request. A number in the report that is not in the facts
means the AI invented it: the report is refused (one retry).
"""

import json
import re

from tutor import db, llm, prompts, schemas

SETTING_KEY = "weekly_report"
NUMBER_PATTERN = re.compile(r"\d+")
# "5 sentences", "3 lessons": small numbers belong to the plan, not to the facts.
LARGEST_FREE_NUMBER = 20


def find_invented_number(report, fact_lines):
    facts_text = " ".join(fact_lines)
    known_numbers = NUMBER_PATTERN.findall(facts_text)

    for sentence in [report.improved, report.still_weak] + report.plan:
        for number in NUMBER_PATTERN.findall(sentence):
            if number not in known_numbers and int(number) > LARGEST_FREE_NUMBER:
                return number

    return None


def create_report(fact_lines, today, database_path=db.DEFAULT_DATABASE_PATH):
    # One request (two when a number was invented). Returns and saves {"date", "improved", "still_weak", "plan"}.
    prompt_text, prompt_version = prompts.build_weekly_report_prompt(fact_lines)
    budget = llm.make_normal_budget()

    for attempt_number in range(2):
        report, model_returned = llm.ask(prompt_text, prompt_version, schemas.WeeklyReport, "create", budget)

        if find_invented_number(report, fact_lines) is None:
            saved_report = {"date": today.isoformat(), **report.model_dump()}
            db.save_setting(SETTING_KEY, json.dumps(saved_report, ensure_ascii=False), database_path)

            return saved_report

    raise llm.AIInvalidAnswerError("The report had a wrong number, so it is not shown. Try again.")


def get_saved_report(database_path=db.DEFAULT_DATABASE_PATH):
    # The last report, or None.
    saved_text = db.get_setting(SETTING_KEY, None, database_path)

    if saved_text is None:
        return None

    return json.loads(saved_text)
