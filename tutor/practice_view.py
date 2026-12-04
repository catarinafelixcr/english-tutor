"""The texts of the Practice page (Step 3b, part b, 2026-12-04). The rules are in docs/DESIGN.md, sections 2, 5 and 6.

The page only draws these Markdown texts (CLAUDE.md, rule 7). Every text that comes from data or from the AI is
escaped by tutor/style.py, so it is shown as written.
"""

from tutor import lessons, skills, style

# Calm and short, like a good teacher: no exclamation marks, no praise words.
VERDICT_TITLES = {"correct": "Correct.", "almost": "Almost.", "partial": "Partly right.", "wrong": "Not quite."}

# A Material icon only where it is faster to read than a word (DESIGN.md, section 3).
VERDICT_ICONS = {"correct": ":material/check: ", "wrong": ":material/close: "}

EXERCISE_TYPE_NAMES = {"gap": "Fill the gap"}

# Only the types that exist are offered (DESIGN.md, Q5). Fix the error and Word order join this list when built.
EXERCISE_TYPES = ["gap"]


def make_verdict_line(state):
    return VERDICT_ICONS.get(state, "") + "**" + VERDICT_TITLES[state] + "**"


def make_sentence_markdown(exercise):
    # The sentence of the exercise, with a Portuguese clue in grey italic.
    clue_is_portuguese = skills.get_gap_clue(exercise.skill_id) == "portuguese"

    return style.make_sentence_markdown(exercise.prompt_text, clue_is_portuguese)


def make_change_line(result, prompt_text):
    # The sentence once, with only the changed words marked (DESIGN.md, section 5).
    # A right answer with no slip: my words in green. Otherwise: my words red and struck through, the right ones green.
    # When the corrected sentence is too different to mark word by word, it is shown plainly.
    if result.state == "correct" and result.detected_mistake_text == "":
        return style.mark_answer(prompt_text, result.your_answer)

    my_sentence = style.fill_the_gap(prompt_text, result.your_answer)
    marked_sentence = style.mark_changes(my_sentence, result.corrected_sentence)

    if marked_sentence is not None:
        return marked_sentence

    return "Right sentence: " + style.escape_markdown(result.corrected_sentence)


def make_explanation_lines(result):
    # The why and the rule, then the small extra lines. Each item is one Markdown paragraph.
    explanation_lines = []

    if result.state in ["partial", "wrong"]:
        explanation_lines.append("You wrote \"" + style.escape_markdown(result.mistake_text) + "\". "
                                 + style.escape_markdown(result.why_wrong))

        # A trap answer (graded in code) has the rule inside its why, so its rule line is empty.
        if result.rule != "":
            explanation_lines.append("Rule: " + style.escape_markdown(result.rule))

    if result.state == "almost":
        explanation_lines.append("The tested grammar is right. The slip is about "
                                 + skills.get_skill(result.detected_skill_id)["name"] + ".")

    if result.note != "":
        explanation_lines.append(style.escape_markdown(result.note))

    if result.reminder != "":
        explanation_lines.append(style.escape_markdown(result.reminder))

    if len(result.other_good_answers) > 0:
        explanation_lines.append("Also right: " + style.escape_markdown(", ".join(result.other_good_answers)))

    if result.memory_tip != "":
        explanation_lines.append("Memory tip: " + style.escape_markdown(result.memory_tip))

    return explanation_lines


def make_choices_title(exercise_type, level, skill_id, topic, lesson):
    # The title of the closed choices box: what is chosen now. A lesson shows its counter instead.
    if lesson is not None:
        return ("Lesson: " + skills.get_skill(lesson["skill_id"])["name"] + " · sentence "
                + str(min(lesson["finished"] + 1, lessons.LESSON_SENTENCE_COUNT)) + " of "
                + str(lessons.LESSON_SENTENCE_COUNT))

    skill_text = "Any skill"

    if skill_id is not None:
        skill_text = skills.get_skill(skill_id)["name"]

    topic_text = "Any topic"

    if topic is not None:
        topic_text = topic.capitalize()

    return " · ".join([EXERCISE_TYPE_NAMES[exercise_type], level, skill_text, topic_text])


def make_daily_text(today_numbers):
    # Over the thin bar: "Today 12 / 15", and "Today's goal: done." once reached. No colour, no icon.
    daily_text = "Today " + str(today_numbers["answers_today"]) + " / " + str(today_numbers["goal"])

    if today_numbers["goal_reached"]:
        daily_text = daily_text + " · Today's goal: done."

    return daily_text


def get_daily_fraction(today_numbers):
    return min(today_numbers["answers_today"] / today_numbers["goal"], 1.0)
