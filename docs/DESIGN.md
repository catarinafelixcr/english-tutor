# Design guide: Look and feel

Written 2026-12-04, before "Step 3b – Look and feel". Status: **Q1, Q2, Q4 answered by Catarina; Q3, Q5, Q6, Q7 answered with Claude's recommendation, for her review**. Parts a to e are built (2026-12-04); Q7 is not built (it waits for her review of the cards). What to check: `docs/review/2026-12-04-look-and-feel.md`.

The app works, but it is not intuitive and it does not help memory enough. This guide says how every screen should look and speak, so the pages can be rebuilt one by one with the same rules.

**The model is a good grammar book, not a chatbot.** Think of *English Grammar in Use*: a calm page, one topic, a short rule, clear examples, the wrong form and the right form side by side, and exercises. Nothing on the page talks about itself, and nothing celebrates.

**Limits:** only what Streamlit 1.68 already has (`st.markdown` colours and badges, `st.segmented_control`, `st.pills`, `st.expander`, `st.progress`, `st.container`, and the theme in `.streamlit/config.toml`). No new library, and no CSS tricks.

---

## How to read the mockups

The mockups are plain text. These marks stand for styles:

| Mark in a mockup | What it looks like on screen | Streamlit |
| --- | --- | --- |
| `[-have-]` | the wrong form: red, with a line through it | `:red[~~have~~]` |
| `[+has+]` | the right form: green and bold | `:green[**has**]` |
| `**has**` | a key word of a rule: bold, normal colour | `**has**` |
| `_perder_` | Portuguese: grey italic | `:gray[*perder*]` |
| `<A2>` | a small level badge, in the level's muted colour | `:blue-badge[A2]` (made by `style.level_badge()`) |
| `[ Check ]` | a main button (only one per screen) | `st.button(..., type="primary")` |
| `( Hint )` | a quiet button | `st.button(...)` |
| `[+] Title` | a closed box: opens with a click | `st.expander("Title")` |
| `■■■■■■□□□□` | a thin bar | `st.progress(...)` |
| `small text` in a grey line | a caption | `st.caption(...)` |

---

## 1. The ten rules

1. **No emojis anywhere.** A Material icon (`:material/...:`) only when it really helps, and rarely (section 3).
2. **Short and calm, like a good teacher.** No exclamation marks, no "Great job", no forced cheer (section 2).
3. **Few colours, and each colour has one meaning everywhere** (section 4). Red means only "the wrong form". Green means only "the right form".
4. **Portuguese always has the same style:** grey italic. English is normal text.
5. **Typography shows wrong and right.** The wrong form is red with a line through it. The right form is green and bold. The key word of a rule is bold.
6. **In a corrected sentence, only the word that changed is highlighted.**
7. **One main thing per screen.** In Practice, that is the sentence and the answer box. Everything else stays closed until I need it.
8. **Practice asks for the exercise type first,** then the level, then the skill.
9. **Progress I can see:** a thin bar for the daily goal, and a plain line when a skill changes status ("Verb to be: weak → learning").
10. **The page never talks about the AI** unless something is broken. A grammar book does not say who printed it.

---

## 2. Words and tone

**The voice:** short sentences, present tense, no praise words, no exclamation marks. The verdict is a fact. The explanation is a rule.

### The fixed texts of the app: today and the new version

| Where | Today | New |
| --- | --- | --- |
| Result title, correct | Correct! | Correct. |
| Result title, almost | Almost! | Almost. |
| Result title, partial | Partly right | Partly right. |
| Result title, wrong | Not quite | Not quite. |
| Try again mode, wrong | Not right yet. Try again. | Not quite. Try again. |
| Try again mode, partial | Partly right. Try again. | Partly right. Try again. *(no change)* |
| Empty answer | Type an answer first. | Type an answer first. *(no change)* |
| The same answer twice | You already tried this. Try something different. | You already tried this answer. |
| Daily goal reached | Daily goal reached. (green, with an icon) | Today's goal: done. (normal text, no colour) |
| Study box | **Verb to be** is weak: 40% in your last 10 answers. Study it now? | Verb to be needs work: 4 of your last 10 answers were right. *(button: Open the lesson)* |
| Spinner | Checking your answer... | Checking... |
| Lesson end | Lesson finished. Verb to be: Learning · 70% … | End of the lesson. Verb to be: weak → learning. |

