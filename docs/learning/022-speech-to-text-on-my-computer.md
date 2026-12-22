# 022 - Speech-to-text on my computer (faster-whisper)

- **Date:** 2026-12-20
- **Step of the plan:** Step 9 (Speaking: Read aloud and a spoken conversation turn)
- **Files where I used it:** `tutor/audio.py`, `tutor/read_aloud.py`, `pages/speaking.py`, `.gitignore`

## what it is

Speech-to-text turns a recording of my voice into written words. Whisper is a speech model made by OpenAI and shared
for free; faster-whisper is a Python library that runs it fast on a normal computer (it uses an engine called
CTranslate2). Everything happens on my computer: no internet after the download, no key, no AI request, and my voice
never leaves the computer.

The library is only the code. The model is a separate set of files (the "weights", what the model learned), downloaded
once. Models come in sizes: tiny, base, small, medium, large. Bigger = more accurate but slower and heavier. I use
"small" (486 MB): good for clear English sentences, and fast enough on a laptop processor.

## why I needed it

Step 9 of the plan: I read a sentence aloud, and the app must know which words it understood. The browser can speak
(the Listen button, Step 5), but it cannot write down what I say in a way the app can check. The free online options
need an account and send my voice away; this runs at home.

## how I used it here

1. The model folder is never in git (`models/` in `.gitignore`), because GitHub refuses big files and the model can be
   downloaded again. I checked the rule BEFORE downloading:

```text
git check-ignore -v models/probe.bin
.gitignore:8:models/	models/probe.bin
```

2. The download, without the engine (it only copies files from Hugging Face, the site that hosts the model):

```python
from huggingface_hub import snapshot_download
snapshot_download("Systran/faster-whisper-small", local_dir="models/faster-whisper-small")
```

3. In `tutor/audio.py`, the model is loaded once and kept, then each recording is transcribed:

```python
whisper_model = WhisperModel(str(model_folder), device="cpu", compute_type="int8")
segments, recording_info = whisper_model.transcribe(audio_file, language="en", beam_size=5, vad_filter=True)
```

- `device="cpu"`: no graphics card needed.
- `compute_type="int8"`: the numbers of the model are stored smaller (8-bit), so it needs less memory and runs faster,
  with almost the same accuracy.
- `language="en"`: I always speak English here, so the model does not have to guess the language.
- `vad_filter=True`: "voice activity detection" cuts the silence at the start and the end.
- The answer comes in pieces (segments); the code joins their texts.

4. Read aloud then compares the text with the sentence using the dictation code (`tutor/dictation.py`), so the score
   and the colours are the same as in Listening.

5. `from faster_whisper import WhisperModel` is written INSIDE the function, not at the top of the file. So the rest of
   the app and all the tests run even on a computer where the engine cannot start; only pressing Record needs it.

## mistakes I made and how I fixed them

- The engine did not start: `Could not find module ...ctranslate2.dll (or one of its dependencies)`. The file was
  there; one of its dependencies was missing. CTranslate2 is written in C++, and C++ programs on Windows need the
  "Microsoft Visual C++ Redistributable" (files like `msvcp140.dll`). Python brings only a part of it
  (`vcruntime140.dll`), so pandas worked but CTranslate2 did not. The fix is a Windows install (with an administrator
  click): `winget install Microsoft.VCRedist.2015+.x64`. Lesson: "or one of its dependencies" in a DLL error usually
  means a missing runtime, not a broken library.
- After the runtime was installed (2026-12-22), the first real test failed in a new place:
  `TypeError: open() got an unexpected keyword argument 'metadata_errors'`. faster-whisper 1.2.1 opens the recording
  with the library `av`, using an option that `av` 19 removed. Two libraries that each work, but not together. Fix:
  the app reads the WAV file itself with Python's `wave` module and numpy (`audio.read_wav_samples()`), and gives
  Whisper the numbers directly. Lesson: tests with a fake model cannot find this kind of bug; only one real run can.
  Test: 5 sentences read by the Windows voice, 5 of 5 transcribed exactly, about 2 seconds each.
- Until the runtime is installed, the page says exactly what to install instead of crashing
  (`TranscriptionUnavailableError` with a plain message).
- The tests never load the real model: they put a fake model in `audio.LOADED_VOICE_MODELS`, so they are fast and run
  on GitHub too.

## links

- faster-whisper: https://github.com/SYSTRAN/faster-whisper
- The small model: https://huggingface.co/Systran/faster-whisper-small
- Microsoft Visual C++ Redistributable: https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist
