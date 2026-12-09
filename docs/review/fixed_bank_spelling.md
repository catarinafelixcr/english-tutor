# Fixed bank: spelling (30 items, for review)

Written by Claude on 2026-12-09 (my decision (b) of 2026-12-07). Reviewed by one subagent, then fixed, then put into
`tutor/fixed_bank.py`. Level A2.

**Why a bank:** Gemini's spelling exercises were translations ("(papel)" → paper): they tested vocabulary, not
spelling (skill-fit review of 2026-12-07).

**Rules for every item**

- The clue is a Portuguese COGNATE whose spelling misleads (profissional, recomendar, comunicação). The learner
  knows the word; the Portuguese form pulls the letters the wrong way. Clue type "portuguese", unchanged.
- The answer is ONE English word, with one spelling only (no theatre / theater, no programme / program).
- The trap is the Portuguese-shaped spelling ("profissional", "recomend"): never correct English, so the code
  grades it. Any other misspelling goes to the AI grader.
- The sentence makes the meaning clear. The hint never contains the answer. Level A2.

| # | Sentence | Answer | Also accepted | Trap | Hint |
| --- | --- | --- | --- | --- | --- |
| 1 | She is a very ___ (profissional) photographer. | professional |  | profissional | Someone who does this job very well |
| 2 | Can you ___ (recomendar) a good restaurant near the hotel? | recommend |  | recomend | Asking a local for advice |
| 3 | Please write your email ___ (endereço) on the form. | address |  | adress | The place where your messages arrive |
| 4 | This sofa is very ___ (confortável). | comfortable |  | confortable | A good place to rest after work |
| 5 | It is ___ (necessário) to show your passport at the border. | necessary |  | necessery | A rule for every traveller |
| 6 | My brother and I have very ___ (diferente) hobbies. | different |  | diferent | Two people who like other things |
| 7 | This job is a great ___ (oportunidade) for my career. | opportunity |  | oportunity | A chance that does not come often |
| 8 | The hotel offers cheap ___ (acomodação) for students. | accommodation | accommodations | acomodation | A place to sleep on a trip |
| 9 | Good ___ (comunicação) is important in a team. | communication |  | comunication | Talking and listening at work |
| 10 | Please pay ___ (atenção) to the safety instructions. | attention |  | atention | Listening carefully before a flight |
| 11 | My son is very ___ (responsável): he always does his homework on time. | responsible |  | responsable | Someone you can trust with a task |
| 12 | Call the doctor ___ (imediatamente) if the pain gets worse. | immediately | straightaway | imediately | Without waiting at all |
| 13 | The internet ___ (conexão) in this café is very slow. | connection |  | conection | Getting online away from home |
| 14 | I wish you every ___ (sucesso) in your new job. | success |  | sucess | A good wish for the future |
| 15 | My ___ (colega) helped me with the report today. | colleague | coworker, co-worker | collegue | Someone from the same office |
| 16 | I want to study ___ (psicologia) at university. | psychology |  | psicology | The science of the mind |
| 17 | Modern ___ (tecnologia) changes the way we work. | technology |  | tecnology | Computers, phones and the internet |
| 18 | He is reading a book about Roman ___ (arquitetura). | architecture |  | arquitecture | Old buildings and how they were made |
| 19 | Don't ___ (exagerar): the test was not that hard. | exaggerate |  | exagerate | Making something sound bigger than it is |
| 20 | The main ___ (personagem) of the film is a young doctor. | character |  | caracter | A person in a story |
| 21 | Our team meets every Monday in the ___ (escritório). | office |  | ofice | The place where people work at desks |
| 22 | The ___ (governo) announced new rules for taxes. | government |  | goverment | The people who run the country |
| 23 | We need more ___ (exercício) and less time on the sofa. | exercise |  | exercice | Moving the body to stay healthy |
| 24 | The ___ (comunidade) in my town organises a market every Saturday. | community |  | comunity | The people who live in one place |
| 25 | She speaks three ___ (línguas): Portuguese, English and French. | languages |  | languagues | Ways to talk to people from other countries |
| 26 | The ___ (efeito) of the medicine lasts six hours. | effect |  | efect | What happens after you take it |
| 27 | Water boils at a ___ (temperatura) of 100 degrees. | temperature |  | temperatura | How hot or cold something is |
| 28 | The ___ (economia) of the country is growing this year. | economy |  | economie | Money, jobs and business in a country |
| 29 | The ___ (aeroporto) is twenty minutes from the city centre by train. | airport |  | aeroport | The place where planes take off |
| 30 | My grandfather became a ___ (milionário) after selling his company. | millionaire |  | milionaire | A very rich person |

## Review

One subagent (fresh context, 2026-12-09) checked the 30 items. **5 problems and 1 borderline item, all fixed:**

- 8: "accommodations" (American plural) added as accepted.
- 11 "difficult": "hard" fits too. Replaced: "My son is very ___ (responsável)" (responsible, trap responsable).
- 15: "coworker" and "co-worker" added as accepted.
- 22 "apartment": "flat" is the usual British word. Replaced: "The ___ (governo) announced new rules for taxes."
  (government, trap goverment).
- 27 "photograph": "photo" and "picture" fit. Replaced: "Water boils at a ___ (temperatura) of 100 degrees."
  (temperature, trap temperatura).
- 12 (borderline): "straightaway" added as accepted.

All other items: no problem.