The numbers in the study box change on purpose: "4 of your last 10" is easier to picture than "40%".

### Texts that Gemini writes

The grader prompt says today: "Tone: kind and encouraging, but the verdict stays strict." This tone was your decision of 2026-11-16, so I do not change it alone (question Q1 at the end). My proposal is to change it to:

> Tone: calm and short, like a grammar book. No exclamation marks, no praise words ("Great", "Well done", "Good try"). Explain the reason (often the Portuguese structure behind the mistake). The verdict stays strict.

A new prompt text gets a new prompt version, so Part 4 (the gold file) would measure it like any other change. It costs no extra request: the next normal grades use it.

### Words about the AI

The page names the AI only when something fails, and then it says what to DO, not what happened inside:

```text
Today:  The AI is busy (503). Try again in a few seconds.
New:    The checker is busy. Try again in a minute.            ( Try again )
        Your answer is kept.
```

The menu counter stays, because you asked for it, but it becomes quiet. It moves to the bottom of the menu as a plain grey line, with no robot icon (section 9).

---

## 3. Symbols

- **No emojis.** There are none in the code today. The rule is for new texts, for the rule cards (if one ever gets one), and for Gemini's texts (Q1).
- **Material icons, rarely.** One icon at most per element, and only where the icon is faster to read than a word:

| Icon | Only for |
| --- | --- |
| `:material/check:` | next to "Correct." |
| `:material/close:` | next to "Not quite." |
| `:material/lightbulb:` | the Hint |
| `:material/menu_book:` | "The rule" and links to a lesson |
| `:material/cloud_off:` | the checker is not available |
| menu icons | the menu items (as today) |

Everything else loses its icon: the seen line, the flash message, "Help used", the lesson counter, the study box, "Small mistakes that come back".

---

## 4. Colours

Each colour has **one** meaning, everywhere in the app.

| Colour | Meaning, and nothing else |
| --- | --- |
| red | the wrong form I wrote |
| green | the right form |
| grey (`gray`) | Portuguese text, and small secondary lines (captions) |
| orange | attention: something about the app itself (the TEST DATABASE banner, no backup folder, the AI counter near the limit). Never about my English. |
| blue | level A2 |
| violet | level B1 |
| yellow (dark, muted) | level B2 |
| the primary colour (a dark ink blue) | level C1, the ONE main button of a screen, and the bars |

**A1:** the app has no A1 skills (`VALID_LEVELS` starts at A2). If A1 skills come one day, A1 can take a muted teal (question Q3).

### What changes because of this table

- **Result boxes.** `st.success` (a green box), `st.error` (a red box) and `st.warning` (a yellow box) colour the WHOLE message. That breaks the table: a red box would say "wrong" about a whole explanation. The verdict becomes one plain bold line, and the colour goes only on the forms (section 5).
- **Skill statuses.** In Learn, weak is red, learning orange, new grey and strong green today. Red and green must mean only "wrong form" and "right form", and orange is now a level. So statuses lose their colour and become words with the score (section 7). The order of the list (weak first) already says what matters.
- **Warnings about the app** (the TEST DATABASE banner, the backup note in the menu, the AI counter near the limit) are orange, and only they are orange (Q2: Catarina chose orange for the banner, so red keeps only one meaning).

### The theme (`.streamlit/config.toml`, a new settings file)

The named colours of Streamlit are bright by default. The theme can soften each one, so every `:blue-badge[...]` and `:red[...]` in the app gets the muted version without changing the code:

