"""One box per mistake, the same on the Writing and the Translate pages."""

import streamlit as st

from tutor import skills, style


def draw_mistakes(placed_mistakes):
    for placed_mistake in placed_mistakes:
        mistake = placed_mistake.mistake

        with st.container(border=True):
            st.markdown(style.wrong_form(mistake.mistake_text) + " → " + style.right_form(mistake.correction))
            st.markdown(style.escape_markdown(mistake.why_wrong))
            st.markdown("**Rule:** " + style.escape_markdown(mistake.rule))
            st.caption(skills.get_skill(mistake.skill_id)["name"])
