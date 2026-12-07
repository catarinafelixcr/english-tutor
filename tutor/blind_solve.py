"""The blind solver (strategy a, 2026-12-03): Lite answers new exercises WITHOUT seeing the answers.

Idea: if a careful solver gives an answer that is not the expected or an accepted one, the sentence probably allows
more than one answer (ambiguous), or its answer is wrong. Such an exercise would be dropped.

Used on every new Practice batch since 2026-12-04 (session 2); the first experiment was
scripts/blind_solve_experiment.py, measured against my hand labels. What the solver sees: the sentence and the
instruction line, like me before any help. Never the hint, the expected answer, the accepted answers or the trap.

Two versions, measured on the same 119 labelled exercises:
- first version (2026-12-03): ask_solver() + judge_solved_answer(): ONE best answer, drop when it is not accepted.
- variant (2026-12-04, THE ONE TO USE): ask_solver_all() + judge_natural_answers(): EVERY natural answer, drop when
  one of them is not accepted (contractions written in full first). On the normal skills it catches 9 of 13 bad
  exercises (first version: 2 of 13) and drops 18% of the good ones (first version: 7%). Details:
  docs/review/2026-12-04-session.md, Task 3. The first version stays so the 2026-12-03 experiment can be re-run.
"""

from tutor import exercises, grading, llm, prompts, schemas
from tutor.answers import answers_match, clean_answer

# Variant "every natural answer" (2026-12-04): a natural answer that differs from an accepted one ONLY by a
# contraction is the same answer ("there's" = "there is": 3 good exercises were dropped for this alone).
# Only for the solver's judgement; the real grader (grading.py) does not change. "'s" and "'d" after a pronoun are
# left out on purpose: "he's" can be "he is" or "he has".
CONTRACTIONS = {
    "there's": "there is", "it's": "it is", "i'm": "i am", "you're": "you are", "we're": "we are",
    "they're": "they are", "isn't": "is not", "aren't": "are not", "wasn't": "was not", "weren't": "were not",
    "don't": "do not", "doesn't": "does not", "didn't": "did not", "haven't": "have not", "hasn't": "has not",
    "won't": "will not", "can't": "cannot",
}


def make_solver_input(exercise_list):
    # The (sentence, instruction) of each exercise, in the same order.
    sentences_and_instructions = []

    for exercise in exercise_list:
        sentences_and_instructions.append((exercise.prompt_text, exercises.choose_gap_instruction(exercise)))

    return sentences_and_instructions


def ask_solver(exercise_list, budget=None):
    # One request for a whole batch. Returns (the answers in the same order as exercise_list, model returned,
    # prompt version). Raises an llm.AIError like any request.
    prompt_text, prompt_version = prompts.build_blind_solve_prompt(make_solver_input(exercise_list))
    schema = schemas.make_blind_solve_schema(len(exercise_list))

    solved_batch, model_returned = llm.ask(prompt_text, prompt_version, schema, "solve", budget)

    return put_in_number_order(solved_batch.answers), model_returned, prompt_version


def put_in_number_order(solved_answers):
    # The schema already checked the numbers are 1 to n, each once.
    answers_by_number = {}

    for solved_answer in solved_answers:
        answers_by_number[solved_answer.number] = solved_answer

    answers_in_order = []

    for number in range(1, len(solved_answers) + 1):
        answers_in_order.append(answers_by_number[number])

    return answers_in_order


def ask_solver_all(exercise_list, budget=None):
    # Variant "every natural answer" (2026-12-04): the same as ask_solver(), but each answer is a list of every
    # natural answer (best first), with no single best answer.
    prompt_text, prompt_version = prompts.build_blind_solve_all_prompt(make_solver_input(exercise_list))
    schema = schemas.make_blind_solve_all_schema(len(exercise_list))

    solved_batch, model_returned = llm.ask(prompt_text, prompt_version, schema, "solve", budget)

    return put_in_number_order(solved_batch.answers), model_returned, prompt_version


def is_a_right_answer(answer, exercise):
    # The same check as my own answers: the expected answer or an accepted one (capital letters do not matter here).
    if answer.strip() == "":
        return False

    code_result, matched_answer = grading.check_answer_in_code(answer, exercise)

    return code_result != grading.NO_MATCH


def is_the_trap(answer, exercise):
    if not exercise.trap:
        return False

    return answers_match(answer, exercise.trap)


