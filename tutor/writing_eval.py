"""Scores the Writing check against the gold texts (Step 4, eval/gold_writing.json). No AI here.

A planned mistake is FOUND when the AI marks at least one of its words. A marked mistake that touches no planned one is
INVENTED. The skill is right when it is one of the accepted skills of the planned mistake ("go" for "went" can be
past_simple or irregular_verbs).
"""

from tutor import writing


def find_planned_span(text, planned_mistake):
    spans = writing.find_spans(text, planned_mistake["words"], 0, len(text))

    if len(spans) != 1:
        raise ValueError("the planned words must be in the text exactly once: " + planned_mistake["words"])

    return spans[0]


def score_text(gold_row, placed_mistakes):
    # {"planned", "found", "right_skill", "invented" (list of words), "missed" (list of words), "wrong_skill" (list)}
    text = gold_row["text"]
    score = {"planned": len(gold_row["mistakes"]), "found": 0, "right_skill": 0, "invented": [], "missed": [],
             "wrong_skill": []}
    planned_spans = []

    for planned_mistake in gold_row["mistakes"]:
        planned_span = find_planned_span(text, planned_mistake)
        planned_spans.append(planned_span)
        matching_mistake = None

        for placed_mistake in placed_mistakes:
            if writing.spans_overlap(planned_span, (placed_mistake.start, placed_mistake.end)):
                matching_mistake = placed_mistake.mistake
                break

        if matching_mistake is None:
            score["missed"].append(planned_mistake["words"])
            continue

        score["found"] = score["found"] + 1

        if matching_mistake.skill_id in planned_mistake["skills"]:
            score["right_skill"] = score["right_skill"] + 1
        else:
            score["wrong_skill"].append(planned_mistake["words"] + " = " + matching_mistake.skill_id)

    for placed_mistake in placed_mistakes:
        touches_a_planned_one = False

        for planned_span in planned_spans:
            if writing.spans_overlap(planned_span, (placed_mistake.start, placed_mistake.end)):
                touches_a_planned_one = True

        if not touches_a_planned_one:
            score["invented"].append(placed_mistake.mistake.mistake_text + " → " + placed_mistake.mistake.correction)

    return score


def text_is_right(score):
    # Every planned mistake found and nothing invented.
    return score["found"] == score["planned"] and len(score["invented"]) == 0


def summarize_scores(scores):
    summary = {"texts": len(scores), "right_texts": 0, "perfect_texts": 0, "perfect_texts_clean": 0, "planned": 0,
               "found": 0, "right_skill": 0, "invented": 0}

    for score in scores:
        if text_is_right(score):
            summary["right_texts"] = summary["right_texts"] + 1

        if score["planned"] == 0:
            summary["perfect_texts"] = summary["perfect_texts"] + 1

            if len(score["invented"]) == 0:
                summary["perfect_texts_clean"] = summary["perfect_texts_clean"] + 1

        summary["planned"] = summary["planned"] + score["planned"]
        summary["found"] = summary["found"] + score["found"]
        summary["right_skill"] = summary["right_skill"] + score["right_skill"]
        summary["invented"] = summary["invented"] + len(score["invented"])

    return summary
