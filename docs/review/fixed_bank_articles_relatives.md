# Fixed banks: articles_a_an (30 items, A2) and relative_pronouns (30 items, B1)

Written by Claude on 2026-12-16, reviewed by one subagent, fixed, in the code (`tutor/fixed_bank_more.py`). Nothing for
you to do here.

**Rules:** articles_a_an shows the noun, and you write it with a or an ("My sister is teacher", "a hour", "an
university"). relative_pronouns has no clue: who, which, that or whose ("the man which", "everything what").
"Gap only" = the word can be left out ("the book I am reading"), so the sentence is never used in Fix the error: there,
deleting the wrong word would be right, but the code cannot grade an empty gap.

**The review:** no trap was right English. 4 article items, 3 relative sentences and 1 explanation text changed; 5
relative sentences are now gap only. The best catch: "She studies at university" is right with no article.

## articles_a_an

| # | Sentence | Answer | Also accepted | Trap | Hint | |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | My sister is ___ (teacher). | a teacher |  | teacher | Her job at the school |  |
| 2 | I waited for ___ (hour) at the station. | an hour |  | a hour | Sixty minutes in the cold |  |
| 3 | Do you have ___ (car)? | a car |  | car | Maybe you always take the bus |  |
| 4 | He wants to be ___ (doctor) when he grows up. | a doctor |  | doctor | His dream is to help ill people |  |
| 5 | There is ___ (university) in my town. | a university |  | an university | Many students live here |  |
| 6 | My brother is ___ (engineer). | an engineer |  | engineer | He builds bridges |  |
| 7 | I have ___ (headache), so I am going to bed. | a headache |  | headache | Too much noise today |  |
| 8 | He eats ___ (apple) every morning. | an apple |  | a apple | Some fruit with his breakfast |  |
| 9 | She works as ___ (waitress) at weekends. | a waitress |  | waitress | She brings the food to the tables |  |
| 10 | The film starts in half ___ (hour). | an hour |  | hour | Thirty minutes from now |  |
| 11 | Portugal is ___ (European country). | a European country |  | an European country | It is next to Spain |  |
| 12 | Her father was ___ (police officer) for thirty years. | a police officer |  | police officer | He looked for thieves |  |
| 13 | It is ___ (interesting book): I read it in two days. | an interesting book |  | a interesting book | The story is very good |  |
| 14 | It is raining, and she went out without ___ (umbrella). | an umbrella | her umbrella, the umbrella | umbrella | She is going to get wet |  |
| 15 | I am ___ (student) at the University of Porto. | a student |  | student | I have classes every day |  |
| 16 | We live in ___ (small flat) in the centre. | a small flat |  | small flat | Only two rooms |  |
| 17 | She is ___ (honest person): she never lies. | an honest person |  | a honest person | You can believe her |  |
| 18 | Is your husband ___ (lawyer)? | a lawyer |  | lawyer | He knows all the laws |  |
| 19 | Can I ask you ___ (question)? | a question |  | question | I don't understand something |  |
| 20 | She bought ___ (uniform) for her new job. | a uniform | her uniform, the uniform | an uniform | White clothes for the hospital |  |
| 21 | My grandmother lives in ___ (old house) near the river. | an old house | the old house | a old house | The building is from 1890 |  |
| 22 | My uncle is ___ (actor), and he is on TV every week. | an actor |  | actor | Many people know his face |  |
| 23 | They are looking for ___ (new house). | a new house |  | new house | Their family is bigger now |  |
| 24 | I got ___ (email) from my boss this morning. | an email | the email | a email | Some news on my computer |  |
| 25 | Ana is ___ (nurse) at the hospital. | a nurse |  | nurse | She takes care of ill people |  |
| 26 | She has ___ (good job) in a bank. | a good job |  | good job | She likes her work |  |
| 27 | This is ___ (useful app) for learning English. | a useful app |  | an useful app | It helps me every day |  |
| 28 | He is training to become ___ (pilot). | a pilot |  | pilot | He wants to fly planes |  |
| 29 | Is there ___ (supermarket) near here? | a supermarket |  | supermarket | I need some milk |  |
| 30 | We had ___ (great time) at the party. | a great time |  | great time | Good music and old friends |  |

## relative_pronouns

| # | Sentence | Answer | Also accepted | Trap | Hint | |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | The man ___ called you yesterday is my boss. | who | that | which | Someone on the phone |  |
| 2 | The book ___ I am reading is very funny. | that | which | what | Three hundred pages of jokes | gap only |
| 3 | The man ___ car was stolen called the police. | whose |  | who | A crime in our street |  |
| 4 | I have a friend ___ speaks five languages. | who | that | which | This person travels a lot |  |
| 5 | My sister Ana, ___ lives in Paris, is coming home for Christmas. | who |  | that | The family will be together |  |
| 6 | This is the key ___ opens the front door. | that | which | what | Don't lose it |  |
| 7 | The lift is broken, ___ means we have to take the stairs. | which |  | what | Five floors on foot |  |
| 8 | The woman ___ lives next door is from Brazil. | who | that | which | My neighbour |  |
| 9 | Everything ___ is in this box is for you. | that |  | what | Some presents from your friends |  |
| 10 | I have a friend ___ mother is a famous singer. | whose |  | who | There is always music in their house |  |
| 11 | Do you know anyone ___ can repair computers? | who | that | which | My laptop is broken |  |
| 12 | The new museum, ___ opened last month, is free on Sundays. | which |  | that | A place with beautiful paintings |  |
| 13 | Where is the cake ___ I bought this morning? | that | which | what | Someone was hungry | gap only |
| 14 | The people ___ work here are very friendly. | who | that | which | It is a nice office |  |
| 15 | The girl ___ phone is ringing is not in the room. | whose |  | who | Nobody can answer the call |  |
| 16 | I like films ___ make me laugh. | that | which | what | Comedies are the best |  |
| 17 | She is the teacher ___ helped me with my exams. | who | that | which | I passed thanks to her |  |
| 18 | All ___ I need is a good night's sleep. | that |  | what | I am very tired | gap only |
| 19 | Mr Lopes, ___ taught me maths, is eighty years old now. | who |  | that | My old teacher |  |
| 20 | The doctor ___ I saw on Monday was very kind. | who | that, whom | which | My appointment at the hospital | gap only |
| 21 | The train ___ goes to Faro leaves at ten. | that | which | what | A trip to the south |  |
| 22 | We helped a woman ___ bag was very heavy. | whose |  | who | We carried it up the stairs |  |
| 23 | The children ___ are playing in the garden are my cousins. | who | that | which | A family party |  |
| 24 | It rained all week, ___ was bad for the hotels on the beach. | which |  | what | The tourists stayed at home |  |
| 25 | The car ___ he wants is too expensive. | that | which | what | He needs more money | gap only |
| 26 | The police are looking for a man ___ stole three cars. | who | that | which | A dangerous thief |  |
| 27 | There is nothing ___ frightens her. | that |  | what | She is very brave |  |
| 28 | My old car, ___ I bought in 2005, still works well. | which |  | that | I don't need a new one |  |
| 29 | That is the boy ___ parents own the restaurant. | whose |  | who | He often eats there for free |  |
| 30 | He is the actor ___ won the prize last year. | who | that | which | He is famous now |  |
