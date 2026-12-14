"""Match each sentence to its rule (Step 3, PLAN.md "Match each sentence to its rule", built 2026-12-14).

A study activity on the Learn page, like "Sort the sentences" (tutor/sorting.py): a few rules and a few whole
sentences; I choose the rule each sentence uses. No AI request: the sentences and their rules are a bank in code,
written by Claude and reviewed by one subagent (a wrong key would teach a wrong rule). Each sentence uses ONE tense
or form only, so it has exactly one rule.

Saved, never scored (like sorting, my decision (b) of 2026-12-07): one "study" attempt per sentence, with the skill
of its rule. mastery.py counts only targeted rows, so a study row never changes a score (choosing among a few rules
can be a guess).
"""

import random

from tutor import db, prompts, skills, style
from tutor.schemas import Attempt, Exercise

MATCHING_MODEL = "matching_set"
SENTENCES_PER_RULE = 2

# group id → its title and its rules. A rule: a short label (the choice on screen), its skill id (the saved
# attempt), a one-line explanation (shown with the result) and its sentences.
MATCHING_GROUPS = {
    "tenses": {
        "title": "present and past tenses",
        "rules": [
            {"label": "habit or fact", "skill_id": "present_simple",
             "why": "Present simple: something that happens regularly, or is always true.",
             "sentences": ["She checks her email every morning.", "Water boils at 100 degrees.",
                           "My team works from home on Fridays."]},
            {"label": "happening now", "skill_id": "present_continuous",
             "why": "Present continuous: in progress now, or around now (this week, this month).",
             "sentences": ["Be quiet, the baby is sleeping.", "I am reading a great book this month.",
                           "Look, it is snowing outside."]},
            {"label": "finished past time", "skill_id": "past_simple",
             "why": "Past simple: a finished action at a finished time (yesterday, in 2019, two hours ago).",
             "sentences": ["We visited Rome in 2019.", "He called me two hours ago.", "I lost my keys last night."]},
            {"label": "in progress at a past moment", "skill_id": "past_continuous",
             "why": "Past continuous: an action in progress at one moment in the past.",
             "sentences": ["At eight o'clock yesterday I was cooking dinner.",
                           "They were watching TV at ten o'clock last night.",
                           "This time last year we were living in Porto."]},
            {"label": "experience or result, no time said", "skill_id": "present_perfect",
             "why": "Present perfect: an experience or a result that matters now, with no finished time.",
             "sentences": ["I have never seen this film.", "She has just finished the report.",
                           "Have you ever eaten sushi?"]},
        ],
    },
    "conditionals": {
        "title": "conditionals",
        "rules": [
            {"label": "real or possible", "skill_id": "conditional_first",
             "why": "Zero or first conditional: a real situation (if + present, then present or will).",
             "sentences": ["If it rains tomorrow, we will stay at home.", "If you heat ice, it melts.",
                           "If the train is late, I will call you."]},
            {"label": "imaginary now", "skill_id": "conditional_second",
             "why": "Second conditional: an imaginary present or future (if + past, would + verb).",
             "sentences": ["If I had a car, I would drive to work.",
                           "If she lived closer, she would visit us more often.",
                           "If I won the lottery, I would travel the world."]},
            {"label": "imaginary past, past result", "skill_id": "conditional_third",
             "why": "Third conditional: an imaginary past with a past result (if + had done, would have done).",
             "sentences": ["If we had left earlier, we would have caught the train.",
                           "If he had studied, he would have passed the exam.",
                           "If you had told me, I would have helped you."]},
            {"label": "imaginary past, result now", "skill_id": "mixed_conditionals",
             "why": "Mixed conditional: an imaginary past with a result now (if + had done, would + verb now).",
             "sentences": ["If I had taken that job, I would live in London now.",
                           "If she had slept more last night, she would not be so tired today.",
                           "If we had bought the house ten years ago, we would be rich now."]},
        ],
    },
    "modals": {
        "title": "must, have to and can't",
        "rules": [
            {"label": "necessary", "skill_id": "modals_obligation",
             "why": "Must / have to: it is necessary.",
             "sentences": ["You have to wear a helmet on the building site.", "I must finish this report today.",
                           "All visitors have to sign in at reception."]},
            {"label": "not necessary", "skill_id": "modals_obligation",
             "why": "Don't have to: it is not necessary (you can choose).",
             "sentences": ["You don't have to bring anything; we have food.",
                           "She doesn't have to work on Saturdays.",
                           "We don't have to wear a suit to the office."]},
            {"label": "not allowed", "skill_id": "modals_obligation",
             "why": "Mustn't: it is not allowed.",
             "sentences": ["You mustn't park in front of the hospital entrance.",
                           "Passengers mustn't smoke on the plane.",
                           "You mustn't tell anyone about the surprise party."]},
            {"label": "almost sure it is true", "skill_id": "modals_deduction",
             "why": "Must (deduction): I am almost sure it is true, because of what I see or know.",
             "sentences": ["He has been working all day; he must be tired.",
                           "The lights are on; they must be at home.",
                           "Her coat is wet; it must be raining outside."]},
            {"label": "almost sure it is not true", "skill_id": "modals_deduction",
             "why": "Can't (deduction): I am almost sure it is not true.",
             "sentences": ["That can't be Ana; she is in Paris this week.",
                           "He can't be hungry; he has just eaten.",
                           "He can't be at work; his office is closed today."]},
        ],
    },
}

