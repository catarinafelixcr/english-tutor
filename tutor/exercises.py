"""Creating exercises: the code chooses skill, topic and sub-topic, the AI writes the sentence, the database saves it.

This file sits between the screens (pages/) and the AI (llm.py), so the pages stay thin (CLAUDE.md, rule 7).
"""

import json
import random
import re

from tutor import blind_solve, db, fixed_bank, frames, llm, mastery, prompts, quality, skill_checks, skills
from tutor.answers import answers_match
from tutor.schemas import (
    Exercise,
    GapExercise,
    contains_whole_words,
    make_gap_exercise_batch_schema,
    make_gap_exercise_draft_schema,
    split_gap_exercise_items,
)

# The topics of the topic selector (PLAN.md, Step 2). Each sub-topic is one small situation, for variety.
TOPICS = {
    "daily life": ["shopping at the supermarket", "cooking dinner at home", "a visit to the dentist",
                   "plans for the weekend", "doing sport at the gym", "talking with a neighbour"],
    "data science and work": ["cleaning a messy dataset", "a model that gives strange results",
                              "writing a SQL query", "a deadline next Friday", "explaining a chart to a colleague",
                              "a new tool at work"],
    "travel": ["a delayed flight", "checking in at a hotel", "asking for directions in a city",
               "buying a train ticket", "a lost suitcase", "visiting a museum"],
    "meetings": ["a daily stand-up", "a project that is late", "asking a manager for feedback",
                 "presenting results to a client", "planning the next sprint", "a meeting that starts late"],
}

# How many saved sentences go in the prompt. The duplicate check uses ALL saved sentences of the skill.
SENTENCES_TO_AVOID_IN_PROMPT = 5

# Exercises per AI request (CLAUDE.md, rule 5). Each topic needs at least this many sub-topics.
BATCH_SIZE = 5

# Exercises the code dropped from a batch, with the reason. Not in ai_log.jsonl: there, one line = one request,
# and the request counter depends on that.
DROPPED_EXERCISES_LOG_PATH = db.PROJECT_FOLDER / "logs" / "dropped_exercises.jsonl"

# The gap is the last word: "___" (maybe with its clue in brackets), then only end punctuation.
# "I haven't finished it ___ (ainda)." matches; "I ___ (ainda) haven't finished it." does not.
GAP_AT_END_PATTERN = r"___\s*(\([^)]*\))?\s*[.?!]*\s*$"


# ---------- choices made by the code ----------

def choose_random_skill(level, excluded_skill_ids=()):
    # One fill-the-gap skill at this level or below (for B1: an A2 or a B1 skill), never an excluded one
    # (a paused skill, tutor/quality.py).
    candidate_skills = []

    for skill in skills.get_fill_the_gap_skills_up_to_level(level):
        if skill["id"] not in excluded_skill_ids:
            candidate_skills.append(skill)

    if len(candidate_skills) == 0:
        raise quality.SkillPausedError("New sentences are paused for every skill of this level.")

    return random.choice(candidate_skills)


def choose_random_topic():
    return random.choice(list(TOPICS))


def choose_random_sub_topic(topic):
    return random.choice(TOPICS[topic])


# ---------- the instruction line above the answer box (Step 2, Part 3b) ----------

# One line per clue type (skills.GAP_CLUES). It describes the TASK, never the rule: "in the correct form",
# never "in the past simple" (that would be a free hint).
GAP_INSTRUCTIONS = {
    "base_word": "Write the word in brackets in the correct form. Add other words if the sentence needs them.",
    "words": "Use the words in brackets, in the correct order and form.",
    "portuguese": "Write the missing word or words in English. The Portuguese in brackets shows the meaning.",
    "add_words": "Write the words in brackets with the word they need before them, or alone if they need none.",
    "none": "Write the missing word or words.",
}

# For an old exercise with brackets that do not match its skill's clue type today (made before clue types).
GENERAL_BRACKET_INSTRUCTION = "Use the words in brackets to fill the gap."


