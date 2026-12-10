"""Experiment A2 (2026-12-10, PLAN.md Step 2 "Later / in parallel"): the reviewed rule card in the grader prompt.

    python -m scripts.card_grade_experiment --max-requests 45

On the 35 DEV rows of eval/gold_gap.csv only (the holdout was used once, on 2026-12-07, and is never graded again
for prompt work). The real prompt is never changed (rule for every experiment): the English card of the tested
skill is put into the prompt for this run only, and the prompt version gets the suffix "+card".
Results: eval/gemini_gap_verdicts_card.csv. The number to compare is the real prompt on the dev rows:
33 of 35 agree with gold, never a wrong answer called correct (docs/review/gemini_dev_run_2026-12-07.md).
Claude reports; Catarina decides.

Why: the explanation review of 2026-12-10 found 3 of 42 rules wrong or too strict. The card is reviewed, so it may
make the verdicts and the rules more exact; it may also make the grader stricter (a form the card does not name).
"""

import argparse
import sys
from pathlib import Path

from eval import run_eval
from tutor import evaluation, prompts, rule_cards

INSERT_BEFORE = "The learner's answer is NOT the expected answer and NOT an accepted answer."

RESULTS_PATH = run_eval.EVAL_FOLDER / "gemini_gap_verdicts_card.csv"

real_build_gap_grade_prompt = prompts.build_gap_grade_prompt


def make_card_block(skill_id):
    # Returns the English card as plain text lines, or "" when the skill has no card.
    if skill_id not in rule_cards.RULE_CARDS:
        return ""

    card = rule_cards.RULE_CARDS[skill_id]["en"]
    lines = ["The reviewed rule card of this skill (it is correct; use it to judge, but a form the card does not "
             "name can still be natural):"]
    lines.append("- What: " + card["what"])
    lines.append("- When: " + card["when"])
    lines.append("- Examples: " + " / ".join(card["examples"]))
    lines.append("- Typical mistake: " + card["mistake"])

    return "\n".join(lines) + "\n\n"


def build_prompt_with_card(exercise, your_answer, sentence_with_answer, explanation_language):
    prompt_text, prompt_version = real_build_gap_grade_prompt(exercise, your_answer, sentence_with_answer,
                                                              explanation_language)

    if INSERT_BEFORE not in prompt_text:
        raise ValueError("The real grader template changed: the card has no place to go.")

    card_block = make_card_block(exercise.skill_id)
    prompt_text = prompt_text.replace(INSERT_BEFORE, card_block + INSERT_BEFORE, 1)

    return prompt_text, prompt_version + "+card"


def main(arguments):
    parser = argparse.ArgumentParser(description="The grader with the rule card, on the dev rows only.")
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--resume", action="store_true")
    options = parser.parse_args(arguments)

    gold_table = run_eval.read_csv_as_text(run_eval.GOLD_PATH)
    dev_rows = evaluation.keep_split(gold_table, "dev")
    gemini_table = run_eval.read_gemini_results(RESULTS_PATH)

    if Path(RESULTS_PATH).exists() and not options.resume:
        print("The results file already exists: use --resume.")
        return

    prompts.build_gap_grade_prompt = build_prompt_with_card

    try:
        gemini_table, stop_reason = run_eval.run_gemini(dev_rows, gemini_table, RESULTS_PATH, options.resume,
                                                        run_eval.grade_gold_row, options.max_requests)
    finally:
        prompts.build_gap_grade_prompt = real_build_gap_grade_prompt

    print("Stopped early:", stop_reason or "no, every row was graded")
    eval_table = run_eval.build_eval_table(dev_rows, run_eval.read_judge_results(run_eval.JUDGE_A_PATH),
                                           run_eval.read_judge_results(run_eval.JUDGE_B_PATH), gemini_table)
    run_eval.print_report(eval_table, "dev")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
