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

row_id: g01
Exercise: The receptionist always ___ (ask) for a passport at the front desk.
Expected answer: asks
Other accepted answers: none
The learner's answer: ask
The learner's full sentence: The receptionist always ask for a passport at the front desk.
The exercise tests this skill: Present simple (he/she/it + s) (present_simple)

row_id: g02
Exercise: During every check-up, the nurse ___ (help) the doctor.
Expected answer: helps
Other accepted answers: none
The learner's answer: helped
The learner's full sentence: During every check-up, the nurse helped the doctor.
The exercise tests this skill: Present simple (he/she/it + s) (present_simple)

row_id: g03
Exercise: On Saturdays, she ___ (clean) her flat before lunch.
Expected answer: cleans
Other accepted answers: none
The learner's answer: cleanes
The learner's full sentence: On Saturdays, she cleanes her flat before lunch.
The exercise tests this skill: Present simple (he/she/it + s) (present_simple)

row_id: g04
Exercise: How old is your brother? He ___ thirty.
Expected answer: is
Other accepted answers: 's
The learner's answer: has
The learner's full sentence: How old is your brother? He has thirty.
The exercise tests this skill: Verb to be (to_be)

row_id: g05
Exercise: ___ a problem with the printer again.
Expected answer: There is
Other accepted answers: There's
The learner's answer: There are
The learner's full sentence: There are a problem with the printer again.
The exercise tests this skill: There is / there are (there_is_are)

row_id: g06
Exercise: Look out of the window! It ___ (snow).
Expected answer: is snowing
Other accepted answers: 's snowing
The learner's answer: snowing
The learner's full sentence: Look out of the window! It snowing.
The exercise tests this skill: Present continuous (present_continuous)

row_id: g07
Exercise: My airline ___ (lose) my luggage at the airport yesterday.
Expected answer: lost
Other accepted answers: none
The learner's answer: losed
The learner's full sentence: My airline losed my luggage at the airport yesterday.
The exercise tests this skill: Past simple (past_simple)

row_id: g08
Exercise: Yesterday afternoon, she ___ [write] a complex SQL query to extract the user logs.
Expected answer: wrote
Other accepted answers: none
The learner's answer: had writed
The learner's full sentence: Yesterday afternoon, she had writed a complex SQL query to extract the user logs.
The exercise tests this skill: Past simple (past_simple)

row_id: g09
Exercise: My sister is ___ engineer at a big company.
Expected answer: an
Other accepted answers: none
The learner's answer: a
The learner's full sentence: My sister is a engineer at a big company.
The exercise tests this skill: A / an (jobs and single things) (articles_a_an)

row_id: g10
Exercise: I have Claude Pro ___ month, so I use it every day.
Expected answer: this
Other accepted answers: none
The learner's answer: in this
The learner's full sentence: I have Claude Pro in this month, so I use it every day.
The exercise tests this skill: Prepositions of time (in / on / at / none) (prepositions_time)

row_id: g11
Exercise: My English class is ___, after work.
Expected answer: on Monday
Other accepted answers: on Mondays
The learner's answer: on monday
The learner's full sentence: My English class is on monday, after work.
The exercise tests this skill: Prepositions of time (in / on / at / none) (prepositions_time)

row_id: g12
Exercise: I don't know if ___ (be) right or not.
Expected answer: it is
Other accepted answers: it's
The learner's answer: is
The learner's full sentence: I don't know if is right or not.
The exercise tests this skill: Subject pronouns (no missing subject) (subject_pronouns)

row_id: g13
Exercise: What ___ (he / ask) for in this email?
Expected answer: is he asking
Other accepted answers: none
The learner's answer: he is asking
The learner's full sentence: What he is asking for in this email?
The exercise tests this skill: Questions and negatives (word order, do / does / did) (questions_negatives)

row_id: g14
Exercise: ___ possible to create an app in one week?
Expected answer: Is it
Other accepted answers: none
The learner's answer: It is
The learner's full sentence: It is possible to create an app in one week?
The exercise tests this skill: Questions and negatives (word order, do / does / did) (questions_negatives)

row_id: g15
Exercise: Sending the report is the last ___ I have to do today.
Expected answer: thing
Other accepted answers: none
The learner's answer: think
The learner's full sentence: Sending the report is the last think I have to do today.
The exercise tests this skill: Spelling (spelling)

row_id: g16
Exercise: This month I pay for ___ (Claude Pro), and I use it every day.
Expected answer: Claude Pro
Other accepted answers: none
The learner's answer: the Claude Pro
The learner's full sentence: This month I pay for the Claude Pro, and I use it every day.
The exercise tests this skill: No article: general ideas, possessives, names (articles_no_article)

row_id: g17
Exercise: Is it possible ___ (create) an app in one week?
Expected answer: to create
Other accepted answers: none
The learner's answer: create
The learner's full sentence: Is it possible create an app in one week?
The exercise tests this skill: Gerund or infinitive (gerund_infinitive)

