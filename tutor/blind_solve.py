"""The blind solver (strategy a, 2026-12-03): Lite answers new exercises WITHOUT seeing the answers.

Idea: if a careful solver gives an answer that is not the expected or an accepted one, the sentence probably allows
more than one answer (ambiguous), or its answer is wrong. Such an exercise would be dropped.

Not used by the Practice page yet: first the experiment (scripts/blind_solve_experiment.py) measures it against my
hand labels. What the solver sees: the sentence and the instruction line, like me before any help. Never the hint,
the expected answer, the accepted answers or the trap.
"""

from tutor import exercises, grading, llm, prompts, schemas
from tutor.answers import answers_match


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

    answers_by_number = {}

    for solved_answer in solved_batch.answers:
        answers_by_number[solved_answer.number] = solved_answer

    answers_in_order = []

    for number in range(1, len(exercise_list) + 1):
        answers_in_order.append(answers_by_number[number])

    return answers_in_order, model_returned, prompt_version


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
