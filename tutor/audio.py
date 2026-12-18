"""Listen and speak helpers: the Listen button and voice to text. (Steps 5 and 9)

The Listen button (Step 5, part 1, 2026-12-18) uses the browser's own voice (the Web Speech API, speechSynthesis):
no library, no key, no AI request. It is a small HTML block in a frame (st.components.v1.html) with two buttons,
"Listen" and "Slowly" (rate 0.7). The voice, British or American English, is a setting saved on Home. Voice quality
depends on the browser: some browsers have few English voices, and then the browser's default voice reads the text.
"""

import json

import streamlit.components.v1 as components

from tutor import db

VOICE_SETTING_KEY = "listen_voice"
VOICE_LANGUAGE_CODES = {"British": "en-GB", "American": "en-US"}
DEFAULT_VOICE = "British"
NORMAL_RATE = 1.0
SLOW_RATE = 0.7
BUTTON_FRAME_HEIGHT = 44

LISTEN_HTML_TEMPLATE = """<div style="font-family: 'Source Sans Pro', sans-serif;">
<button id="listen_normal" style="{button_style}">Listen</button>
<button id="listen_slow" style="{button_style}">Slowly</button>
<span id="listen_message" style="color: #6B6F76; font-size: 0.85rem;"></span>
</div>
<script>
const textToRead = {text_json};
const languageCode = {language_json};

function chooseVoice() {{
    const voices = window.speechSynthesis.getVoices();
    const exactVoice = voices.find(voice => voice.lang.replace("_", "-") === languageCode);

    if (exactVoice) {{
        return exactVoice;
    }}

    return voices.find(voice => voice.lang.startsWith("en"));
}}

function readAloud(rate) {{
    if (!("speechSynthesis" in window)) {{
        document.getElementById("listen_message").textContent = "This browser cannot read text aloud.";
        return;
    }}

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(textToRead);
    utterance.lang = languageCode;
    utterance.rate = rate;
    const voice = chooseVoice();

    if (voice) {{
        utterance.voice = voice;
    }}

    window.speechSynthesis.speak(utterance);
}}

document.getElementById("listen_normal").onclick = () => readAloud({normal_rate});
document.getElementById("listen_slow").onclick = () => readAloud({slow_rate});
</script>
"""

BUTTON_STYLE = ("background: #FFFFFF; color: #1F2328; border: 1px solid #D0D3D8; border-radius: 0.5rem; "
                "padding: 0.2rem 0.75rem; margin-right: 0.4rem; font-size: 0.9rem; cursor: pointer;")


# ---------- the voice setting ----------

def get_voice(database_path=db.DEFAULT_DATABASE_PATH):
    saved_voice = db.get_setting(VOICE_SETTING_KEY, DEFAULT_VOICE, database_path)

    # A broken value (edited by hand) never breaks a page: the default comes back.
    if saved_voice not in VOICE_LANGUAGE_CODES:
        return DEFAULT_VOICE

    return saved_voice


def save_voice(voice, database_path=db.DEFAULT_DATABASE_PATH):
    if voice not in VOICE_LANGUAGE_CODES:
        raise ValueError("the voice must be one of: " + ", ".join(VOICE_LANGUAGE_CODES))

    db.save_setting(VOICE_SETTING_KEY, voice, database_path)


# ---------- the button ----------

def make_script_value(value):
    # A Python value as a safe JavaScript value: JSON, with "<" written as <, so a text with "</script>" can
    # never close the script early. json.dumps also escapes quotes, backslashes and every non-ASCII character.
    return json.dumps(value).replace("<", "\\u003c")


def make_listen_html(text, language_code):
    return LISTEN_HTML_TEMPLATE.format(button_style=BUTTON_STYLE, text_json=make_script_value(text),
                                       language_json=make_script_value(language_code), normal_rate=NORMAL_RATE,
                                       slow_rate=SLOW_RATE)


def get_english_part(example):
    # A card example is "English sentence. (Frase portuguesa.)": only the English part is read aloud.
    if not example.endswith(")") or " (" not in example:
        return example.strip()

    return example[:example.rindex(" (")].strip()


def listen_button(text, database_path=db.DEFAULT_DATABASE_PATH):
    # Draws the two buttons under a sentence. An empty text draws nothing.
    if text.strip() == "":
        return

    language_code = VOICE_LANGUAGE_CODES[get_voice(database_path)]
    components.html(make_listen_html(text, language_code), height=BUTTON_FRAME_HEIGHT)