row_id: g18
Exercise: I really enjoy ___ (read) before I go to sleep.
Expected answer: reading
Other accepted answers: none
The learner's answer: to read
The learner's full sentence: I really enjoy to read before I go to sleep.
The exercise tests this skill: Gerund or infinitive (gerund_infinitive)

row_id: g19
Exercise: She ___ (finish) the report, so we can send it now.
Expected answer: has finished
Other accepted answers: 's finished
The learner's answer: has finish
The learner's full sentence: She has finish the report, so we can send it now.
The exercise tests this skill: Present perfect vs past simple (present_perfect)

row_id: g20
Exercise: My parents ___ (go) to the new restaurant twice this month.
Expected answer: have been
Other accepted answers: 've been
The learner's answer: have went
The learner's full sentence: My parents have went to the new restaurant twice this month.
The exercise tests this skill: Present perfect vs past simple (present_perfect)

row_id: g21
Exercise: They ___ (finish) the project, so the client is happy now.
Expected answer: have finished
Other accepted answers: 've finished
The learner's answer: have finised
The learner's full sentence: They have finised the project, so the client is happy now.
The exercise tests this skill: Present perfect vs past simple (present_perfect)

row_id: g22
Exercise: I ___ (live) in Lisbon since 2020.
Expected answer: have lived
Other accepted answers: 've lived, have been living, 've been living
The learner's answer: live
The learner's full sentence: I live in Lisbon since 2020.
The exercise tests this skill: Present perfect with for / since (present_perfect_for_since)

row_id: g23
Exercise: We ___ (know) each other for ten years.
Expected answer: have known
Other accepted answers: 've known
The learner's answer: have been knowing
The learner's full sentence: We have been knowing each other for ten years.
The exercise tests this skill: Present perfect with for / since (present_perfect_for_since)

row_id: g24
Exercise: I ___ a mistake in the last line of the code.
Expected answer: made
Other accepted answers: none
The learner's answer: did
The learner's full sentence: I did a mistake in the last line of the code.
The exercise tests this skill: Make vs do (make_do)

row_id: g25
Exercise: Our plan for Saturday depends ___ the weather.
Expected answer: on
Other accepted answers: none
The learner's answer: of
The learner's full sentence: Our plan for Saturday depends of the weather.
The exercise tests this skill: Verb or adjective + preposition (dependent_prepositions)

row_id: g26
Exercise: I ___ (see) the dentist tomorrow at 10. I booked it last week.
Expected answer: am seeing
Other accepted answers: 'm seeing, am going to see, 'm going to see
The learner's answer: will see
The learner's full sentence: I will see the dentist tomorrow at 10. I booked it last week.
The exercise tests this skill: Future: will / going to / present continuous (future_forms)

row_id: g27
Exercise: If it ___ (rain) tomorrow, we will stay at home.
Expected answer: rains
Other accepted answers: none
The learner's answer: will rain
The learner's full sentence: If it will rain tomorrow, we will stay at home.
The exercise tests this skill: Zero and first conditional (conditional_first)

row_id: g28
Exercise: The report ___ (write) by Ana yesterday.
Expected answer: was written
Other accepted answers: none
The learner's answer: written
The learner's full sentence: The report written by Ana yesterday.
The exercise tests this skill: Passive voice (present and past) (passive_voice)

row_id: g29
Exercise: I am used to ___ (wake) up early for work.
Expected answer: waking
Other accepted answers: none
The learner's answer: wake
The learner's full sentence: I am used to wake up early for work.
The exercise tests this skill: Used to / be used to (used_to)

row_id: g30
Exercise: If I ___ (have) more money, I would travel more.
Expected answer: had
Other accepted answers: none
The learner's answer: would have
The learner's full sentence: If I would have more money, I would travel more.
The exercise tests this skill: Second conditional (conditional_second)

row_id: g31
Exercise: When I arrived, the meeting ___ (already / finish).
Expected answer: had already finished
Other accepted answers: none
The learner's answer: already finished
The learner's full sentence: When I arrived, the meeting already finished.
The exercise tests this skill: Past perfect (past_perfect)

row_id: g32
Exercise: By the time we got to the cinema, the film ___ (start).
Expected answer: had started
Other accepted answers: 'd started, had already started
The learner's answer: had begun
The learner's full sentence: By the time we got to the cinema, the film had begun.
The exercise tests this skill: Past perfect (past_perfect)

row_id: g33
Exercise: She ___ me that she was busy.
Expected answer: told
Other accepted answers: none
The learner's answer: said
The learner's full sentence: She said me that she was busy.
The exercise tests this skill: Reported speech (say / tell) (reported_speech)

row_id: g34
Exercise: He isn't here. He ___ (must / forget) the meeting.
Expected answer: must have forgotten
Other accepted answers: must've forgotten
The learner's answer: must have forgot
The learner's full sentence: He isn't here. He must have forgot the meeting.
The exercise tests this skill: Must / might / can't have (deduction) (modals_deduction)

