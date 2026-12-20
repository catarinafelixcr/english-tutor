"""The only file that talks to the AI. It sends a prompt and returns a validated Pydantic object.

Main function: ask(prompt_text, prompt_version, schema, task, budget) -> (validated object, model returned)
task is "create" (writing exercises, lessons) or "grade" (checking answers): each task has its own reasoning
effort in .env, so the code never names a provider-specific value.
budget (optional) is a RequestBudget shared by several ask() calls for ONE piece of work.

Rules (PLAN.md, Step 1, and the experiments in JOURNAL.md):
- The openai client never retries by itself (max_retries=0): every request sent is ours, logged and counted.
- One line in logs/ai_log.jsonl per request sent, also for failed ones (failed requests use quota too).
- A bad answer is retried once. A 429 or 503 is retried at most 2 times. All of it inside a budget of
  4 requests and about 20 seconds.
- Timeouts, wrong settings and refused requests are never retried.
- The API key is never written to the log.
"""

import json
import math
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import openai
from dotenv import load_dotenv
from pydantic import ValidationError

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
LOG_PATH = PROJECT_FOLDER / "logs" / "ai_log.jsonl"

# Gemini resets the requests-per-day quota at midnight Pacific time.
QUOTA_TIME_ZONE = ZoneInfo("America/Los_Angeles")

MAX_INVALID_ANSWER_RETRIES = 1
MAX_BUSY_RETRIES = 2
BUSY_RETRY_WAITS_SECONDS = [2, 4]
LONGEST_WAIT_SECONDS = 10
RETRY_BUDGET_SECONDS = 20

# 1 request + 1 retry for a bad answer + 2 retries when busy. Also the ceiling for grading one answer.
MAX_REQUESTS_PER_BUDGET = 4

BUSY_MESSAGE = "The AI is busy. Try again in a minute."

DEFAULT_TIMEOUT_SECONDS = 30
DEFAULT_DAILY_LIMIT_MARGIN = 20

# Words that show a 429 is about the DAILY quota (from Google's docs; the real body is not known yet).
DAILY_QUOTA_WORDS = ["perday", "per day", "quota_exceeded", "daily"]

# The kinds of AI work. Each one reads AI_REASONING_EFFORT_<TASK> from .env (for example AI_REASONING_EFFORT_CREATE).
# "solve" (2026-12-03): the blind solver of new exercises (tutor/blind_solve.py). Without AI_REASONING_EFFORT_SOLVE
# in .env it uses AI_REASONING_EFFORT, like every task.
# "judge" (2026-12-05): a judge of the gold file (Part 4). It uses its OWN settings (JUDGE_SETTINGS_PREFIX), so it
# talks to another provider (Groq) through this same file, with the same log, retries and budgets.
TASKS = ["create", "grade", "solve", "judge"]

# The names of the settings in .env start with this: AI_MODEL, AI_API_KEY... The judge of the gold file (Part 4)
# reads JUDGE_AI_MODEL, JUDGE_AI_API_KEY... instead, so it never uses the Gemini key or the Gemini daily counter.
DEFAULT_SETTINGS_PREFIX = "AI_"
JUDGE_SETTINGS_PREFIX = "JUDGE_AI_"


# ---------- errors that pages can show ----------

class AIError(Exception):
    """Every AI error has a friendly message that a page can show."""


class AIConfigurationError(AIError):
    """Wrong or missing key, model or settings in .env."""


class AIDailyLimitError(AIError):
    """No more requests today (our counter, or Google's daily quota)."""


class AIUnavailableError(AIError):
    """The AI did not answer now. Trying again later can work."""

    def __init__(self, message, retry_after_seconds=None):
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class AIRequestRejectedError(AIError):
    """Google refused the request itself. Trying again will not fix it: the code must change."""


class AIInvalidAnswerError(AIError):
    """The AI answered twice, but both answers broke the schema rules."""


class AnswerNotParsedError(Exception):
    """Internal: the response came back, but without a parsed object (for example a refusal)."""


# ---------- settings ----------

