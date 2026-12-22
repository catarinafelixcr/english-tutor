"""Listen and speak helpers: the Listen button and voice to text. (Steps 5 and 9)

The Listen button (Step 5, part 1, 2026-12-18) uses the browser's own voice (the Web Speech API, speechSynthesis):
no library, no key, no AI request. It is a small HTML block in a frame (st.components.v1.html) with two buttons,
"Listen" and "Slowly" (rate 0.7). The voice, British or American English, is a setting saved on Home. Voice quality
depends on the browser: some browsers have few English voices, and then the browser's default voice reads the text.
"""

import json
import wave

import numpy
import streamlit as st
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


# ---------- the player of the Listening page (2026-12-19) ----------

# The Listen button above cannot tell Python anything. This one can: it is Streamlit's own two-way component
# (st.components.v2, no new library), so the page knows how many times I pressed Play. The sentence goes in as data,
# never as HTML, and is not written on the page.
PLAYER_HTML = """<div class="player">
<button id="play_normal">Play</button>
<button id="play_slow">Play slowly</button>
<span id="play_message"></span>
</div>"""

PLAYER_CSS = """
.player { font-family: var(--st-font); }
button { background: #FFFFFF; color: #1F2328; border: 1px solid #D0D3D8; border-radius: 0.5rem;
         padding: 0.35rem 1.1rem; margin-right: 0.5rem; font-size: 1rem; cursor: pointer; }
button:focus-visible { outline: 2px solid #1F2328; }
#play_message { color: #6B6F76; font-size: 0.85rem; }
"""

PLAYER_JAVASCRIPT = """
export default function(component) {
    const { data, parentElement, setStateValue } = component;

    // Streamlit calls this function again after every change on the page. The counts stay on the element, and start
    // again only for a new exercise.
    if (parentElement.exerciseKey !== data.exercise_key) {
        parentElement.exerciseKey = data.exercise_key;
        parentElement.playCounts = { normal: 0, slow: 0 };
    }

    function chooseVoice() {
        const voices = window.speechSynthesis.getVoices();
        const exactVoice = voices.find(voice => voice.lang.replace("_", "-") === data.language_code);

        return exactVoice || voices.find(voice => voice.lang.startsWith("en"));
    }

    function play(speed, rate) {
        if (!("speechSynthesis" in window)) {
            parentElement.querySelector("#play_message").textContent = "This browser cannot read text aloud.";
            return;
        }

        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(data.text);
        utterance.lang = data.language_code;
        utterance.rate = rate;
        const voice = chooseVoice();

        if (voice) {
            utterance.voice = voice;
        }

        window.speechSynthesis.speak(utterance);
        parentElement.playCounts[speed] += 1;
        setStateValue("plays", { ...parentElement.playCounts });
    }

    // The first call makes the browser load its voices, so they are ready for the first click.
    if ("speechSynthesis" in window) {
        window.speechSynthesis.getVoices();
    }

    parentElement.querySelector("#play_normal").onclick = () => play("normal", data.normal_rate);
    parentElement.querySelector("#play_slow").onclick = () => play("slow", data.slow_rate);
}
"""


def read_play_counts(component_state):
    # The counts the browser sent, as {"normal": 2, "slow": 1}. Nothing sent yet = zero plays.
    plays = component_state.get("plays")

    if not plays:
        return {"normal": 0, "slow": 0}

    return {"normal": int(plays["normal"]), "slow": int(plays["slow"])}


def do_nothing():
    # Streamlit gives back a state value only when it has a callback. The page reads the value itself.
    return


def play_button(text, exercise_key, database_path=db.DEFAULT_DATABASE_PATH):
    # Draws Play and Play slowly, with no text on the page. Returns how many times each one was pressed.
    player = st.components.v2.component("listening_player", html=PLAYER_HTML, css=PLAYER_CSS, js=PLAYER_JAVASCRIPT)
    player_data = {"text": text, "language_code": VOICE_LANGUAGE_CODES[get_voice(database_path)],
                   "exercise_key": exercise_key, "normal_rate": NORMAL_RATE, "slow_rate": SLOW_RATE}
    component_state = player(data=player_data, key="player_" + exercise_key, on_plays_change=do_nothing)

    return read_play_counts(component_state)


