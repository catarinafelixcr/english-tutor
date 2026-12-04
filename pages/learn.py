"""Learn: a short lesson on one grammar skill, then 5 sentences about it. (Step 3)

Part 2 (2026-12-04): the skill chosen in Practice ("Study it now") and its whole reviewed card. Part 3 adds the
lesson: my own last mistakes on the skill and 5 practice sentences. No AI.
"""

import streamlit as st

from tutor import help_ladder, prompts, skills

# Characters that Markdown reads as formatting (the same list as the Practice page).
MARKDOWN_SPECIAL_CHARACTERS = ["\\", "`", "*", "_", "$", "#", "|", "~", "[", "]", "<", ">"]


def escape_markdown(text):
    for special_character in MARKDOWN_SPECIAL_CHARACTERS:
        text = text.replace(special_character, "\\" + special_character)

    return text


def draw_card(skill_id):
    skill_name, card_text = help_ladder.describe_rule(skill_id, prompts.DEFAULT_EXPLANATION_LANGUAGE)
    st.subheader(skill_name)

    if card_text is None:
        st.caption(help_ladder.NO_CARD_TEXT)
        return

    with st.container(border=True):
        st.caption(":material/verified: The rule (reviewed)")
        st.markdown(escape_markdown(card_text["what"]))
        st.markdown(escape_markdown(card_text["when"]))

        for example in card_text["examples"]:
            st.markdown("- " + escape_markdown(example))

        st.markdown(escape_markdown(card_text["portuguese"]))
        st.markdown("**" + escape_markdown(card_text["mistake"]) + "**")


st.title("Learn")
chosen_skill_id = st.session_state.get("learn_skill_id")

if chosen_skill_id is None or skills.get_skill(chosen_skill_id) is None:
    st.info("Coming in Step 3: short lessons on your weakest skills. For now, open a skill from Practice "
            "(\"Study it now\").")
else:
    draw_card(chosen_skill_id)