def choose_gap_instruction(exercise):
    # The instruction comes from the skill's clue type, but the SENTENCE decides when they disagree: old
    # exercises were made before clue types (2026-11-19), so a "none" instruction under a sentence with
    # brackets, or a "brackets" instruction under a sentence without any, would confuse me.
    sentence_has_brackets = "(" in exercise.prompt_text or "[" in exercise.prompt_text

    if not sentence_has_brackets:
        return GAP_INSTRUCTIONS["none"]

    # A skill with no clue type (not a fill-the-gap skill today) must not crash the page.
    if exercise.skill_id not in skills.GAP_CLUES:
        return GENERAL_BRACKET_INSTRUCTION

    gap_clue = skills.get_gap_clue(exercise.skill_id)

    if gap_clue == "none":
        return GENERAL_BRACKET_INSTRUCTION

    return GAP_INSTRUCTIONS[gap_clue]


def make_word_trap_key(word_trap):
    # What the code can see in a sentence to tell two pairs apart: the Portuguese word, and the sentence words
    # when the pair has them (all make_do pairs say "fazer"; their noun tells them apart).
    sentence_words = tuple(word_trap.get("sentence_words", []))

    return word_trap["portuguese"], sentence_words


def choose_word_traps(skill_id):
    # One known trap pair per exercise of the batch (word_choice, false_friends, make_do), never two pairs the code
    # cannot tell apart: esperar → hope / expect in one batch could swap places, and each exercise would get the
    # other pair's why. An empty list for a skill with no known traps: the AI then finds the trap itself.
    word_traps = skills.get_word_traps(skill_id)

    if len(word_traps) == 0:
        return []

    shuffled_traps = random.sample(word_traps, len(word_traps))
    chosen_traps = []
    used_keys = []

    for word_trap in shuffled_traps:
        word_trap_key = make_word_trap_key(word_trap)

        if word_trap_key in used_keys:
            continue

        chosen_traps.append(word_trap)
        used_keys.append(word_trap_key)

        if len(chosen_traps) == BATCH_SIZE:
            break

    return chosen_traps


def contains_one_of_the_words(sentence, words):
    for word in words:
        if contains_whole_words(sentence, word):
            return True

    return False


def find_word_trap_problem(draft, word_trap):
    # The AI must use the Portuguese word the code chose for this position. Returns a reason, or "" if it is fine.
    if not contains_whole_words(draft.sentence, word_trap["portuguese"]):
        return "the Portuguese word of the situation is not in the brackets: " + word_trap["portuguese"]

    # make_do: the noun of the pair must be in the sentence (#107: "plans" got the phone-call pair and its why).
    if "sentence_words" in word_trap and not contains_one_of_the_words(draft.sentence, word_trap["sentence_words"]):
        return "the sentence does not contain the noun of its pair: " + ", ".join(word_trap["sentence_words"])

    # yet (ainda): "I still haven't finished" is correct English, so the gap must be the last word.
    if "gap_at_end" in word_trap and re.search(GAP_AT_END_PATTERN, draft.sentence) is None:
        return "the gap must be the last word of the sentence for this pair: " + word_trap["portuguese"]

    return ""


def choose_trap_why_and_confirmation(gap_exercise, word_trap):
    # Returns (trap_why, trap_confirmed) for a new exercise. word_trap: the pair of its position, or None.
    # A trap from its pair (or a listed form of it) gets the pair's REVIEWED why, never Gemini's text. It is
    # confirmed only if the pair is safe (2026-11-22): an unsafe pair's trap waits for one AI check.
    # Any other trap keeps Gemini's trap_why, unconfirmed: the AI grader checks it the first time.
    if word_trap is None:
        return gap_exercise.trap_why, False

    if not skills.trap_matches_the_pair(word_trap, gap_exercise.trap):
        return gap_exercise.trap_why, False

    return word_trap["why"], word_trap["safe"]