```toml
[theme]
base = "light"
backgroundColor = "#FBFAF7"   # warm paper, not pure white
textColor = "#1F2328"         # ink
primaryColor = "#2F4A6D"      # dark ink blue: the main button and the bars
font = "Georgia, serif"       # a book font, already on Windows and Mac (no download)
redColor = "#B3261E"          # the wrong form: clear but not loud
greenColor = "#2E7D32"        # the right form
grayColor = "#6B6F76"         # Portuguese and captions
orangeColor = "#B06A2B"       # attention: about the app, never about my English
blueColor = "#4A6FA5"         # A2
violetColor = "#7A5C99"       # B1
yellowColor = "#9A7B1C"       # B2
# C1 uses the primary colour (the badge :primary-badge[C1])
```

The exact colour values are a first proposal, to adjust in the browser. The font is question Q4: a serif font makes it feel like a book, but some people read a screen faster in a sans-serif font. In the built file the font line is switched off (`# font = ...`) until Catarina tries it.

---

## 5. Wrong and right with typography

### The forms

- The wrong form I wrote: **red, with a line through it**.
- The right form: **green and bold**.
- The key word of a rule: **bold, normal colour**.
- Portuguese: grey italic, always, even inside an English line.

### A wrong answer (fill the gap, present perfect)

```text
She ___ finished the report, so she can go home.

Not quite.                                                    (with the close icon)

  She [-have-] [+has+] finished the report, so she can go home.

  You wrote "have". With she, the verb is **has**.
  Rule: he / she / it + **has** + past participle.

  [+] The rule (reviewed): Present perfect
```

The full sentence is shown once, with the change inside it, so the eye goes to one place. The old separate line "Correct sentence: ..." goes away for fill the gap.

### A correct answer

```text
She ___ finished the report, so she can go home.

Correct.                                                      (with the check icon)

  She [+has+] finished the report, so she can go home.

  Also right: has now (a line only when there are other good answers)
```

Only the word that was in the gap is green. The rest of the sentence is normal.

### Almost (the tested rule is right, there is a slip in another skill)

```text
I ___ (write) to her yesterday.

Almost.

  I [-writed-] [+wrote+] to her yesterday.

  The past simple is right. "Write" is irregular: write → **wrote**.

  [+] The rule (reviewed): Irregular verbs
```

### Portuguese inside English

```text
I don't have ___ _(muito)_ time this week.            (the clue is Portuguese: grey italic)

Not quite.

  I don't have [-many-] [+much+] time this week.

  "Time" is uncountable here. _Muito_ is **much** with uncountable nouns.
```

### How the code finds "the word that changed"

For fill the gap, the changed word is the gap: my answer against the expected answer. For longer sentences (Writing in Step 4, Translate in Step 6), the code compares my sentence and the corrected one word by word with `difflib`. That is in the Python standard library, so it is not a new library, and the Listening plan already uses it. Only the changed words get colours.

---

## 6. Practice: one main thing per screen

### Choosing the exercise: type, then level, then skill

The choices go in a closed box, titled with what is chosen now, so the sentence is the first thing on the page:

```text
Practice
Today 12 / 15   ■■■■■■■■□□□                                   (thin bar)

[+] Fill the gap · <A2> · Any skill · Any topic
──────────────────────────────────────────────────────────────

    My sister ___ (work) in a hospital since 2020.
    Write the verb in brackets in the correct form.

    [ your answer                                     ]

    [ Check ]        ( Hint )  ( Rule )  ( Show the answer )

[+] Options and reports
```

When the box opens:

```text
[-] Fill the gap · <A2> · Any skill · Any topic

    Exercise   ( Fill the gap )  ( Fix the error )  ( Word order )     ← st.segmented_control
    Level      ( A2 )  ( B1 )  ( B2 )  ( C1 )                          ← st.segmented_control
    Skill      [ Any skill                                  v ]        ← st.selectbox, grouped as today
    Topic      [ Any topic                                  v ]
```

- **The type comes first** because it changes everything else: some skills exist only in one type (`capitalization` is only in Fix the error).
- **Only the types that exist are shown.** Until Fix the error and Word order are built, the row has one choice. It stays in its place so the page does not move later (question Q5).
- **The box is open the first time** (nothing chosen yet). After that it stays closed.
- **A lesson from Learn** sets these choices for me and shows its counter on the summary line instead: `Lesson: Verb to be · sentence 2 of 5`.

