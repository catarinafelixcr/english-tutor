"""How much two graders agree on the gold file (Step 2, Part 4). Plain pandas: no AI, no database.

The graders are columns of one table: the gold verdict (gold_verdict: the design label, kept only where both blind
judges agree with it, tutor/judging.py), the design label, the two judges and Gemini (gemini_verdict). Each verdict
is "correct", "partial" or "wrong"; an empty cell means "not graded yet", and that row is left out of every number
that uses that grader.

Numbers (PLAN.md, "Test the grader"):
- agreement: the share of rows where the two graders give the same verdict;
- with 3 verdicts, and with 2 (partial counted as wrong, because both send the sentence to Review);
- Cohen's kappa next to every agreement: the agreement corrected for chance;
- a confusion matrix, the agreement per CEFR level, and the agreement on the detected skill.
"""

import random

import pandas as pd

VERDICTS = ["correct", "partial", "wrong"]
TWO_VERDICTS = ["correct", "wrong"]
LEVELS = ["A2", "B1", "B2", "C1"]

# No detected skill is a value too: "none" (an empty cell in the CSV).
NO_DETECTED_SKILL = "none"

# The holdout split (PLAN.md, 2026-11-19): 15 of the 50 rows, drawn ONCE with this seed, after my verdicts.
HOLDOUT_ROW_COUNT = 15
HOLDOUT_SEED = 20261119


def clean_verdict(verdict):
    # "Correct " → "correct"; an empty cell (NaN or "") → "". Any other text is refused: a typo must not count.
    if pd.isna(verdict):
        return ""

    verdict_text = str(verdict).strip().lower()

    if verdict_text == "":
        return ""

    if verdict_text not in VERDICTS:
        raise ValueError("unknown verdict: " + str(verdict) + ". Use one of: " + ", ".join(VERDICTS))

    return verdict_text


def clean_detected_skill(skill_id):
    if pd.isna(skill_id):
        return NO_DETECTED_SKILL

    skill_text = str(skill_id).strip()

    if skill_text == "":
        return NO_DETECTED_SKILL

    return skill_text


def to_two_verdicts(verdict):
    # partial counts as wrong: both send the sentence to Review.
    if verdict == "partial":
        return "wrong"

    return verdict


def keep_rows_graded_by_both(table, first_column, second_column):
    # The rows where both graders have a verdict. The verdicts are cleaned first.
    first_verdicts = table[first_column].map(clean_verdict)
    second_verdicts = table[second_column].map(clean_verdict)
    both_graded = (first_verdicts != "") & (second_verdicts != "")

    return first_verdicts[both_graded], second_verdicts[both_graded]


def calculate_agreement(first_verdicts, second_verdicts):
    # Returns the share of equal verdicts (0 to 1), or None when there is no row.
    if len(first_verdicts) == 0:
        return None

    same_count = 0

    for first_verdict, second_verdict in zip(first_verdicts, second_verdicts):
        if first_verdict == second_verdict:
            same_count = same_count + 1

    return same_count / len(first_verdicts)


def calculate_cohen_kappa(first_verdicts, second_verdicts, labels):
    # kappa = (observed agreement - agreement by chance) / (1 - agreement by chance).
    # Agreement by chance: for each label, (share of label for grader 1) x (share of label for grader 2), summed.
    # Returns None when it cannot be calculated: no rows, or both graders always use the same single label.
    row_count = len(first_verdicts)

    if row_count == 0:
        return None

    observed_agreement = calculate_agreement(first_verdicts, second_verdicts)
    first_list = list(first_verdicts)
    second_list = list(second_verdicts)
    chance_agreement = 0.0

    for label in labels:
        first_share = first_list.count(label) / row_count
        second_share = second_list.count(label) / row_count
        chance_agreement = chance_agreement + first_share * second_share

    if chance_agreement == 1.0:
        return None

    return (observed_agreement - chance_agreement) / (1.0 - chance_agreement)


def make_confusion_matrix(first_verdicts, second_verdicts, labels=VERDICTS):
    # Rows: the first grader. Columns: the second grader. Every label is shown, even with 0 rows.
    matrix = pd.DataFrame(0, index=labels, columns=labels)

    for first_verdict, second_verdict in zip(first_verdicts, second_verdicts):
        matrix.loc[first_verdict, second_verdict] = matrix.loc[first_verdict, second_verdict] + 1

    matrix.index.name = "first grader"
    matrix.columns.name = "second grader"

    return matrix


def compare_two_graders(table, first_column, second_column):
    # One line of numbers for one pair of graders. Returns a dict.
    first_verdicts, second_verdicts = keep_rows_graded_by_both(table, first_column, second_column)
    first_two = first_verdicts.map(to_two_verdicts)
    second_two = second_verdicts.map(to_two_verdicts)

    return {"first": first_column, "second": second_column, "rows": len(first_verdicts),
            "agreement_3": calculate_agreement(first_verdicts, second_verdicts),
            "kappa_3": calculate_cohen_kappa(first_verdicts, second_verdicts, VERDICTS),
            "agreement_2": calculate_agreement(first_two, second_two),
            "kappa_2": calculate_cohen_kappa(first_two, second_two, TWO_VERDICTS)}


