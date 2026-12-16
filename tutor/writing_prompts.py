"""The writing prompts (Step 4): what to write about, by topic and level.

Written by hand, not by the AI (2026-12-16): the button then always works, also when Gemini is busy, and costs no
request. The topics are the ones of Practice (tutor/exercises.py, a test checks it).
"""

import random

WRITING_PROMPTS = {
    "daily life": {
        "A2": ["Write about your normal morning. What do you do before work?",
               "Write a message to a friend. Invite them to dinner at your home on Saturday.",
               "Describe your home. Which room do you like most, and why?"],
        "B1": ["Write about something you did last weekend. What happened, and how did you feel?",
               "Write a message to your neighbour. You have a problem with noise at night.",
               "Write about a habit you want to change. Why is it difficult?"],
        "B2": ["Is it better to live in a big city or in a small town? Give two reasons for your opinion.",
               "Write an email to a shop. You bought something that stopped working after one week.",
               "Write about a decision that changed your life. What would be different today without it?"],
        "C1": ["Some people say that we own too many things. How far do you agree?",
               "Write about a tradition in your country that is disappearing. Should people try to save it?",
               "Describe a person who changed the way you think, without saying only good things."],
    },
    "data science and work": {
        "A2": ["Write about your job. What do you do every day?",
               "Write a message to a colleague. You need help with a file.",
               "Describe your desk and the things you use at work."],
        "B1": ["Write about a problem you had at work and how you solved it.",
               "Write an email to your manager. You need two more days to finish a report.",
               "Explain to a new colleague how to use a tool that you know well."],
        "B2": ["Explain a chart or a result to a person who does not work with data.",
               "Write an email to a client. The numbers in last week's report were wrong.",
               "Should people work from home every day? Give your opinion with examples."],
        "C1": ["A manager wants to trust a model that you think is not ready. Write the email you would send.",
               "How will artificial intelligence change your job in the next five years?",
               "Write a short proposal to improve the way your team works, and say what it would cost."],
    },
    "travel": {
        "A2": ["Write about your last holiday. Where did you go?",
               "Write a message to a hotel. Ask for a room for two nights.",
               "What do you put in your bag before a trip?"],
        "B1": ["Write about a trip where something went wrong.",
               "Write an email to a friend who is coming to your city. What should they see?",
               "Would you like to travel alone? Say why or why not."],
        "B2": ["Write a complaint to an airline. Your flight was cancelled and nobody helped you.",
               "Does tourism help or damage a city? Use a place that you know.",
               "Write about a place that was very different from what you had expected."],
        "C1": ["Should people fly less to protect the planet, even if it means seeing less of the world?",
               "Write a review of a place you visited that is honest about its good and its bad sides.",
               "Can you understand a country by visiting it for one week? Discuss."],
    },
    "meetings": {
        "A2": ["Write a message to your team. The meeting tomorrow starts at a different time.",
               "Write about the meetings you have every week.",
               "You are late for a meeting. Write a short message to your manager."],
        "B1": ["Write an email after a meeting: what did the team decide, and who will do what?",
               "Write a message to a colleague who missed the meeting. Tell them the important points.",
               "Write about a meeting that was useful, or one that was a waste of time."],
        "B2": ["Write an email to move an important meeting, and explain the reason politely.",
               "Your team has too many meetings. Suggest two changes to your manager.",
               "You do not agree with a decision from a meeting. Write to the person who made it."],
        "C1": ["Write the opening of a presentation to people who do not support your project yet.",
               "Write an email to a colleague who often interrupts other people in meetings.",
               "A project is three weeks late. Write the update for the director: honest, but with a plan."],
    },
}


def choose_writing_prompt(topic, level, current_prompt=""):
    # A random prompt for this topic and level, never the one already on the screen.
    other_prompts = []

    for writing_prompt in WRITING_PROMPTS[topic][level]:
        if writing_prompt != current_prompt:
            other_prompts.append(writing_prompt)

    return random.choice(other_prompts)
