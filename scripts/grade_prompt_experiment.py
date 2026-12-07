"""Grader prompt experiment (2026-12-07, Step 2 Part 4, "Improve the prompt"): a checklist before the verdict.

    python -m scripts.grade_prompt_experiment --max-requests 50

On the 35 DEV rows of eval/gold_gap.csv only (the holdout is never touched). The real prompt is never changed (rule
for every experiment): the checklist is put into the prompt for this run only, and the prompt version gets a suffix.
Results: eval/gemini_gap_verdicts_checklist[_b].csv (--variant a or b). The number to compare is the low-effort run
of the real prompt (30 of 35 agree with gold, docs/review/gemini_dev_run_2026-12-07.md). Claude reports; Catarina
decides.

Why: the real prompt has both rules, but Gemini graded 5 right answers down: a slip of another skill graded wrong
("losed", "cleanes", "does she speaks"), and a form the sentence also allows graded wrong ("helped", "was believed").
"""

import argparse
import sys
from pathlib import Path

from eval import run_eval
from tutor import evaluation, prompts

INSERT_BEFORE = "Slips of ANOTHER skill go in detected_mistake"

CHECKLIST_A = """Before you choose the verdict, answer these two questions in your head:
1. Would a native speaker also say the learner's form in THIS sentence (another tense or form the words allow)?
   If yes, the verdict is correct, with a short note that it is also right.
2. Is the tested skill right, and the only problem in a part that another skill tests (the letters of a word, an
   irregular past form, do / does + verb)? If yes, the verdict is correct, and that slip goes in detected_mistake.
A verdict "wrong" or "partial" with the error type spelling is never allowed: a spelling slip is correct + detected.

"""

# Version b (2026-12-07): version a graded "think" for "thing" correct (a different word, called a spelling slip).
CHECKLIST_B = """Before you choose the verdict, answer these two questions in your head:
1. Would a native speaker also say the learner's form in THIS sentence (another tense or form the words allow)?
   If yes, the verdict is correct, with a short note that it is also right.
2. Did the learner choose the right form for the tested skill, with only a slip in the letters of THAT SAME word
   ("finised" for "finished", "cleanes" for "cleans") or a wrong irregular form of the right verb ("losed")? If yes,
   the verdict is correct, and the slip goes in detected_mistake. A different real word ("think" for "thing",
   "make" for "do") is NOT a slip: it is a wrong answer.
A verdict "wrong" or "partial" with the error type spelling is never allowed: a spelling slip is correct + detected.

"""

VARIANTS = {"a": CHECKLIST_A, "b": CHECKLIST_B}

real_build_gap_grade_prompt = prompts.build_gap_grade_prompt


def make_checklist_builder(variant):
    def build_prompt_with_checklist(exercise, your_answer, sentence_with_answer, explanation_language):
        prompt_text, prompt_version = real_build_gap_grade_prompt(exercise, your_answer, sentence_with_answer,
                                                                  explanation_language)

        if INSERT_BEFORE not in prompt_text:
            raise ValueError("The real grader template changed: the checklist has no place to go.")

        # Since 2026-12-07 the real prompt has checklist b (gap_grade@118f33): never add a second checklist.
        if "Before you choose the verdict" in prompt_text:
            raise ValueError("The real grader prompt already has a checklist: this experiment is finished.")

        prompt_text = prompt_text.replace(INSERT_BEFORE, VARIANTS[variant] + INSERT_BEFORE, 1)

        return prompt_text, prompt_version + "+checklist_" + variant

    return build_prompt_with_checklist


def make_results_path(variant):
    # Version a kept its first file name.
    if variant == "a":
        return run_eval.EVAL_FOLDER / "gemini_gap_verdicts_checklist.csv"

    return run_eval.EVAL_FOLDER / ("gemini_gap_verdicts_checklist_" + variant + ".csv")


def main(arguments):
    parser = argparse.ArgumentParser(description="The grader with a checklist, on the dev rows only.")
    parser.add_argument("--max-requests", type=int, required=True)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--variant", choices=sorted(VARIANTS), default="b")
    options = parser.parse_args(arguments)
    results_path = make_results_path(options.variant)

    gold_table = run_eval.read_csv_as_text(run_eval.GOLD_PATH)
    dev_rows = evaluation.keep_split(gold_table, "dev")
    gemini_table = run_eval.read_gemini_results(results_path)

    if Path(results_path).exists() and not options.resume:
        print("The results file already exists: use --resume.")
        return

    prompts.build_gap_grade_prompt = make_checklist_builder(options.variant)

    try:
        gemini_table, stop_reason = run_eval.run_gemini(dev_rows, gemini_table, results_path, options.resume,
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