# The lesson of each of these skills shows the group of its rule.
GROUP_BY_LESSON_SKILL = {"present_simple": "tenses", "present_continuous": "tenses", "past_simple": "tenses",
                         "past_continuous": "tenses", "present_perfect": "tenses",
                         "conditional_first": "conditionals", "conditional_second": "conditionals",
                         "conditional_third": "conditionals", "mixed_conditionals": "conditionals",
                         "modals_obligation": "modals", "modals_deduction": "modals"}


def find_group_for_skill(skill_id):
    # The group id for the lesson of this skill, or None (no matching box on that lesson).
    return GROUP_BY_LESSON_SKILL.get(skill_id)


def get_rule_labels(group_id):
    labels = []

    for rule in MATCHING_GROUPS[group_id]["rules"]:
        labels.append(rule["label"])

    return labels


def choose_items(group_id, random_generator=random):
    # SENTENCES_PER_RULE sentences of every rule, in a random order. An item: (rule index, sentence index).
    chosen_items = []

    for rule_index, rule in enumerate(MATCHING_GROUPS[group_id]["rules"]):
        sentence_indexes = random_generator.sample(range(len(rule["sentences"])), SENTENCES_PER_RULE)

        for sentence_index in sentence_indexes:
            chosen_items.append((rule_index, sentence_index))

    random_generator.shuffle(chosen_items)

    return chosen_items


def get_sentence(group_id, item):
    rule_index, sentence_index = item

    return MATCHING_GROUPS[group_id]["rules"][rule_index]["sentences"][sentence_index]


def check_matching(group_id, items, chosen_labels):
    # One result per sentence: the sentence, my label, the right label and its why, and whether it is right. No AI.
    results = []

    for item, chosen_label in zip(items, chosen_labels):
        rule = MATCHING_GROUPS[group_id]["rules"][item[0]]
        results.append({"item": item, "sentence": get_sentence(group_id, item), "chosen_label": chosen_label,
                        "right_label": rule["label"], "why": rule["why"],
                        "is_right": chosen_label == rule["label"]})

    return results


def make_matching_exercise(group_id, item):
    rule = MATCHING_GROUPS[group_id]["rules"][item[0]]
    sentence = get_sentence(group_id, item)
    version = prompts.make_prompt_version(MATCHING_MODEL, group_id + "|" + sentence + "|" + rule["label"])
    level = skills.get_skill(rule["skill_id"])["level"]

    return Exercise(section="learn", skill_id=rule["skill_id"], level=level, prompt_text=sentence,
                    expected_answer=rule["label"], model=MATCHING_MODEL, prompt_version=version)


def find_or_save_exercise(exercise, database_path):
    # The exercise id of this sentence, saved the first time it is answered (like the sorting sentences).
    for exercise_id, saved_exercise in db.get_exercises_by_model(exercise.skill_id, MATCHING_MODEL, database_path):
        if saved_exercise.prompt_version == exercise.prompt_version:
            return exercise_id

    return db.save_exercise(exercise, database_path)


def save_matching_answers(group_id, results, database_path=db.DEFAULT_DATABASE_PATH):
    # One "study" attempt per sentence (rule 3). Never counted for mastery, never a review.
    for result in results:
        exercise = make_matching_exercise(group_id, result["item"])
        exercise_id = find_or_save_exercise(exercise, database_path)
        submission_id = db.new_submission_id()
        verdict = "correct"
        wrong_error_type = None

        if not result["is_right"]:
            verdict = "wrong"
            wrong_error_type = "grammar"

        attempt = Attempt(submission_id=submission_id, exercise_id=exercise_id, section="learn",
                          skill_id=exercise.skill_id, source="study", your_answer=result["chosen_label"],
                          verdict=verdict, error_type=wrong_error_type, try_number=1,
                          first_submission_id=submission_id, graded_by="code")
        db.save_attempt(attempt, database_path)


# ---------- the texts of the Learn box (the page only draws them) ----------

def make_result_markdown(result):
    # "We visited Rome in 2019. → finished past time" in green when right; my choice struck through when wrong.
    sentence_text = style.escape_markdown(result["sentence"])

    if result["is_right"]:
        return sentence_text + " → " + style.right_form(result["right_label"])

    my_choice = style.wrong_form(result["chosen_label"])
    why_text = style.escape_markdown(result["why"])

    return sentence_text + " → " + my_choice + " " + style.right_form(result["right_label"]) + "  \n" + why_text


def make_score_text(results):
    right_count = 0

    for result in results:
        if result["is_right"]:
            right_count = right_count + 1

    return str(right_count) + " of " + str(len(results)) + " right. Practice only: your score does not change."
