"""Files for my two hand reviews of Step 2, Part 4 (PLAN.md, "Test the grader"). No AI.

1. 20 generated exercises: does each one really test the skill that was asked? The AI returns a draft and the
   code adds the skill id, so this hand check is the only proof that the AI wrote about the right skill.
2. 20 explanations of wrong or partial answers: is any rule or grammar term wrong? (Example from the grade demo:
   "present continuous" for "have been living".)

3. Good examples (strategy b, 2026-12-04): ALL the kept exercises (no bad_sentence report), for me to mark the
   good ones, so the best sentences of each skill can later be shown to the AI as examples. Not a sample.

Each review is a CSV with empty columns for me to fill. The rows are a random sample, with a seed, so the same
database and seed give the same rows. A file is never overwritten.
"""

import json
import random
from pathlib import Path

import pandas as pd

from tutor import db, skills

REVIEW_ROW_COUNT = 20

EXERCISES_SQL = """
SELECT id, skill_id, level, topic, prompt_text, expected_answer, accepted_answers, hint, created_at
FROM exercises
WHERE section = 'practice' AND exercise_type = 'gap'
ORDER BY id
"""

# The targeted rows the AI graded wrong or partial: the ones with a 3-part explanation (quote, why, rule).
EXPLANATIONS_SQL = """
SELECT attempts.id AS attempt_id, attempts.skill_id, exercises.prompt_text, attempts.your_answer, attempts.verdict,
       attempts.mistake_text, attempts.correction, attempts.explanation, attempts.created_at
FROM attempts
JOIN exercises ON exercises.id = attempts.exercise_id
WHERE attempts.graded_by = 'ai' AND attempts.source = 'targeted' AND attempts.verdict IN ('wrong', 'partial')
      AND attempts.explanation != ''
ORDER BY attempts.id
"""


# The kept exercises: Practice gap exercises with no bad_sentence report. Grouped by skill.
GOOD_EXAMPLES_SQL = """
SELECT exercises.id, exercises.skill_id, exercises.level, exercises.prompt_text, exercises.expected_answer,
       exercises.accepted_answers, exercises.trap, exercises.trap_why, exercises.hint
FROM exercises
WHERE exercises.section = 'practice' AND exercises.exercise_type = 'gap'
      AND NOT EXISTS (SELECT 1 FROM problem_reports
                      WHERE problem_reports.exercise_id = exercises.id AND problem_reports.kind = 'bad_sentence')
ORDER BY exercises.skill_id, exercises.id
"""

GOOD_EXAMPLES_COLUMNS = ["exercise_id", "skill_id", "skill_name", "level", "clue_type", "sentence", "expected_answer",
                         "accepted_answers", "trap", "trap_why", "hint", "solver_also_natural", "good_example",
                         "notes"]

# solver_also_natural when the blind solver never saw the exercise.
NOT_CHECKED_BY_SOLVER = "(not checked)"


def read_table(sql_text, database_path):
    with db.connect(database_path) as connection:
        return pd.read_sql_query(sql_text, connection)


def choose_sample(table, row_count, seed):
    # Up to row_count rows at random (all of them when there are fewer), then sorted by the first column.
    if len(table) <= row_count:
        return table.copy()

    random_generator = random.Random(seed)
    chosen_positions = sorted(random_generator.sample(range(len(table)), row_count))

    return table.iloc[chosen_positions].copy()


def make_exercise_review_table(database_path=db.DEFAULT_DATABASE_PATH, row_count=REVIEW_ROW_COUNT, seed=0):
    # One row per exercise, with the skill's name and typical mistake (what "the right skill" means), and two
    # empty columns for me: tests_the_skill (yes / no) and notes.
    exercises_table = read_table(EXERCISES_SQL, database_path)
    sample = choose_sample(exercises_table, row_count, seed)
    review_rows = []

    for row_index, exercise_row in sample.iterrows():
        skill = skills.get_skill(exercise_row["skill_id"])
        accepted_answers = json.loads(exercise_row["accepted_answers"] or "[]")

        review_rows.append({"exercise_id": exercise_row["id"], "skill_id": exercise_row["skill_id"],
                            "skill_name": skill["name"], "skill_typical_mistake": skill["typical_mistake"],
                            "level": exercise_row["level"], "sentence": exercise_row["prompt_text"],
                            "expected_answer": exercise_row["expected_answer"],
                            "accepted_answers": " | ".join(accepted_answers), "hint": exercise_row["hint"],
                            "tests_the_skill": "", "notes": ""})

    return pd.DataFrame(review_rows, columns=["exercise_id", "skill_id", "skill_name", "skill_typical_mistake",
                                              "level", "sentence", "expected_answer", "accepted_answers", "hint",
                                              "tests_the_skill", "notes"])