def find_word_trap_for_exercise(exercise):
    # The reviewed pair an OLD exercise was made from, or None. For scripts/apply_list_trap_whys.py.
    # The pair is found by the Portuguese word in the sentence and the trap (or a form of it). Two pairs can share
    # both (esperar → hope / expect, trap wait): then the expected answer decides. Still two or none → None.
    candidate_pairs = []

    for word_trap in skills.get_word_traps(exercise.skill_id):
        if not contains_whole_words(exercise.prompt_text, word_trap["portuguese"]):
            continue

        if not skills.trap_matches_the_pair(word_trap, exercise.trap):
            continue

        sentence_words = word_trap.get("sentence_words", [])

        if len(sentence_words) > 0 and not contains_one_of_the_words(exercise.prompt_text, sentence_words):
            continue

        candidate_pairs.append(word_trap)

    if len(candidate_pairs) == 1:
        return candidate_pairs[0]

    pairs_with_the_same_answer = []

    for word_trap in candidate_pairs:
        if answers_match(word_trap["answer"], exercise.expected_answer):
            pairs_with_the_same_answer.append(word_trap)

    if len(pairs_with_the_same_answer) == 1:
        return pairs_with_the_same_answer[0]

    return None


# ---------- create and save one exercise ----------

def check_gap_skill_and_level(skill_id, level):
    # Guard clauses, BEFORE any request is spent. Returns the skill dict.
    if skill_id not in skills.get_fill_the_gap_skill_ids():
        raise ValueError("this skill cannot be used in fill the gap: " + skill_id)

    skill = skills.get_skill(skill_id)

    if skills.VALID_LEVELS.index(skill["level"]) > skills.VALID_LEVELS.index(level):
        raise ValueError("the skill " + skill_id + " is " + skill["level"] + ", above the level " + level)

    return skill


def create_gap_exercise(skill_id, level, topic, database_path=db.DEFAULT_DATABASE_PATH):
    # Asks the AI for ONE sentence on THIS skill and saves it. Returns (Exercise, new exercise id).
    # Used by scripts/step1_demo.py. The Practice page uses create_gap_exercises() (5 per request).
    # Raises an llm.AIError if the AI fails (the page or script shows its message).
    skill = check_gap_skill_and_level(skill_id, level)

    sub_topic = choose_random_sub_topic(topic)
    used_sentences = db.get_exercise_sentences(skill_id, database_path)
    recent_sentences = used_sentences[:SENTENCES_TO_AVOID_IN_PROMPT]

    prompt_text, prompt_version = prompts.build_gap_exercise_prompt(level, topic, sub_topic, skill, recent_sentences)

    # The schema refuses a sentence already saved for this skill: llm.ask() then retries once, like any bad answer.
    draft_schema = make_gap_exercise_draft_schema(used_sentences)
    draft, model_returned = llm.ask(prompt_text, prompt_version, draft_schema, "create")

    # The code adds the skill and the level it chose. Pydantic needs field names here.
    gap_exercise = GapExercise(**draft.model_dump(), skill_id=skill_id, level=level)

    # This one-sentence prompt gives the AI no pair, so its trap is never confirmed at creation.
    trap_why, trap_confirmed = choose_trap_why_and_confirmation(gap_exercise, None)

    exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level=level, topic=topic,
                        sub_topic=sub_topic, prompt_text=gap_exercise.sentence,
                        expected_answer=gap_exercise.expected_answer, accepted_answers=gap_exercise.accepted_answers,
                        hint=gap_exercise.hint, trap=gap_exercise.trap, trap_why=trap_why,
                        trap_confirmed=trap_confirmed, model=model_returned, prompt_version=prompt_version)
    exercise_id = db.save_exercise(exercise, database_path)

    return exercise, exercise_id


# ---------- create and save a batch of exercises (Step 2) ----------

