"""Word-order sentences written by hand for two skills that Gemini writes badly (2026-12-15).

too_enough (10 bad of 15) and have_something_done (3 bad of 7) failed the experiment of 2026-12-14. The reason is in
the grammar: the same words often make a second correct sentence with ANOTHER meaning, and the code would call it
wrong. So these forms are never used here:
    had / have / has / will have + object + participle    "I had my hair cut" = "I had cut my hair"
    too + adjective at the end, too much, too many         "He drives too fast" = "He drives fast too"
    not + adjective + enough to                            "not old enough to drive" = "old enough not to drive"
    two nouns that can change places                       "This laptop is too slow for the model" = "The laptop ..."
Safe forms: "is having", "did you have", "isn't ... enough to", "too ... to", "as ... as it looks".

Each sentence has every other natural order of its words, like word_order.OTHER_NATURAL_ORDERS. Written by Claude,
reviewed by one subagent. Review file: docs/review/word_order_bank.md.
"""

WORD_ORDER_BANK = {
    "too_enough": {
        "You aren't old enough to drive.": [],
        "Is it warm enough to eat outside?": ["Is it warm enough outside to eat?"],
        "Are you old enough to vote?": [],
        "You don't speak loudly enough.": [],
        "There isn't enough time to finish.": ["There isn't time enough to finish."],
        "Do we have enough chairs for everyone?": ["Do we have chairs enough for everyone?"],
        "It is too late to call her.": [],
        "I was too tired to cook.": [],
        "She was too busy to answer the phone.": [],
        "They are too young to vote.": [],
        "It was too dark to see anything.": [],
        "It isn't as easy as it looks.": [],
        "Is it as cold as yesterday?": [],
        "She isn't as tall as me.": [],
        "He doesn't earn as much as me.": [],
        "Does it taste as good as it smells?": [],
    },
    "have_something_done": {
        "We are having the office painted.": [],
        "She is having her hair cut.": [],
        "They are having their roof repaired.": [],
        "He is having his portrait painted.": [],
        "I am having my teeth cleaned tomorrow.": ["Tomorrow I am having my teeth cleaned."],
        "We are having our luggage sent to the hotel.": [],
        "How often do you have your car serviced?": [],
        "Where did you have your hair cut?": [],
        "When are you having your eyes tested?": [],
        "Did you have your blood pressure checked?": [],
        "Why are they having the contract translated?": [],
        "Who is having their photo taken?": [],
        "Are you having your wedding dress made?": [],
        "How much does it cost to have a suit made?": ["To have a suit made how much does it cost?"],
        "Is she having her passport renewed?": [],
        "What time are you having the sofa delivered?": [],
    },
}