def read_ai_settings(prefix=DEFAULT_SETTINGS_PREFIX):
    # Reads .env. Never prints or logs the key.
    # prefix: "AI_" for the app (Gemini); JUDGE_SETTINGS_PREFIX for the judge of the gold file (Groq, Part 4).
    load_dotenv()

    settings = {
        "provider": os.getenv(prefix + "PROVIDER", "").strip(),
        "model": os.getenv(prefix + "MODEL", "").strip(),
        "base_url": os.getenv(prefix + "BASE_URL", "").strip(),
        "api_key": os.getenv(prefix + "API_KEY", "").strip(),
        "reasoning_effort": os.getenv(prefix + "REASONING_EFFORT", "").strip(),
    }

    missing_setting_names = []

    for setting_name in ["model", "base_url", "api_key"]:
        if settings[setting_name] == "":
            missing_setting_names.append(prefix + setting_name.upper())

    if missing_setting_names:
        raise AIConfigurationError("These settings are empty: " + ", ".join(missing_setting_names)
                                   + ". Check your key and model in .env.")

    settings["daily_limit"] = read_number_setting(prefix + "DAILY_LIMIT", None)
    settings["daily_limit_margin"] = read_number_setting(prefix + "DAILY_LIMIT_MARGIN", DEFAULT_DAILY_LIMIT_MARGIN)
    settings["timeout_seconds"] = read_number_setting(prefix + "TIMEOUT_SECONDS", DEFAULT_TIMEOUT_SECONDS)

    settings["reasoning_effort_by_task"] = {}

    for task_name in TASKS:
        task_reasoning_effort = read_task_reasoning_effort(task_name, settings["reasoning_effort"], prefix)
        settings["reasoning_effort_by_task"][task_name] = task_reasoning_effort

    return settings


def read_task_reasoning_effort(task_name, general_reasoning_effort, prefix=DEFAULT_SETTINGS_PREFIX):
    # AI_REASONING_EFFORT_CREATE missing from .env = use AI_REASONING_EFFORT.
    # AI_REASONING_EFFORT_CREATE= (present but empty) = the model's own default (the option is not sent).
    setting_text = os.getenv(prefix + "REASONING_EFFORT_" + task_name.upper())

    if setting_text is None:
        return general_reasoning_effort

    return setting_text.strip()


def settings_for_task(settings, task):
    # A copy of the settings with the reasoning effort of this task. The original dict is not changed.
    task_settings = dict(settings)
    task_settings["reasoning_effort"] = settings["reasoning_effort_by_task"][task]

    return task_settings


def read_number_setting(setting_name, default_value):
    setting_text = os.getenv(setting_name, "").strip()

    if setting_text == "" and default_value is not None:
        return default_value

    if not setting_text.isdigit():
        raise AIConfigurationError(setting_name + " in .env must be a whole number, for example 500.")

    return int(setting_text)


# ---------- the network call (the only place that uses the internet) ----------

def build_request_options(settings, prompt_text, schema):
    request_options = {"model": settings["model"], "messages": [{"role": "user", "content": prompt_text}],
                       "response_format": schema}

    if settings["reasoning_effort"] != "":
        request_options["reasoning_effort"] = settings["reasoning_effort"]

    return request_options


def call_ai(settings, prompt_text, schema):
    # Tests replace this function with a fake AI, so they never use the internet or the quota.
    # max_retries=0: the openai client must never retry by itself. OpenAI() only accepts these arguments by name.
    client = openai.OpenAI(base_url=settings["base_url"], api_key=settings["api_key"], max_retries=0,
                           timeout=settings["timeout_seconds"])

    return client.chat.completions.parse(**build_request_options(settings, prompt_text, schema))


def read_parsed_answer(response):
    message = response.choices[0].message

    if message.parsed is None:
        raise AnswerNotParsedError("no parsed answer (refusal: " + str(message.refusal) + ")")

    return message.parsed


# ---------- clock (tests replace these two, so they never really wait) ----------

def monotonic_seconds():
    return time.monotonic()


def wait_seconds(seconds):
    time.sleep(seconds)


# ---------- reading error bodies (must never crash) ----------

def find_error_object(body):
    # Gemini sends [{"error": {...}}] (seen in the experiments). Others send {"error": {...}} or a plain dict.
    if isinstance(body, list):
        if len(body) == 0:
            return None

        body = body[0]

    if not isinstance(body, dict):
        return None

    if isinstance(body.get("error"), dict):
        return body["error"]

    return body