### The help ladder

The three help buttons are quiet buttons on one line, after the main button. What they show appears BELOW the answer box, so the sentence never moves:

```text
    [ Check ]        ( Hint )  ( Rule )  ( Show the answer )

    Hint (the lightbulb icon): Something that started in 2020 and is still true now.
```

After "Show the answer":

```text
    The answer is **has worked**. Type it to finish.
```

### Try again mode

Between tries, only the verdict line, my earlier answers, and the box:

```text
    My sister ___ (work) in a hospital since 2020.

    Not quite. Try again.                               try 2 of 3
    Before: worked

    [ your answer                                     ]
    [ Check ]        ( Hint )  ( Rule )  ( Show the answer )
```

### Under the result

In this order, and nothing more:

1. The verdict line (section 5).
2. The sentence with the change.
3. The why and the rule (2 lines).
4. A status line, only when a status changed: `Verb to be: weak → learning` (section 8).
5. The closed rule card: `[+] The rule (reviewed): Present perfect`.
6. `[ Next sentence ]`.
7. At the bottom, small: `[+] Report a problem`.

"Memory tip" and "Also right" stay, as single lines under the rule, only when they exist.

The "Try again mode" switch and "Skip: this sentence is bad" move into `[+] Options and reports`, closed.

---

## 7. Learn

### The skill list

```text
Learn

Study first
    Verb to be <A2>                  needs work · 4 of 10 right        ( Open )
    Past simple <A2>                 learning · 7 of 10 right          ( Open )
    Prepositions of time <A2>        learning · 6 of 9 right           ( Open )

All skills
[+] Verbs                                        2 need work · 1 strong
[+] Articles                                     not practised yet
[+] Prepositions                                 1 learning
...
```

- **Statuses as words with plain numbers.** "needs work" replaces "weak" on the screen (the database keeps `weak`). "New" becomes "not practised yet", or "3 answers so far", until it gets a score (question Q6).
- **Each category title has a short count,** so I see where the work is without opening it.
- The level badge sits next to the name, in the level's colour.

### A lesson

The page reads like a page of a grammar book: the rule, then MY mistakes, then exercises. (The card text below is only an example of the layout; the real text stays the reviewed one in `tutor/rule_cards.py`.)

```text
( All skills )

Verb to be <A2>
needs work · 4 of your last 10 answers were right

Explanation   ( English )  ( Portuguese )

  WHAT IT IS
  The verb **be** has three forms in the present: **am**, **is**, **are**.

  WHEN
  I **am** · he / she / it **is** · you / we / they **are**

  EXAMPLES
  I **am** a data scientist.
  They **are** in a meeting.

  PORTUGUESE
  _Eu sou_ and _eu estou_ are both "I am" in English.

  TYPICAL MISTAKE
  I [-is-] [+am+] tired.

Your mistakes
  I [-is-] [+am+] ready for the meeting.                     2 days ago
  They [-is-] [+are+] in the office.                         5 days ago

[ Practise 5 sentences ]
```

- **The mistakes use the same typography as the results**, so my own mistake looks like the "typical mistake" of the book. That link helps memory.
- **The card has small headings** (WHAT IT IS, WHEN, ...) like a book page, instead of five plain paragraphs.
- **The key word of the card in bold** (**am**, **is**, **are**). The cards are reviewed text, so the bold must be added by hand in `tutor/rule_cards.py`, with your review (question Q7).

---

## 8. Progress I can see

### The daily goal: a thin bar

On Home, and at the top of Practice (it replaces "This session: 5 answers · 3 correct"):

```text
Today 12 / 15   ■■■■■■■■□□□
```

When the goal is reached:

```text
Today 16 / 15   ■■■■■■■■■■■   Today's goal: done.
```

No colour, no icon, no animation.

### A status change: one plain line

Under the result, ONLY on the answer that changed a status:

```text
Verb to be: needs work → learning
Past simple: learning → strong
Prepositions of time: learning → needs work
```

The same line ends a lesson:

```text
End of the lesson.
Verb to be: needs work → learning · 7 of your last 10 answers were right.
```

