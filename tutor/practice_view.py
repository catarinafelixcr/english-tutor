"""The texts of the Practice page (Step 3b, part b, 2026-12-04). The rules are in docs/DESIGN.md, sections 2, 5 and 6.

The page only draws these Markdown texts (CLAUDE.md, rule 7). Every text that comes from data or from the AI is
escaped by tutor/style.py, so it is shown as written.
"""

from tutor import lessons, skills, style, trap_whys_pt

# Calm and short, like a good teacher: no exclamation marks, no praise words.
VERDICT_TITLES = {"correct": "Correct.", "almost": "Almost.", "partial": "Partly right.", "wrong": "Not quite."}

# A Material icon only where it is faster to read than a word (DESIGN.md, section 3).
VERDICT_ICONS = {"correct": ":material/check: ", "wrong": ":material/close: "}

EXERCISE_TYPE_NAMES = {"gap": "Fill the gap", "fix_error": "Fix the error", "word_order": "Word order"}

# Only the types that exist are offered (DESIGN.md, Q5). Word order joins this list when built.
EXERCISE_TYPES = ["gap", "fix_error", "word_order"]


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


def translate_trap_why(result, explanation_language):
    # A trap answer explains itself with the pair's reviewed why: in Portuguese when I chose Portuguese (Step 4).
    translated_why = trap_whys_pt.choose_trap_why(result.why_wrong, explanation_language)

    if translated_why == result.why_wrong:
        return result

    return result.model_copy(update={"why_wrong": translated_why})


def make_why_line(result):
    # The quote of my words, then why (my Step 2 rule: first what I wrote). The grader is asked to start why_wrong
    # with "You wrote ...", so the page adds the quote only when Gemini did not.
    why_text = style.escape_markdown(result.why_wrong)

    if result.why_wrong.strip().lower().startswith("you wrote"):
        return why_text

    return "You wrote \"" + style.escape_markdown(result.mistake_text) + "\". " + why_text


def make_why_and_rule_lines(result):
    # A wrong or partial answer: the why, then the rule. A trap answer (graded in code) has the rule inside its why,
    # so its rule line is empty.
    if result.state not in ["partial", "wrong"]:
        return []

    why_and_rule_lines = [make_why_line(result)]

    if result.rule != "":
        why_and_rule_lines.append("Rule: " + style.escape_markdown(result.rule))

    return why_and_rule_lines


def make_explanation_lines(result):
    # The why and the rule, then the small extra lines. Each item is one Markdown paragraph.
    return make_why_and_rule_lines(result) + make_extra_lines(result)


def get_mistake_key(result):
    # Two tries are "the same mistake" when they have the same rule (or, with no rule, the same why).
    if result.rule != "":
        return result.rule.strip().lower()

    return result.why_wrong.strip().lower()


def make_tries_explanation_lines(earlier_results, final_result):
    # After several tries (browser test, 2026-12-19): the FIRST try is explained in full, because it is the one that
    # counts (a trap shows its reviewed why). Each later wrong try gets one short line, only when its mistake is new.
    # Then the small extra lines of the final result. With one try: the usual explanation.
    if len(earlier_results) == 0:
        return make_explanation_lines(final_result)

    first_result = earlier_results[0]
    lines = ["**Your first try, the one that counts:** \"" + style.escape_markdown(first_result.your_answer) + "\""]
    lines = lines + make_why_and_rule_lines(first_result)
    explained_mistakes = [get_mistake_key(first_result)]
    later_results = earlier_results[1:] + [final_result]

    for try_number, later_result in enumerate(later_results, start=2):
        if later_result.state not in ["partial", "wrong"]:
            continue

        if get_mistake_key(later_result) in explained_mistakes:
            continue

        explained_mistakes.append(get_mistake_key(later_result))
        lines.append("Try " + str(try_number) + ", \"" + style.escape_markdown(later_result.your_answer) + "\": "
                     + style.escape_markdown(later_result.why_wrong))

    return lines + make_extra_lines(final_result)


def make_extra_lines(result):
    # The small lines under the why: the slip of another skill, the note, the reminder, other answers, the tip.
    explanation_lines = []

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
