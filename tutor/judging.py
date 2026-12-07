"""The judges of the gold file (Step 2, Part 4, built 2026-12-05). The plan: docs/review/2026-12-04-session-2.md.

You cannot judge English yet, so the gold verdicts come from three layers that can catch each other's mistakes:

1. the design label: the verdict Claude chose when it wrote the row, from the kind of answer it built
   (design_verdict, design_detected_skill, design_reason in eval/gold_gap.csv);
2. two blind judges, who never see the design label or each other:
   - judge A: Claude in a fresh context (a subagent that reads only the blind input file);
   - judge B: a model of another family (Groq), through llm.py with its own JUDGE_AI_* settings;
3. a row is kept only when the labels agree on the verdict AND on the detected skill. Every other row is replaced by
   a new, clearer row (your answer, 2026-12-05: nobody can check the disputed rows). A gold row must never be a doubt,
   because it would punish Gemini for a choice that is also right.

Change of 2026-12-07: you could not create a Groq account, so for now there is NO judge B. The labels are the design
label and judge A, both from Claude: they may share blind spots. When eval/judges/gap_judge_b.csv exists, judge B
is used again (choose_label_sources).

No screen here. eval/run_judges.py is the command line.
"""

import json

import pandas as pd
from pydantic import ValidationError

from tutor import evaluation, grading, llm, prompts, schemas

JUDGE_COLUMNS = ["row_id", "judge_verdict", "judge_detected_skill", "reason"]
JUDGE_B_COLUMNS = JUDGE_COLUMNS + ["model", "prompt_version", "time_utc", "error"]

# The graders of layer 1 and 2: (name, verdict column, detected skill column) in the comparison table.
DESIGN_AND_JUDGE_A = [("design", "design_verdict", "design_detected_skill"),
                      ("judge A", "judge_a_verdict", "judge_a_detected_skill")]
LABEL_SOURCES = DESIGN_AND_JUDGE_A + [("judge B", "judge_b_verdict", "judge_b_detected_skill")]


def choose_label_sources(judge_b_table):
    # Judge B counts only when it ran (2026-12-07: no Groq key yet, so usually the design label and judge A).
    if len(judge_b_table) == 0:
        return DESIGN_AND_JUDGE_A

    return LABEL_SOURCES


# ---------- one gold row ----------

def read_accepted_answers(accepted_text):
    accepted_text = accepted_text.strip()

    if accepted_text == "":
        return []

    return json.loads(accepted_text)


def make_row_values(gold_row):
    # What a judge sees of one row: never the design label, the notes or must_quote.
    return {"sentence": gold_row["sentence"], "expected_answer": gold_row["expected_answer"],
            "accepted_answers": read_accepted_answers(gold_row["accepted_answers"]),
            "learner_answer": gold_row["learner_answer"],
            "sentence_with_answer": grading.build_sentence_with_answer(gold_row["sentence"],
                                                                       gold_row["learner_answer"]),
            "skill_id": gold_row["skill_id"]}


# ---------- judge A: the blind input file ----------

def make_judge_a_input(gold_table):
    # The rules, then every row with its row_id. The same rules and the same row text as judge B.
    input_parts = [prompts.build_judge_gap_rules(), "", "Rows to judge:", ""]

    for row_index, gold_row in gold_table.iterrows():
        input_parts.append("row_id: " + gold_row["row_id"])
        input_parts.append(prompts.build_judge_gap_row(make_row_values(gold_row)))

    return "\n".join(input_parts)


# ---------- checking a judge's answers ----------

def check_judge_row(tested_skill_id, verdict, detected_skill):
    # The same checks as judge B's schema. Returns "" when the row is fine, or the reason it is not.
    verdict_schema = schemas.make_judge_gap_verdict_schema(tested_skill_id)

    try:
        verdict_schema(verdict=verdict, detected_skill_id=detected_skill, reason="checked by the code")
    except ValidationError as error:
        return schemas.describe_validation_error(error)

    return ""


def check_judge_table(gold_table, judge_table):
    # Every gold row must have exactly one valid answer from the judge. Returns a list of problems (empty = fine).
    problems = []
    skill_by_row_id = dict(zip(gold_table["row_id"], gold_table["skill_id"]))

    for row_id in gold_table["row_id"]:
        row_count = int((judge_table["row_id"] == row_id).sum())

        if row_count != 1:
            problems.append(row_id + ": " + str(row_count) + " answers (1 needed)")

    for row_index, judge_row in judge_table.iterrows():
        row_id = judge_row["row_id"]

        if row_id not in skill_by_row_id:
            problems.append(row_id + ": not a row of the gold file")
            continue

        problem = check_judge_row(skill_by_row_id[row_id], judge_row["judge_verdict"].strip().lower(),
                                  judge_row["judge_detected_skill"].strip() or schemas.NO_DETECTED_SKILL)

        if problem != "":
            problems.append(row_id + ": " + problem)

    return problems


