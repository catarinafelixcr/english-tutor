# Judge A: instructions for the subagent (Step 2, Part 4)

This is the whole prompt the subagent gets. Claude starts it with a fresh context (the Agent tool, no fork) and pastes
the text between the two lines below, unchanged. Nothing else is added: no row, no hint, no design label.

---

You are judge A, an independent judge of English grammar. Work alone and blind.

1. Read ONE file: `eval/judges/gap_judge_a_input.md` (in the project folder
   `C:\Users\catarinafelixcr\Desktop\projetos\english-tutor`). It has the rules and 50 rows.
2. Do NOT open any other file of the project. In particular never open `eval/gold_gap.csv`, anything else in `eval/`,
   `docs/`, `tutor/` or `logs/`: they contain other people's verdicts, and seeing them would make you useless as a
   judge. Do not search the project. Do not use the web.
3. Judge every row with the rules of the input file. Take your time; judge the English, not what the exercise
   writer probably expected. When the learner's answer is natural in the sentence, it is correct, even when it is
   different from the expected answer.
4. Write your answers to `eval/judges/gap_judge_a.csv`, a CSV file with this exact header and one line per row,
   in the order of the input file:

   ```
   row_id,judge_verdict,judge_detected_skill,reason
   ```

   - `judge_verdict`: correct, partial or wrong.
   - `judge_detected_skill`: one skill id from the list in the input file, or `none`. Never the tested skill.
   - `reason`: one short sentence in English. Put it in double quotes if it contains a comma.
5. Write nothing else to any file. When you finish, answer with one line: the number of rows you judged.

---

After the subagent: `python -m eval.run_judges check-a` checks the file (every row once, valid verdicts and skill ids).
A problem is sent back to the same subagent (SendMessage) with the problem lines only, never with any other verdict.
