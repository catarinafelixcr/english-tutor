"""Tests for the reviewed Portuguese trap whys (tutor/trap_whys_pt.py) and their place on the Practice page."""

from tutor import practice_view, skills, trap_whys_pt
from tutor.grading import GapResult

LOSE_WHY = skills.WORD_TRAPS["word_choice"][0]["why"]


def make_trap_result(why_wrong):
    return GapResult(submission_id="s1", state="wrong", graded_by="code", your_answer="lose",
                     corrected_sentence="I missed the bus.", mistake_text="lose", correction="miss",
                     why_wrong=why_wrong)


def test_every_pair_has_one_portuguese_why_and_nothing_else():
    english_whys = []

    for skill_id in skills.WORD_TRAPS:
        for word_trap in skills.WORD_TRAPS[skill_id]:
            english_whys.append(word_trap["why"])

    assert len(english_whys) == len(set(english_whys))
    assert set(trap_whys_pt.TRAP_WHYS_PT) == set(english_whys)

    for portuguese_why in trap_whys_pt.TRAP_WHYS_PT.values():
        assert portuguese_why.strip() != ""
        assert "!" not in portuguese_why


def test_the_reviewed_changes_are_in():
    assert "que parte sem ti" in trap_whys_pt.TRAP_WHYS_PT[LOSE_WHY]
    assert "(ball sports use play)" in " ".join(trap_whys_pt.TRAP_WHYS_PT)


def test_choose_the_why_by_language():
    assert trap_whys_pt.choose_trap_why(LOSE_WHY, "English") == LOSE_WHY
    assert trap_whys_pt.choose_trap_why(LOSE_WHY, "Portuguese").startswith("Lose é para algo")
    # A grader's reason has no reviewed translation: it stays as it is.
    assert trap_whys_pt.choose_trap_why("Some other reason.", "Portuguese") == "Some other reason."


def test_the_page_result_follows_the_language():
    result = make_trap_result(LOSE_WHY)

    assert practice_view.translate_trap_why(result, "English") is result
    portuguese_result = practice_view.translate_trap_why(result, "Portuguese")
    assert portuguese_result.why_wrong.startswith("Lose é para algo")
    assert result.why_wrong == LOSE_WHY