def log_dropped_exercises(rejected_items, skill_id, prompt_version, model_returned):
    # One JSON line per dropped exercise, so I can see later WHY the AI's exercises were refused.
    if len(rejected_items) == 0:
        return

    DROPPED_EXERCISES_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(DROPPED_EXERCISES_LOG_PATH, "a", encoding="utf-8") as log_file:
        for rejected_item in rejected_items:
            log_line = {"time_utc": db.to_iso_text(db.utc_now()), "skill_id": skill_id,
                        "prompt_version": prompt_version, "model_returned": model_returned,
                        "position": rejected_item["position"], "reason": rejected_item["reason"],
                        "item": rejected_item["item"]}
            log_file.write(json.dumps(log_line, ensure_ascii=False) + "\n")


def create_gap_exercises(skill_id, level, topic, database_path=db.DEFAULT_DATABASE_PATH, budget=None):
    # ONE request for BATCH_SIZE sentences on THIS skill, each about a different sub-topic of the topic.
    # Saves the valid ones and drops (and logs) the bad ones. Returns a list of (Exercise, new exercise id).
    # Raises an llm.AIError if the AI fails, or if no exercise of the batch is valid twice in a row.
    # budget: an llm.RequestBudget (for example a fail-fast one for a refill), or None for a normal one.
    skill = check_gap_skill_and_level(skill_id, level)

    # random.sample: BATCH_SIZE DIFFERENT sub-topics, in random order.
    sub_topics = random.sample(TOPICS[topic], BATCH_SIZE)
    used_sentences = db.get_exercise_sentences(skill_id, database_path)
    recent_sentences = used_sentences[:SENTENCES_TO_AVOID_IN_PROMPT]
    word_traps = choose_word_traps(skill_id)
    chosen_frames = frames.choose_frames(skill_id, BATCH_SIZE)

    prompt_text, prompt_version = prompts.build_gap_exercise_batch_prompt(level, topic, sub_topics, skill,
                                                                          recent_sentences, word_traps, chosen_frames)
    batch_schema = make_gap_exercise_batch_schema(used_sentences, skills.get_gap_clue(skill_id))
    batch, model_returned = llm.ask(prompt_text, prompt_version, batch_schema, "create", budget)

    # The batch schema already checked that at least one item is valid. Now we split the good from the bad.
    items_asked_for = batch.exercises[:BATCH_SIZE]
    valid_items, rejected_items = split_gap_exercise_items(items_asked_for, batch_schema.strict_draft_schema)

    if len(word_traps) > 0:
        valid_items = drop_items_without_their_word_trap(valid_items, word_traps, rejected_items)

    # A code-built frame: the item must keep it; the code sets the trap, its why and the clue order.
    if len(chosen_frames) > 0:
        valid_items = frames.apply_frames(valid_items, chosen_frames, rejected_items)

    # Code checks per skill (2026-12-07): the "not" check for every skill, and the checks of some paused skills.
    valid_items = skill_checks.apply_skill_checks(valid_items, skill_id, rejected_items)

    # Last check, one more request: the blind solver drops the ambiguous items. If it fails, nothing is saved.
    try:
        valid_items = drop_ambiguous_items(valid_items, skill_id, level, rejected_items, budget)
    except llm.AIError:
        log_dropped_exercises(rejected_items, skill_id, prompt_version, model_returned)
        raise

    for extra_position in range(BATCH_SIZE, len(batch.exercises)):
        rejected_items.append({"position": extra_position, "reason": "more exercises than asked for",
                               "item": batch.exercises[extra_position].model_dump()})

    log_dropped_exercises(rejected_items, skill_id, prompt_version, model_returned)

    saved_exercises = []

    for position, draft in valid_items:
        # The code adds the skill and the level it chose, and the sub-topic of this position.
        gap_exercise = GapExercise(**draft.model_dump(), skill_id=skill_id, level=level)

        # The pair of THIS position (the code chose it), or None for a skill with no pair list.
        word_trap = None

        if len(word_traps) > 0:
            word_trap = word_traps[position]

        trap = gap_exercise.trap
        trap_why, trap_confirmed = choose_trap_why_and_confirmation(gap_exercise, word_trap)

        # A skill with no trap (2026-12-04): the AI's trap is not saved, so the AI grader grades every answer.
        if skill_id in skills.NO_TRAP_SKILL_IDS:
            trap = None
            trap_why = None
            trap_confirmed = False

        exercise = Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level=level, topic=topic,
                            sub_topic=sub_topics[position], prompt_text=gap_exercise.sentence,
                            expected_answer=gap_exercise.expected_answer,
                            accepted_answers=gap_exercise.accepted_answers, hint=gap_exercise.hint,
                            trap=trap, trap_why=trap_why, trap_confirmed=trap_confirmed,
                            model=model_returned, prompt_version=prompt_version)
        exercise_id = db.save_exercise(exercise, database_path)
        saved_exercises.append((exercise, exercise_id))

    return saved_exercises


