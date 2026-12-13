"""The capitalization bank (2026-12-13, part 5 of docs/review/2026-12-10-plan-two-exercise-types.md): no AI.

PLAN.md, Step 2: "capitalization is available in Fix the error (for example "on monday i speak english"). For this
skill only, the code check compares capital letters exactly." Fill the gap never uses capitalization, so these items
are NOT in fixed_bank.FIXED_BANK_SKILL_IDS: they are only sources of fix-the-error copies (tutor/fix_error.py).

Each item has ONE mistake: a word that needs a capital letter in English and not in Portuguese (days, months,
languages, nationalities, the pronoun I). The trap is the word in small letters, as a Portuguese speaker writes it.
    item:   "We have a team meeting every ___ morning."   answer "Monday"   trap "monday"
    I see:  "We have a team meeting every monday morning."
Written by Claude, reviewed by one subagent (CLAUDE.md, "Working alone").
"""

from tutor import fixed_bank, skills
from tutor.schemas import Exercise

SKILL_ID = "capitalization"

WHY_TEMPLATES = {
    "day": ("Days of the week always start with a capital letter in English: {answer}. In Portuguese they do not "
            "(segunda-feira)."),
    "month": ("Months always start with a capital letter in English: {answer}. In Portuguese they do not "
              "(janeiro)."),
    "language": ("Languages always start with a capital letter in English: {answer}. In Portuguese they do not "
                 "(inglês)."),
    "nationality": ("Nationality words always start with a capital letter in English, also before a noun (French "
                    "cheese): {answer}. In Portuguese they do not (português)."),
    "pronoun_i": ("The pronoun I is always written with a capital letter in English, anywhere in the sentence "
                  "(also in I'm, I've, I'll): {answer}. Portuguese \"eu\" is not capitalized."),
}

CAPITALIZATION_BANK = [
    # days
    {"sentence": "We have a team meeting every ___ morning.", "answer": "Monday", "kind": "day"},
    {"sentence": "The museum is closed on ___.", "answer": "Tuesdays", "kind": "day"},
    {"sentence": "My sister is coming to visit on ___.", "answer": "Saturday", "kind": "day"},
    {"sentence": "I always go to the market on ___ mornings.", "answer": "Sunday", "kind": "day"},
    {"sentence": "The report is due next ___.", "answer": "Friday", "kind": "day"},
    {"sentence": "We played tennis last ___ evening.", "answer": "Wednesday", "kind": "day"},
    # months
    {"sentence": "My birthday is in ___.", "answer": "March", "kind": "month"},
    {"sentence": "The new office opens on 3 ___.", "answer": "June", "kind": "month"},
    {"sentence": "We are going to Italy in ___.", "answer": "August", "kind": "month"},
    {"sentence": "It sometimes snows in the mountains in ___.", "answer": "January", "kind": "month"},
    {"sentence": "The course starts at the beginning of ___.", "answer": "October", "kind": "month"},
    {"sentence": "Our holiday ends on 30 ___.", "answer": "September", "kind": "month"},
    # languages
    {"sentence": "My colleague speaks very good ___.", "answer": "German", "kind": "language"},
    {"sentence": "Can you translate this email into ___?", "answer": "French", "kind": "language"},
    {"sentence": "We have ___ lessons twice a week.", "answer": "English", "kind": "language"},
    {"sentence": "My son is learning ___ at school.", "answer": "Spanish", "kind": "language"},
    {"sentence": "Is it difficult to learn ___?", "answer": "Japanese", "kind": "language"},
    {"sentence": "The film is in ___, with English subtitles.", "answer": "Portuguese", "kind": "language"},
    # nationalities
    {"sentence": "We had dinner at a small ___ restaurant.", "answer": "Italian", "kind": "nationality"},
    {"sentence": "Our new manager is ___.", "answer": "Brazilian", "kind": "nationality"},
    {"sentence": "I love ___ cheese.", "answer": "French", "kind": "nationality"},
    {"sentence": "There are many ___ tourists in Lisbon in summer.", "answer": "British", "kind": "nationality"},
    {"sentence": "My neighbour is a ___ engineer.", "answer": "Spanish", "kind": "nationality"},
    {"sentence": "She cooks traditional ___ food at home.", "answer": "Portuguese", "kind": "nationality"},
    # the pronoun I
    {"sentence": "My friends and ___ went to the beach.", "answer": "I", "kind": "pronoun_i"},
    {"sentence": "Yesterday ___ left my keys at home.", "answer": "I", "kind": "pronoun_i"},
    {"sentence": "Do you think ___ can finish it today?", "answer": "I", "kind": "pronoun_i"},
    {"sentence": "When ___ was young, my family lived in Porto.", "answer": "I", "kind": "pronoun_i"},
    {"sentence": "My manager says ___ late too often.", "answer": "I'm", "kind": "pronoun_i"},
    {"sentence": "Can you wait for me while ___ park the car?", "answer": "I", "kind": "pronoun_i"},
]


def make_trap(answer):
    # The word as a Portuguese speaker writes it: "Monday" → "monday", "I'm" → "i'm".
    return answer.lower()


def make_capitalization_exercise(item):
    # A gap-shaped Exercise, only as the source of a fix-the-error copy: it is never saved as a gap exercise.
    trap_why = WHY_TEMPLATES[item["kind"]].format(answer=item["answer"])
    exercise_fields = {"skill_id": SKILL_ID, "sentence": item["sentence"], "answer": item["answer"],
                       "trap_why": trap_why}

    return Exercise(section="practice", exercise_type="gap", skill_id=SKILL_ID,
                    level=skills.get_skill(SKILL_ID)["level"], prompt_text=item["sentence"],
                    expected_answer=item["answer"], trap=make_trap(item["answer"]), trap_why=trap_why,
                    trap_confirmed=True, model=fixed_bank.BANK_MODEL,
                    prompt_version=fixed_bank.make_item_version(exercise_fields))


def get_capitalization_exercises():
    capitalization_exercises = []

    for item in CAPITALIZATION_BANK:
        capitalization_exercises.append(make_capitalization_exercise(item))

    return capitalization_exercises