def compare_detected_skills(table, first_column, second_column, first_verdict_column, second_verdict_column):
    # Agreement on the detected skill, on the rows where BOTH graders gave a verdict. "none" is a value.
    first_verdicts, second_verdicts = keep_rows_graded_by_both(table, first_verdict_column, second_verdict_column)
    graded_rows = table.loc[first_verdicts.index]

    first_skills = graded_rows[first_column].map(clean_detected_skill)
    second_skills = graded_rows[second_column].map(clean_detected_skill)

    return {"first": first_column, "second": second_column, "rows": len(graded_rows),
            "agreement": calculate_agreement(first_skills, second_skills)}


def compare_by_level(table, first_column, second_column):
    # One row per CEFR level: the number of rows and the agreement (3 verdicts and 2 verdicts).
    level_rows = []

    for level in LEVELS:
        rows_of_level = table[table["level"] == level]
        numbers = compare_two_graders(rows_of_level, first_column, second_column)
        level_rows.append({"level": level, "rows": numbers["rows"], "agreement_3": numbers["agreement_3"],
                           "kappa_3": numbers["kappa_3"], "agreement_2": numbers["agreement_2"]})

    return pd.DataFrame(level_rows)


def keep_sure_rows(table):
    # The rows where I wrote sure = yes.
    sure_values = table["sure"].fillna("").astype(str).str.strip().str.lower()

    return table[sure_values == "yes"]


def keep_split(table, split_name):
    # "all" = every row; "dev" or "holdout" = the rows of that split.
    if split_name == "all":
        return table

    split_values = table["split"].fillna("").astype(str).str.strip().str.lower()

    return table[split_values == split_name]


def choose_holdout_count_per_verdict(verdict_counts, holdout_row_count):
    # How many rows of each verdict go to the holdout: proportional, but at least 1 and at most (count - 1), so each
    # verdict type is in BOTH splits. Then the total is adjusted to exactly holdout_row_count.
    holdout_counts = {}

    for verdict, count in verdict_counts.items():
        if count < 2:
            raise ValueError("the verdict " + verdict + " has " + str(count) + " row: it cannot be in both splits")

        proportional_count = round(count * holdout_row_count / sum(verdict_counts.values()))
        holdout_counts[verdict] = min(max(proportional_count, 1), count - 1)

    # Rounding can give 14 or 16: add to (or take from) the biggest groups, one row at a time, within the limits.
    verdicts_biggest_first = sorted(verdict_counts, key=verdict_counts.get, reverse=True)

    while sum(holdout_counts.values()) < holdout_row_count:
        changed = False

        for verdict in verdicts_biggest_first:
            if holdout_counts[verdict] < verdict_counts[verdict] - 1:
                holdout_counts[verdict] = holdout_counts[verdict] + 1
                changed = True
                break

        if not changed:
            raise ValueError("not enough rows for a holdout of " + str(holdout_row_count))

    while sum(holdout_counts.values()) > holdout_row_count:
        changed = False

        for verdict in verdicts_biggest_first:
            if holdout_counts[verdict] > 1:
                holdout_counts[verdict] = holdout_counts[verdict] - 1
                changed = True
                break

        if not changed:
            raise ValueError("too many verdict types for a holdout of " + str(holdout_row_count))

    return holdout_counts


def make_holdout_split(table, verdict_column="gold_verdict", holdout_row_count=HOLDOUT_ROW_COUNT,
                       seed=HOLDOUT_SEED):
    # Returns a Series ("dev" or "holdout") with the same index as the table. Draw it ONCE, after the gold verdicts are
    # filled: every row needs a verdict, and each verdict type goes to both splits. The same table and seed always
    # give the same split. Writing it into the gold file is the caller's job (eval/run_eval.py --make-split).
    verdicts = table[verdict_column].map(clean_verdict)

    if (verdicts == "").any():
        empty_count = int((verdicts == "").sum())
        raise ValueError(str(empty_count) + " rows have no verdict yet: fill every verdict before the split")

    verdict_counts = {}

    for verdict in VERDICTS:
        count = int((verdicts == verdict).sum())

        if count > 0:
            verdict_counts[verdict] = count

    holdout_counts = choose_holdout_count_per_verdict(verdict_counts, holdout_row_count)
    random_generator = random.Random(seed)
    split = pd.Series("dev", index=table.index)

    for verdict in VERDICTS:
        if verdict not in holdout_counts:
            continue

        # sorted(): the same rows in the same order every time, so the seed always gives the same draw.
        row_indexes = sorted(verdicts[verdicts == verdict].index)
        holdout_indexes = random_generator.sample(row_indexes, holdout_counts[verdict])
        split.loc[holdout_indexes] = "holdout"

    return split


def format_share(share):
    # 0.9 → "90.0%"; None (or NaN, the same inside a DataFrame) → "-" (no rows).
    if share is None or pd.isna(share):
        return "-"

    return f"{share * 100:.1f}%"


def format_kappa(kappa):
    if kappa is None or pd.isna(kappa):
        return "-"

    return f"{kappa:.2f}"