# ---------- judge B: one row per request ----------

def ask_judge_b(gold_row, settings, budget=None):
    # One request for one row. Returns (JudgeGapVerdict, model returned, prompt version). Raises an llm.AIError.
    prompt_text, prompt_version = prompts.build_judge_gap_prompt(make_row_values(gold_row))
    verdict_schema = schemas.make_judge_gap_verdict_schema(gold_row["skill_id"])
    judge_verdict, model_returned = llm.ask(prompt_text, prompt_version, verdict_schema, "judge", budget, settings)

    return judge_verdict, model_returned, prompt_version


# ---------- comparing the three labels ----------

def clean_detected_skill(skill_id):
    # An empty cell and "none" are the same: no slip of another skill.
    return evaluation.clean_detected_skill(skill_id)


def build_comparison_table(gold_table, judge_a_table, judge_b_table):
    # One row per gold row: the design label and the two judges side by side. A missing judge = empty cells.
    comparison = gold_table[["row_id", "skill_id", "level", "design_verdict", "design_detected_skill"]].copy()

    for judge_table, verdict_column, skill_column in [(judge_a_table, "judge_a_verdict", "judge_a_detected_skill"),
                                                      (judge_b_table, "judge_b_verdict", "judge_b_detected_skill")]:
        judge_part = judge_table[["row_id", "judge_verdict", "judge_detected_skill"]].rename(
            columns={"judge_verdict": verdict_column, "judge_detected_skill": skill_column})
        comparison = comparison.merge(judge_part, on="row_id", how="left")

    return comparison.astype(object).fillna("")


def all_labels_agree(comparison_row, label_sources=LABEL_SOURCES):
    # The same verdict AND the same detected skill for every label source.
    verdicts = []
    detected_skills = []

    for source_name, verdict_column, skill_column in label_sources:
        verdicts.append(evaluation.clean_verdict(comparison_row[verdict_column]))
        detected_skills.append(clean_detected_skill(comparison_row[skill_column]))

    if "" in verdicts:
        return False

    return len(set(verdicts)) == 1 and len(set(detected_skills)) == 1


def find_rows_to_replace(comparison, label_sources=LABEL_SOURCES):
    # The row ids where the labels do not all agree (my rule: they are replaced, never kept as a doubt).
    rows_to_replace = []

    for row_index, comparison_row in comparison.iterrows():
        if not all_labels_agree(comparison_row, label_sources):
            rows_to_replace.append(comparison_row["row_id"])

    return rows_to_replace


def compare_label_sources(comparison, label_sources=LABEL_SOURCES):
    # Each pair of label sources: rows, agreement and kappa (3 verdicts and 2), and the detected skill agreement.
    pair_numbers = []

    for first_index in range(len(label_sources)):
        for second_index in range(first_index + 1, len(label_sources)):
            first_name, first_verdict, first_skill = label_sources[first_index]
            second_name, second_verdict, second_skill = label_sources[second_index]
            numbers = evaluation.compare_two_graders(comparison, first_verdict, second_verdict)
            skill_numbers = evaluation.compare_detected_skills(comparison, first_skill, second_skill, first_verdict,
                                                               second_verdict)
            numbers["first"] = first_name
            numbers["second"] = second_name
            numbers["detected_skill_agreement"] = skill_numbers["agreement"]
            pair_numbers.append(numbers)

    return pair_numbers


def apply_gold_verdicts(gold_table, comparison, label_sources=LABEL_SOURCES):
    # For every row where all labels agree: gold_verdict and gold_detected_skill = that label, sure = yes.
    # The other rows keep empty gold cells (they are replaced). Returns a NEW table.
    new_table = gold_table.copy()
    rows_to_replace = find_rows_to_replace(comparison, label_sources)

    for row_index, gold_row in new_table.iterrows():
        if gold_row["row_id"] in rows_to_replace:
            new_table.loc[row_index, ["gold_verdict", "gold_detected_skill", "sure"]] = ["", "", ""]
            continue

        detected_skill = clean_detected_skill(gold_row["design_detected_skill"])

        if detected_skill == evaluation.NO_DETECTED_SKILL:
            detected_skill = ""

        new_table.loc[row_index, ["gold_verdict", "gold_detected_skill", "sure"]] = [
            evaluation.clean_verdict(gold_row["design_verdict"]), detected_skill, "yes"]

    return new_table


def make_empty_judge_table(columns=JUDGE_COLUMNS):
    return pd.DataFrame(columns=columns)