# ---------- voice to text (Step 9, 2026-12-20) ----------
#
# faster-whisper with the "small" model, on this computer: free, offline, no AI request, not counted in "AI today".
# The model files live in models/faster-whisper-small (never in git, .gitignore). The library is imported only when a
# voice is transcribed, so the rest of the app and the tests never need it.

WHISPER_MODEL_FOLDER = db.PROJECT_FOLDER / "models" / "faster-whisper-small"
LOADED_VOICE_MODELS = {}

ENGINE_HELP_TEXT = ("The voice engine cannot start on this computer. Install the Microsoft Visual C++ Redistributable "
                    "(x64), then open the app again.")
MODEL_HELP_TEXT = "The voice model is missing: it must be in models/faster-whisper-small."


class TranscriptionUnavailableError(Exception):
    """Voice to text cannot run here. The message says what to do, in plain words."""


def load_whisper_model(model_folder=WHISPER_MODEL_FOLDER):
    # Loaded once (a few seconds), then kept for the whole visit.
    if model_folder in LOADED_VOICE_MODELS:
        return LOADED_VOICE_MODELS[model_folder]

    if not (model_folder / "model.bin").exists():
        raise TranscriptionUnavailableError(MODEL_HELP_TEXT)

    try:
        from faster_whisper import WhisperModel
    except (ImportError, OSError) as error:
        raise TranscriptionUnavailableError(ENGINE_HELP_TEXT + " (" + str(error) + ")") from error

    # int8 on the CPU: the small model then needs about 1 GB of memory and no graphics card.
    whisper_model = WhisperModel(str(model_folder), device="cpu", compute_type="int8")
    LOADED_VOICE_MODELS[model_folder] = whisper_model

    return whisper_model


WHISPER_SAMPLE_RATE = 16000
SAMPLE_SCALES = {1: 128.0, 2: 32768.0, 4: 2147483648.0}
SAMPLE_TYPES = {1: "uint8", 2: "<i2", 4: "<i4"}


def read_wav_samples(audio_file):
    # A WAV recording as the numbers Whisper wants: one channel, 16,000 samples a second, between -1 and 1.
    # Why not the library's own reader: faster-whisper 1.2.1 opens files with an option that av 19 removed
    # (2026-12-22, the first real test), and st.audio_input always gives a WAV file, which Python reads by itself.
    try:
        with wave.open(audio_file, "rb") as wav_file:
            channel_count = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            sample_rate = wav_file.getframerate()
            frame_bytes = wav_file.readframes(wav_file.getnframes())
    except (wave.Error, EOFError) as error:
        message = "The recording is not a WAV file the app can read: " + str(error)
        raise TranscriptionUnavailableError(message) from error

    if sample_width not in SAMPLE_TYPES:
        message = "The recording uses " + str(8 * sample_width) + "-bit sound: not supported."
        raise TranscriptionUnavailableError(message)

    samples = numpy.frombuffer(frame_bytes, dtype=SAMPLE_TYPES[sample_width]).astype(numpy.float32)

    # 8-bit WAV is unsigned: silence is 128, not 0.
    if sample_width == 1:
        samples = samples - 128.0

    samples = samples / SAMPLE_SCALES[sample_width]
    samples = samples.reshape(-1, channel_count).mean(axis=1)

    if sample_rate == WHISPER_SAMPLE_RATE or len(samples) == 0:
        return samples

    # A straight line between the old samples (the browser often records at 44,100 or 48,000 a second): good enough
    # for speech.
    duration_seconds = len(samples) / sample_rate
    new_times = numpy.arange(0, duration_seconds, 1 / WHISPER_SAMPLE_RATE)
    old_times = numpy.arange(len(samples)) / sample_rate

    return numpy.interp(new_times, old_times, samples).astype(numpy.float32)


def transcribe(audio_file, model_folder=WHISPER_MODEL_FOLDER):
    # The text of an English recording (a WAV file from st.audio_input).
    whisper_model = load_whisper_model(model_folder)
    samples = read_wav_samples(audio_file)
    segments, recording_info = whisper_model.transcribe(samples, language="en", beam_size=5, vad_filter=True)
    segment_texts = []

    for segment in segments:
        segment_texts.append(segment.text.strip())

    return " ".join(segment_texts).strip()
