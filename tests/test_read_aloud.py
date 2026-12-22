"""Tests for Read aloud (tutor/read_aloud.py), voice to text (tutor/audio.py) and the page. No real voice model."""

import io
import random
import wave
from pathlib import Path

import numpy
import pytest
from streamlit.testing.v1 import AppTest

from tutor import audio, db, read_aloud, rule_cards

SPEAKING_PAGE_PATH = str(db.PROJECT_FOLDER / "pages" / "speaking.py")


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    temporary_database_path = tmp_path / "test_tutor.db"
    db.init_db(temporary_database_path)
    monkeypatch.setattr(db, "DEFAULT_DATABASE_PATH", temporary_database_path)

    return temporary_database_path


def test_the_sentences_are_the_reviewed_card_examples_of_my_level():
    a2_sentences = read_aloud.get_card_sentences("A2")
    c1_sentences = read_aloud.get_card_sentences("C1")

    assert 0 < len(a2_sentences) < len(c1_sentences)
    assert len(c1_sentences) == 2 * len(rule_cards.RULE_CARDS)
    assert set(a2_sentences) <= set(c1_sentences)


def test_a_sentence_i_already_read_comes_back_only_when_all_are_read(database_path):
    first_skill_id, first_sentence = read_aloud.get_card_sentences("A2")[0]
    read_aloud.check_reading(first_skill_id, first_sentence, "A2", first_sentence, db.new_submission_id(), 5,
                             database_path)

    for seed in range(20):
        skill_id, sentence = read_aloud.choose_sentence("A2", database_path, random.Random(seed))
        assert sentence != first_sentence


def test_check_a_reading(database_path):
    sentence = "I have already sent the file."
    good_result = read_aloud.check_reading("present_perfect", sentence, "A2", "I have already sent the file",
                                           db.new_submission_id(), 5, database_path)
    bad_result = read_aloud.check_reading("present_perfect", sentence, "A2", "I have all ready sent a pile",
                                          db.new_submission_id(), 5, database_path)
    attempts = db.get_attempts(None, database_path)

    assert good_result.verdict == "correct"
    assert good_result.missed_words == []
    assert bad_result.verdict == "wrong"
    assert "already" in bad_result.missed_words
    assert list(attempts["skill_id"]) == ["speaking", "speaking"]
    assert list(attempts["section"]) == ["speaking", "speaking"]
    assert "already" in attempts.iloc[1]["explanation"]


def test_nothing_heard_saves_nothing_and_one_reading_is_saved_once(database_path):
    submission_id = db.new_submission_id()

    with pytest.raises(ValueError):
        read_aloud.check_reading("to_be", "She is a doctor.", "A2", "  ", submission_id, 5, database_path)

    assert len(db.get_attempts(None, database_path)) == 0
    read_aloud.check_reading("to_be", "She is a doctor.", "A2", "She is a doctor.", submission_id, 5, database_path)

    with pytest.raises(db.AnswerAlreadySavedError):
        read_aloud.check_reading("to_be", "She is a doctor.", "A2", "She is a doctor.", submission_id, 5,
                                 database_path)


# ---------- voice to text ----------

class FakeSegment:
    def __init__(self, text):
        self.text = text


class FakeWhisperModel:
    def transcribe(self, audio_file, language, beam_size, vad_filter):
        return [FakeSegment(" I have already "), FakeSegment(" sent the file. ")], None


def make_wav_file(sample_values, sample_rate, channel_count=1, sample_width=2):
    # A small WAV file in memory, like the one st.audio_input gives.
    wav_bytes = io.BytesIO()

    with wave.open(wav_bytes, "wb") as wav_file:
        wav_file.setnchannels(channel_count)
        wav_file.setsampwidth(sample_width)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(numpy.array(sample_values, dtype=audio.SAMPLE_TYPES[sample_width]).tobytes())

    wav_bytes.seek(0)

    return wav_bytes


def test_transcribe_joins_the_pieces(tmp_path, monkeypatch):
    monkeypatch.setitem(audio.LOADED_VOICE_MODELS, tmp_path, FakeWhisperModel())

    assert audio.transcribe(make_wav_file([0, 100, -100], 16000), tmp_path) == "I have already sent the file."


def test_a_stereo_48000_recording_becomes_mono_16000():
    # One second of stereo sound: the left channel at half volume, the right one silent.
    one_second_stereo = [16384, 0] * 48000
    samples = audio.read_wav_samples(make_wav_file(one_second_stereo, 48000, 2))

    assert len(samples) == 16000
    assert samples.dtype == numpy.float32
    assert abs(float(samples.mean()) - 0.25) < 0.001


def test_8_bit_silence_is_zero():
    samples = audio.read_wav_samples(make_wav_file([128, 128, 128], 16000, 1, 1))

    assert list(samples) == [0.0, 0.0, 0.0]


def test_a_file_that_is_not_wav_says_so():
    with pytest.raises(audio.TranscriptionUnavailableError, match="not a WAV file"):
        audio.read_wav_samples(io.BytesIO(b"this is not a recording"))


def test_a_missing_model_says_what_to_do(tmp_path):
    with pytest.raises(audio.TranscriptionUnavailableError, match="models/faster-whisper-small"):
        audio.transcribe(b"fake audio", Path(tmp_path) / "no_model")


# ---------- the page ----------

def test_the_page_opens_on_read_aloud_with_a_card_sentence(database_path):
    page = AppTest.from_file(SPEAKING_PAGE_PATH, default_timeout=30).run()

    assert not page.exception
    card_skill_id, sentence = page.session_state["read_aloud_sentence"]
    assert (card_skill_id, sentence) in read_aloud.get_card_sentences("A2")
    first_submission_id = page.session_state["read_aloud_submission_id"]

    page.button(key="read_aloud_next").click().run()
    assert not page.exception
    assert page.session_state["read_aloud_submission_id"] != first_submission_id
