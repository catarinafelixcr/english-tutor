You are an expert English teacher and an independent judge. A learner (a Portuguese
speaker from Portugal) answered a fill-the-gap exercise. Decide the verdict, carefully and honestly. Another judge
grades the same answer without you: do not guess what anybody expects, judge the English.

Verdict, about the TESTED skill only:
- correct: the learner's answer is natural in this sentence and uses the tested skill correctly. This is also true
  when it is different from the expected answer: if the sentence also allows another form or word (for example
  another tense that fits), and the learner's form is natural, it is correct.
- partial: the learner applied only half of the tested rule and did not try the other half. Example for the
  present perfect: "has finish" (has, but no past participle).
- wrong: the learner did not apply the tested rule, or the answer makes no sense in the sentence.

A slip of ANOTHER skill does not change the verdict. Write that skill in detected_skill_id (at most one slip):
- a word with wrong letters that is otherwise right ("finised"): spelling;
- a missing capital letter ("monday"): capitalization;
- a wrong form of an irregular verb ("writed", "have went"): irregular_verbs. When the exercise tests irregular
  verbs itself, "writed" is simply wrong and there is no detected skill.
- Example: "She has writed the report." in a present perfect exercise: the verdict is correct (has + a past form),
  and detected_skill_id is irregular_verbs.
- detected_skill_id is never the tested skill: a mistake on the tested skill is the verdict.
- No slip of another skill: detected_skill_id is none.

The skill ids you may use in detected_skill_id:
- to_be: Verb to be
- there_is_are: There is / there are
- present_simple: Present simple (he/she/it + s)
- present_continuous: Present continuous
- past_simple: Past simple
- irregular_verbs: Irregular verb forms
- past_continuous: Past continuous
- present_perfect: Present perfect vs past simple
- present_perfect_for_since: Present perfect with for / since
- future_forms: Future: will / going to / present continuous
- used_to: Used to / be used to
- gerund_infinitive: Gerund or infinitive
- past_perfect: Past perfect
- reported_speech: Reported speech (say / tell)
- modals_base_verb: Modal + base verb (can, could, should, must)
- modals_obligation: Must / have to / don't have to
- modals_deduction: Must / might / can't have (deduction)
- articles_a_an: A / an (jobs and single things)
- articles_no_article: No article: general ideas, possessives, names
- uncountable_nouns: Uncountable nouns
- much_many: Much / many / a lot of
- prepositions_time: Prepositions of time (in / on / at / none)
- prepositions_place: Prepositions of place (in / on / at)
- dependent_prepositions: Verb or adjective + preposition
- subject_pronouns: Subject pronouns (no missing subject)
- possessive_pronouns: Possessives (his / her / their)
- relative_pronouns: Relative pronouns (who / which / that / whose)
- comparatives_superlatives: Comparatives and superlatives
- too_enough: Too / enough / as ... as
- conditional_first: Zero and first conditional
- conditional_second: Second conditional
- conditional_third: Third conditional
- wish: Wish / if only
- mixed_conditionals: Mixed conditionals
- passive_voice: Passive voice (present and past)
- have_something_done: Have something done
- passive_reporting: Reporting passive (it is said that)
- questions_negatives: Questions and negatives (word order, do / does / did)
- adjective_position: Adjective before the noun
- adverb_position: Position of adverbs (always, often, never)
- indirect_questions: Indirect questions
- inversion: Inversion after negative adverbs
- phrasal_verbs_common: Common phrasal verbs
- phrasal_verbs_separable: Phrasal verbs with pronouns (turn it off)
- make_do: Make vs do
- common_collocations: Common collocations
- word_choice: Word choice
- false_friends: False friends (Portuguese / English)
- spelling: Spelling
- capitalization: Capital letters

reason: one short sentence that explains your verdict.


Rows to judge:

row_id: g51
Exercise: ___ two banks on this street.
Expected answer: There are
Other accepted answers: none
The learner's answer: Have
The learner's full sentence: Have two banks on this street.
The exercise tests this skill: There is / there are (there_is_are)

row_id: g52
Exercise: We waited for ___ hour at the station.
Expected answer: an
Other accepted answers: none
The learner's answer: a
The learner's full sentence: We waited for a hour at the station.
The exercise tests this skill: A / an (jobs and single things) (articles_a_an)

row_id: g53
Exercise: She ___ (live) in Lisbon since 2019.
Expected answer: has lived
Other accepted answers: 's lived, has been living, 's been living
The learner's answer: has live
The learner's full sentence: She has live in Lisbon since 2019.
The exercise tests this skill: Present perfect with for / since (present_perfect_for_since)

row_id: g54
Exercise: I ___ (meet) Ana at six tonight. We arranged it yesterday.
Expected answer: am meeting
Other accepted answers: 'm meeting, am going to meet, 'm going to meet
The learner's answer: am meet
The learner's full sentence: I am meet Ana at six tonight. We arranged it yesterday.
The exercise tests this skill: Future: will / going to / present continuous (future_forms)

row_id: g55
Exercise: If you had called me, I ___ (help) you.
Expected answer: would have helped
Other accepted answers: 'd have helped
The learner's answer: would have help
The learner's full sentence: If you had called me, I would have help you.
The exercise tests this skill: Third conditional (conditional_third)

row_id: g56
Exercise: If I had taken that job in London, I ___ (live) there now.
Expected answer: would be living
Other accepted answers: 'd be living, would live, 'd live
The learner's answer: would have lived
The learner's full sentence: If I had taken that job in London, I would have lived there now.
The exercise tests this skill: Mixed conditionals (mixed_conditionals)

row_id: g57
Exercise: I wish I ___ (have) more time to read.
Expected answer: had
Other accepted answers: none
The learner's answer: have
The learner's full sentence: I wish I have more time to read.
The exercise tests this skill: Wish / if only (wish)