row_id: g35
Exercise: If I had known about the traffic, I ___ (leave) earlier.
Expected answer: would have left
Other accepted answers: 'd have left
The learner's answer: could have left
The learner's full sentence: If I had known about the traffic, I could have left earlier.
The exercise tests this skill: Third conditional (conditional_third)

row_id: g36
Exercise: If we had left earlier, we ___ (not / miss) the train.
Expected answer: wouldn't have missed
Other accepted answers: would not have missed
The learner's answer: wouldn't miss
The learner's full sentence: If we had left earlier, we wouldn't miss the train.
The exercise tests this skill: Third conditional (conditional_third)

row_id: g37
Exercise: Can I ___ a question about the project?
Expected answer: ask
Other accepted answers: none
The learner's answer: make
The learner's full sentence: Can I make a question about the project?
The exercise tests this skill: Common collocations (common_collocations)

row_id: g38
Exercise: We need to ___ a decision before Friday.
Expected answer: make
Other accepted answers: none
The learner's answer: take
The learner's full sentence: We need to take a decision before Friday.
The exercise tests this skill: Common collocations (common_collocations)

row_id: g39
Exercise: I wish I ___ (can) speak English better.
Expected answer: could
Other accepted answers: none
The learner's answer: can
The learner's full sentence: I wish I can speak English better.
The exercise tests this skill: Wish / if only (wish)

row_id: g40
Exercise: I didn't fix my laptop myself. I ___ (have / it / repair) at a shop.
Expected answer: had it repaired
Other accepted answers: none
The learner's answer: had it repair
The learner's full sentence: I didn't fix my laptop myself. I had it repair at a shop.
The exercise tests this skill: Have something done (have_something_done)

row_id: g41
Exercise: This music is too loud. Please turn ___ (off / it).
Expected answer: it off
Other accepted answers: none
The learner's answer: off it
The learner's full sentence: This music is too loud. Please turn off it.
The exercise tests this skill: Phrasal verbs with pronouns (turn it off) (phrasal_verbs_separable)

row_id: g42
Exercise: Can you tell me where ___ (the station / be)?
Expected answer: the station is
Other accepted answers: none
The learner's answer: is the station
The learner's full sentence: Can you tell me where is the station?
The exercise tests this skill: Indirect questions (indirect_questions)

row_id: g43
Exercise: If I had studied medicine, I ___ (be) a doctor now.
Expected answer: would be
Other accepted answers: 'd be
The learner's answer: would have been
The learner's full sentence: If I had studied medicine, I would have been a doctor now.
The exercise tests this skill: Mixed conditionals (mixed_conditionals)

row_id: g44
Exercise: If she weren't so stubborn, she ___ (accept) the offer last year.
Expected answer: would have accepted
Other accepted answers: 'd have accepted
The learner's answer: would accept
The learner's full sentence: If she weren't so stubborn, she would accept the offer last year.
The exercise tests this skill: Mixed conditionals (mixed_conditionals)

row_id: g45
Exercise: ___ (say) that the company will close two of its offices.
Expected answer: It is said
Other accepted answers: It's said
The learner's answer: Says
The learner's full sentence: Says that the company will close two of its offices.
The exercise tests this skill: Reporting passive (it is said that) (passive_reporting)

row_id: g46
Exercise: The minister ___ (believe) to have left the country last night.
Expected answer: is believed
Other accepted answers: none
The learner's answer: was believed
The learner's full sentence: The minister was believed to have left the country last night.
The exercise tests this skill: Reporting passive (it is said that) (passive_reporting)

row_id: g47
Exercise: Never ___ (I / see) such a beautiful sunset.
Expected answer: have I seen
Other accepted answers: none
The learner's answer: I have seen
The learner's full sentence: Never I have seen such a beautiful sunset.
The exercise tests this skill: Inversion after negative adverbs (inversion)

row_id: g48
Exercise: Not only ___ (she / speak) French, but she also speaks Japanese.
Expected answer: does she speak
Other accepted answers: none
The learner's answer: does she speaks
The learner's full sentence: Not only does she speaks French, but she also speaks Japanese.
The exercise tests this skill: Inversion after negative adverbs (inversion)

row_id: g49
Exercise: I wish you ___ (stop) interrupting me during meetings.
Expected answer: would stop
Other accepted answers: 'd stop
The learner's answer: stopped
The learner's full sentence: I wish you stopped interrupting me during meetings.
The exercise tests this skill: Wish / if only (wish)

row_id: g50
Exercise: She ___ (can't / see) the email, because she was offline all day.
Expected answer: can't have seen
Other accepted answers: cannot have seen
The learner's answer: couldn't have seen
The learner's full sentence: She couldn't have seen the email, because she was offline all day.
The exercise tests this skill: Must / might / can't have (deduction) (modals_deduction)