The study box ("Open the lesson") stays, but it uses this line too: `Verb to be: learning → needs work`. It says WHAT changed, and the button says what to do.

---

## 9. Home

```text
Home

Today 12 / 15   ■■■■■■■■□□□
Streak: 4 days

Reviews due
  Review comes in Step 7.

Study first
  Verb to be <A2>   needs work · 4 of 10 right            [ Open the lesson ]

Small mistakes that come back
  Irregular verbs <A2>   3 in the last 14 days            ( Practise 5 sentences )

[+] Settings
```

The menu, in a grey caption with no icon: `AI today: 65 / 480` (Catarina's wording from Step 3, kept). It turns orange near the limit (orange = attention about the app).

---

## 10. The building order (after your review)

One page per commit, each with its tests, in this order:

1. **The base:** `.streamlit/config.toml` (colours, font), and a small module `tutor/style.py` with the text helpers: `wrong_form()`, `right_form()`, `portuguese()`, `level_badge()`, `status_words()`. Every page uses the SAME helpers, so the rules cannot drift. A test that scans the texts of `pages/` and `tutor/` for emojis and exclamation marks.
2. **Practice** (sections 5, 6, 8).
3. **Learn** (section 7).
4. **Home and the menu** (sections 8, 9).
5. **The prompt tone** (Q1), only with your OK.

**Done when:** you open each page after your browser test and find no emoji, no exclamation mark, no colour used for anything other than its one meaning, and in Practice the sentence is the first thing you see.

---

## Questions for you

- **Q1. Gemini's tone.** Do I change the grader prompt from "kind and encouraging" to "calm and short, no exclamation marks, no praise words"? It is your decision of 2026-11-16, and it gives a new prompt version.
  - **Answer (Catarina, 2026-12-04):** yes: calm and short, no exclamation marks, no praise words, still kind. Built LAST (part e), and the new prompt version goes in the journal.
- **Q2. The TEST DATABASE banner.** Can it stay red (the one exception to "red = wrong form")?
  - **Answer (Catarina):** orange, not red, so red keeps one meaning. Orange is now "attention: about the app" (section 4), so B2 moved from orange to yellow and C1 to the primary colour.
- **Q3. Level colours.**
  - **Claude's choice (to review):** A2 blue, B1 violet, B2 yellow (dark, muted), C1 the primary ink blue. Only 8 named colours exist in Streamlit, and red, green, grey and orange already have a meaning, so these are the four left. The badge shape and the letters make the level clear; the colour only helps to find it. No A1 today; if A1 skills come, its badge can be grey with the text "A1" (the badge shape keeps it apart from Portuguese grey italic).
- **Q4. The font.** Georgia (a book font) for the whole app, or the normal sans-serif font?
  - **Answer (Catarina, after trying it):** no Georgia. The normal font stays; the line stays off in `.streamlit/config.toml`.
- **Q5. Exercise types not built yet.**
  - **Claude's choice (to review):** show only the types that exist. A button that does nothing teaches me to ignore buttons. The row stays in its place, so the page does not move when Fix the error comes.
- **Q6. Status words.**
  - **Claude's choice (to review):** yes, on the screen: "needs work / learning / strong / not practised yet" (and "3 answers so far" before a score). "Weak" sounds like a judgement of me; "needs work" says what to do. The database, the code and the tests keep `weak / learning / strong / new`.
- **Q7. Bold key words in the rule cards.**
  - **Claude's choice (to review):** yes, by hand, in batches of 10 cards in `docs/review/`, like the cards themselves. Only the bold changes, never a word, and a test checks that each card's text without the `**` is the same as the reviewed one. It belongs to part c (Learn). **Answer (Catarina, 2026-12-04):** yes, only bold, no word changes, and every bold word listed for her check. **Built:** the card text is not edited at all; the key forms are listed per skill in `tutor/card_bold.py` and bolded when the card is drawn (WHAT IT IS, WHEN, EXAMPLES). Her check list: `docs/review/card_bold_words.md`.

Your notes from the browser test go here:

-
