# Look and feel: what changed and what to check (2026-12-04)

Step 3b, parts a to e, plus experiment B. Built by Claude alone, on your order. Each part has its own commit, and `ruff` and `pytest` pass (1091 tests). The design rules are in `docs/DESIGN.md`; my smaller choices are in `docs/review/2026-12-04-session-2.md` (section "Step 3b, Look and feel").

**Open the app on the test copy** (never on your real data):

```
python -m scripts.run_test_app
```

Then open http://localhost:8502. You see the orange "TEST DATABASE" banner. After the test: `python -m scripts.run_test_app --check`.

---

## The whole app (part a)

What changed: a calm theme (warm white page, dark ink-blue buttons, softer red and green), no emojis and no exclamation marks anywhere (a test checks it), the normal font (no Georgia), the TEST DATABASE banner in orange.

Check, in order:

1. [ ] The banner at the top and "TEST" in the menu are orange, not red.
2. [ ] The page background is a warm white, and the main buttons are dark blue.
3. [ ] You find no emoji and no "!" on any page.

## Practice (part b)

What changed: the sentence comes first, big; the choices are in one closed box whose title says what is chosen ("Fill the gap · A2 · Any skill · Any topic"); type first, then level, then skill; the verdict is one calm line ("Correct.", "Not quite."); the sentence is shown once with only the changed words marked (red struck through, then green bold); "You wrote "…". why" then "Rule: …"; a line when a skill changes status ("Verb to be: needs work → learning"); the thin daily bar "Today 3 / 15" instead of the session counter; Portuguese clues in grey italic; "Skip" and "Report a problem" together in a closed box at the bottom; app errors in orange, not red.

Check, in order:

1. [ ] The first thing you see is the sentence (after the title and the thin bar).
2. [ ] Open the choices box: the order is type, level, skill, topic, then "Try again mode". Close it: its title shows your choices.
3. [ ] Answer one sentence right: "Correct." with a check, and your word in green inside the sentence.
4. [ ] Answer one wrong, 3 times (try-again mode on): "Not quite. Try again." and "Try 2 of 3 · Before: ~~your answer~~". After the 3rd: the sentence with your wrong word struck through in red and the right word in green, then "You wrote …" and "Rule: …".
5. [ ] "You wrote" appears ONCE (Gemini also starts with it; the page does not repeat it).
6. [ ] Under the wrong result, the closed box "The rule (reviewed): …". Open it: small headings (WHAT IT IS, WHEN, EXAMPLES, PORTUGUESE, TYPICAL MISTAKE), and the typical mistake in the same red / green marks.
7. [ ] "More help": one step at a time (hint, then the rule with the start of the card, then the answer).
8. [ ] A much_many sentence: the clue "(muito)" in grey italic.
9. [ ] Gemini's explanation: calm and short, no "!", no "Great" or "Well done" (part e).
10. [ ] The bar "Today N / 15" grows after each answer.
11. [ ] "Report a problem" at the bottom: before an answer only "Skip: this sentence is bad"; after the result, the report form.

## Learn (part c)

What changed: no status colours (red and green mean wrong and right forms, so statuses are words); each skill row has the name, the level badge, the status in words ("needs work · 4 of 10 right", "not practised yet") and "Open"; each category title has a count ("Verbs · 2 need work · 1 strong"); a lesson reads like a book page: the name, the badge and "needs work · 4 of your last 10 answers were right", the language as two buttons (English / Portuguese), the card with small headings, "Your mistakes" in the result marks with "2 days ago", then "Practise 5 sentences".

Check, in order:

1. [ ] The level badges: A2 blue, B1 violet, B2 yellow, C1 dark blue (Q3). Easy to tell apart?
2. [ ] The status words read well (Q6): "needs work", "learning", "strong", "not practised yet".
3. [ ] A category title with a count, for example after the verb to be answers.
4. [ ] Open "Verb to be": the card looks like a grammar book page. The TYPICAL MISTAKE line is marked like a result.
5. [ ] Switch to Portuguese: the headings change too (O QUE É, QUANDO...). The Portuguese card is in normal text, not grey italic (my choice; question 2 below).
6. [ ] "Your mistakes": your sentence with only the wrong word marked, and "today" / "yesterday" / "N days ago" next to it.
7. [ ] "Practise 5 sentences" opens Practice in the lesson mode ("Lesson: Verb to be · sentence 1 of 5"), and the end shows the status change.

## Home and the menu (part d)

What changed: the same thin bar as Practice ("Today 12 / 15", "Today's goal: done."), "Streak: 4 days" as a plain line (no big numbers, no green box), "Study first" as one row with "Open the lesson", "Small mistakes that come back" with their count ("3 in the last 14 days"); in the menu, "AI today: 65 / 480" in grey with no robot icon (orange near the limit), and the backup warning in orange.

Check, in order:

1. [ ] The bar and "Streak: N days" are plain, with no colour and no icon.
2. [ ] "Study first": name, badge, status, "Open the lesson" opens the lesson.
3. [ ] After the browser test of Step 3 (verb to be wrong 6 times), verb to be is in "Study first".
4. [ ] The menu counter "AI today: N / 480" is a quiet grey line (your wording, kept).
5. [ ] Settings: change the daily goal, and the bar follows.

## Gemini's tone (part e)

The grader prompt asks for a calm and short tone, still kind: no exclamation marks, no praise words. **New prompt version: `gap_grade@162efc`** (before: `gap_grade@5192a2`). It is checked in Practice, item 9 above. If you still see "!" or praise, tell me: then a code check can remove them.

---

## Experiment B: the rule card in the creation prompt

20 AI requests of the 25 allowed. The real prompt was not changed, and the sentences were saved only in a copy (`data/experiment_b.db`).

- **Skill choice:** only ONE skill has 5 reviewed sentences in the current prompt version: `questions_negatives` (5 bad of 5). So the experiment ran on that skill, with 4 batches per arm (2 got "busy": 3 against 3).
- **Result:** no difference. Each arm: 15 items, 6 dropped by the code, 9 saved, **3 bad in my hand check, 6 good**. No copied card example.
- **The real cause of the bad sentences:** the tense is open ("Why ___ (you / show) this chart?" fits "are you showing" and "did you show"). The card does not fix that.
- **My recommendation:** do not add the card to the creation prompt. For `questions_negatives` (still paused), first try a prompt rule only for this skill (every sentence has a word that fixes the tense), about 10 requests; if it still gives over 30% bad, a fixed bank like possessives.

Details, the table and my reason for each sentence: `docs/review/2026-12-04-session-2.md` and `eval/experiments/cards_b_2026-12-04.csv`.

---

## Open questions for you

1. **Q3, Q5, Q6:** my choices are built (level colours, only the existing exercise types, the status words). OK after the browser test?
2. **Portuguese in grey italic:** only the Portuguese words the code can find (the clues) are grey italic. A whole card in Portuguese is in normal text, because a long grey italic text is hard to read. OK?
3. **Q7, bold key words: built after your OK** (the card text unchanged). Check the list in `docs/review/card_bold_words.md`, and in Learn open a card: the key forms are bold in WHAT IT IS, WHEN and EXAMPLES.
4. **The menu counter:** I kept your "AI today: 65 / 480" (the DESIGN mockup had changed it). OK?
5. **questions_negatives:** option (a) was tried (40% bad, over your line). The plan for (b), a fixed bank, waits for your OK: see the end of `docs/review/2026-12-04-session-2.md` (2 questions).
6. **The experiment copy** `data/experiment_b.db` is not in git (data/ is ignored). Delete it, or keep it for a while?
7. **Your notes from the browser test** go at the end of `docs/DESIGN.md` ("Your notes from the browser test go here").
