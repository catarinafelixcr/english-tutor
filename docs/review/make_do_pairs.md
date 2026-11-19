# make_do pair list: for your review

Written 2026-11-19 by Claude, while you were away (decision 4 of the journal). **Not in `skills.py` yet.**
When you approve it (with your changes), it goes into `skills.WORD_TRAPS["make_do"]`, in the same shape as the
`word_choice` pairs. Then Gemini only writes the sentence: the code gives it the pair.

## How the pairs work for make_do

- The brackets always show `(fazer)`. The noun AFTER the gap decides make or do: "I ___ (fazer) a mistake".
- `answer` is make or do, `trap` is the other one. The `used_for` text tells Gemini which noun to use.
- I left out every collocation where BOTH verbs are natural, because then the trap would be a right answer
  (the lesson of #81, "do a presentation").

## 8 pairs with MAKE (trap: do)

| # | Portuguese | Answer | Trap | used_for (the noun after the gap) | also_right |
| --- | --- | --- | --- | --- | --- |
| 1 | fazer (um erro) | make | do | a mistake | |
| 2 | fazer (uma chamada) | make | do | a phone call | |
| 3 | fazer (barulho) | make | do | noise | |
| 4 | fazer (planos) | make | do | plans (for the weekend, for a trip) | |
| 5 | fazer (a cama) | make | do | the bed | |
| 6 | fazer (uma promessa) | make | do | a promise | |
| 7 | fazer (progressos) | make | do | progress | |
| 8 | fazer (uma reclamação) | make | do | a complaint | |

## 8 pairs with DO (trap: make)

| # | Portuguese | Answer | Trap | used_for (the noun after the gap) | also_right |
| --- | --- | --- | --- | --- | --- |
| 9 | fazer (os trabalhos de casa) | do | make | homework | |
| 10 | fazer (exercício) | do | make | exercise, sport at the gym | get |
| 11 | fazer (as compras) | do | make | the shopping | |
| 12 | fazer (a loiça) | do | make | the dishes, the washing-up | wash |
| 13 | fazer (um favor) | do | make | someone a favour | |
| 14 | fazer (o seu melhor) | do | make | your best | |
| 15 | fazer (negócio) | do | make | business with a company | |
| 16 | fazer (uma pesquisa) | do | make | research | carry out |

## Left out on purpose (both verbs, or another verb, are natural)

- a presentation (do and make are both fine: #81)
- dinner, a cake ("do dinner" is fine in informal British English)
- a test, an exam, a course (take is the most natural; do is fine in British English)
- money ("make money" is right, but the Portuguese is usually "ganhar dinheiro", which tests another thing)
- a suggestion, a decision (Portuguese uses "dar" and "tomar", so the trap would be give/take, not do)

## A problem to decide: verb forms and confirmed traps

The strict rule (B) confirms a trap only when it equals the pair's trap: "do". But make and do change form:
"Yesterday I ___ (fazer) a mistake" needs "made", and the trap is "did". "did" is not "do", so **almost every
make_do exercise would stay unconfirmed**, and the AI would check each trap the first time.

Three ways to fix it:

1. **Base form only (my recommendation):** `used_for` and the prompt ask for sentences where the gap takes the
   base form ("Can you ___ me a favour?", "Don't ___ noise!"). Simple, and the strict rule stays as it is.
   Downside: less variety (no past tense).
2. **Forms in the pair:** each pair gets `trap_forms: ["do", "does", "did", "done", "doing"]`, and
   `is_trap_from_the_list()` accepts any of them. More variety, a little more code, and the trap still comes
   from your reviewed list.
3. **Leave it:** the AI checks each trap once. It costs one request per new exercise trap, and it works now.

## Your review

- Mark each pair: OK, change, or remove.
- Choose 1, 2 or 3 for the verb forms.
- My doubts: #4 "plans" (make plans is right, but "do plans" is a Portuguese-English mix I am not sure a
  learner writes); #15 "do business" is B2 vocabulary; #10 "get exercise" is American.