def judge_solved_answer(exercise, solved_answer):
    # What the solver's answer says about the exercise:
    #   solved:          its best answer is the expected or an accepted one. False = drop (the rule of strategy a)
    #   answer_is_trap:  its best answer is the trap: the trap may be correct English
    #   extra_answers:   other answers it finds natural that the exercise does not accept (a second ambiguity sign)
    #   trap_also_right: the trap is among its other answers
    extra_answers = []
    trap_also_right = False

    for other_answer in solved_answer.other_answers:
        if other_answer.strip() == "":
            continue

        if is_the_trap(other_answer, exercise):
            trap_also_right = True
            continue

        if not is_a_right_answer(other_answer, exercise):
            extra_answers.append(other_answer)

    return {"solved": is_a_right_answer(solved_answer.answer, exercise),
            "answer_is_trap": is_the_trap(solved_answer.answer, exercise),
            "extra_answers": extra_answers, "trap_also_right": trap_also_right}


def expand_contractions(answer):
    # "There's" → "there is". Lower case, cleaned like every answer. "can not" (two words) becomes "cannot" before
    # the words are split, so it also works inside a longer answer ("I can not go").
    cleaned_answer = " " + clean_answer(answer).lower() + " "
    cleaned_answer = cleaned_answer.replace(" can not ", " cannot ")
    expanded_words = []

    for word in cleaned_answer.split():
        expanded_words.append(CONTRACTIONS.get(word, word))

    return " ".join(expanded_words)


def is_a_right_answer_with_contractions(answer, exercise):
    # A right answer, or the same as a right answer once the contractions are written in full.
    if is_a_right_answer(answer, exercise):
        return True

    right_answers = [exercise.expected_answer] + list(exercise.accepted_answers)

    for right_answer in right_answers:
        if expand_contractions(answer) == expand_contractions(right_answer):
            return True

    return False


def judge_natural_answers(exercise, natural_answers):
    # What the list of natural answers says about the exercise (variant "every natural answer"):
    #   unaccepted_answers: natural answers that are not the expected or an accepted one, the trap included.
    #                       Not empty = ambiguous = drop (the rule of the variant)
    #   trap_listed:        the trap is among them: the trap may be correct English
    #   expected_listed:    at least one natural answer is the expected or an accepted one
    unaccepted_answers = []
    trap_listed = False
    expected_listed = False

    for natural_answer in natural_answers:
        if is_a_right_answer_with_contractions(natural_answer, exercise):
            expected_listed = True
            continue

        if is_the_trap(natural_answer, exercise):
            trap_listed = True

        unaccepted_answers.append(natural_answer)

    return {"unaccepted_answers": unaccepted_answers, "trap_listed": trap_listed, "expected_listed": expected_listed}


# ---------- the experiment: the solver as a classifier of bad exercises ----------

def count_confusion(table, flag_column):
    # table: one row per exercise, with my_label ("bad" / "good") and a True/False flag column (True = drop).
    # Returns the 4 counts: bad and dropped, bad and kept, good and dropped, good and kept.
    counts = {"bad_dropped": 0, "bad_kept": 0, "good_dropped": 0, "good_kept": 0}

    for row_index, exercise_row in table.iterrows():
        if exercise_row[flag_column]:
            decision = "dropped"
        else:
            decision = "kept"

        count_name = exercise_row["my_label"] + "_" + decision
        counts[count_name] = counts[count_name] + 1

    return counts


def share_or_none(part, whole):
    if whole == 0:
        return None

    return part / whole


def summarize_classifier(table, flag_column):
    # The numbers of a drop rule, measured against my labels:
    #   caught:          share of the bad exercises it drops (recall)
    #   false_drops:     share of the good exercises it drops by mistake
    #   precision:       share of the dropped exercises that were really bad
    #   bad_rate_before: bad share of all exercises; bad_rate_after: bad share of the kept ones
    counts = count_confusion(table, flag_column)
    bad_count = counts["bad_dropped"] + counts["bad_kept"]
    good_count = counts["good_dropped"] + counts["good_kept"]
    dropped_count = counts["bad_dropped"] + counts["good_dropped"]
    kept_count = counts["bad_kept"] + counts["good_kept"]

    summary = dict(counts)
    summary["caught"] = share_or_none(counts["bad_dropped"], bad_count)
    summary["false_drops"] = share_or_none(counts["good_dropped"], good_count)
    summary["precision"] = share_or_none(counts["bad_dropped"], dropped_count)
    summary["bad_rate_before"] = share_or_none(bad_count, bad_count + good_count)
    summary["bad_rate_after"] = share_or_none(counts["bad_kept"], kept_count)

    return summary
