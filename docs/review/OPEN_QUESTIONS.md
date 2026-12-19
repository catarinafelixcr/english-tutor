# Open questions for Catarina

Everything Claude is not sure about, in one place (your request of 2026-12-16). We go through it together later. Nothing
here stops the work: "Until then" says what the app does now.

## Decisions

| # | Question | Claude's suggestion | Until then |
| --- | --- | --- | --- |
| 1 | May one subagent label the 10 Fix the error test answers (`eval/gold_fix_error.csv`)? | Yes: the plan asks for a second, blind opinion | AI grades in Fix the error do not count for your score |
| 2 | The same for Writing: the 20 test texts (`eval/gold_writing.json`) have only Claude's labels. May one subagent check them? | Yes | The numbers are "against Claude's design" |
| 3 | Word order made by Gemini is on for 3 skills (indirect_questions, adverb_position, phrasal_verbs_separable). Keep it? | Keep it (under 30% bad) | On |
| 4 | The 4 rules of Fix the error (sentences from confirmed traps; the box starts with the wrong sentence; a change outside the mistake saves nothing; AI grades count only after 10 gold rows at 90%). Do you agree? | Agree | Built like this |
| 5 | DESIGN.md Q3 (level colours), Q5 (exercise types not built yet), Q6 (the status words "needs work"...) | Decide after your browser test | Claude's choices |
| 6 | Verb to be has a Portuguese clue now: "I ___ (ter) 32 years old". Do you like it, or is it too much help? | Keep it: without it many sentences had two right answers | Clue on |
| 7 | Writing: a text with mistakes counts as 1 answer of the daily goal. Is 1 fair for a long text? | Keep 1 for now | 1 answer |
| 8 | Writing: the writing prompts are a fixed list (48, written by Claude), not made by the AI. OK? | Keep: it works when Gemini is busy and costs nothing | Fixed list |
| 10 | Writing test (2026-12-18): 19 of 20 right. In w07 Gemini gave "explained me the problem" as "more natural", not as a mistake, so it does not lower the score. Change the prompt for this? | Not now: 1 in 20; look again if it comes back in your real texts | Prompt unchanged |
| 11 | past_continuous is paused: Gemini's trap (the past simple) was correct English in all 12 sentences. Claude's idea: a reviewed bank where the past simple is impossible: an action still going on ("When I left, she ___ (still / sleep)") and verbs that never take -ing ("I ___ (know) the answer"). OK? | Yes, written by Claude and reviewed by one subagent like the other banks | Built 2026-12-18 (`docs/review/fixed_bank_past_continuous.md`): say if you do not want it |
| 12 | Dictation (Step 5, part 2): the plan counts how many times I press Play, but a button inside the voice frame cannot send a number back to Python. Count nothing, or try a Streamlit Play button (a browser may refuse to speak then)? | Count nothing for now; the score is enough | Built 2026-12-19: Streamlit's own component can send the count, no library needed |
| 13 | Dictation sentences: the plan says Gemini writes them. Another way: use the sentences already in the stock (reviewed, kept by the solver), filled with their answer, at my level; no request, and the skill of the sentence is known. Which one? | The stock sentences first (no request), Gemini later for more topics | Your answer (2026-12-19, browser test): never a bank sentence in Word order or Dictation (I would remember it). Word order changed the same day. Built the same day as in PLAN.md: Gemini writes sentences only for dictation |
| 14 | Fix the error also uses copies of gap-bank sentences (the ones with a confirmed trap). Your rule for Word order and Dictation (never a bank sentence: I would remember it) may fit here too. Change it? | Yes for the same reason, but it leaves Fix the error with only the Gemini sentences (92 checked) and capitalization: maybe keep the copies until there are more | Your answer (2026-12-19): keep the copies, and the 7-day rule works across all exercise types. Built the same day |
| 9 | Do you want learning notes about: the order of the fields in an AI answer (why it changed the result), building the corrected text in code, and the browser's voice in a Streamlit frame (Web Speech API, `components.html`)? | Yes, both are useful | Not written |

## Things only you can do

- Review the 65 trap explanations in European Portuguese: `docs/review/trap_whys_pt.md` (written 2026-12-18; you
  can judge Portuguese). After your OK they go into the code.
- Your browser test on the test copy (`python -m scripts.run_test_app`): Steps 2, 3 and 3b, and now Writing. The
  checklist is in `docs/review/2026-12-04-look-and-feel.md`.

## Not done, on purpose

- `word_choice` mistakes found in Writing as new trap candidates (PLAN.md, Part 3b, "later").
- 2 skills have only 2 to 4 unused Gemini sentences: there_is_are and past_continuous. 26 more skills have a reviewed
  bank since 2026-12-16. past_continuous is hard for a bank: "I watched TV when she called" can also mean "after she
  called".
- Bank sentences have no topic. So with "any skill" and a topic chosen (for example travel), Practice uses only the
  skills that still come from Gemini, and needs more requests. With more banks this matters more. Suggestion: give each
  bank sentence a topic, or let "any skill" use the banks also when a topic is chosen. You decide.
- Many native speakers say "This is the first time I'm eating sushi". The bank teaches "I have eaten" and sends "am
  eating" to the AI grader. Not checked yet: does the grader call it clearly wrong?
- The explanation you reviewed for do + exercise says "With exercise and sport, English uses do". It is not true for ball
  sports (play football). Suggestion: "With exercise and yoga". Not changed, because it is your reviewed text.

## New on 2026-12-19 (second part)

- **The voice part of Speaking** needs the library `faster-whisper` (free, works offline, downloads a model of about
  150 MB or more). Until you say yes, the conversation is typed and "Read aloud" is not built.
- **The 7-day rule and Gemini sentences.** The rule covers the bank sentences in every exercise type. The 92 Gemini
  sentences that exist in Fill the gap AND in Fix the error are not covered. Suggestion: cover them too.
- **Reviews and the score.** A review less than 7 days after the last time does not count for mastery. Built this way;
  say so if you want every review to count.
- **Restore a backup from the app.** Not built, because it replaces your data. Suggestion: a button in Settings that
  first makes a copy of the data you have now.