def make_solver_exercise(draft, skill_id, level):
    # An Exercise built from a draft, only for the blind solver (never saved): it needs the sentence and the clue
    # type for the instruction line, and the answers and the trap for the judgement.
    trap = draft.trap

    if skill_id in skills.NO_TRAP_SKILL_IDS:
        trap = None

    return Exercise(section="practice", exercise_type="gap", skill_id=skill_id, level=level,
                    prompt_text=draft.sentence, expected_answer=draft.expected_answer,
                    accepted_answers=draft.accepted_answers, hint=draft.hint, trap=trap)


def drop_ambiguous_items(valid_items, skill_id, level, rejected_items, budget):
    # The blind solver, variant "every natural answer" (my decision, 2026-12-04: requests are cheap, quality is what
    # matters). ONE request for the items still valid. An item whose sentence allows a natural answer that the
    # exercise does not accept (or the trap) is ambiguous: dropped and logged. No valid item = no request.
    # Raises an llm.AIError if the solver fails: then the whole batch is NOT saved (my decision: never save an
    # unchecked batch). The budget is shared with the create request of the same batch.
    if len(valid_items) == 0:
        return valid_items

    solver_exercises = []

    for position, draft in valid_items:
        solver_exercises.append(make_solver_exercise(draft, skill_id, level))

    solved_answers, model_returned, prompt_version = blind_solve.ask_solver_all(solver_exercises, budget)
    kept_items = []

    for item_number in range(len(valid_items)):
        position, draft = valid_items[item_number]
        natural_answers = solved_answers[item_number].natural_answers
        judgement = blind_solve.judge_natural_answers(solver_exercises[item_number], natural_answers)

        if len(judgement["unaccepted_answers"]) > 0:
            reason = "the blind solver found another natural answer: " + " | ".join(judgement["unaccepted_answers"])
            rejected_items.append({"position": position, "reason": reason, "item": draft.model_dump()})
            continue

        kept_items.append((position, draft))

    return kept_items


def drop_items_without_their_word_trap(valid_items, word_traps, rejected_items):
    # Keeps the items that use the Portuguese word of their position; adds the others to rejected_items (logged).
    kept_items = []

    for position, draft in valid_items:
        problem = find_word_trap_problem(draft, word_traps[position])

        if problem != "":
            rejected_items.append({"position": position, "reason": problem, "item": draft.model_dump()})
            continue

        kept_items.append((position, draft))

    return kept_items


# ---------- the exercise stock (Step 2, Part 2) ----------

# Below this many unanswered exercises, a new batch is created (PLAN.md, "Exercise stock").
MINIMUM_STOCK = 3

# An empty stock after a refill whose new items were all dropped by the checks. The page shows "Try again".
NO_GOOD_SENTENCE_MESSAGE = "The AI wrote no good sentence this time (the checks dropped them all). Try again."

# Shown on the page when the AI was busy but the stock still had an exercise. A notice, not an error.
BUSY_STOCK_NOTICE = "The AI is busy right now, so you are practising with your saved sentences."


