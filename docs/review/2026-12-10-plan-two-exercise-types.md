# Plan: the two more exercise types (fix the error, word order)

Claude, 2026-12-10 (queue task 4, PLAN.md Step 2 "Two more exercise types"). A plan only: no code yet. 4 questions
for Catarina at the end. Nothing here needs a new library or a change to an existing table: the `exercises` table
already has `exercise_type` (gap, fix_error, word_order), and the Practice page already has the type selector.

## What stays the same for both types

- The same Practice page: the help ladder (hint, rule, show the answer), "Try again" mode, the reviewed rule card under
  the result, "Report a problem", the session counter.
- Every answer is saved with `save_attempt()`, targeted, with the skill of the exercise. The same mastery rules
  (first try only, help counts as half, help level 4 does not count).
- The stock: `db.get_unanswered_exercises(exercise_type, ...)` already filters by type. Each type gets its own stock.
- Rule d (`quality.py`) today counts only gap exercises: it gets the exercise type as a value, so a bad fix-the-error
  batch never pauses the gap sentences of the same skill (and the other way round).

## 1. Fix the error

**What I see:** a sentence with one mistake, "She have finished the report yesterday." I rewrite the sentence
correctly.

**Where the sentences come from (my proposal, question 1):** first from the code, with NO AI: a gap exercise with a
CONFIRMED trap already gives a wrong sentence (the gap filled with the trap) and the right one (the gap filled with
the expected answer, plus one right sentence per accepted answer). The trap is confirmed by my review (the 8 banks) or
by the grader, so the wrong sentence is really wrong, and its why is already written (`trap_why`).

- Today's database: 220 exercises with a confirmed trap, in 7 skills (mostly banks). 472 exercises have a trap, in 43
  skills, but most are unconfirmed (the AI wrote them and nobody checked them yet).
- Later (second part): the AI writes new ones for the other skills. Even then the AI writes the RIGHT sentence and the
  wrong words, and the code builds the wrong sentence, so it has exactly one mistake. A blind solver (like the gap
  one) fixes it: if its fix is not the expected one, the sentence has two possible fixes and is dropped.
- A fix-the-error exercise is saved as its own row (`exercise_type = fix_error`), with `prompt_text` = the wrong
  sentence, `expected_answer` = the right sentence, `accepted_answers` = the other right sentences, `trap_why` = the
  why. A link to the gap exercise it came from is not needed (no new column).

**Grading, code first:**

1. My sentence equals the right one or an accepted one (ignoring capital letters at the start, spaces and the final
   full stop) → correct, no AI.
2. My sentence equals the wrong sentence (I changed nothing) → wrong, with "The sentence still has its mistake" and the
   trap why, no AI.
3. I fixed the mistake word but wrote something else wrong (a typo elsewhere) → the AI, with a new grader prompt for
   fix the error (same `GapGrade` schema, same 3-part explanation, same checks of the quotes).
4. `capitalization` (PLAN): only here, and only for that skill, the code compares capital letters exactly ("on monday
   i speak english"). Its sentences: a small reviewed bank (about 15), because capitalization has no gap exercises.

**The answer box (question 2):** filled in with the wrong sentence, so I only change the wrong part. Typing the whole
sentence again adds typos that have nothing to do with the skill (and AI requests to grade them).

## 2. Word order

**What I see:** the words of a sentence in a mixed order, "always / she / late / is / for / meetings". I type the
sentence.

**Skills:** `get_word_order_skill_ids()` (with a test): the `word_order` category (questions_negatives,
adjective_position, adverb_position, indirect_questions, inversion) plus too_enough, phrasal_verbs_separable and
have_something_done.

**Where the sentences come from:**

- First, by code: the bank sentences of adjective_position and questions_negatives (the right sentence of each item),
  no AI.
- Then the AI: it writes the right sentence and EVERY other natural order (expected answer + accepted answers). The
  code shuffles the words, never into the right order or an accepted one, and shows them in small letters (except
  "I" and names) with no final punctuation, so the capital letter does not give the first word away.
- Quality: a blind solver puts the mixed words in order. If its order is not saved but is a real sentence, the item has
  a second order the AI forgot: it is dropped ("when in doubt, drop").

**Grading, code first:**

1. My sentence is the right order or an accepted one (ignoring the capital at the start and the final punctuation) →
   correct, no AI.
2. I did not use exactly the given words (one missing, one added, one changed) → question 3.
3. The same words, another order → the AI (a word-order grader prompt, same schema): another natural order is
   correct, with a note; otherwise wrong, with the 3-part explanation.

**Word tiles:** not now. PLAN says to decide again before building them, because the options step gave the answer
away; typing is the task.

## Order of the work (each part: tests first, commit, push)

1. Fix the error from confirmed traps: build the exercises by code, the stock, the code grading (steps 1 and 2), the
   page. No AI requests.
2. The fix-the-error grader prompt (step 3) and 10 gold rows for it (the judge A method), measured before it counts.
3. Word order from the bank sentences: shuffling, the code grading, the page. No AI requests.
4. Word order made by the AI (prompt, solver, a blind hand check on a copy, with a request cap), and its grader prompt
   with 10 gold rows.
5. The capitalization bank (written by Claude, one subagent reviews it).

## Questions for Catarina

1. Fix the error: start from the gap exercises with a confirmed trap (no AI, reviewed sentences), and add AI-made ones
   later? **My recommendation: yes.**
2. Fix the error: the answer box starts with the wrong sentence, and I edit it (instead of typing it all again)?
   **My recommendation: yes** (it tests the skill, not my typing).
3. Word order: when I do not use exactly the given words, the app says "Use all the words, and only these" and saves
   NOTHING (it is not a try)? **My recommendation: yes** (it is a typo, not a word-order mistake).
4. The AI grading of the two new types counts for mastery only after its 10 gold rows agree at 90% or more (like rule
   7 of PLAN.md); until then, only the answers graded by code count? **My recommendation: yes.**