def read_retry_delay_seconds(error_object, message):
    # 1) Google's RetryInfo detail: {"@type": "...RetryInfo", "retryDelay": "37s"}
    for detail in error_object.get("details") or []:
        if isinstance(detail, dict) and "retryDelay" in detail:
            delay_match = re.fullmatch(r"(\d+(?:\.\d+)?)s", str(detail["retryDelay"]).strip())

            if delay_match:
                return float(delay_match.group(1))

    # 2) The same information inside the message: "Please retry in 12.5s."
    message_match = re.search(r"retry in (\d+(?:\.\d+)?)\s*s", message, re.IGNORECASE)

    if message_match:
        return float(message_match.group(1))

    return None


def read_error_details(body):
    # Returns code, status, message and retry_delay_seconds. Never raises: an unreadable body gives empty details.
    error_details = {"code": None, "status": None, "message": "", "retry_delay_seconds": None}

    try:
        error_object = find_error_object(body)

        if error_object is None:
            return error_details

        error_details["code"] = error_object.get("code")
        error_details["status"] = error_object.get("status")
        error_details["message"] = str(error_object.get("message") or "")
        error_details["retry_delay_seconds"] = read_retry_delay_seconds(error_object, error_details["message"])
    except Exception:
        return {"code": None, "status": None, "message": "", "retry_delay_seconds": None}

    return error_details


def is_daily_quota_error(body):
    body_text = str(body).lower()

    for daily_quota_word in DAILY_QUOTA_WORDS:
        if daily_quota_word in body_text:
            return True

    return False


def classify_error(error):
    # Returns one of: invalid_answer, timeout, connection, configuration, rejected, daily_quota, busy, unknown.
    if isinstance(error, (ValidationError, AnswerNotParsedError, json.JSONDecodeError, openai.LengthFinishReasonError,
                          openai.ContentFilterFinishReasonError)):
        return "invalid_answer"

    # APITimeoutError is a kind of APIConnectionError, so it must be checked first.
    if isinstance(error, openai.APITimeoutError):
        return "timeout"

    if isinstance(error, openai.APIConnectionError):
        return "connection"

    status_code = getattr(error, "status_code", None)
    error_body = getattr(error, "body", None)

    if status_code in [401, 403, 404]:
        return "configuration"

    if status_code == 400:
        error_message = read_error_details(error_body)["message"].lower()

        if "api key" in error_message:
            return "configuration"

        return "rejected"

    if status_code == 429:
        if is_daily_quota_error(error_body):
            return "daily_quota"

        return "busy"

    if status_code == 503:
        return "busy"

    return "unknown"


# ---------- log ----------

def remove_models_prefix(model_name):
    if model_name is None:
        return None

    return model_name.removeprefix("models/")


def make_log_line(settings, request_info, outcome, seconds_taken, response, error):
    # Builds the log values by hand from safe fields only: the settings dict (with the key) is never dumped.
    model_returned = getattr(response, "model", None)
    usage = getattr(response, "usage", None)
    answer_text = None

    if response is not None:
        answer_text = response.choices[0].message.content

    error_body = None

    if error is not None:
        error_body = getattr(error, "body", None) or str(error)

    log_line = {
        "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "provider": settings["provider"],
        "model_asked": settings["model"],
        "model_returned": model_returned,
        "model_mismatch": model_returned is not None
                          and remove_models_prefix(model_returned) != remove_models_prefix(settings["model"]),
        "prompt_version": request_info["prompt_version"],
        "task": request_info["task"],
        "reasoning_effort": settings["reasoning_effort"],
        "schema_name": request_info["schema_name"],
        "attempt_number": request_info["attempt_number"],
        "outcome": outcome,
        "seconds": round(seconds_taken, 2),
        "prompt_tokens": getattr(usage, "prompt_tokens", None),
        "answer_tokens": getattr(usage, "completion_tokens", None),
        "total_tokens": getattr(usage, "total_tokens", None),
        "prompt": request_info["prompt_text"],
        "answer_text": answer_text,
        "error_type": type(error).__name__ if error is not None else None,
        "error_status": getattr(error, "status_code", None),
        "error_body": error_body,
    }

    return log_line