def refill_stock(skill_id, level, topic, stock_is_empty, database_path):
    # One batch. With exercises still in the stock, a busy AI stops at once (no 2 s + 4 s waits):
    # I keep practising instead of waiting. With an EMPTY stock, the normal retries are worth the wait.
    # skill_id or topic None = "any": the code chooses one at random for this batch, never a paused skill.
    # A paused skill chosen by me raises quality.SkillPausedError: no request is spent on it.
    paused_skill_ids = quality.find_paused_skill_ids(database_path)

    # The fixed-bank skills never go to the AI (my decision, 2026-12-04).
    excluded_skill_ids = paused_skill_ids + fixed_bank.FIXED_BANK_SKILL_IDS

    if skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        raise quality.SkillPausedError(skill_id + " uses the fixed bank: no new sentences from the AI.")

    if skill_id is None:
        skill_id = choose_random_skill(level, excluded_skill_ids)["id"]
    elif skill_id in paused_skill_ids:
        raise quality.SkillPausedError(quality.describe_pause(skill_id, database_path))

    if topic is None:
        topic = choose_random_topic()

    if stock_is_empty:
        budget = llm.make_normal_budget()
    else:
        budget = llm.make_fail_fast_budget()

    create_gap_exercises(skill_id, level, topic, database_path, budget)


def is_usable_stock_exercise(exercise):
    # The fixed-bank skills are not in the stock: their bank exercises come from fixed_bank.py, and their old Gemini
    # sentences stay in the database but never come back.
    return exercise.skill_id not in fixed_bank.FIXED_BANK_SKILL_IDS


# The any-skill mix (my rule, Step 3 Part 4, 2026-12-04): about 60% weak skills, 30% learning, 10% new or strong.
MIX_GROUP_WEIGHTS = [("weak", 0.6), ("learning", 0.3), ("other", 0.1)]


def get_mix_group(status):
    if status in ["weak", "learning"]:
        return status

    return "other"


def choose_mix_group(skill_ids_by_group):
    # A weighted random group among the groups that have skills; an empty group gives its share to the others.
    available_groups = []
    total_weight = 0.0

    for group, weight in MIX_GROUP_WEIGHTS:
        if len(skill_ids_by_group.get(group, [])) > 0:
            available_groups.append((group, weight))
            total_weight = total_weight + weight

    if len(available_groups) == 0:
        return None

    random_point = random.random() * total_weight
    cumulative_weight = 0.0

    for group, weight in available_groups:
        cumulative_weight = cumulative_weight + weight

        if random_point < cumulative_weight:
            return group

    return available_groups[-1][0]


def find_ready_skill_ids(level, topic, database_path):
    # Skills with a sentence ready, so no AI request is needed: a skill with stock, or a bank skill (no topic only).
    ready_skill_ids = []

    for exercise_id, exercise in get_usable_stock(level, None, topic, database_path):
        if exercise.skill_id not in ready_skill_ids:
            ready_skill_ids.append(exercise.skill_id)

    if topic is None:
        for bank_skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
            if fixed_bank.bank_has_items_left(bank_skill_id, database_path):
                ready_skill_ids.append(bank_skill_id)

    return ready_skill_ids


def choose_skill_for_any_skill(level, topic, database_path):
    # "Any skill" chooses like a tutor: first a group by the mix, then a skill of that group at or below my level,
    # never a paused one. Inside the group, a skill with a sentence ready first, so the mix does not ask the AI more
    # often than before. None = no skill at all (the old random choice from the whole stock).
    paused_skill_ids = quality.find_paused_skill_ids(database_path)
    stats = mastery.load_skill_stats(database_path)
    status_by_skill_id = {}

    for stats_row in stats.to_dict("records"):
        status_by_skill_id[stats_row["skill_id"]] = stats_row["status"]

    skill_ids_by_group = {}

    for skill in skills.get_fill_the_gap_skills_up_to_level(level):
        if skill["id"] in paused_skill_ids:
            continue

        # The bank has no topic, and a bank with every item reported has nothing to show.
        if skill["id"] in fixed_bank.FIXED_BANK_SKILL_IDS:
            if topic is not None or not fixed_bank.bank_has_items_left(skill["id"], database_path):
                continue

        group = get_mix_group(status_by_skill_id.get(skill["id"], "new"))
        skill_ids_by_group.setdefault(group, []).append(skill["id"])

    group = choose_mix_group(skill_ids_by_group)

    if group is None:
        return None

    ready_skill_ids = find_ready_skill_ids(level, topic, database_path)
    ready_in_group = []

    for skill_id in skill_ids_by_group[group]:
        if skill_id in ready_skill_ids:
            ready_in_group.append(skill_id)

    if len(ready_in_group) > 0:
        return random.choice(ready_in_group)

    return random.choice(skill_ids_by_group[group])