def make_explanation_review_table(database_path=db.DEFAULT_DATABASE_PATH, row_count=REVIEW_ROW_COUNT, seed=0):
    # One row per AI explanation, with two empty columns for me: something_wrong (yes / no: a wrong rule or grammar
    # term) and notes.
    explanations_table = read_table(EXPLANATIONS_SQL, database_path)
    sample = choose_sample(explanations_table, row_count, seed)
    sample["something_wrong"] = ""
    sample["notes"] = ""

    return sample.rename(columns={"prompt_text": "sentence"})


def make_good_examples_table(database_path=db.DEFAULT_DATABASE_PATH, solver_findings=None):
    # One row per kept exercise, with two empty columns for me: good_example (yes / no) and notes.
    # solver_findings: exercise_id → the natural answers the blind solver found that the exercise does not accept
    # ("" = none: the solver saw no ambiguity). An exercise not in it gets NOT_CHECKED_BY_SOLVER.
    if solver_findings is None:
        solver_findings = {}

    exercises_table = read_table(GOOD_EXAMPLES_SQL, database_path)
    example_rows = []

    for row_index, exercise_row in exercises_table.iterrows():
        exercise_id = int(exercise_row["id"])
        skill = skills.get_skill(exercise_row["skill_id"])
        accepted_answers = json.loads(exercise_row["accepted_answers"] or "[]")

        example_rows.append({"exercise_id": exercise_id, "skill_id": exercise_row["skill_id"],
                             "skill_name": skill["name"], "level": exercise_row["level"],
                             "clue_type": skills.get_gap_clue(exercise_row["skill_id"]),
                             "sentence": exercise_row["prompt_text"],
                             "expected_answer": exercise_row["expected_answer"],
                             "accepted_answers": " | ".join(accepted_answers), "trap": exercise_row["trap"] or "",
                             "trap_why": exercise_row["trap_why"] or "", "hint": exercise_row["hint"],
                             "solver_also_natural": solver_findings.get(exercise_id, NOT_CHECKED_BY_SOLVER),
                             "good_example": "", "notes": ""})

    return pd.DataFrame(example_rows, columns=GOOD_EXAMPLES_COLUMNS)


# ---------- good examples chosen by the code (strategy b, 2026-12-04: I cannot judge English yet) ----------

# The exercises Claude checked by hand, sentence by sentence: the stock of 2026-12-03 (#1-#119, docs/review/
# 2026-12-03-session.md) and the frames experiment of 2026-12-04 (#125-#153, eval/experiments/frames_2026-12-04.csv).
HAND_CHECKED_EXERCISE_IDS = list(range(1, 120)) + list(range(125, 154))


def choose_good_examples(examples_table, hand_checked_exercise_ids=HAND_CHECKED_EXERCISE_IDS):
    # From make_good_examples_table() (kept exercises only), the rows that are good examples: checked by hand AND
    # the blind solver found no other natural answer (an empty solver_also_natural; "(not checked)" does not pass).
    chosen_rows = []

    for row_index, example_row in examples_table.iterrows():
        if example_row["exercise_id"] not in hand_checked_exercise_ids:
            continue

        if example_row["solver_also_natural"] != "":
            continue

        chosen_rows.append(row_index)

    return examples_table.loc[chosen_rows]


GOOD_EXAMPLES_MODULE_HEADER = '''"""Good example sentences per skill (strategy b). WRITTEN BY A SCRIPT: never edit it.

    python -m scripts.choose_good_examples

Chosen by the code, never by me (2026-12-04: I cannot judge English yet): kept exercises (no bad_sentence report),
checked by hand by Claude, and with no other natural answer for the blind solver (variant "every natural answer").
Not used by the batch prompt yet: that is a later experiment, because it changes the prompt of every skill.
"""

GOOD_EXAMPLES = {
'''


def make_good_examples_module_text(chosen_table):
    # The text of tutor/good_examples.py: skill_id → a list of {exercise_id, sentence, expected_answer}.
    module_lines = [GOOD_EXAMPLES_MODULE_HEADER.rstrip("\n")]

    for skill_id, skill_rows in chosen_table.groupby("skill_id"):
        module_lines.append("    " + json.dumps(skill_id) + ": [")

        for row_index, example_row in skill_rows.iterrows():
            module_lines.append("        {\"exercise_id\": " + str(int(example_row["exercise_id"])) + ",")
            # json.dumps writes a valid Python string in double quotes (ensure_ascii=False keeps "→" and "ã").
            module_lines.append("         \"sentence\": " + json.dumps(example_row["sentence"], ensure_ascii=False)
                                + ",")
            module_lines.append("         \"expected_answer\": "
                                + json.dumps(example_row["expected_answer"], ensure_ascii=False) + "},")

        module_lines.append("    ],")

    module_lines.append("}")

    return "\n".join(module_lines) + "\n"


def write_new_csv(table, csv_path):
    # Never overwrites: a review I started must not be lost.
    csv_path = Path(csv_path)

    if csv_path.exists():
        raise FileExistsError("the file already exists, choose another name: " + str(csv_path))

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(csv_path, index=False)

    return csv_path