def write_log_line(log_line):
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(LOG_PATH, "a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(log_line, ensure_ascii=False, default=str) + "\n")


# ---------- request counter ----------

def start_of_quota_day_in_utc(now):
    # Midnight in Los Angeles for the day of "now", written in UTC.
    local_now = now.astimezone(QUOTA_TIME_ZONE)
    local_midnight = local_now.replace(hour=0, minute=0, second=0, microsecond=0)

    return local_midnight.astimezone(timezone.utc)


def count_requests_today(model, now=None):
    # An ESTIMATE: it only sees requests sent by this file. Broken log lines are skipped, never a crash.
    if now is None:
        now = datetime.now(timezone.utc)

    if not LOG_PATH.exists():
        return 0

    quota_day_start = start_of_quota_day_in_utc(now)
    request_count = 0

    with open(LOG_PATH, encoding="utf-8") as log_file:
        for log_text in log_file:
            try:
                log_line = json.loads(log_text)
                request_time = datetime.fromisoformat(log_line["time_utc"])
            except (ValueError, KeyError, TypeError):
                continue

            if log_line.get("model_asked") == model and request_time >= quota_day_start:
                request_count = request_count + 1

    return request_count


def count_requests_per_day(model, log_path=None):
    # For the Progress chart (2026-12-20): {quota day (a date in Los Angeles): requests sent}. Same rules as
    # count_requests_today(): one log line = one request, broken lines skipped.
    if log_path is None:
        log_path = LOG_PATH

    request_counts = {}

    if not Path(log_path).exists():
        return request_counts

    with open(log_path, encoding="utf-8") as log_file:
        for log_text in log_file:
            try:
                log_line = json.loads(log_text)
                request_time = datetime.fromisoformat(log_line["time_utc"])
            except (ValueError, KeyError, TypeError):
                continue

            if log_line.get("model_asked") != model:
                continue

            quota_day = request_time.astimezone(QUOTA_TIME_ZONE).date()
            request_counts[quota_day] = request_counts.get(quota_day, 0) + 1

    return request_counts


def describe_usage_today(settings=None, now=None):
    # For the menu (Step 3, Part 4): {"used": 37, "stop_at": 480}, the REAL stop point (the limit minus the margin).
    # None when .env has no model or no daily limit (read_ai_settings() then raises AIConfigurationError): the
    # counter is hidden, it never breaks the app.
    if settings is None:
        try:
            settings = read_ai_settings()
        except AIConfigurationError:
            return None

    return {"used": count_requests_today(settings["model"], now),
            "stop_at": settings["daily_limit"] - settings["daily_limit_margin"]}


def stop_if_daily_limit_reached(settings):
    requests_today = count_requests_today(settings["model"])
    usable_limit = settings["daily_limit"] - settings["daily_limit_margin"]

    if requests_today >= usable_limit:
        raise AIDailyLimitError("No more AI requests today (" + str(requests_today) + " used, the app stops at "
                                  + str(usable_limit) + "). The quota resets at midnight Pacific time.")


# ---------- a budget shared by several requests ----------

class RequestBudget:
    """The limits for ONE piece of work, shared by every ask() call made for it.

    Grading one answer can need two ask() calls (the grade, then one retry for bad quotes). With ONE budget, both
    together stay under 4 requests and about 20 seconds (my rule, 2026-11-16). Without a budget, ask() makes its own.
    busy_retries False: a 429 or 503 stops at once, with no wait (a refill of the exercise stock must not make me
    wait while I still have exercises).
    """

    def __init__(self, max_requests, max_seconds, busy_retries):
        self.requests_left = max_requests
        self.max_seconds = max_seconds
        self.busy_retries = busy_retries
        self.start_seconds = None

    def start_clock_if_needed(self):
        # The clock starts at the first ask() that uses this budget, not when the budget is created.
        if self.start_seconds is None:
            self.start_seconds = monotonic_seconds()

    def seconds_used(self):
        if self.start_seconds is None:
            return 0

        return monotonic_seconds() - self.start_seconds

    def is_used_up(self):
        if self.requests_left <= 0:
            return True

        return self.seconds_used() >= self.max_seconds


def make_normal_budget():
    # 4 requests, about 20 seconds, retries when busy: the same limits ask() always had.
    return RequestBudget(MAX_REQUESTS_PER_BUDGET, RETRY_BUDGET_SECONDS, True)


def make_fail_fast_budget():
    # The same, but a busy AI stops at once (no 2 s + 4 s waits).
    return RequestBudget(MAX_REQUESTS_PER_BUDGET, RETRY_BUDGET_SECONDS, False)


# ---------- deciding what to do after an error ----------

def choose_busy_wait_seconds(error, busy_retry_number):
    retry_delay_seconds = read_error_details(getattr(error, "body", None))["retry_delay_seconds"]

    if retry_delay_seconds is not None:
        return retry_delay_seconds

    return BUSY_RETRY_WAITS_SECONDS[busy_retry_number - 1]


def raise_final_error(error_kind, settings, error):
    # Errors that are never retried.
    if error_kind == "configuration":
        raise AIConfigurationError("Check your key and model in .env.") from error

    if error_kind == "rejected":
        raise AIRequestRejectedError("The app sent a request Google refused. See the log (logs/ai_log.jsonl).") \
            from error

    if error_kind == "daily_quota":
        raise AIDailyLimitError("Google says the daily quota is used up. It resets at midnight Pacific time.") \
            from error

    if error_kind == "timeout":
        raise AIUnavailableError("The AI did not answer in " + str(settings["timeout_seconds"])
                            + " seconds. Try again in a moment.") from error

    if error_kind == "connection":
        raise AIUnavailableError("No connection to the AI. Check your internet.") from error

    raise AIUnavailableError("Unexpected AI error. See the log (logs/ai_log.jsonl).") from error


# ---------- the main function ----------

def ask(prompt_text, prompt_version, schema, task, budget=None, settings=None):
    # Returns (validated object, model returned). Raises one of the AIError types above.
    # task: one of TASKS. It chooses the reasoning effort from .env.
    # budget: a RequestBudget shared with other ask() calls, or None for a new normal budget.
    if task not in TASKS:
        raise ValueError("unknown AI task: " + str(task) + ". Use one of: " + ", ".join(TASKS))

    if settings is None:
        settings = read_ai_settings()

    if budget is None:
        budget = make_normal_budget()

    # From here on, settings["reasoning_effort"] is the effort of THIS task (sent in the request and logged).
    settings = settings_for_task(settings, task)

    budget.start_clock_if_needed()
    attempt_number = 0
    invalid_answer_count = 0
    busy_retry_count = 0

    while True:
        stop_if_daily_limit_reached(settings)

        if budget.is_used_up():
            raise AIUnavailableError("The AI did not give a usable answer in time. Try again in a minute.")

        budget.requests_left = budget.requests_left - 1
        attempt_number = attempt_number + 1
        request_info = {"prompt_text": prompt_text, "prompt_version": prompt_version, "task": task,
                        "schema_name": schema.__name__, "attempt_number": attempt_number}
        request_start_time = monotonic_seconds()
        response = None

        try:
            response = call_ai(settings, prompt_text, schema)
            parsed_answer = read_parsed_answer(response)
        except Exception as error:
            seconds_taken = monotonic_seconds() - request_start_time
            error_kind = classify_error(error)
            write_log_line(make_log_line(settings, request_info, error_kind, seconds_taken, response, error))

            if error_kind == "invalid_answer":
                invalid_answer_count = invalid_answer_count + 1

                if invalid_answer_count > MAX_INVALID_ANSWER_RETRIES:
                    raise AIInvalidAnswerError("The AI gave 2 invalid answers. Try again.") from error

                continue

            if error_kind != "busy":
                raise_final_error(error_kind, settings, error)

            if not budget.busy_retries:
                raise AIUnavailableError(BUSY_MESSAGE) from error

            busy_retry_count = busy_retry_count + 1

            if busy_retry_count > MAX_BUSY_RETRIES or budget.requests_left <= 0:
                raise AIUnavailableError(BUSY_MESSAGE) from error

            wait_time = choose_busy_wait_seconds(error, busy_retry_count)

            if wait_time > LONGEST_WAIT_SECONDS:
                rounded_wait = math.ceil(wait_time)
                raise AIUnavailableError("The AI is busy. Wait " + str(rounded_wait) + " seconds and try again.",
                                    rounded_wait) from error

            if budget.seconds_used() + wait_time > budget.max_seconds:
                raise AIUnavailableError(BUSY_MESSAGE) from error

            wait_seconds(wait_time)
            continue

        seconds_taken = monotonic_seconds() - request_start_time
        write_log_line(make_log_line(settings, request_info, "ok", seconds_taken, response, None))

        return parsed_answer, response.model