def get_usable_stock(level, skill_id, topic, database_path):
    usable_stock = []

    for exercise_id, exercise in db.get_unanswered_exercises("gap", level, skill_id, topic, database_path):
        if is_usable_stock_exercise(exercise):
            usable_stock.append((exercise_id, exercise))

    return usable_stock


def choose_from_stock(stock, skill_id):
    # One skill: the oldest first. Any skill: a random one, so I do not get 5 sentences on one skill in a row.
    if skill_id is not None:
        return stock[0]

    return random.choice(stock)


def get_next_gap_exercise(level, skill_id=None, topic=None, database_path=db.DEFAULT_DATABASE_PATH):
    # The next fill-the-gap exercise for the Practice page. Returns (exercise id, Exercise, notice).
    # notice is "" normally, or BUSY_STOCK_NOTICE when the AI was busy and the exercise came from the stock.
    # skill_id and topic are filters (None = any skill, any topic). Practice never depends on a live request
    # while the stock has exercises: only an EMPTY stock + an AI error raises the llm.AIError (the page shows
    # it with a "Try again" button).
    # "Any skill" (skill_id None): the mix chooses the skill (choose_skill_for_any_skill). For a skill chosen by the
    # mix, a refill happens only when its stock is EMPTY: the mix must not ask the AI more often than before.
    # A fixed-bank skill: the next exercise of its bank, with no AI request. The level and topic filters do not
    # apply (a bank has the level of its skill, and no topic).
    minimum_stock = MINIMUM_STOCK
    chosen_by_the_mix = False

    if skill_id is None:
        mix_skill_id = choose_skill_for_any_skill(level, topic, database_path)

        if mix_skill_id is not None:
            skill_id = mix_skill_id
            minimum_stock = 1
            chosen_by_the_mix = True

    if skill_id in fixed_bank.FIXED_BANK_SKILL_IDS:
        exercise_id, exercise = fixed_bank.choose_next_bank_exercise(skill_id, database_path)

        return exercise_id, exercise, ""

    stock = get_usable_stock(level, skill_id, topic, database_path)
    notice = ""
    refill_error = None

    if len(stock) < minimum_stock:
        stock_is_empty = len(stock) == 0

        try:
            refill_stock(skill_id, level, topic, stock_is_empty, database_path)
        except llm.AIError as error:
            if stock_is_empty and not chosen_by_the_mix:
                raise

            notice = BUSY_STOCK_NOTICE
            refill_error = error
        except quality.SkillPausedError as error:
            # The page shows the pause message; with saved sentences left, I practise them first.
            if stock_is_empty and not chosen_by_the_mix:
                raise

            notice = str(error)
            refill_error = error

        stock = get_usable_stock(level, skill_id, topic, database_path)

    # The mix chose a skill with no sentence and the AI could not make one: any other saved sentence is better than
    # an error (Practice never depends on a live request while the stock has exercises).
    if len(stock) == 0 and chosen_by_the_mix:
        stock = get_usable_stock(level, None, topic, database_path)
        skill_id = None

        if len(stock) == 0 and refill_error is not None:
            raise refill_error

    # The refill worked, but the checks dropped every new item (2026-12-04: more likely with the blind solver).
    # Before, choose_from_stock() crashed on the empty list.
    if len(stock) == 0:
        raise llm.AIInvalidAnswerError(NO_GOOD_SENTENCE_MESSAGE)

    exercise_id, exercise = choose_from_stock(stock, skill_id)

    return exercise_id, exercise, notice
