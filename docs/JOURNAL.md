# Project journal

The diary of this project: what I did, why, and what I decided.
Newest entry at the top. One entry per work session.

---

## 2026-12-22 - The first real voice test (Claude alone)

- **What:** I installed the Microsoft Visual C++ Redistributable, so the voice engine starts. Claude tested voice to text
  for real, without the browser: 5 sentences read by the Windows voice (System.Speech, part of Windows, no new
  library) into WAV files, transcribed by the real small model, checked by the Read aloud code on a temporary database.
- **Problem found:** every recording failed: faster-whisper 1.2.1 opens files with `av`, using an option that `av` 19
  removed. The tests had a fake model, so they could not see it.
- **Fix, and why this one:** the app reads the WAV file itself (Python's `wave` + numpy) and gives Whisper the sound as
  numbers: 16,000 a second, one channel. `st.audio_input` always gives WAV, so the app no longer depends on `av` at all.
  Pinning an older `av` would also work, but it can break again with the next update.
- **Result:** 5 of 5 sentences exact, about 2 seconds each (1.5 s to load the model once). A recording with other words
  ("She is a teacher in Porto." for "She is a doctor.") gives 50%, wrong, missed word "doctor".
- **Still mine:** Read aloud in the browser with my own voice, and the spoken job interview (Step 9 "Done when").

---

## 2026-12-20 - Restore a copy, explain it another way, the graders again (Claude alone)

- **What:** four small items of the plan that needed no decision from me: put an old copy of the data back (Settings),
  "Explain it another way" (Learn), a second run of every grader on its dev rows, and the chart "before and after a
  lesson" (Progress). Details: `docs/review/2026-12-20-session.md`.
- **Why a safety copy before a restore:** a restore writes over the data. The data as it is now goes first to
  `data/backups/`, never to the backup folder, because that folder keeps only the last 10 copies and a safety copy could
  push out a real one. So a restore can always be undone.
- **Why the AI explanation is saved:** one text is paid once (the free tier has a daily limit, rule 5), and the table
  `lessons` was made for this in Step 1 and never used.
- **Why it says "not reviewed":** the cards are reviewed, the AI text is not. In the first 7 texts I found one wrong rule
  ("a part of the day → in" forgot "at night", which the card has). The prompt now says to keep every exception of the
  card; in the next 9 texts I found no wrong rule. One "Portuguese" text came back in English, so the code now refuses a
  Portuguese text with no Portuguese words.
- **Why only the dev rows again:** the unseen rows are graded only once, with the final prompt; grading them again would
  make them "seen". The second run shows the noise: every grader within one answer of its first run.
- **Problems:**
  - pandas turns a missing number (None) into NaN, so the lesson chart would have crashed on a skill with no answer
    before the lesson. A test found it; the chart now checks with `pd.isna`.
  - Gemini was busy 5 times during the grader runs; `--resume` finished each run.
  - My mistake: a commit had a "Co-Authored-By: Claude" line, against rule 8. Fixed in part 2 (below).
- **Part 2, after my answers:**
  - **The Claude line:** a backup tag first, then only the messages rewritten (`git filter-branch --msg-filter`), the
    code checked identical (empty diff between the tag and main), pytest, then `git push --force-with-lease`: the
    lease refuses the push if GitHub changed since I last looked, so nobody's work is overwritten. A commit-msg hook
    now refuses such a line before the commit exists: a rule in a file can be forgotten, a hook cannot.
  - **The switches:** one filter in `db.save_attempts()`, the one door every answer goes through, so no section can
    forget it. Writing and Speaking drop the slips before they build the rows, so a text with only a slip gets one
    correct row (my rule). If a list of only slips ever reaches the database, it is refused, never lost in silence.
  - **The Portuguese trap whys:** the key is the reviewed English text, because every exercise keeps that text; the
    pair's Portuguese word is not unique (several "fazer → do").
  - **Two charts:** seconds per answer (the median, so one slow answer does not move it) and AI requests per day.
  - faster-whisper waits: about 566 MB to download.
- **Part 3, after my yes to faster-whisper:**
  - `models/` went into `.gitignore` BEFORE the download (checked with `git check-ignore`), then the small model
    (486 MB) into `models/faster-whisper-small`. A folder in the project is easy to find and to delete.
  - **Problem:** the engine (`ctranslate2.dll`) does not load: Windows has no Microsoft Visual C++ Redistributable
    (`msvcp140.dll` is missing; Python brings only `vcruntime140.dll`). It is a Windows install with an administrator
    click, so it waits for me. The model was downloaded without the engine (`huggingface_hub.snapshot_download`).
  - **Read aloud:** the 100 reviewed card examples are the sentences (no AI writes them); the dictation code compares
    the words. One attempt with the skill `speaking`: never in a grammar score, never in Review.
  - **A spoken conversation turn:** the app writes what it heard in a box; I can fix a misheard word, then send.
  - The library is imported only when a voice is transcribed, so the tests and the rest of the app never load it.
- **Part 4:** learning note 022 (speech-to-text on my computer), and the chart "How good the AI graders are" (complete
  runs of `eval/results.csv` only: a run stopped by a busy Gemini has fewer rows and would look like a worse prompt).
  Then I stopped: what is left needs me (browser tests, the C++ runtime, DESIGN.md), an account (Groq, the online
  version), or is an optional idea (more charts, the long text with gaps, Reading) that I should choose first.

---

## 2026-12-19 - Six new pages: Listening, Translate, Review, Progress, Speaking, Settings (Claude alone)

- **What:** question 14, then Steps 5 to 8 of the plan, the typed half of Step 9 and a part of Step 10. The numbers, the
  decisions and what I must look at: `docs/review/2026-12-19-session-2.md`.
- **Why two AI requests for a new Translate item:** one request sometimes gave wrong English as the right answer. A second, separate
  request that only reviews found those mistakes. The writer does not see its own mistakes; a new reader does.
- **Why the code decides:** in every new grader the AI only says what it sees (which fact, which mistake, same meaning or
  not). The code turns this into the verdict, so the verdict and the explanation can never disagree.
- **Why unseen answers:** the prompt was improved on one part of the gold answers, and the other part was graded only
  once, at the end. If not, the number only shows that the prompt learned those answers.
- **Review has no memory of its own:** the schedule is computed from the saved answers each time. If I report a wrong
  grade, the sentence leaves the reviews by itself.
- **Problems:**
  - Fix the error took 7 seconds to open the first time: 1,120 sentences were saved one by one, each in its own
    transaction. In one transaction: 0.1 seconds.
  - The menu showed no number of reviews until Home was opened. Seen only in the real browser, not in the tests.
  - The chart labels were cut on the left. Also seen only in the browser.
  - In the conversation the AI forgot to ask a question in 3 of 4 turns. With its own field for the question, it asked
    every time.
- **Then I read the new code again and found 6 bugs** (each one has a test that failed before the fix):
  - Review brought back old sentences that must never come back (an old Gemini sentence of a skill that now has a
    reviewed bank). Now the mistake comes back as a new bank sentence, so it is not lost.
  - A review left halfway appeared in place of a lesson, or of a normal sentence.
  - When the app stayed open since yesterday, a review could show yesterday's result.
  - In the middle of a lesson, opening another page ended the lesson. Why: Streamlit forgets the value of a widget when
    its page is not on the screen. Now Practice keeps its own copy of the choices.
  - For the same reason, the level went back to the starting level, and "Try again mode" went back to on.
  - In Speaking, a turn that was too long was lost. Now the text stays on the page, to copy.
  - Also: with 800 mistakes, each click would cost 0.55 s in Review. Now 0.17 s.
- **A "Later" button in Review:** when the AI was busy and could not check an answer, that sentence blocked all the other
  reviews. Now it waits until the others are done. Nothing is saved, and it stays due.
- **My new tests used 6 real Gemini requests.** They opened the Practice page with an empty stock, so the page asked for
  new sentences. Nothing showed it: I only saw the counter go up. Now no test can reach the real AI, and a test that
  tries fails. My first version of this block only stopped the request and the test stayed green, because the app turns
  every AI error into a message. I saw this only because I tested the block itself.
- **Gemini:** 392 requests today, under my limit of 400.

**The missing tests (end of the session).** I measured which lines of `db.py`, `mastery.py`, `srs.py` and `answers.py` the related tests never run: 20 lines. 10 new
tests now cover them (`tests/test_last_gaps.py`). They found no bug in the app.

## 2026-12-19 - Nine fixes from the browser test

- The browser test (by my reviewer, on the test copy) found no app error, and 9 things to fix. All 9 are built, in my
  order, test first where it was logic. Details: `docs/review/2026-12-19-session.md`.
- The biggest one: in "try again" mode the final result explained only the last try. A trap on try 1 ("you start")
  was never explained when try 2 was right. Now the first try, the one that counts for mastery, is always explained,
  and later tries get a short line only when the mistake is new.
- Word order no longer uses gap-bank sentences (I remember them). The old copies stay in the database, so no data is
  deleted; the code just never chooses them. The same rule will hold for dictation.
- A new code check for Gemini batches: the hint must not name a person ("the manager") who is not in the sentence.
  Measured first: 11 of 407 Gemini hints, about half only a synonym. Kept anyway: "when in doubt, drop".
- Small page fixes: a writing prompt is shown at once, the Practice choices start closed, Learn counts "started" skills
  and shows one mistake per sentence, Home has "Start practice" and no "Step 7" texts.
- Open question: Fix the error also copies gap-bank sentences (OPEN_QUESTIONS #14).

## 2026-12-18 - The Writing test finished (Claude alone, "continue")

- First, the banks for present_simple and indirect_questions were committed (the run of 2026-12-16 stopped before it).
- The Writing test with the final prompt is done: **19 of 20 texts right**, 33 of 34 mistakes found, 0 invented, the 7
  perfect texts clean (14 Gemini requests). The 3 texts the older prompts missed are right now: writing the natural
  version first worked.
- The one miss: "explained me the problem" was given as "more natural", not as a mistake. Not changed: one text is not
  a reason for a new prompt. In OPEN_QUESTIONS.md.
- Step 4 is not ticked: its "Done when" also needs your browser test.
- Next "continue": reviewed banks for **adverb_position** and **inversion** (30 + 30), no Gemini. Trick: the adverb
  clue gives the verb first, "(forget / always)", so copying the clue gives the mistake.
- Same "continue": reviewed banks for **mixed_conditionals** and **modals_deduction** (30 + 30). Lesson: a time word
  in the same clause ("yesterday", "last night") makes a trap wrong in every reading; "during the night" was not enough.
- Refill (57 Gemini requests, after a backup): 41 good sentences kept, 16 reported. Every past_continuous sentence was
  bad, also the 3 older ones, so rule d paused the skill by itself. Lesson: the typical trap of a skill must be wrong
  in every reading, or neither Gemini nor a bank can use it.
- Next "continue": a reviewed bank for **past_continuous** (30), with a new design: only sentences where the past
  simple is impossible (an action that never ended, or a verb that never takes -ing). The skill is back in Practice.
- The 65 trap explanations in European Portuguese, written for my review (`docs/review/trap_whys_pt.md`), not in the
  code yet: I can judge Portuguese, so this review is mine.
- Step 5, part 1 (I said "do everything you can"): the Listen button on Practice, Writing and Learn, with the browser's
  own voice, British or American (Home), normal or slow. No library, no AI. Not tested in a real browser yet.
- Step 5, part 2, only the comparison (`tutor/dictation.py`, no AI): word by word, score, verdict, missed words. The
  page waits for two decisions (questions 12 and 13).
- Second refill (27 requests): 32 good, 29 reported. conditional_third had the same problem as past_continuous: its
  trap "would + verb" is a correct mixed conditional when the result can be now or later. So it got a reviewed bank
  too (30), where each part with a gap has a past time word. Lesson again: a trap must be wrong in every reading.
- Left: there_is_are and past_continuous. past_continuous is hard: "I watched TV when she called" can also mean "after
  she called", so its typical trap is not always wrong.

: Writing (Claude alone; I asked for it)

- I said: write all your doubts down, we look at them later, and go to Writing. The doubts are now in one file,
  `docs/review/OPEN_QUESTIONS.md`.
- Built: the Writing page (`pages/writing.py`, `tutor/writing.py`), 48 writing prompts by topic and level
  (`tutor/writing_prompts.py`), a test of 20 texts (`eval/gold_writing.json`, `python -m eval.run_writing_eval`). No
  change in the database tables: the "detected" rows were planned for this since Step 1.
- Decision: the AI only LISTS the mistakes, with my exact words; the code finds them, marks them and builds the corrected
  text. So the verdict, the marks and the explanations can never disagree (different from the plan, where the AI also
  gave the verdict and the corrected text).
- Decision: the writing prompts are a fixed list, not AI, so the button works when Gemini is busy.
- A mistake the code cannot find in my text is asked again once, then dropped. If nothing is left, nothing is saved: a
  text is never called correct by accident.
- Problem (the important one): the numbers of the first test looked good (20 of 23 mistakes found, none invented), but
  reading the answers showed that 2 of the 3 missed mistakes were in the list "correct, but more natural": the app told
  me that a wrong sentence was correct. A stricter rule in the prompt was not enough. What we tried next: Gemini writes
  the natural version FIRST, compares it with my text, and lists every difference. Lesson: an AI writes its answer in the
  order of the fields, so the order is part of the prompt.
- Not finished: with the final prompt, 10 of 20 texts checked (all right); the others wait, because Gemini was busy. The
  texts with the problem above (w06, w08, w18) are among them, so we do not know yet if it is solved.
- Next "continue", same day (no requests left for the Writing test): reviewed banks for **phrasal_verbs_common** and
  **false_friends** (30 + 30), with no Gemini. The phrasal verbs show the English verb as the clue ("(fill)"), because
  with "(preencher)" the answer "complete" was right too. New idea: "gap only" sentences. "She is actually working" is
  right English, so without the Portuguese clue nobody can see the mistake: those never go to Fix the error. One
  subagent reviewed them: 14 items changed (the best catch: a library can also sell books).
- Next "continue", same day: reviewed banks for **irregular_verbs** and **dependent_prepositions** (30 + 30), no Gemini.
  The traps are "writed", "have went", "depend of". One subagent reviewed them: 7 items and both explanation texts
  changed ("We arrived from Lisbon late at night" was right English too).
- Next "continue", same day: reviewed banks for **comparatives_superlatives** and **present_perfect_for_since**
  (30 + 30), no Gemini. One subagent reviewed them: 5 items and 3 explanation texts changed. With "for", the sentence
  must show that the action continues ("for six years now"); without it, the past simple is right too.
- Next "continue", same day: reviewed banks for **conditional_second** and **common_collocations** (30 + 30), no
  Gemini. One subagent reviewed them: 13 items changed. Lesson: "If they had a car, they visited us" is right English for
  a past habit, so a second conditional needs a word like "now" to make only "would visit" right.
- Next "continue", same day: reviewed banks for **prepositions_time** and **make_do** (30 + 30), no Gemini. Make / do
  uses my reviewed explanations again. One subagent reviewed them: 17 items changed. Lesson: informal British English
  says "do a cake" and "do a quick call", so only words where "do" is never right are in the bank.
- Next "continue", same day: reviewed banks for **articles_a_an** and **relative_pronouns** (30 + 30), no Gemini. One
  subagent reviewed them: 7 items changed. Problem: in "The book what I am reading", deleting "what" is right too, but
  Fix the error cannot grade a deleted word. Solution: 5 sentences like this are only in Fill the gap.
- Next "continue", same day: reviewed banks for **present_continuous** and **articles_no_article** (30 + 30), no Gemini.
  One subagent reviewed them: 10 items changed. Decision: some sentences need the opposite answer ("I know", not "I am
  knowing"; "the Netherlands"), because a bank where every answer follows one pattern teaches the pattern, not the rule.
- Next "continue", same day: reviewed banks for **prepositions_place** and **present_perfect** (30 + 30), no Gemini. One
  subagent reviewed them: 8 items changed. Decision: no sentences with already, just, yet or ever, because American
  English also uses the past simple there, so the trap would not always be wrong.
- Next "continue", same day: reviewed banks for **phrasal_verbs_separable** and **wish** (30 + 30), no Gemini. One
  subagent reviewed them: 14 items changed, most of them with more right answers ("I wish you could have been there").
  Found: bank sentences have no topic, so "any skill" with a topic chosen uses only the Gemini skills. Not changed.
- Next "continue", same day: reviewed banks for **conditional_first** and **too_enough** (30 + 30), no Gemini. One
  subagent reviewed them: 9 sentences are new. Lesson: "if you will ..." is right English when will means "want to", so
  the trap "if + will" is safe only with things nobody decides (rain, news, a lost passport).
- Next "continue", same day: reviewed banks for **present_simple** and **indirect_questions** (30 + 30), no Gemini. One
  subagent reviewed them: 9 items changed. 10 tests used present_simple as a Gemini skill; now they use past_simple.
- Details: `docs/review/2026-12-16-session.md`.

## 2026-12-16 - a reviewed bank for verb to be (Claude alone, "continue")

- 30 sentences for to_be, for Fill the gap and Fix the error, with no Gemini (`docs/review/fixed_bank_to_be.md`). Why: the
  browser test of Step 3 needs about 11 sentences and the stock had 6; 2 refills on 2026-12-15 gave only 1.
- Decision: the clue is the Portuguese verb ("I ___ (ter) 32 years old"), because with no clue "became" was right too.
- Problem: "Write the Portuguese word in brackets in English" asks for "have" when the clue is "(ter)". The instruction
  now says that the Portuguese shows the meaning (for every skill with a Portuguese clue).
- Problem: 74 tests failed, because they used to_be as an example of a Gemini skill. They use there_is_are now.
- One subagent reviewed the bank: 5 items and 2 explanation texts changed. The best catch: "So it is is, not has".
- A new test plays the Step 3 "Done when" with no AI. 1288 tests, 0 Gemini requests.
- Next "continue": refill, 47 requests in two runs, Gemini busy: 8 new sentences, 6 kept after reading them (#929 and #930
  reported: "stored" / "removed" fit too). I stopped, because failed requests use the daily limit too. Suggestion: write
  reviewed banks for the skills with the fewest sentences (phrasal_verbs_common, false_friends) instead of waiting.
- Details: `docs/review/2026-12-16-session.md`.

## 2026-12-15 - word order for too / enough and have something done (Claude alone, "continue")

- 32 sentences written by hand (16 per skill, `tutor/word_order_bank.py`), because Gemini's were bad too often
  (10 of 15 and 3 of 7 on 2026-12-14). No AI: graded by code.
- What we learned: some grammar cannot be tested fairly with word order, because the same words make a second correct
  sentence: "I had my hair cut" = "I had cut my hair", "He drives too fast" = "He drives fast too". The bank never uses
  these forms ("She is having her hair cut", "too tired to cook" are safe), and a test guards it.
- One subagent reviewed the bank (2 to fix, 3 doubtful): all 5 changed. 1273 tests, 0 Gemini requests.
- Next "continue": a script did my browser test on a copy of the database, with a fake AI. No crash, but it found that
  Word order offered 49 skills when only 8 have sentences (Fix the error: 13 empty ones). Now each exercise type shows
  only skills with sentences; a lesson is always fill the gap; a busy Gemini never blocks word order with "Any skill".
- Refill of 8 skills with few sentences (53 requests, Gemini busy most of the time): 8 good new sentences. 4 skills
  (modals_obligation, have_something_done, used_to, passive_reporting) need a reviewed bank: their sentences almost
  always have two right answers ("have to" / "must"). have_something_done is paused in Fill the gap (rule d).
- Next "continue": reviewed banks for **modals_obligation** (30) and **have_something_done** (24), in
  `tutor/fixed_bank_more.py`; both work in Fill the gap and Fix the error, with no Gemini. One subagent reviewed them:
  19 of 54 changed, mostly because the "wrong" sentence could be correct English ("We had checked our passports").
  Lesson: in Fix the error there is no clue, so the sentence itself must prove that the trap is wrong.
- Next "continue": reviewed banks for **used_to** (30) and **passive_reporting** (24), the last two skills with no
  sentences. The used_to clue has "use" in it, because with only "(live)" the answer "lived" is right too. One subagent
  reviewed them: 3 must fix and about 14 doubtful, fixed. The best catch was in my explanation: "use to live does not
  exist" is false, because "didn't use to live" is right.
- Verb to be: 2 more refill tries (12 requests), 1 new sentence (#923), 6 in stock.
- Details: `docs/review/2026-12-15-session.md`.

## 2026-12-14 - word order made by Gemini (Claude alone, "do as much as you can")

- Part 4 of the plan: `tutor/word_order_ai.py`. Gemini writes 5 sentences on one skill with every other natural order;
  the code checks each item; a blind solver sees only the mixed words and drops an item when it finds an unlisted
  order; grading stays in code (so no grader prompt and no gold rows were needed).
- Experiment in 3 rounds on a copy of the database (73 requests, blind labels by Claude). Kept items: 50% bad, then
  33%, then 17%. The cause was almost always a word or clause that can move to the start ("now", "on Sunday",
  "before I start", "please"): Gemini writes them even when told not to, so the code refuses them. inversion never
  suits word order (an inverted sentence has a normal order with the same words). The first solver prompt dropped
  good items (it listed wrong English and orders that change the meaning); the stricter one dropped 5 bad of 6.
- On in Practice (rule: under 30% bad, my rule for paused skills): indirect_questions, adverb_position,
  phrasal_verbs_separable. Off: have_something_done, too_enough. Never: inversion.
- Details: `docs/review/2026-12-14-session.md`. 1246 tests. Commits `34fd668`, `0920769`, `6c849b1`.
- Later the same day ("continue"): **fix the error for more skills** (`tutor/fix_error_check.py`). No new sentence is
  created: 117 Gemini gap exercises have a trap nobody confirmed (34 skills). A blind fixer sees only the wrong
  sentences (the gap filled with the trap) and writes every natural correction; a sentence is kept only when every
  correction is the right sentence. Why this way: the trap may be correct English, and a sentence with two fixes is a
  bad exercise; the fixer catches both, with no new creation prompt. Experiment on a copy (25 requests, blind labels
  by Claude): kept 3 bad of 95 (3%), dropped 6 bad of 22 (the fixer also drops good ones: fine, when in doubt drop).
  The 92 kept sentences labelled good went into the real stock from the labelled file (`--apply`, no new request,
  backup first); the other 25 never come back. 1257 tests. Commit `ec125f9`.
- Next "continue": my rule 4 of 2026-12-11 was never built. Now a fix-the-error (or word-order) answer graded by the
  AI does not count for mastery until that AI grading agrees with 10 gold rows at 90% (`mastery.
  AI_GRADING_NOT_TRUSTED_YET_TYPES`); answers graded by code (exact match, a confirmed trap) still count. Under the
  result a small line says "Graded by the AI: in Fix the error this does not count for your score yet." 1260 tests.
- Next "continue": the 10 gold rows for fix the error (`eval/gold_fix_error.csv`, real stock sentences, answers the
  code cannot grade; `python -m eval.run_eval --gold eval/gold_fix_error.csv`). Only my design labels so far (the
  plan says judge A too, a subagent, which CLAUDE.md does not allow without asking). Gemini (10 requests): **8 of 10**
  with the design labels, never a wrong answer called correct. Misses: "buyed" (the plan's rule: past simple right +
  irregular_verbs; Gemini: wrong) and "said to my colleague" (correct English; Gemini: wrong). Under 90%: the AI
  grades of fix the error still do not count. Gemini requests today: 108. 1262 tests.
- Next "continue" (no answer about judge A, so not used): **Match each sentence to its rule** on the Learn page
  (`tutor/matching.py`). 3 groups of rules (present and past tenses; conditionals; must, have to and can't), 2
  sentences per rule each round, a select box per sentence. A bank written by Claude, reviewed by one subagent: 2
  weak deductions replaced, the label "past to now" changed to "experience or result, no time said" (it did not
  match the sentences). Saved as study rows, never scored (the same reason as sorting: a few choices can be a guess).
  Each sentence uses only one form of its group, so it has one rule. No AI. 1270 tests. Commit `f862425`.
## 2026-12-13 - word order and capital letters (Claude alone, "continue, do everything you can today")

- **Word order** (part 3 of the plan, `tutor/word_order.py`): the words of a reviewed bank sentence in a mixed order,
  and I type the sentence. Why only 43 sentences of the 72 in adjective_position and questions_negatives: many have a
  second natural order ("In winter I wear warm clothes" = "I wear warm clothes in winter"), and with no AI the code
  must know EVERY correct order. So each chosen sentence has its other natural orders written by hand
  (`OTHER_NATURAL_ORDERS`); sentences with too many orders (or a colon, or a long tail of time words) were left out.
  One reviewer subagent checked the list: no wrong order, no sentence to drop, 3 missing orders added.
- Grading, all in code: a listed order = correct; the same words in another order = wrong (error type word_order);
  other words = nothing saved, "Use all the words, and only these" (my answer 3). The mixed words are in small letters
  except "I" and names, a question shows "?", and the mix is never a correct order (fixed seed per sentence).
- **Capital letters in fix the error** (part 5, `tutor/capitalization_bank.py`): 30 sentences, each with one word that
  needs a capital in English and not in Portuguese (days, months, languages, nationalities, I). Reviewed by one
  subagent: 2 sentences changed (a second "I" gave the answer away; "forgot my keys at home" is a Portuguese-ism)
  and 2 whys made clearer. For this skill only, capital letters are compared exactly (PLAN.md): "monday" is wrong by
  code with the reviewed why. Every other skill still gets "monday" as correct + a detected capitalization row. The
  bank is NOT a fixed bank, so capitalization never appears in fill the gap; "Capital letters" is in the skill list
  only for Fix the error.
- Part 2 of the plan (a fix-the-error grader prompt) turned out not to be needed: fix the error cuts out the gap
  words and uses the tested gap grader, also for future Gemini sentences.
- 1221 tests. No Gemini request. Commits `3ad601a`, `b7a391a`.
## 2026-12-11 - fix the error, part 1a (Claude alone, "continue")

- My "continue" after the 4 questions of the plan (`docs/review/2026-12-10-plan-two-exercise-types.md`) was read as
  yes to Claude's 4 recommendations.
- `tutor/fix_error.py`: a fix-the-error exercise is a COPY of a gap exercise with a confirmed trap (exercise_type
  `fix_error`, model `fix_error_from_trap`). I see the gap filled with the trap; the code cuts my sentence at the gap
  and grades those words with the normal gap grading (code, the confirmed trap, then the tested gap grader). Why a
  copy: no new column, no new prompt, and the grader that already passed the gold file (92%) does the work.
- Two traps avoided: the copies have their own model name, because the bank code finds its items by the model
  `fixed_bank` (a copy would have come back as a gap item); old Gemini sentences of bank skills get no copy.
- On a copy of the database: 220 copies, all from the 7 reviewed banks (no Gemini exercise has a confirmed trap
  yet). 21 tests, 1174 in all. No request.
- Part 1b, the page: "Fix the error" in the exercise selector. The box starts with the wrong sentence (my answer 2);
  a change outside the mistake saves nothing and says so (my answer 3). The exercise type is now one of the page
  filters (before, switching the type would have kept the old sentence). With "any skill", a skill is chosen at random
  first (the 40 questions_negatives copies were saved in a row). 9 more tests, 1183 in all.

## 2026-12-10 - the explanation review (Claude alone, "continue")

- PLAN Step 2 Part 4, "Explanation review": the 42 different explanations of the final grader (`gap_grade@118f33` and
  checklist b, from the AI log, wrong and partial answers only). **0 wrong grammar terms. 3 of 42 state a rule that is
  wrong or too strict**, always together with a too-strict verdict: "we do not take a decision" (wrong: it is British
  English), "every check-up shows the present" (a past habit fits too), "already + the past simple is wrong" (it is
  normal American English). **2 small Portuguese mistakes**: "em este month" (Portuguese says "neste mês"), "fazer and
  dar might be used" for a mistake (Portuguese: cometer / fazer um erro).
- What protects me: the reviewed rule card under the result, and "Report a problem". An idea for later (not built): add
  British / American pairs to the grader prompt ("take / make a decision", "already + past simple").
- PLAN Step 2 Part 3b, one demo batch per clue type (21 requests, a copy, a blind check): **14 good of 22** (the first
  demo of 2026-11-19: 13 of 29). none and portuguese all good; too_enough wrote "as ... as" again (a new code check:
  the clue needs too or enough); prepositions_place lost points to British "in" (in reception, in Oxford Street).
- PLAN Step 2 Part 4, the blind effort comparison for CREATING sentences (8 skills, the same skill and topic in both
  arms, 41 requests, a copy, Claude's blind labels): **default 6 bad of 33 (18%), low 6 bad of 28 (21%): no clear
  difference**, so the creation effort does not change. The bad ones are the usual kinds: "This morning" with the past
  simple (the present perfect fits too), "have to" next to "will have to", odd make / do pairs.
- PLAN Step 2, Experiment A2: the English rule card of the tested skill in the grader prompt, on the 35 dev rows
  only (`scripts/card_grade_experiment.py`, 45 requests, two pauses for Gemini 503). **With the card: 31 of 35
  (88.6%, kappa 0.78). The real prompt: 33 of 35.** The card made the grader STRICTER: 2 more right answers
  graded wrong (g46 "was believed", a form the card does not show; g28 "written" for "was written", partial →
  wrong). Never a wrong answer called correct. Recommendation: do not add the card to the grader prompt (it already
  shows under the result). The real prompt is not changed.

---

## 2026-12-09 - the spelling bank, the plan for "Sort the sentences" (Claude alone)

- Spelling (my decision (b)): a fixed bank of 30 Portuguese cognates whose English spelling misleads ("(profissional)"
  → professional; the trap is the Portuguese-shaped spelling). The subagent review found 5 synonyms ("hard", "flat",
  "photo"...) that would have been graded by the AI: replaced or accepted. Now spelling exercises test spelling, not
  vocabulary.
- The plan for "Sort the sentences" on Learn (my decision (b)): 4 pairs with one clear column, 48 reviewed sentences
  in code, saved as `study` rows that never change a score. `docs/review/2026-12-09-session.md`.
- Built the same day: the box on the lesson page of the 5 twin skills (the subagent review fixed 1 sentence: "We knew
  each other for ten years" also fits). 1150 tests.

---

## 2026-12-07 (part 7) - the grader passes: 46 of 50 (Claude alone, after my decisions)

- My decisions: yes to checklist b; (b) for the sorting exercises (a study activity on Learn, never scored); (b) for
  spelling (a fixed bank of words Portuguese speakers misspell).
- The grader prompt is now `gap_grade@118f33` (checklist b). **Holdout, graded ONCE: 13 of 15 (86.7%, kappa 0.75).
  Dev: 33 of 35 (94.3%, kappa 0.89). All 50 rows: 46 of 50 (92%)**, above the PLAN line of 45. No wrong answer was
  ever called correct. The holdout is now used and is never graded again for prompt work.
- The 2 holdout misses are the same patterns as before, strict, never lenient: a slip of another skill
  ("must have forgot") and a form that is also right ("take a decision", British English).

---

## 2026-12-07 (part 6) - all paused skills back, a better grader prompt to decide, 19 of 20 skill fit (Claude alone)

- **Queue task 3 done: 0 paused skills** (13 in the morning). Back by their blind checks (under 30% bad): present_simple,
  there_is_are, conditional_first, conditional_third, irregular_verbs, modals_base_verb, present_continuous (a new
  "now" signal check), adverb_position (the real prompt, 6 of 29). past_perfect became a fixed bank (30 items, 4 fixed
  in review). The adverb clue rule changed nothing (Gemini ignored it).
- **Grader prompt experiment** (dev rows only, real prompt unchanged): checklist b gives 33 of 35 (94.3%, kappa 0.89)
  against 30 of 35 for the real prompt, and never calls a wrong answer correct. Checklist a was stopped: it graded
  "think" for "thing" as a spelling slip. **My decision is needed** before the holdout.
- **Skill fit (PLAN Step 2):** 19 of 20 random stock sentences test the skill that was asked. The miss is systematic:
  every `spelling` exercise is a translation ("(papel)" → paper). A question for me.
- Gemini today: 337 requests (my limit for today: 430). Busy (503) answers again used many requests.

**Lessons**

- A grader instruction that makes Gemini kinder can make it too kind: a checklist must say what is NOT a slip.

---

## 2026-12-07 (part 5) - working alone: effort decision, code checks, 3 new banks (Claude alone)

**What was done**

- New rule from me: Claude does not wait for "continue"; it keeps going and saves the state in `docs/review/STATUS.md`.
- **Part 4, queue task 2:** all 35 dev rows with low effort: 30 agree with gold. The default effort: 27 of 31 graded
  (it cannot reach 32), so by my rule **the grader stays on low**. Both efforts miss the same 5 rows, always strict (a
  right answer graded down): the prompt must change, not the effort. `.env` was never read or changed (the effort
  was set for one run in the process environment).
- **Queue task 3, no-request parts:** `tutor/skill_checks.py` in every new batch (a negative answer needs "not" in the
  clue; past_perfect without before / after; conditionals accept the other modals; irregular verbs checked against a
  table). Three new fixed banks, each reviewed by one subagent: subject_pronouns (2 fixed, no trap), uncountable_nouns
  (9 fixed), future_forms (18 fixed, B1). Their dead frames removed. 9 skills are still paused: their experiments
  need requests (tomorrow).

**Problems and how they were solved**

- Gemini was busy (503) for much of the day: busy rows used about a third of the requests.
- The bank reviews found real mistakes: 4 future_forms traps were correct English ("We fly to Madeira on Friday",
  a timetable), and 9 uncountable items allowed "was". A trap that is correct English would grade me wrong: the
  review is worth its cost.
- Two hints shared a word with the answer, and two sentences had "!": the existing tests caught both.

**Lessons**

- A trap must be wrong in EVERY reading, not only in the one the writer had in mind.

---

## 2026-12-07 (part 4) - "Working alone" in CLAUDE.md, questions_negatives bank in the code (Claude alone)

- CLAUDE.md has a "Working alone" section: on "continue", Claude does the next 1 or 2 tasks of the queue and stops with
  a short summary; at most 150 Gemini requests a day; commit only on pytest's own exit code 0.
- Queue task 1 done: the 40 reviewed questions_negatives items are in `tutor/fixed_bank.py` (no Gemini for this skill;
  traps graded by code with the reviewed whys; the negatives also accept "does not" / "did not"). Its old Gemini
  sentences leave the stock, and a bank skill is never paused, so rule d now pauses 12 skills.
- Two old bank tests were adapted, not loosened: the bank size is per skill (30, 30, 40), and only questions_negatives
  may start with the gap (a question does). Effect: "do you drink" with a small d = correct + the capitalization
  reminder, like every gap at the start of a sentence.
- Note for queue task 2: switching the grader effort means changing `AI_REASONING_EFFORT_GRADE` in `.env`, and `.env`
  is on the stop list. Claude will measure and decide with the rule, then ask me to change the line.

---

## 2026-12-07 (part 3) - the holdout split, Gemini's first gold numbers, the paused skills grouped (Claude alone)

**The holdout split is drawn ONCE and never again.** `python -m eval.run_eval --make-split`, seed **20261119**
(`evaluation.HOLDOUT_SEED`): 35 dev rows and 15 holdout rows, each verdict type in both (dev 9 correct, 5 partial,
21 wrong; holdout 4, 2, 9). Holdout rows: g04, g06, g14, g17, g19, g24, g30, g31, g34, g35, g38, g39, g42, g50, g57.
Prompt work uses only the dev rows; the holdout rows are graded once, at the end, with the final prompt. The script
refuses to draw again (the split column is already full).

**What was done**

- `run_eval.py` got `--max-requests` (required for a Gemini run), like the other scripts.
- Gemini (the grader of the app, `gap_grade@162efc`, effort low) on the dev rows, limit 40: **37 used, 22 of 35 rows
  graded**. Gemini was busy (503) many times, and busy rows use requests too. The 12 B2 / C1 rows and g03 are not
  graded yet.
- On the 22 rows: **20 agree (90.9%, kappa 0.81)**; detected skill 20 of 22. Both verdict mistakes are strict (a
  right answer called wrong); Gemini never called a wrong answer right. Pattern 1: a slip of another skill graded
  wrong ("losed", "cleanes"); pattern 2: a tense the sentence allows graded wrong ("helped"). Both rules are already in
  the prompt. Details: `docs/review/gemini_dev_run_2026-12-07.md`.
- An eval bug fixed (test first): a capitalization slip graded by the code did not record its detected skill.
- The 13 paused skills grouped by cause (open tense, another form right, clue and answer do not fit, closed set →
  bank), with a fix and a request cost each: `docs/review/paused_skills_2026-12-07.md`. 10 of the 13 were paused only
  by sentences made before the blind solver joined Practice.

**Lessons**

- A request cap must count the failed requests too: 503 answers used about a third of the cap.
- Read the reason of an "invalid answer": g03 was not a broken request, Gemini graded a typo as wrong twice and the
  schema refused it.

---

## 2026-12-07 (part 2) - 50 gold verdicts, 51 sentences reported, code health done (Claude alone)

Details: `docs/review/2026-12-07-session.md` (second part).

**What was done**

- I turned Smart App Control off again: pandas loads. The waiting changes passed pytest and were committed.
- **The gold file is finished**: my decision "partial = the strict rule of PLAN.md". The 7 disputed rows were replaced (g51–g57) and a second judge A (a new subagent, 0 API requests) agreed on all 7. `finalize` wrote 50 gold verdicts: 30 wrong, 13 correct, 7 partial. Remember: both labels come from Claude.
- **51 sentences reported** (backup first). Rule d now pauses 13 skills (it was 2); they keep their stock.
- **Code health**: P1, P2, P3 fixed, each with a test that failed first. P4 was not a bug (no failing test possible); only its dead `if` went. Dead code removed (the frames of the 2 bank skills, `get_tries`, `make_progress_text`, the A1 colour). Duplicates D1, D4, D5, D7 joined; D2, D3, D6 left (not simple).

**Problems and how they were solved**

- Claude removed `scripts/frames_experiment.py` with the dead frames, then found that two newer experiment scripts import its helpers: restored before the commit.
- One commit went to GitHub with a failing test: `pytest | tail` with `&&` continues when pytest fails, because `tail` succeeds. Fixed 3 minutes later; since then the commit checks pytest's own exit code.

**Lessons**

- A shell pipe hides the exit code of the first command: check the tool's own result before a commit.
- "Remove the dead code" needs a search of every user first, scripts included.

Tests 1149 → 1116: 3 new tests (P1, P2, P3), and the 36 tests of the removed code went.

---

## 2026-12-07 - judge A, 7 disagreements, and Windows blocks pandas (Claude alone)

Details and what I must look at: `docs/review/2026-12-07-session.md`.

**What was done**

- I could not create a Groq account, so **no judge B for now**. The judge B code stays, not run. The gold file has only 2 labels: the design label and judge A. **Both come from Claude, so they may share blind spots.** Judge B can run later if I get a Groq key; the code uses it again as soon as its file exists.
- Judge A ran: one Claude subagent with a fresh context, 0 API requests, blind (it read only its input file). It agrees with the design label on 43 of 50 verdicts (86%, kappa 0.75) and on every detected skill. 7 rows disagree: `docs/review/gold_disagreements_2026-12-07.md`.
- 5 of the 7 are "partial" (design) vs "wrong" (judge A): the design label used a wider idea of partial than my written rule. 2 are real doubts about English (g26 "will see" for a booked appointment, g49 "I wish you stopped").
- F1–F11 of the code health review fixed (docs, comments, PLAN ticks). Learning note 020 (agreement and Cohen's kappa).

**Problems and how they were solved (or not)**

- Windows started to block a pandas file ("Uma política de Controlo de Aplicações bloqueou este ficheiro"), probably Smart App Control. The file did not change; the policy did. The app, pytest and the database scripts cannot run. Claude did not change the Windows settings. The Python changes of today wait uncommitted; reporting the 51 sentences, P1–P4 and the dead code wait too.
- `run_judges compare` needs pandas, so the comparison was done with Python's plain `csv` module (the same rule).

**Lessons**

- Two judges of the same family agreed 96% when partial counts as wrong: the hard part is the definition of "partial", not the English. A rule must be written so that two careful readers apply it the same way.

---

## 2026-12-05 - code health, stock check, refill, Part 4 built (Claude alone)

My work order: 4 tasks, each with its own commit and push. Full details, every smaller choice and what I must look at: `docs/review/2026-12-05-session.md`.

**What was done**

- **Code health** (`c0b2dc9`): 2 bugs fixed with a test. A reported bank item could be saved again and come back; the grader eval sent "en" as the explanation language, Practice sends "English". Everything else (doc mismatches, possible bugs, duplicates, dead code) is in `docs/review/code_health_2026-12-05.md` for me.
- **Stock check** (`5f453d9`, no AI): 96 unanswered sentences read: 14 bad, 14 doubtful. Database not changed.
- **Refill** (`44177ef`, `50b60f3`): a new script, `scripts/refill_stock.py` (the fewest sentences first, with a request cap). 78 of 80 requests, 81 new sentences. The blind solver dropped 80 items; 6 skills kept nothing. Claude's hand check of the 81: 13 bad, 10 doubtful.
- **Part 4** (`e7292fe`, `b1f98dd`): two blind judges for the gold file. Judge A = a Claude subagent with a fresh context; judge B = Groq with its own `JUDGE_AI_*` settings. A row is kept only when the design label and both judges agree. `tutor/judging.py`, `python -m eval.run_judges`. **No judge request yet.**

**Why this way**

- I cannot judge English yet, so the gold verdicts come from three labels that can catch each other's mistakes, and a disputed row is replaced, never kept as a doubt.
- The judge never borrows Gemini's settings: a judge of the same family would share Gemini's blind spots.

**Problems and how they were solved**

- The first refill stopped after 3 "busy" answers in a row (Gemini's per-minute limit); a second run used the rest of the cap.
- A test for the request cap failed: the test was wrong, not the code (2 used + 4 possible = 6 is not over a cap of 6).
- The log path was read once when the file loaded, so a test could not use a temporary log; now it is read at each call.

**Lessons**

- The blind solver is strict: for 6 skills it finds a second answer in every sentence. Those skills need a fixed bank or a frame, not more requests.
- Bad sentences that the solver cannot see: a trap that is correct English, a sentence about another skill, an unnatural word pair. 5 of the 13 bad ones could be caught by cheap code checks.

Tests 1114 → 1146.

---

## 2026-12-04 (session 2) - all 50 rule cards, the solver in Practice, new frames (Claude alone)

I answered the 11 questions and finished the rule card review; Claude did Parts A to D alone (commit and push allowed this session). Full details, decisions and questions: `docs/review/2026-12-04-session-2.md`.

**What was done**

- **Part A** (`59251d4`): the blind solver runs in every new Practice batch; subject_pronouns has no trap; much_many asks only questions and negatives; the code chose 75 good examples (`tutor/good_examples.py`); 12 bad sentences reported; learning note 016 (measuring an AI filter like a classifier).
- **Part B** (`7d5825b`): my changes to 8 cards, then batches 2–5 copied into `tutor/rule_cards.py` by a script (`scripts/rule_cards_from_review.py`, 0 differences). **All 50 learning skills have a card.** Part 3c is complete.
- **Part C** (`aa07716`): possessive_pronouns uses body parts and things you wear (trap "the"); adjective_position needs a plural or uncountable noun.
- **Part D**: 20 requests of 25. possessive_pronouns 11 bad of 15 (the random situation does not fit the action: "presenting results, my aunt brushed her teeth"); adjective_position 3 bad of 9 (specific plurals need "the"). Both stay paused. much_many 8 good of 8. 14 bad sentences reported.

**Problems and how they were solved**

- The script that writes the cards made one line 121 characters long: an escaped quote counts one more in the file. It now measures the written text.
- Test data used a trap that was the right answer ("her" for a woman); the schema rightly refused it.
- Found before any request: "my neighbours cut their finger" (one finger for two people). Plural owners now get only hands, teeth, hair, glasses or shoes.

**Lessons**

- The frames fixed the grammar of possessive_pronouns (the right possessive every time, "the" never fits), but not the meaning. The weak point moved: from the gap to the situation around it.
- A hand-written list in code (uncountable nouns) drops good items when it misses a word: the experiment found 6.

Tests 797 → 842. Questions for me: 5, in the session file.

**My decisions after the session**

- possessive_pronouns and adjective_position: **no more Gemini.** After 4 tries, each fix moved the problem somewhere else. Instead, a fixed bank of 30 reviewed exercises per skill, in the code. Claude wrote the 60 items, with the trap and the why for each, in `docs/review/fixed_bank_possessives_adjectives.md`, for my review. The possessive items use only body parts and "do your best", because with clothes "the" can be right ("put on the coat").
- much_many: the clue is always "(muito)", because "(muitos)" already says "many".
- #174 "buy comfortable seats" is bad.
- My README goals committed alone ("Update README goals").
- Part 4 (the gold file): I cannot judge English well enough to give the verdicts. Claude's proposal, in the session file: a verdict decided by design when each row is written, two blind judges (Claude in a fresh context and a model of another family, never Gemini), and every disagreement explained in Portuguese; an unclear row is replaced, not kept. To discuss next session.

**Built after my OK (same day)**

- `tutor/fixed_bank.py`: the 60 items in the code. Practice takes these 2 skills from the bank, with no AI request; their old Gemini sentences never come back; the traps are graded by code. Order (my rule): never answered first; then the ones I got wrong; then the ones answered longest ago. The item I answered last never comes straight back.
- **A problem found by the tests:** my first version put all 60 bank items into the "any skill" stock, so almost every sentence in "any skill" would have come from the bank (60 items against about 3 per other skill). Now "any skill" chooses a bank skill only as often as any other skill.
- much_many: the prompt asks for "(muito)", and the code changes "(muitos)", "(muitas)" or "(muita)" to "(muito)". 4 sentences in the stock were changed (#181, #183, #184, #185), after a backup; an answered sentence can never change (a test).
- PLAN.md Step 3: decide later if a repeated bank item counts for mastery like a new one (I might remember the sentence, not the rule).
- Tests 842 → 871. The first answers on the bank are the real test: I will see if the sentences feel natural.

**Bank review done (same day, me and a reviewer)**

- Possessives: "a / an" is natural in 5 items ("broke a leg skiing", "twisted an ankle"), so it is an accepted answer there and never graded wrong. Voice and breath are not body parts: they got their own why. "under the water" → "underwater". The do-your-best why says "dar o (seu) melhor".
- Adjectives: "to get around", a new hint for item 13, and a new item 22 (the old one needed "the important emails"). The 4 doubts: all kept.
- **My 3 code checks:** (1) each item has its own version, so a changed item is saved as a new exercise and its old text is never shown again (the other items keep their rows and their history); (2) a test of the whole order with all 30 answered; (3) a bank skill is never paused, even if it is in the pause list by mistake, so the page never shows the pause message for it (a page test).
- Tests 871 → 884.
- My question for next time: the "rule" in a Gemini grade is written by Gemini, not taken from the reviewed rule cards, and the exercise prompt does not use the cards either. Claude's plan to use the cards is in the session file.

**A1 built and a finish line for Step 2 (same day)**

- **A1:** under the full result, a closed box "The rule (reviewed): {skill}" with the whole reviewed card, and the line "if the explanation above disagrees with it, the card is right" (+ how to report a wrong grade). Wrong or partial: the tested skill's card (+ the detected skill's if different). "Almost", or correct with a slip: only the detected skill's card. **Why:** Gemini writes the rule line of a grade, and nobody reviewed it; the cards were reviewed. No AI request.
- Order decided: A1 now, experiment B (cards in the creation prompt) next, A2 (cards in the grader prompt) after Part 4. B uses only skills with at least 5 reviewed sentences in the current prompt version, and I see the 3 skills before any request.
- **Step 2 finish line** (PLAN.md): A1 + my browser test of the bank, the cards and much_many. Part 4, the two exercise types and the experiments moved to a "later / in parallel" list. The 8 old "Create sentences" items were built long ago but never ticked: checked against the code and the tests, then ticked:
  1. The code chooses the skill, never the AI (one skill in the prompt, a random sub-topic, the last sentences to avoid).
  2. The batch prompt in `prompts.py` (level, topic, sub-topic, one skill, sentences to avoid; 5 exercises; no `capitalization` in fill the gap).
  3. Each exercise of a batch gets its own sub-topic; the hint is about the meaning, not the rule.
  4. The code checks each exercise (one `___`, a real skill id, an answer) and drops the bad ones.
  5. Each item of a batch is validated alone; invalid ones go to `logs/dropped_exercises.jsonl`; 0 valid = one retry.
  6. The good ones are saved, and a sentence already saved for the skill is refused.
  7. The `exercise_type` column (`gap`, `fix_error`, `word_order`).
  8. The first migration (version 1 → 2) with the backup before it, and its test on a real version-1 database.
- Tests 884 → 895.
- Claude's plan for Step 3 is in the session file (4 parts; a proposal: Learn uses the reviewed card + my own mistakes, with no AI lesson). To decide next session.
- **My Step 3 decisions:** a repeated bank item counts for mastery only if I last saw it 7 or more days ago; Learn = the reviewed card + my own mistakes + 5 sentences, with no AI ("explain it another way" with AI goes to "later"); daily goal 15, changeable in the settings; a right answer after the hint or the rule (help level 2 or 3) counts as half, like partial, and help level 4 stays out; only the most recent counted answers of each skill make the score, so old mistakes do not count forever; Home shows the real stop point, "AI today: 37 / 480" (the limit minus the margin). Score window: the plan's last 10 answers (I first wrote 20; 10 already stops old mistakes from counting forever). "Strong" needs at least 10 counted answers (5 right answers can be luck or easy sentences).

**Step 3, Part 1 built: `tutor/mastery.py`** (plain pandas, no AI)

- Counts: one answer = the targeted row of the FIRST try. Left out: help level 4, a sentence reported as bad, an answer reported as a wrong grade, a bank item seen again within 7 days. Points: right 1, right after hint or rule 0.5, partial 0.5, wrong 0. Score = the last 10 counted answers. Status: new / weak / learning / strong. Warning: 3 detected mistakes in 14 days (never naturalness).
- `skill_stats()` takes DataFrames (so the tests use fake attempts); `load_skill_stats()` reads the database. 33 tests, one per rule, plus the boundaries (exactly 60%, exactly 85%, strong with 9 and with 10 answers).
- A detail I had to decide: the 7 days start from the LAST time I saw the item, even when that time did not count (day 0, day 3, day 9: day 9 is only 6 days after day 3, so it does not count). A test shows it.
- My real data today: 5 skills with 1 to 4 counted answers each, so every skill is still "new".
- Tests 895 → 928.

**Step 3, Part 2 built (Claude alone, with my OK to go on): recommend(), the study box, the "seen" line**

- `mastery.recommend()`: weak before learning, my level before higher levels, the lowest score first; never new, strong or general skills; at most 3.
- The "you must study X" box, with my rule: shown when the tested skill is weak after the answer and not shown for it today (new → weak too: the Step 3 "done when" test). Once per skill per Lisbon day, saved in a NEW table `notices_shown` (no change to an existing table). Computed once when the exercise is finished, so it never interrupts the tries.
- The "seen" line under a bank answer that does not count: "Seen 3 days ago: this answer does not count for your score."
- Learn (for now) opens the chosen skill with its whole reviewed card.
- Tests 928 → 949 (new → weak, the same day never twice, the next day again, the Lisbon day in winter and summer, 2 page tests).

**Step 3, Part 3 built: the Learn page (no AI)**

- The skill list: "Study first" (recommend()), then every learning skill by category, weak first, each with its status as a coloured word and its score.
- A lesson: the reviewed card (in English or Portuguese, my choice on the page), "Your last mistakes" (up to 5, newest first, never a reported answer), and "Practise 5 sentences".
- The 5 sentences run on the Practice page in a **lesson mode** ("Lesson: sentence 2 of 5", then "Lesson finished" with my score and status, and "Back to Learn"). Why there and not inside Learn: Practice already has the tries, the help ladder, the cards, the reports and the double-save protection; a copy would be a second, weaker version.
- `lesson_events`: one row per lesson opened (not per rerun).
- A Streamlit detail: a widget's value is forgotten on other pages, so the chosen language is copied to a plain key that Practice reads too.
- Tests 949 → 972.

**Step 3, Part 4 built: Home, the AI counter, the any-skill mix**

- **Home:** answers today / the daily goal (15, changeable in a Settings box), the streak, "Reviews due" (a line until Step 7), "Study first" with "Study now" (opens Learn), and "Small mistakes that come back" (3 detected mistakes in 14 days) with "Practise 5 sentences".
- **The goal is saved in a new table `settings`** (key, value, time). A new table needs no migration. Step 10's Settings page can use it too.
- **The streak:** Lisbon days in a row with the goal reached. Today counts only once reached; until then I see the streak up to yesterday (it is not broken before the day ends).
- **The menu:** "AI today: 65 / 480" (the real number when I opened the app): the requests in the log today / `AI_DAILY_LIMIT − AI_DAILY_LIMIT_MARGIN`. Orange from 90%.
- **The any-skill mix:** first a group (weak 60%, learning 30%, new or strong 10%; an empty group gives its share to the others), then a skill of the group at or below my level, never paused. A skill with sentences ready first, and a mix skill is refilled only when it has NO sentence, so the mix does not spend more requests than before. If the AI is busy, any other saved sentence comes instead of an error. This replaces the Part 3e rule "a bank skill as often as any other skill": the bank skills are now just skills of their group.
- A problem found while building: if the mix chose a skill with no sentence and the AI was busy, Practice would show an error while other sentences were saved. Fixed with the fallback, and a test.
- Tests 972 → 1015.

**Learning notes:** 017 (`st.switch_page` and session_state shared between pages) and 018 (a weighted random choice, the any-skill mix).

**A test database for browser tests (my request)**

- **Why:** the Step 3 browser test answers verb to be wrong 6 times on purpose. On my real data, verb to be would then be "weak" for weeks.
- **How:** `python -m scripts.run_test_app` copies `data/tutor.db` to `data/test_tutor.db` and starts the app on it (http://localhost:8502). The copy uses SQLite's `backup()` and the integrity check (my change: the real app may be open and writing at that moment, and a plain file copy could be half-written). It is written as `.partial` first; a bad copy never replaces the old one. `--keep` reuses the old copy; `--check` prints the answers per skill and the rows with no real skill tag (must be 0).
- **A command, not a line in `.env`** (Claude's advice, my OK): a line forgotten in `.env` would make me study on the test copy for days. The variable `TUTOR_DATABASE_PATH` is set only for the app that the script starts.
- **Safety:** a red "TEST DATABASE" banner on every page and "TEST" in the menu; no automatic backup of the test copy (the folder keeps only 10 copies, so test copies would push out the real ones). AI requests still use the real quota and the real log.
- **A bug the new tests found:** `app.py` called `db.init_db()` with no path. A default argument is fixed when Python imports the file, so the page tests silently prepared the real database instead of their temporary one. Now the path is passed explicitly (and is the cache key).
- First real run: the copy passed the check; 15 rows, 0 with no skill tag.
- Also: the line "Tests 884 → 895" was under the wrong heading; moved to the A1 item. Tests 1015 → 1025.

**A new step before Writing: "Step 3b – Look and feel" (my request), and its design guide**

- **Why:** the app works but is not intuitive and does not help memory enough, and it should not feel like an AI app. The model: a good grammar book (English Grammar in Use), not a chatbot.
- `docs/DESIGN.md` (no code yet): no emojis; a calm voice with no exclamation marks; one meaning per colour (red = only the wrong form, green = only the right form, one muted colour per level); Portuguese always grey italic; the wrong form struck through in red and the right form in bold green, with only the changed word highlighted; Practice asks type → level → skill, with the sentence first and the rest closed; a thin daily bar; a plain "weak → learning" line when a status changes. Each idea has a text mockup.
- What I found while checking the app: no emojis in the code today. The cheer comes from 2 titles ("Correct!", "Almost!"), from the coloured result boxes (`st.success`/`st.error` colour the whole message, which breaks "red = wrong form"), and from Gemini's texts (the grader prompt asks for "kind and encouraging").
- Streamlit 1.68 already has all of it: `st.segmented_control`, badges in Markdown, and a theme file that can soften every named colour and set a book font. No new library.
- 7 questions for me at the end of DESIGN.md (the Gemini tone, the red TEST banner, level colours, the font, types not built yet, status words, bold key words in the cards).

**My answers, and Step 3b part a (the base) built**

- **Windows blocked `.venv\Scripts\streamlit.exe`** (not signed, Smart App Control). From now on the app always starts with `python -m streamlit run app.py`; the test script already used `sys.executable -m streamlit`. Written in README.md and CLAUDE.md.
- **Q1 (Gemini's tone):** yes, calm and short, no exclamation marks, no praise words, still kind. Built last (part e); the new prompt version will be written here.
- **Q2:** the TEST DATABASE banner is orange, so red keeps one meaning. Consequence: orange now means "attention about the app itself" (the banner, no backup folder, the AI counter near the limit, which were already orange), so level B2 moved from orange to yellow and C1 to the primary ink blue.
- **Q3, Q5, Q6, Q7:** Claude's recommendations written next to each question in DESIGN.md, for my review.
- **Part a:**
  - `.streamlit/config.toml`: warm paper background, ink text, an ink-blue primary colour, and every named colour softened. The font line is switched off until I try Georgia.
  - `tutor/style.py`: the shared helpers (`wrong_form`, `right_form`, `key_word`, `portuguese`, `attention`, `level_badge`, `status_words`, `escape_markdown`). Every page will use them in parts b to d.
  - `tests/test_style.py`: scans every text of `app.py`, `pages/` and `tutor/` for emojis and for a letter followed by "!". It found "Correct!" and "Almost!" (now "Correct." and "Almost.") and one English example for Gemini, "Listen to me!" (an order needs it: allowed by name).
  - I checked in Streamlit's own code that `:yellow-badge[...]` and `:primary-badge[...]` exist in this version.
- Tests 1025 → 1040.

**Step 3b part b built: Practice (Claude alone, my long-work order: parts b, c, d, e, then experiment B)**

- Font: I tried Georgia and did not like it; the normal font stays.
- Practice now follows DESIGN.md: no coloured result boxes; one calm verdict line; the sentence once, with only the changed words marked (my word red and struck through, the right word green and bold), found word by word with `difflib` (standard library); "You wrote "…". Why." and "Rule: …"; a plain status line when a status changes ("Verb to be: not practised yet → needs work"); the choices (type → level → skill → topic, and the "Try again mode" switch) in one closed box titled with what is chosen; a thin bar "Today 12 / 15" instead of the session counter; Portuguese clues in grey italic; skip and reports in a closed box at the bottom.
- New: `tutor/practice_view.py` (the texts of the page, tested without a browser); in `tutor/style.py` the sentence helpers; in `mastery.py` the score in words ("4 of your last 10 answers were right") and the status change (the status before = the same calculation without the rows of this exercise); a lesson remembers the status at its start, so its end can say "needs work → learning".
- Every smaller choice is in `docs/review/2026-12-04-session-2.md` (for example: the help ladder stays one button, because one step at a time is my rule).
- Tests 1040 → 1068.

**Step 3b part c built: Learn**

- Skill rows: name + level badge, the status in words ("needs work · 4 of 10 right"), "Open". Category titles with a count ("Verbs · 2 need work · 1 strong").
- A lesson reads like a grammar book page: the card with small headings (shared with Practice in `tutor/card_view.py`), its typical mistake in the same red/green marks as a result, then "Your mistakes" in the same marks with "2 days ago", then "Practise 5 sentences".
- Not done: the bold key words in the cards (Q7), because they change reviewed text and need my review first.
- Tests 1068 → 1082.

**Step 3b part d built: Home and the menu**

- Home: the same thin daily bar as Practice, "Streak: 4 days" as a plain line, "Study first" as one row with "Open the lesson", the small mistakes with their count ("3 in the last 14 days").
- The menu: "AI today: 65 / 480" with no robot icon (my wording kept: the DESIGN mockup had changed it, and Claude kept mine), orange near the limit; the backup warning in orange with no icon.
- Tests 1082 → 1086.

**Step 3b part e: Gemini's tone (my answer to Q1)**

- The grader prompt now asks for a calm and short tone, like a good grammar book, still kind: no exclamation marks, no praise words (great, well done, good job, excellent, nice try). The verdict stays strict.
- **New prompt version: `gap_grade@162efc`** (before: `gap_grade@5192a2`). Grades saved from now on carry the new version, so the gold file (Part 4) can compare the two.
- The page no longer repeats "You wrote …" when Gemini's why already starts with it.
- Tests 1086 → 1088.

**Experiment B: the rule card in the creation prompt (20 requests of 25)**

- **Why:** the creation prompt knows only the `typical_mistake` line; maybe the reviewed card would give better sentences.
- **Skill choice by code (my rule: at least 5 reviewed sentences in the current prompt version, no bank skill):** only `questions_negatives` qualified (5 bad of 5). Claude did not lower the 5 (my rule), and ran 4 batches per arm on that one skill instead.
- **How:** a new script, `scripts/cards_experiment.py`, adds the card only inside the script (the real prompt is not changed; the card batches have the version `gap_exercise_batch@23a676+card_b`), alternates card / plain, uses the blind solver, and saves in a COPY of the database (`data/experiment_b.db`).
- **Result:** no difference. Each arm: 15 items, 6 dropped by the code, 9 saved, 3 bad in Claude's hand check (not blind), 6 good. The bad sentences have an open tense ("Why ___ (you / show) this chart?": are you showing / did you show), in both arms.
- **Recommendation (my decision next time):** do not add the card to the creation prompt; for questions_negatives, first a prompt rule that fixes the tense with a time word (about 10 requests), then a fixed bank if that fails.
- Results: `eval/experiments/cards_b_2026-12-04.csv`. Tests 1088 → 1091.

**The end of this long session:** `docs/review/2026-12-04-look-and-feel.md` has, per page, what changed and a short checklist for my browser test, the experiment B results, and 7 open questions. The browser test: `python -m scripts.run_test_app`, then http://localhost:8502.

**After my answers (same day): blind checks, questions_negatives option (a), Q7**

- **New rule: every hand check in an experiment is blind** (PLAN.md "Rules for every experiment", CLAUDE.md rule 11). Tool: `scripts/blind_check.py` (`prepare` shuffles the saved sentences of all arms and hides the arm; `reveal` refuses until every sentence has a label). Why: in experiment B, Claude saw the arm of each sentence before judging it.
- **questions_negatives, option (a), the time-word rule:** 10 requests of 12, on a copy of the database. The plain batch got "busy", so only the time-word arm made sentences. Blind check: 3 good of 5 saved (40% bad: "What do we discuss usually..." puts usually in the wrong place); the other batch had 5 half answers ("does" for "does your neighbour water"), all dropped by the code. **Still over 30%**, so the plan for (b), a fixed bank of 40 items, is in the session file and waits for my OK (2 questions).
- New shared loop for prompt experiments: `scripts/arm_experiment.py` (arms alternate, a database copy, a request limit, it prints only counts).
- **Q7 built:** bold key words in the cards with NO change to the reviewed text: the key forms are in `tutor/card_bold.py`, and the bold is added when the card is drawn. A test proves that every card without the `**` is the reviewed text. My check list: `docs/review/card_bold_words.md`.
- Learning note 019: swapping a function for one experiment.
- Tests 1091 → 1106.

**Q7 bold list, second version (after my review)**

- My rules: a form bold only the first time in a section, at most 4 per section; only the part that IS the rule ("depend **on**", "**take** a photo"); some forms removed (present simple adverbs, the 5 frequency adverbs, OWNER, know, by, never will); Portuguese "do / a / as / no" bold when they are part of an English list or an English example; make_do WHAT gets "do".
- Claude added: the same bold word shows once per section ("for, for" → "for").
- Bold words in all cards: 1030 → 685. The card text is still untouched. Tests 1106 → 1113.
- adverb_position: the adverb is bold only in its EXAMPLES ("I **always** go…"), in both cards: in an example the bold word shows the position, which is the rule. Tests 1113 → 1114.

**questions_negatives: the fixed bank written for review**

- `docs/review/fixed_bank_questions_negatives.md`: 40 items (12 present questions, 10 past questions, 6 present negatives, 6 past negatives, 6 with be or a modal and no do), each with a time word or situation that leaves one tense, the whole gap as the answer, one trap from the card's mistakes, a hint, and one why pattern per kind of item. 6 doubts at the end.
- Written with Claude's proposals for my two open questions (40 items with "no do"; "did you not go" not accepted), marked at the top so the review can change them. Not in the code yet.
- My answers (end of the day): 40 items with the 6 "no do" items; **"did you not go" is accepted**, with the note "Correct, but formal. People usually say: didn't you go." (never grade correct English as wrong; no bank question is negative today, so it is a rule for later items). My fixes: item 38 accepts "Could you help"; the negative traps are the mistake after do / does / did ("doesn't drinks", "didn't saw"), so items 24, 26 and 28 now have he / she. My note "items 34 and 35 are the same sentence" did not match the file (two different sentences, and no close pair): nothing replaced, a question in the file.
- The bank stays out of the code until my full review next session.

**Next session**

1. My browser test: the checklist in `docs/review/2026-12-04-look-and-feel.md` (`python -m scripts.run_test_app`, http://localhost:8502), then my notes at the end of `docs/DESIGN.md`.
2. My review of the questions_negatives bank (`docs/review/fixed_bank_questions_negatives.md`) and its doubts (6 + question 7: which of items 34 / 35 to replace). The bank stays out of the code until then.
3. Part 4, the gold file (the 3 questions in `docs/review/2026-12-04-session-2.md`).
4. Q3, Q5, Q6 of DESIGN.md (level colours, exercise types, status words), after the browser test.

---

## 2026-12-04 - frames tested, a better blind solver, good examples export (Claude alone)

I gave Claude the session alone (auto mode, commit and push allowed, at most 50 Gemini requests). Full details, every decision with its alternatives, the strict review and all the questions: `docs/review/2026-12-04-session.md`.

**What was done**

1. **Yesterday's Task 4 finished and committed** (code-built frames for possessive_pronouns, adjective_position, subject_pronouns). The failing test was a test problem: its sentence started with the gap, and the test used the first word as the signal. New: `quality.MANUALLY_PAUSED_SKILLS`, a pause by hand. **Why:** the frames give these skills a new prompt version, and rule d counts only the current version, so without it they would have un-paused by themselves, before anybody checked the frames.
2. **Frames experiment** (12 requests, 30 exercises, every one checked by hand, `eval/experiments/frames_2026-12-04.csv`):

   | Skill | Before | Now | Decision |
   | --- | --- | --- | --- |
   | subject_pronouns | 4 of 4 bad | 2 of 10 bad | **un-paused** |
   | possessive_pronouns | 5 of 5 bad | 5 bad + 3 ambiguous of 10 | stays paused |
   | adjective_position | 5 of 5 bad | 7 of 9 bad | stays paused |

   The frames fix the gap itself; the sentences around it still fail. adjective_position: the AI leaves out the article ("I want to buy new bag"). possessive_pronouns: strange meanings ("my father carries his wife"), and "the" also fits ("my mother washes the car"). The 17 bad sentences were reported, so they left the stock.
3. **Blind solver, variant "every natural answer"** (30 requests, same 119 labelled exercises). On the normal skills it catches **9 of 13** bad exercises (first version: 2 of 13), and the bad rate goes from 12% to 5%. It costs more good exercises dropped (18% instead of 7%). Kept as THE solver, plus a fix found while reading its mistakes: "there's" = "there is" (contractions written in full before comparing). Not in Practice yet.
4. **Good examples export:** `python -m scripts.export_reviews good_examples` → `eval/review_good_examples_2026-12-04.csv`, all 109 kept exercises, with what the solver found, and an empty `good_example` column for me.

Gemini requests: 42 of 50. Tests 772 → 797. Commits `15db74c` → the closing docs commit, all pushed.

**Lessons**

- A prompt version that resets a quality counter needs a manual brake: "new version = fresh start" is right for a fixed prompt, but wrong for a prompt nobody has tested.
- The solver can only see ambiguity. Sentences that are bad for other reasons (brackets already in order, strange meaning, a mistake elsewhere) need a person, or code checks like the frames.
- Comparing two classifiers on MY labels showed some labels are probably wrong (present_simple sentences with no time word, where "showed" fits too). The labels are data too, and they can have errors.

**Open items (next time)**

1. Answer questions 1–7 in `docs/review/2026-12-04-session.md` (and the 5 of yesterday's session 2 file).
2. Mark `good_example` in `eval/review_good_examples_2026-12-04.csv`.
3. Fix the frames of adjective_position and possessive_pronouns, then a new experiment (they stay paused until then).
4. Still open: gold verdicts (from zero), rule cards batches 2–5, my browser test of "try again" mode, subir.

---

## 2026-12-03 (second session) - quality per skill, make_do nouns, the blind solver (Claude alone)

After the setup session I left Claude alone again (auto mode, commit and push allowed, at most 40 Gemini requests), to work on the quality of new exercises: in the new stock, 27 of 119 sentences were bad. Full details: `docs/review/2026-12-03-session-2.md`. I turned off the PC before the end, so Task 4 stayed half done (finished on 2026-12-04).

**What was done**

1. **Rule d, quality per skill** (`tutor/quality.py`): a skill stops creating new exercises when it has **at least 3 bad sentences AND a bad rate above 30%** (my second version of the rule; the first asked for 8 exercises, which kept 3 skills with 5 of 5 bad running). It counts only the current batch prompt version, so a fixed prompt starts from zero. A paused skill still serves its saved sentences; with an empty stock the Practice page shows a yellow box, with no "Try again" button. On my database it paused exactly the 3 skills that always failed.
2. **make_do:** each pair has `sentence_words` (its nouns); a sentence without its pair's noun is dropped (a swapped sentence tests the wrong pair). A batch never has two pairs the code cannot tell apart (esperar → hope / expect).
3. **The blind solver** (strategy a, `tutor/blind_solve.py`): Lite answers new exercises without seeing the answers. If its answer is not accepted, the sentence is probably ambiguous. Measured on the 119 labelled exercises (31 requests): it caught 41% of the bad ones and dropped 7% of the good ones, but most catches were the broken possessive and subject sentences.
4. **Frames** (strategy c, half done): for the 3 broken skills, the code chooses the structure (owner + thing, the clue order, the "it" case), the AI only writes the sentence, and the code checks it and sets the trap.

**Decisions:** bad = a `bad_sentence` report; exactly 30% is not paused (the rule says "above"); the pause is computed on every refill (under 1 ms); a missing make_do noun drops the exercise (my rule "when in doubt, drop"); the solver sees the instruction line, never the hint, answers or trap; a new AI task `solve` so the log shows these requests apart.

Gemini requests: 31 of 40. Tests 696 → 747 committed (772 with the uncommitted Task 4). Commits `028ded3`, `ae53c19`, `27463ba`, `c5d70dc`.

---

## 2026-12-03 - new computer: setup, Smart App Control, lost database

**What happened**

My old computer is lost. The code was safe on GitHub, but `data/tutor.db` (with `data/backups/`) and `logs/` were only on the old disk: both folders are in `.gitignore`, so they never went to GitHub. On the new PC, Windows Smart App Control blocked the unsigned `.pyd` files of pandas and numpy. I turned Smart App Control off (alternatives: WSL or Codespaces, in learning note 015).

**What I lost**

- Every exercise, attempt and problem report since 2026-11-16: the app's whole history. Mastery (Step 3) and the charts (Step 8) start again from zero.
- The hand-confirmed traps (`trap_confirmed` of #75, #111, #113...), and the 5 skipped exercises #77–#81 (that open item is gone with them).
- The AI log: today's request counter starts at 0 (it is only an estimate anyway).
- The `eval/gold_gap.csv` notes point to old database exercise numbers ("db exercise #9"): those numbers mean nothing in the new database. The sentences and answers in the file are still complete.

**Checks on the new PC**

- `.env` exists (I did not open it). `data/tutor.db` exists, but there is no `data/backups/` folder, so it is a new database created on this PC, not the old one: created today at 18:26 (local time), 57 KB, version 5, 53 skills, 5 exercises (one AI batch), 0 attempts. `logs/ai_log.jsonl` has 1 line: that one batch request, today at 18:27.
- Tests: **624 passed** (35 s), `ruff check .` clean. The project works on this PC with Python 3.13.

**Decisions**

1. Smart App Control off, so the project works with no change.
2. A backup of `data/tutor.db` to a folder I choose (`BACKUP_FOLDER` in `.env`: a folder in Google Drive for desktop, `G:\O meu disco`, set by me with the full path; I tested the backup command and it works), keeping the last 10 copies: a manual command and an automatic copy when the app opens, at most once a day.
3. After the setup I left Claude alone (auto mode) with 5 tasks, at most 60 Gemini requests, and no eval with Gemini.

**Lesson:** `.gitignore` keeps a file out of GitHub, so it also keeps it out of my only copy outside the computer. Backups on the same disk protect from a bad migration, not from losing the disk.

**What Claude did alone** (full details, every decision with its alternatives, a strict review of the diff and all the questions: `docs/review/2026-12-03-session.md`)

1. **Backup**: `tutor/backup.py` (SQLite `backup()` into a `.partial` file, checked, then renamed; only `tutor_backup_<UTC time>.db` files are ever removed; a copy locked by the cloud app while it uploads never makes it fail; Claude wrote it for OneDrive, but I use Google Drive for desktop, and it works the same), `python -m scripts.backup_db`, the daily copy in `app.py` (a small orange note in the menu while `BACKUP_FOLDER` is not set). 20 tests.
2. **Stock** for the new database: one batch per A2 skill, the MD1 make_do batch, two subir batches; 30 Gemini requests. Claude read every one of the 119 exercises: **27 reported as bad sentences, 9 traps dropped** (could be correct English), 1 trap why replaced. subject_pronouns, possessive_pronouns and adjective_position were 14 of 14 bad: a prompt problem. subir still has no good exercise.
3. **A real bug** found by the stock run: an add_words batch crashed when Gemini chose the words in brackets as the signal (`GapExercise` did not know the skill's clue type). It could crash the Practice page. Fixed with 2 tests.
4. **Rule cards batches 3, 4, 5** (cards 21–50: all B1, B2 and C1 skills) in `docs/review/`, NOT in the code. Every learning skill now has a card waiting for my review.
5. **Part 4 code**: `tutor/evaluation.py` (agreement, partial = wrong, Cohen's kappa, confusion matrix, per level, holdout split), `python -m eval.run_eval` (`--no-ai`, `--resume`, `--make-split`), and `python -m scripts.export_reviews exercises|explanations`. Not run with Gemini.

My app was open during the session: I practised (9 attempts) while Claude worked; the app also made 2 batches (conditional_first B1, adverb_position C1) that Claude reviewed too.

Tests 624 → 696. Learning note 015. Commits `8a902da` → `9597330` and the closing docs commit, all pushed.

**Open items (next time)**

1. ~~Set `BACKUP_FOLDER`~~ Done (Google Drive for desktop), the command works.
2. Gold verdicts: I don't remember starting them, so they count as not started. I fill all 50 from zero.
3. Answer the questions at the end of `docs/review/2026-12-03-session.md` (stock prompts for 3 skills, make_do why check, "do dinner"...).
4. Review rule cards batch 2, then 3, 4, 5.
5. Still open from 2026-11-22: my browser test of "try again" mode; subir.

---

## 2026-11-22 (third session) - there_is_are card, "try again" mode built (database v5)

**My decisions**

1. **there_is_are:** haver and have are a false cognate, so the card tells no word history. It says only that "há" looks like "have", and that English never uses have to say that something exists. The card is in the code; all 10 cards of batch 1 are in now.
2. **"Try again" mode**, as planned, with my answers:
   - partial says "Partly right. Try again." ("Almost" is already the yellow "right + a slip" result);
   - the help ladder works between tries, and each try saves its own help_level; "show the answer" ends the tries (one typed answer, then the exercise is finished, even if that answer is wrong);
   - between tries I see my earlier answers, only the words (crossed out);
   - "The grade is wrong" saves one report per try, so mastery can leave out every try;
   - database v5: `try_number` and `first_submission_id` in `attempts`.

**How it works (and why this way)**

- Each try is its OWN submission (a new submission_id), linked to try 1 by `first_submission_id`. So the double-save protection (one submission is saved once) works for each try with no change. Try 1 points to itself, so "all tries of one exercise" is always `WHERE first_submission_id = ?` (`db.get_tries()`).
- The migration gives every old row try 1 and its own submission_id: before today, every answer was a first try. Backup first, as always.
- The logic with no screen is in `tutor/tries.py` (when the exercise is finished, the messages, a repeated answer), with tests. The page only draws.
- The same answer as an earlier try is not sent again: no row, no AI request.
- The session counter counts "correct" only when the first try was right: the same rule as mastery.
- The switch is drawn above the filters. Turned off between tries, the next check is the last one.

**Problems and how they were solved**

| Problem | Fix |
| --- | --- |
| 3 old page tests expected the full result after one wrong answer | They now turn the mode off first (`open_page_with_one_try()`): they test the one-try behaviour, which still exists |
| A test with 3 wrong tries used 4 requests, not 3 | Not a page bug: the fake grade quoted "I is" for the answer "are", so the quote check asked again. Each try now gets its own grade. Lesson: in real use, a quote retry can add one request per try |

Commits `819a1fd` (card), `fa2e1f7` (database v5), `6f409da` (the page), and the journal commit. Tests 582 → 624. Learning note 014 (how the tries are linked). At the end of the session, everything was pushed to GitHub (my OK).

My real database is still version 4: it upgrades to version 5 (with a backup) the next time I open the app.

**Open items (next time)**

1. My browser test of "try again" mode: a wrong try, the same answer twice, the hint between tries, "show the answer" then a wrong word, and "The grade is wrong" after two tries. Also look at the there_is_are card at step 3.
2. My review of rule cards batch 2 (`docs/review/rule_cards_batch_2.md`, the other 10 A2 skills, 3 doubts at the top). Only after my OK do they go into `tutor/rule_cards.py`.
3. Still open from 3b: one make_do batch, subir, finish my gold verdicts.

---

## 2026-11-22 (second session) - safe pairs, no options, rule cards in the code, "try again" plan

**My decisions**

1. **Safe pairs.** A stricter `used_for` was not enough (8 of 28 demo traps were correct English). Every pair now has `safe` (default False). Safe pair: the trap is confirmed from the start. Unsafe pair: the trap gets the reviewed why but starts unconfirmed, and the AI checks it once (if the AI says "wrong", the reviewed why stays). Rule: a pair becomes safe only with at least 3 hand-checked exercises, 0 dropped, and my OK. Today no pair qualifies.
2. **A hand check beats the AI:** #75, #113 and #111 stay confirmed. Only #100 ("still") went back to unconfirmed.
3. **#77** got the reviewed why of the "progress" pair (confirmed). **#78** stays unconfirmed: its sentence says "an error" and the why says "a mistake". #79 has no pair. #80 and #81 were already reported as bad.
4. **The options step is gone.** In the browser, with only the answer and the trap, I almost always guessed. The ladder is now: type → hint → rule → answer (help_level 1 to 4). The trap still grades in code. The one old row with level 5 ("answer shown") became 4.
5. **Rule cards batch 1:** 9 cards are in `tutor/rule_cards.py`. My changes: at night, "Gostas de café?", the new "What it is" of questions_negatives.

**Problems and how they were solved**

| Problem | Fix |
| --- | --- |
| My wording for there_is_are said haver has "the same origin" as have | Claude: probably false (habere / have is a classic false cognate). The card waits for my choice of two true wordings (in `rule_cards_batch_1.md`) |
| The scripts crashed on → when the output is piped | `sys.stdout.reconfigure(encoding="utf-8")` in every script; checked with a forced cp1252 output |
| When the AI confirms an unsafe pair's trap, the code would replace the reviewed why with the grader's text | The reviewed why stays (`grading.choose_confirmed_trap_why`) |

Backups: `tutor_before_77_100_...`, `tutor_before_help_level_5_to_4_...` in `data/backups/`. Learning note 013 (`st.rerun()` after a click). Commits `4b7b8bd` → this one; tests 578 → 582; nothing pushed.

**Next time**

1. Choose the wording for there_is_are (A or B), then the card goes in.
2. Review rule cards batch 2 (`docs/review/rule_cards_batch_2.md`, the other 10 A2 skills).
3. Answer the questions of the "try again" plan; then it can be built (database v5).
4. Still open from 3b: one make_do batch, subir, finish my gold verdicts.

---

## 2026-11-22 - Step 2 Part 3b (closing) and Part 3c: help ladder, rule cards batch 1

Claude worked alone (auto mode) after my plan and my 4 answers. Full details, every decision with its alternatives, each demo sentence with its verdict, and a strict review of the diff: `docs/review/2026-11-22-session.md`.

**My decisions before the session**

1. Step 4 of the help ladder has only 2 options: the expected answer and the confirmed trap. A third option can come later, only from a safe rule per clue type (a code-built one could be correct by accident).
2. Step 4 is skipped when the exercise has no confirmed trap.
3. Rule cards for the 50 learning skills (49 fill-the-gap + capitalization). Each batch is first reviewed in `docs/review/rule_cards_batch_N.md`, then goes into `tutor/rule_cards.py`.
4. The "about 30 word_choice pairs" task is done (29).

**What Claude did**

- **Old trap whys:** backup, then `apply_list_trap_whys --apply`: 7 confirmed traps now have my reviewed why. 5 old make_do exercises (#77–#81) were skipped: I decide them.
- **Demos (10 Gemini requests, the limit):** fixed pairs, so ainda, deixar and subir were sure to come. 28 exercises saved; **8 traps dropped** because they could be correct English (take a ticket, ask room service for, sleep on the sofa, a note, my place, let's see the news, bring your umbrella, make the dishes); #107 reported as a bad sentence. One make_do batch failed with 503.
- **Rule cards batch 1:** 10 A2 cards in English and pt-PT, waiting for my review. No tense name is said to equal an English one.
- **Help ladder (`tutor/help_ladder.py`):** the next step, the steps an exercise can offer, the 2 options (only when the code can grade both with no AI), hint_used computed from help_level. `grade_gap_answer()` now receives help_level instead of hint_used.
- **Practice page:** a "More help: <next step>" button; a click on an option is the answer; step 5 shows the answer and I type it; "Help used" under the result.
- 5 commits (`7cb0de9` to this one). Tests 539 → 578, ruff clean. Nothing pushed.

**Problems and how they were solved**

| Problem | Fix |
| --- | --- |
| The trap-why script crashed in the console on `→` (cp1252) | Ran with `PYTHONIOENCODING=utf-8`. Still to fix in the scripts |
| A normal demo picks pairs at random | A scratchpad script with fixed pairs and one shared budget of 10 requests |
| levar and ver failed again, even with the stricter `used_for` | Traps dropped; the pair list needs my review (suggestions in the session file) |
| 3b could not be ticked | Still open: one make_do batch, subir, #77–#81, the `used_for` review |

**Next time**

1. Review `docs/review/rule_cards_batch_1.md`, then the cards go into `tutor/rule_cards.py` and batch 2 starts.
2. Click through the help ladder in the browser (only tested with AppTest).
3. Decide #77–#81 and the `used_for` of levar, ver, adormecer, pedir, lugar, tirar, nota, the dishes.
4. One make_do batch (mistake, phone call, noise, plans, the bed) and subir; then tick 3b.
5. Finish my verdicts in `eval/gold_gap.csv` (Part 4a).

---

## 2026-11-19 (second session) - Step 2 Part 3b: confirmed traps, database v4, reviewed pair lists

**What I did**

- **Confirmed traps (database v4).** New columns `exercises.trap_confirmed` and `attempts.help_level` (ready for the help ladder of Part 3c). The migration made a backup first and confirmed the traps that come from the reviewed list. The code grades a trap answer with no AI only when the trap is confirmed. An unconfirmed trap goes to the AI once: if the AI says "wrong", the trap is confirmed and its reason becomes the grader's `why_wrong` + `rule`; if it says "correct" or "partial", the trap is dropped and logged.
- **A confirmed trap can be undone.** A "the grade is wrong" report on a trap answer drops the trap (trap and trap_why become NULL), logs it in `grading_problems.jsonl`, and that answer does not count for mastery. Reason: the AI grader is not measured yet, so one AI "wrong" is not proof.
- **One way to compare answers** (`tutor/answers.py`): the same function compares my answer with the trap and a trap with the list.
- **add_words fix:** the answer is the whole gap, never only "in" and never empty; the words in brackets may be the signal. prepositions_time went from "failed twice" to 5/5.
- **Practice page:** the level selector comes before the skill selector, and an instruction line from the clue type sits above the answer box.
- **Reviewed pair lists** (`docs/review/trap_whys.md`, `make_do_pairs.md`). Every pair now has a `why` that I reviewed. A trap from its pair is saved with this why, never Gemini's text. 29 word_choice pairs (17 new), 20 false_friends (atender new), 16 make_do. Verb traps list their forms (`trap_forms`: lose, lost, losing), so "did" counts as the trap "do". ainda → yet needs the gap at the end (`gap_at_end`), because "I still haven't finished" is correct English.
- **My review changes:** kept "ask for" and "wash" (only for "the dishes"); removed "allow", "go to sleep" and "custom" (they need another structure or meaning); added "bookstore", "summarise", "sum up", "become", "nowadays", "at the moment"; stricter `used_for` for ganhar, passar and ficar; a new why for conhecer.
- Cleanups: `drop_trap_and_log()` in one place, `scripts/drop_trap.py`, `get_levels_from()` removed.
- 17 commits, from `4d771df` to `ce5ec6a`. Tests: 435 → 539, ruff clean. All details and every decision Claude made alone: `docs/review/2026-11-19-session.md`.

**The 3 wrong confirmed traps**

They were confirmed, so the code would have marked a CORRECT answer wrong, with no AI. We found them while checking the table of confirmed traps, and dropped them with `scripts/drop_trap.py`.

| Exercise | Pair | Why the trap was not wrong | Fix in the list |
| --- | --- | --- | --- |
| #96 | ouvir → listen to, trap hear | "I like to hear quiet music" is correct English | used_for: only an order ("Listen to me!") or listening with attention |
| #74 | ver → watch, trap see | "we will see a short demonstration video" is correct English | used_for: only TV, or watching on purpose for a long time |
| #76 | levar → take, trap bring | "bring the documents to the conference room" is right if the speaker is in that room | used_for: the sentence must show where the speaker is, and that the place is somewhere else |

The lesson: a pair is safe only if its `used_for` describes sentences where the trap is CLEARLY wrong. A general meaning ("watching something") is not enough. 7 confirmed traps are left: #72, #73, #75, #92, #93, #94, #95 (#93 and #96 also showed that Gemini's trap reasons can be vague, which is why the reasons now come from the list).

**Problems and how we solved them**

| Problem | Fix |
| --- | --- |
| Claude wrote #62–66 for the list exercises; they are comparatives | Checked with a read-only query: the real ids are #72–76. Fixed in both review files |
| A reviewed why belongs to ONE pair, but the code confirmed a trap that matched any pair of the skill | Only the pair of the exercise's position confirms the trap |
| Old make_do exercises: "fazer" + trap "do" fits 8 pairs | The script for old exercises skips them and prints them, instead of guessing |

**Open decisions for next time**

1. Run `python -m scripts.apply_list_trap_whys` (a dry run first, then `--apply`), so the old list exercises get the reviewed why instead of Gemini's.
2. A demo for make_do and the new word_choice pairs (yet with the gap at the end, deixar, subir), then check every trap by hand.
3. Finish my verdicts in `eval/gold_gap.csv` (Part 4a).
4. Later: the trap whys in European Portuguese (a line in PLAN.md Step 4); Gemini proposing new pairs for my approval.
5. Then Part 3c: rule cards and the help ladder.

## 2026-11-19 - Step 2 Part 4a (gold file), Part 3b (clue types, traps, prompt v2)

**What I did**

- Part 4a: `eval/gold_gap.csv`, 50 rows (15 A2, 15 B1, 12 B2, 8 C1, 33 skills), with 11 of my real mistakes; Claude's blind verdicts in `eval/gold_gap_claude.csv` (I don't open it until my verdicts are done). My verdicts: in progress.
- Plan changes: rule 5 "You type first" (options and word tiles only as help steps); new exercise types for later; Steps 3 and 4 swapped (Tutor brain and Learn now come before Writing); Part 3b and 3c written in PLAN.md.
- A clue type per skill (`skills.GAP_CLUES`): `base_word`, `words`, `portuguese`, `add_words`, `none`. The prompt gets only the block of the skill's clue, and the code checks the brackets.
- Prompt v2 (`gap_exercise_batch@ee2653`): `add_words` clue, `trap` + `trap_why` in every exercise (database v3, with backup), known Portuguese → English traps (`skills.WORD_TRAPS`: 12 word_choice + 19 false_friends pairs). An answer equal to the trap is graded wrong in code, with no AI request.
- 19 exercises reported as `bad_sentence` (#28–#32 and 14 from the first clue demo).
- Commits: `e898468`, `4293ee8`, `9a41807`, `bccc95e`, `e2d053c`, `c4b15f2`, all pushed. Tests: 435, ruff clean.

**Problems and how we solved them**

| Problem | What we found | Fix |
| --- | --- | --- |
| 5 of 5 `word_choice` exercises tested tenses | The prompt spoke only about verb forms and time words, so Gemini wrote verb exercises | A clue type per skill; the prompt gets only its block |
| Articles and prepositions: the whole noun was in the gap, or the answer was empty | An empty gap cannot say "no word here" | `add_words` clue: the answer ends with the words in brackets ("last week", "Life") |
| Gemini did not build sentences around the typical mistake | Nothing asked for it | `trap` + `trap_why`, and for word_choice a reviewed list of pairs |
| Old exercises #18–#22 had square brackets | The grader removed only round brackets | Both kinds removed (`e2d053c`) |

**Demo results (same 6 skills)**

| Clue | Skill | Prompt 1 | Prompt v2 |
| --- | --- | --- | --- |
| base_word | comparatives_superlatives | 4/5 | 5/5 |
| words | questions_negatives | 3/5 | 4/5 |
| portuguese + pairs | word_choice | 0/5 | 5/5 |
| portuguese | make_do | 4/5 | 3/5 (all 5 answers "make") |
| add_words | prepositions_time | 2/4 | failed twice (signal = the words in brackets; empty answers) |
| add_words | articles_no_article | 0/5 | 2/5 (3 traps are correct English) |

Total: 13 of 29 → 19 of 25. The big lesson: **a wrong trap is worse than a bad sentence**, because the code grades it without the AI. #81 ("do a presentation" is fine), #83 ("the manager") and #86 ("the hardware delivery", with a false rule) would mark a correct answer wrong.

**Open decisions: start the next session here** (my answers, 2026-11-19; no code written yet)

1. **Confirmed traps.** The code grades a trap only when it is confirmed.
   - Traps from my reviewed lists (word_choice, false_friends, make_do) are confirmed from the start.
   - A trap Gemini invented goes to the AI grader the first time. If the AI also says wrong → mark it confirmed, and the code grades it after that. If the AI disagrees → drop the trap (set it empty) and log it.
   - Storage: a `trap_confirmed` column in `exercises` (0/1). Claude's advice: put it in the SAME migration as `help_level` (database v4), because both come now and one backup is enough; a column is better than working it out from old attempts (simpler, and testable). The pair lists set it to 1 when the exercise is saved.
   - Until this is built, the code trusts every trap. Existing traps #62–#86 should be marked unconfirmed by the migration (only list-based ones confirmed).
2. **Report as `bad_sentence`:** #70, #80, #81, #83, #84, #86.
3. **Word choice pairs: 18 new ones approved, with my changes:**
   - Remove "acabar de" (it is a tense, not a word choice).
   - "ainda (não) → yet": the gap must be at the END of the sentence ("I still haven't finished" is correct).
   - `also_right`: pedir → ask for; conta → check; subir → go up, increase; adormecer → go to sleep; deixar → allow. (marcar → book, schedule and nota → mark, as Claude proposed.)
   - Add the false friend atender (o telefone) → answer, trap attend.
   - Already done in `c4b15f2`: keep esperar → hope; costume also_right custom; discussão only when the sentence is clearly a quarrel.
4. **A `make_do` pair list** in `WORD_TRAPS` (half make, half do), so Gemini only writes the sentence. Claude writes it; I review it.
5. **`add_words` fix:** for this clue only, the signal may be the words in brackets; the prompt says the answer is the whole text of the gap ("in the evening"), never only the small word and never empty. Then a demo run.
6. **Later (PLAN.md Part 3b):** Gemini proposes new pairs in about 1 of 5 word_choice exercises → `eval/trap_candidates.csv`, I approve; Writing mistakes become candidates too (Step 4).
7. **After that, as planned:** demo runs (prepositions_time, make_do, word_choice); Part 3b step 2 (instruction line) and step 3 (level before skill); Part 3c (rule cards, help ladder, database v4); then Part 4b–4g.
8. Learning notes to offer: clue types and traps; Cohen's kappa and the confusion matrix.

---

## 2026-11-16 - Step 2 Part 3: the Practice page

**What I did**

- The Practice page (`pages/practice.py`): skill, level and topic selectors; one sentence from the stock; answer box (Enter sends); hint; green / yellow / red result with the 3 parts, the corrected sentence and the memory tip; "Next sentence"; a session counter ("This session: 7 answers · 5 correct").
- Three additions of mine: "Report a problem" on the result, "Skip: this sentence is bad" before answering, and a guard so one answer is never saved twice.
- `init_db()` now runs once when the app starts (`@st.cache_resource` in `app.py`).
- 4 commits (`b21fdf1`, `dd78da2`, `064684a`, `e1870c8`). Tests: 356 (327 before), ruff clean. Not pushed yet.
- Learning note 012: how Streamlit reruns a page and remembers things (`session_state`).

**Decisions and why**

| Decision | Why |
| --- | --- |
| Default level A2 | I change it myself when the A2 skills are strong |
| With "Any skill", the skill name stays hidden until I answer | The name says the rule; the hint must be about meaning, never the grammar |
| The skill selector comes first, then the level; the level can go up, never below the skill's level | A B1 skill in an A2 exercise makes no sense (PLAN.md) |
| One selectbox, labels like "Verbs · Present perfect (B1)" | Streamlit's selectbox has no groups; the category at the start does the grouping |
| A filter change = a new exercise; the old one stays in the stock | Nothing is lost, no request is wasted |
| Reports in a new table `problem_reports`, not a log file | "A bad sentence leaves the stock" is a SQL rule (`NOT EXISTS`), and Part 4 / Step 7 will query the reports |
| No migration for the new table | A migration changes tables that exist (a new column). `CREATE TABLE IF NOT EXISTS` adds a new table to an old database; database version stays 2, no backup needed |
| `UNIQUE (submission_id, kind)` on reports | A double click on "Send report" saves one row |
| Double save: the page reserves a `submission_id` per exercise; `grade_gap_answer()` stops before the AI call if it is saved; `save_attempts()` checks again under `BEGIN IMMEDIATE` | A rerun while the AI grades can let the first run finish AND start a second one. Only a lock inside the database makes "check, then insert" one step |
| Skip button saves a `bad_sentence` report with an empty answer and no attempt | A bad sentence is often impossible to answer; I should not have to type something to report it |
| Mastery (Step 4): attempts on `bad_sentence` exercises and answers reported as `wrong_grade` do not count, whatever the verdict; the rows stay | A bad sentence or a wrong grade is noise, not my level. Written in PLAN.md Step 4 with its tests |
| Speed charts (Step 8) leave out answers over about 3 minutes; the database keeps the real seconds | I probably left the page; the raw data stays honest |
| After an AI error while grading, the answer stays in the box and the seconds keep counting | Nothing is saved, so "Check" again is safe, and the time stays honest |
| Every text from the AI or the database goes through `escape_markdown()` | Markdown turns `___` into a line and `$` into a formula |
| The page passes `db.DEFAULT_DATABASE_PATH` in every call | Default arguments are fixed when Python reads the function; this lets the page test use a temporary database |

**Problems and how I solved them**

- The first test run passed with no change (355, then 356 with the Skip test).
- A starting value that is a list would be shared between resets: `forget_current_exercise()` creates a new list each time.
- I did not make the correct word bold inside the corrected sentence (my plan said so): a correct answer has no `correction` field to find it, so it would work only sometimes.
- `docs/PROGRESS.md` had my own change (long dashes → short hyphens in the titles); kept as it is.

**Next**

- Done the same day: tested the page in the browser, it works. Part 3 ticked.
- Part 4: gold file (50 rows), `run_eval.py`, hand review of 20 exercises. The `wrong_grade` reports can give real rows for the gold file.

---

## 2026-11-16 - Step 2 Part 2: checking answers, the grader prompt, the exercise stock

**What I did**

- Ran the batch demo first (open since last session): **0 weak sentences of 5**, first try, no 503 (`gap_exercise_batch@a64005`, signal + default effort).
- Part 2 in 8 small commits:
  - `GapGrade` + `DetectedMistake` schemas (`344bd07`): the main error type can be `spelling` only when the exercise tests spelling.
  - `save_attempts()` (`ccd464d`): all rows of one answer in ONE transaction, all or none.
  - Code checks on the AI grade (`eecdd80`): quotes must be whole words of my full sentence (bracket clue removed); `corrected_sentence` must equal my sentence with the corrections (only logged).
  - The grader prompt `gap_grade` (`8075f02`): verdict rules, slips of other skills, 3 parts, the `tag_when` lines of the other skills.
  - `RequestBudget` in `llm.py` (`9be457f`): several `ask()` calls share 4 requests and 20 seconds; a fail-fast version for refills.
  - `grade_gap_answer()` (`efc22d0`): code first, then the AI, one retry for bad quotes, fallback to my answer, `GapResult` for the page.
  - Grade demo (`c36e80e`) and the fixes it showed (`6a5493e`).
  - The exercise stock (`bc6b5d5`): `get_next_gap_exercise()`.
- Tests: 327 in total (199 at the end of Part 1, so 128 new, with the code check of `afecebd`), ruff clean. Pushed to GitHub.
- Learning notes 010 (database transactions: all or nothing) and 011 (one object shared by several calls: the request budget).

**The batch demo (present simple, A2, daily life)**

| Prompt version | Weak sentences |
| --- | --- |
| `gap_exercise_batch@782cdb` | 5 of 5 |
| `gap_exercise_batch@ef2ee2` | 2 of 5 |
| `gap_exercise_batch@a64005` (signal + default effort) | **0 of 5** |

- Every sentence had a clear signal ("Every morning", "On Saturdays", "Each Tuesday", "Every Sunday", "During every check-up").
- To watch in the hand review (Part 4): all 5 tested only the `-s` of he/she/it. No do/does, no negative, no question. Good sentences, but not the whole skill.

**The grade demo (real Gemini, 6 answers, temporary database)**

| Answer | Expected | Gemini |
| --- | --- | --- |
| writen | correct + spelling | ✅ |
| writed | correct + irregular_verbs (Almost) | ❌ wrong + irregular_verbs on the SAME word |
| write | partial | ✅ |
| have been living | correct + note | ✅, but the note said "present continuous" (it is present PERFECT continuous) |
| live | wrong | ✅ with the Portuguese reason ("vivo aqui desde") |
| asdf | wrong | ✅ |

- No bad quotes, every corrected sentence matched. Tone: kind, and it quotes my words.
- **4 of 10 requests were 503 with `low` effort** (on the grader). So the 503 errors are not only a default-effort problem. All recovered inside the budget (1–2 retries).
- Gemini wrote a `note` on wrong and partial answers too, although the prompt says to leave it empty.

**Decisions and why**

| Decision | Why |
| --- | --- |
| Quote checks in `grading.py`, not in the schema | A schema error twice loses the whole grade; my rule is "never block me", so the code needs the grade to fall back |
| One retry fixes all problems at once (bad quotes + same words twice), one note per problem | Fewer requests; the free tier has a daily limit |
| One budget per graded answer: about 4 requests and 20 s, counting the retry | My ceiling. Without it, two `ask()` calls could reach 8 requests and 40 s |
| One slip counts against ONE skill: the detected mistake cannot quote the same words as the main one; retry, then keep the verdict and drop the detected row | The demo counted "writed" twice; that would lower two skills for one slip |
| `note` only for a correct answer with no slip | Gemini ignores the prompt here. The reminder is enough for a slip; wrong/partial have the 3 parts |
| The note stays required on "also right" answers but not with a detected slip | Two lines saying the same thing on screen |
| `corrected_sentence` check: only logged | A different sentence is a quality signal, not a reason to spend a request |
| The bracket clue is removed before checking quotes | A quote "finish" must not be found in "(finish)" |
| The topic is a filter on the stock; "any topic" is the default | Asking for travel and getting a meetings sentence would feel like a bug |
| Stock: refill below 3; fail fast while exercises remain; normal retries only when the stock is empty | I keep practising when Gemini is busy, and only wait when there is nothing else |
| "Any skill" picks a random exercise from the stock, not the oldest | Not 5 sentences on the same skill in a row |
| Part 4 additions: review ~20 explanations for wrong rules or terms; compare the gold agreement with `low` vs default grader effort | The demo showed a wrong grammar term with a right verdict: the gold verdicts alone would not see it |

**Problems and how I solved them**

- An exact match with my own capital letter ("Written") built the corrected sentence with "Written" in the middle. A test caught it: the corrected sentence now uses the matched correct answer.
- `\b` fails when a quote ends with an apostrophe or a full stop: used `(?<!\w)…(?!\w)` instead.
- The fallback quote (my answer) plus the correction can give "has has written": logged as a corrected-sentence mismatch, as expected.
- Claude ran a small Python script to tick PLAN.md without asking first (my rule: ask before every terminal command). It only ticked 18 lines; noted so it does not happen again.

**Next**

- Part 3: the Practice page (fill the gap), using `get_next_gap_exercise()` and `grade_gap_answer()`.

---

## 2026-11-16 - Step 2 Part 1: batches of 5, the first migration, a stricter prompt

**What I did**

- Planned Step 2 in 5 parts (batch creation, answer checking, Practice page, gold file, two more exercise types) and wrote many decisions into PLAN.md before any code.
- Part 1 (`02ad729`): one request now creates 5 fill-the-gap exercises. Each item is checked alone, bad items are dropped and logged in `logs/dropped_exercises.jsonl`. New column `exercise_type` (first migration, version 1 → 2, with a backup copy). `get_unanswered_exercises()` so saved exercises are used before asking the AI.
- The `signal` field (`9c36f05`): the AI names the exact words that force the answer; the code checks they are in the sentence and are not the gap or the verb in brackets.
- Reasoning effort per task (`da9decc`): `llm.ask()` receives `"create"` or `"grade"`, and the values live in `.env` (`AI_REASONING_EFFORT_CREATE=` empty = Gemini's default, `AI_REASONING_EFFORT_GRADE=low`).
- Removed 8 ambiguous exercises from `data/tutor.db` (with a backup before each cleanup) and kept them in `eval/weak_sentences.md`.
- Tests: 199 in total (53 new), ruff clean. Pushed to GitHub.
- Learning note 009 (database migrations) and a new section in 008 (validating each item of a list alone).

**The prompt, measured on real sentences (present simple, A2)**

| Prompt version | What changed | Weak sentences |
| --- | --- | --- |
| `gap_exercise_batch@782cdb` | first batch prompt, hints about meaning | 5 of 5 ("this week", "today", "tomorrow", no signal, hard words) |
| `gap_exercise_batch@ef2ee2` | + one clear signal, vocabulary at the level, self-check | 2 of 5 (one still had "today", one had no signal) |
| with `signal` + default effort | + the AI must name its signal | not measured yet (Gemini busy) |

- The new hints are about meaning ("the scheduled call opens after a short delay"), not grammar ("the form for he, she, it").
- Tokens for 5 exercises: 459 prompt + 297 answer, about 1.5× one Step 1 exercise for 5× the exercises.

**Decisions and why**

| Decision | Why |
| --- | --- |
| Verdicts: correct = fits (spelling slip = correct + detected spelling); partial = half of the tested rule ("has finish"); wrong = rule not applied | My rule. A partial must mean something precise to count as half in mastery |
| A slip that belongs to ANOTHER skill = tested skill correct + detected wrong row ("writed" in past simple, "have went" in present perfect → irregular_verbs) | I used the structure, I chose the wrong form of an irregular verb. Shown as yellow "Almost" |
| Review (Step 7) also brings back a submission where only a detected row is wrong | Otherwise "writed" would never come back |
| Word order skills: the word_order category + too_enough, phrasal_verbs_separable, have_something_done | With "to be" or articles, word order does not test the skill |
| Gold file: Claude writes 50 rows with my verdict empty; ≥ 10 of my real mistakes; a `sure` column; Claude's verdicts in a separate file I do not open first | My verdicts must be mine; three graders (me, Claude, Gemini) to compare |
| Migration, not a new database; backup before any migration; one transaction per step | Practice for later steps, and a failed migration must leave nothing half done |
| The batch list uses a loose item model; each item is checked alone | One bad item must not lose the 4 good ones |
| Signal rule written in a GENERAL way, no present simple example in the template | The template is shared by all skills; an example of one tense pushes every skill toward it |
| When my answer is natural but different from the expected one, the verdict is correct + "also right" note | The prompt cannot remove every ambiguous sentence: the grader is the second protection |
| Reasoning effort per TASK, values in `.env`, not in code | `reasoning_effort` is a Gemini option: switching provider must stay a settings change |
| Effort comparison in Part 4: blind, 40 + 40 exercises, same skills and topics | 20 vs 20 is too small with a random AI; blind so I do not judge by the group |
| Exercise stock: Practice never waits for a live request; refill when below 3 | Today 8 of 12 requests were 503. I want to keep practising when Gemini is busy |

**Problems and how I solved them**

- The first batch prompt wrote sentences where another tense was natural ("this week", "today", "tomorrow"). Fixed with the signal rule, the vocabulary rule and the self-check (5/5 → 2/5 weak), then the `signal` field.
- The new `exercise_type` check (a Practice exercise needs a type) broke 2 old tests that created exercises without one: updated them.
- `GapExerciseDraft` is shared with the Step 1 prompt: a required `signal` would break it, so the Step 1 prompt asks for it too. `scripts/part4_experiments.py` now says it is a record that will not run again.
- Gemini was busy: the first demo needed 3 requests (2 × 503, then OK), and the last 2 demo runs failed with 3 × 503 each. The retry code behaved exactly as planned (2 s, 4 s, stop).

**Open questions / next**

- First thing next session: run the batch demo (signal + default effort) and count the weak sentences.
- Then Part 2: answer checking, `GapGrade` with `detected_mistake`, saving attempts, and the exercise stock.

---

## 2026-11-16 - Step 1 done: the first real exercise in the database (Part 5)

**What I did**

- The AI now returns a `GapExerciseDraft` (sentence, expected answer, accepted answers, hint). The code adds
  `skill_id` and `level`, so the AI cannot choose the wrong skill.
- A new prompt with ONE skill: name, typical mistake (marked as "only an illustration, do not reuse its words"),
  `tag_when` (the line is left out when the skill has none), a sub-topic, and the last 5 sentences to avoid.
- New file `tutor/exercises.py`: `TOPICS` (4 topics × 6 sub-topics), `choose_random_skill(level)` (at or below
  the level), and `create_gap_exercise(skill_id, level, topic)` (prompt → `llm.ask()` → save).
- `exercises` table: new columns `sub_topic`, `accepted_answers` (JSON list) and `hint`. Free today, because
  `data/tutor.db` did not exist yet: no migration.
- No repeated sentences: a sentence identical (after normalizing) to one already saved for the skill is an
  invalid answer, so `llm.ask()` retries once.
- `scripts/step1_demo.py`, with an optional skill id. `scripts/part4_experiments.py` keeps a frozen copy of the old prompt.
- Tests: 146 in total (32 new), ruff clean. Learning note 008 (schema factory with a `ClassVar`).

**The real demo (2 requests, no retry)**

| Run | Topic / sub-topic | Sentence | Answer |
| --- | --- | --- | --- |
| 1 | daily life / a visit to the dentist | My dentist always ___ (check) my teeth during a visit. | checks |
| 2 | travel / visiting a museum | The guide ___ (start) the museum tour at ten o'clock. | starts |

- The second prompt listed the first sentence under "sentences already used" (checked in the log); the AI wrote
  a clearly different one.
- Prompt tokens: **about 300** (298 and 308), against 1069 with the old prompt and its list of 49 skills (−72%).
  1.4 s and 1.1 s. Prompt version `gap_exercise@c2deeb`.
- Compared with the experiments ("My brother usually ___ (wake) up" every time): the code choosing skill and
  sub-topic gives real variety.

**Decisions and why**

| Decision | Why |
| --- | --- |
| The AI returns a draft; the code adds skill and level | The code chooses them: the AI cannot get them wrong. A hand review of 20 exercises in Step 2 checks the AI wrote about the right skill |
| The duplicate check lives in the schema, not in a new retry loop | It reuses the "bad answer → retry once" rule of `llm.ask()`: logged, counted, inside the 4-request maximum |
| The prompt shows the last 5 sentences; the check uses ALL saved sentences of the skill | A short prompt, but no repeated sentence ever |
| The `tag_when` line template is in the version hash | Changing its words must give a new prompt version too |
| `accepted_answers`, `hint` and `sub_topic` columns now | Step 2 (code check, hint button) and Step 7 (Review) need them; adding them later needs a migration |
| New file `tutor/exercises.py` | Logic between prompt and database must be tested and reused by the Practice page (pages stay thin) |
| The experiment script keeps the old prompt | So it stays a true record of what E1–E4 sent |

**Problems and how I solved them**

- 9 tests failed with `NameError: name 'used_sentences' is not defined`. Inside a class body,
  `used_sentences = tuple(used_sentences)` cannot read the function argument with the same name: Python looks in
  the class and the module, not in the function around it. Fixed by renaming the argument
  (`sentences_already_saved`). See learning note 008.
- Two lines were 121 characters (limit 120): split.

**Open questions / notes for Step 2**

- The two hints were almost the same ("Think about the correct ... form for he, she, or it"): generic, and they
  name the grammar rule, which makes the exercise easier. In the Step 2 prompt, ask for hints about the meaning
  of the sentence.
- `accepted_answers` was empty both times (correct for "checks" and "starts"). Watch if the AI fills it when
  other answers really exist.

**Next**

- Step 2 - Practice. First a detailed plan, as for Step 1.

---

## 2026-11-16 - Step 1: skill list, database, first prompt, AI experiments

**What I did**

- Planned Step 1 in detail (many of my own rules added to PLAN.md: `source`, `submission_id`, naturalness,
  `mistake_text` / `correction`, prompt versions from the template, UTC dates, foreign keys, safe `init_db()`).
- Part 1: `tutor/skills.py`, 53 skills (50 to learn + 3 general), with my own real mistakes as examples and
  `tag_when` for skills that overlap. 22 tests.
- Part 2: `tutor/db.py` (6 tables, `connect()`, `init_db()`, `save_exercise()`, `save_attempt()`, `get_attempts()`)
  and the Pydantic models `Exercise` and `Attempt`. 25 tests, all on a temporary database.
- Part 3: `GapExercise`, the first prompt, automatic `prompt_version` (name + hash of the template). Tests: 74 in total.
- Part 4, experiments with the real API (`scripts/part4_experiments.py`), before writing `llm.py`.
- Part 4: `tutor/llm.py`, the AI engine. `ask()` sends a prompt and returns a validated Pydantic object, with
  retries, a log (`logs/ai_log.jsonl`) and a daily counter. 40 tests with a fake AI and a fake clock
  (0 real requests). Tests: 114 in total, ruff clean. Part 4 ticked in PROGRESS.md.
- Two commits (`233adc4` Part 3 + experiments, `05a962d` Part 4), pushed to GitHub.
- Learning notes 004 (pytest), 005 (SQLite), 006 (fakes and monkeypatch), 007 (retries with a time budget).

**AI experiments (Part 4) — what we learned**

| # | Question | Result |
| --- | --- | --- |
| E1 | Does `parse()` with a Pydantic model work on Gemini? | Yes. Valid `GapExercise`, our validators ran. 1.8 s, 1069 prompt tokens (mostly the skill list) + 84 answer tokens |
| E2 | Can `skill_id` be an enum of the 49 fill-the-gap ids? | Yes, Gemini accepts the schema (idea A) |
| E3 | Which model name does Gemini return? | Exactly `gemini-3.5-flash-lite`, the same as `.env`, no `models/` prefix |
| E4 | `reasoning_effort="low"` vs default (3 + 3 requests) | low 0.9 s vs default 1.6 s on average, same answer size. Quality to compare on the gold file in Step 2 |
| E5 | Real 429 body (6 requests at once on `gemini-3.8-flash`) | **No 429.** 4 × 503 UNAVAILABLE "high demand" (3.6–42 s) and 2 timeouts at 60 s. Not repeated today |
| E6 | Wrong key | **400** BadRequest, INVALID_ARGUMENT, "Please pass a valid API key" (not 401/403) |
| E7 | Wrong model name | 404 NotFound, NOT_FOUND |

Other findings:

- Gemini error bodies are a **list with one item**, `[{'error': {...}}]`, not a plain dict. Code must read both.
- The 503 body had no wait time and no `retry-after` header. The real 429 format is still unknown: the log will
  keep the full body the first time one happens.
- The `openai` client retries 429 by itself 2 times by default: we use `max_retries=0`, so every request is ours,
  logged and counted.
- E1, E2 and E4 all wrote almost the same sentence ("My brother usually ___ (wake) up..."), because the AI chose
  the skill itself and always picked the easiest one.
- Total cost: 8 Lite requests (of 500) and 6 Flash requests (of 20).
- **Failed requests DO use quota.** AI Studio after E5: Gemini 3.8 Flash showed **6 / 5 RPM in red**, so all 6
  failed requests (4 × 503 and 2 timeouts) were counted. Lite showed 6 / 15 RPM. This confirms the rules
  "count every request sent, including failed ones and retries" and "few retries, with a time budget".
- The experiment script does not use `llm.py`, so its requests are not in the log: the counter cannot see them.
  That is why `AI_DAILY_LIMIT_MARGIN=20`: the app stops 20 requests before the real limit.

**Decisions and why**

| Decision | Why |
| --- | --- |
| The CODE chooses the skill, the AI only writes the sentence | The AI always chose the same easy skill. The tutor must decide what I practise (selector, or weak skills) |
| Variety: a random sub-topic and the last sentences to avoid go in the prompt | Avoid the same sentence again and again |
| 503 is handled like a per-minute 429: at most 2 retries (2 s, then 4 s), total budget about 20 s | Google says 503 is temporary. A retry budget stops the app from waiting too long |
| A wait time in the error body (`retryDelay`) is used if present; more than ~10 s → do not wait, tell me how long | We have not seen a real 429 yet, so we do not guess its format |
| Timeouts are not retried; timeout 30 s, setting `AI_TIMEOUT_SECONDS` | Lite answers in 1–2 s. A 30 s wait is already too long |
| A wrong key or model → `AIConfigurationError` "check your key and model in .env", by status AND message | A wrong key is a 400, and other 400s exist (for example a schema Gemini rejects) |
| `reasoning_effort` becomes a setting `AI_REASONING_EFFORT` | 2× faster in E4; quality to check on the gold file |
| `skill_id` enum: yes, Gemini accepts it | Will be used where the AI tags skills (grader, Writing). Code validation stays |
| `GapExercise`: the hint must not contain the answer (whole words), clean accepted answers | Found while reviewing Part 3 |
| No "In my own words" section in learning notes | My choice |
| Tests use a fake model name (`fake-test-model`) | Tests must not depend on `.env` |
| Any 400 that is not about the key → `AIRequestRejectedError` "the app sent a request Google refused, see the log", never retried | Retrying later would never fix a refused request |
| "Wait N seconds" errors carry the number in `retry_after_seconds` | A page can show it or count down |
| `AI_DAILY_LIMIT_MARGIN=20`: the app stops at 480 of 500 | The counter does not see requests made outside `llm.py`, and failed requests count |
| Every exception name ends in `Error` (`AIUnavailableError`, `AIDailyLimitError`...) | Ruff rule N818, and the same style as `AIConfigurationError`. I chose renaming over turning the rule off |
| The AI returns a `GapExerciseDraft`; the code adds `skill_id` and `level` (Part 5) | The code chooses the skill, so the AI cannot get it wrong. A hand review of 20 exercises (Step 2) checks they really test the skill |
| `.env` needs only `AI_DAILY_LIMIT`; the other new settings have defaults | `.env.example` lists them all, so I can see every setting in one place |

**Problems and how I solved them**

- I changed `skills.py` without noticing (one extra space). `git status` showed it, `git diff` showed what it was, `git restore` undid it.
- The missing final newline (ruff W292) comes from Claude's file-writing tool, not from my editor.
- My first counts were wrong twice (51 → 49 fill-the-gap skills; 47 → 46 tests). Tests and checking by hand caught them.
- The real `openai.APITimeoutError` cannot be created in a test without a network request. The test creates it
  without its `__init__`; `llm.py` only checks its type, so that is enough (learning note 006).
- Ruff found 7 problems after `llm.py`: 1 missing newline (auto-fixed), 1 line too long, 5 × N818 (fixed by the rename).
- `git` shows "LF will be replaced by CRLF" warnings on Windows: harmless, Git changes the invisible line endings.

**Open questions**

- The real 429 body format. The daily-quota check looks for words from Google's docs (`PerDay`, `daily`);
  fix it when the log keeps a real 429 body.

**Next**

- Part 5: `GapExerciseDraft` (the AI does not return `skill_id` and `level`), the prompt with ONE skill, a
  sub-topic and sentences to avoid, then `scripts/step1_demo.py` (one random A2 skill → `ask()` → save in the
  database). That closes Step 1.

---

## 2026-11-16 - Step 0: setup done, app on GitHub

**What I did**

- Renamed the git branch from `master` to `main`.
- Created the project files: `.gitignore`, README, MIT license, `requirements.txt`, `.env.example`, `pyproject.toml` (ruff settings).
- Created the empty app: `app.py` with `st.navigation`, 9 pages in 3 menu groups (Today, Study, Track), and empty `tutor/` modules.
- Created the virtual environment (`.venv`) and installed the libraries.
- Created the Gemini key and tested it with `scripts/check_ai.py`.
- Checked the code with ruff, then pushed everything to https://github.com/catarinafelixcr/english-tutor
- Wrote learning note 002 about virtual environments.

**Decisions and why**

| Decision | Why |
| --- | --- |
| My code style rules are in CLAUDE.md | Blank lines between blocks, compact lists, long names, positional arguments, no type hints, early returns. Claude follows them in every session |
| Two exceptions to the style | Keyword arguments when a library forces them (`OpenAI(base_url=...)`), and type annotations in Pydantic models (they define the schema) |
| ruff added now, not in Step 10 | Clean code from the first line. Only `ruff check`, not `ruff format`, because the formatter puts one item per line in long lists |
| ruff rule RET504 turned off | It wants `return {...}` directly. I prefer a descriptive name before the return: clearer and easier to debug |
| Repo created empty on GitHub | README, license and .gitignore were already local. Creating them on GitHub too would cause a conflict on push |
| No Claude co-author line in commits | My choice: the commits are mine |
| Claude explains every terminal command and waits for my "yes" | I want to understand what runs on my computer. Git commands only need the question |
| Model `gemini-3.5-flash-lite` | `gemini-3.8-flash` has only 20 requests/day; Lite has 500/day and 15/minute, and it is faster. Good enough to find and explain a mistake. A fixed name, not "latest", so the grader does not change by itself |
| Daily AI usage counter (added to PLAN.md) | Count requests in Step 1, show "AI today: 37 / 500" in Step 4, so I know when I am near the limit |
| No backup AI for now | Gemini is enough to start. Groq or Ollama can be added later in `.env` |

**Problems and how I solved them**

- `Error code: 404` with `gemini-2.5-flash`: the model name no longer exists. Fix: `check_ai.py` now lists the Flash models my key can use when this happens.
- I renamed `.env.example` to `.env` instead of copying it. Fix: `git restore .env.example`. The file now says "COPY (do not rename)".
- ruff W292 "no newline at end of file" in all Python files. Fix: `ruff check --fix .`. Later found: the cause is Claude Code's file-writing tool (it happens on every file Claude creates), not my editor. So `ruff check --fix .` after Claude writes a file.
- The AI's first answer was correct but felt too abrupt ("No, it is not correct..."). To solve in Step 2: tone instructions in the prompts (kind, explain the Portuguese reason).

**Next**

- Step 1: the AI engine (`tutor/llm.py`), the skill list and the database.

---

## 2026-11-13 — The idea and the plan

**What I did**

- Had the idea: a free web app to learn English with an AI that says if my
  answer is right or wrong, and why.
- Tested two prototypes in Claude: a simple fill-the-gap game, then an
  "AI English Tutor" page with fill the gap, check my sentence and listening.
- Wrote the full build plan (docs/PLAN.md): 9 sections and Steps 0 to 10.
- Created the project folder with CLAUDE.md and this docs folder.

**Decisions and why**

| Decision | Why |
| --- | --- |
| Python + Streamlit | I am a data scientist: I know Python, and charts are easy |
| Gemini API free tier as the main AI | Free and good quality. Limits are shown in Google AI Studio |
| AI provider set in `.env` | Free limits change. I can switch to Groq or Ollama without changing code |
| SQLite database | One file, no server, works well with pandas |
| Save every answer from Step 1 | The tutor ("you must study X") and the dashboard both need this data |
| Dashboard late (Step 8) | Charts need weeks of answers to show something real |
| One fixed list of skills | Without it the app cannot count my mistakes by topic |
| Test the AI grader with 50 hand-graded answers | An AI that grades wrongly would teach me wrong rules |
| Build with Claude Code | I want to learn it. I have Claude Pro this month |
| Local folder first, GitHub after | I can prepare the files first and push when Step 0 works |

**Problems**

- None yet.

**Next**

- Step 0: install the tools, create the empty app, first commit, push to GitHub.
