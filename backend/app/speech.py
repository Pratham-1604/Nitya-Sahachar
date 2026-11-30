"""Listening and speaking with Sarvam AI (Indian languages, code-mixed speech).

speech_to_text: Sarvam saaras (REST, short clips).
text_to_speech: Sarvam bulbul, MP3. Audio is cached by (text, language, pace): the call's fixed lines
are generated once and then served instantly.
"""

import base64
import hashlib
import logging
import time

import httpx

from app import config

log = logging.getLogger("sahachar.speech")

STT_URL = "https://api.sarvam.ai/speech-to-text"
TTS_URL = "https://api.sarvam.ai/text-to-speech"
STT_MODEL = "saaras:v3"
TTS_MODEL = "bulbul:v3"
LANG_CODES = {"hi": "hi-IN", "mr": "mr-IN", "en": "en-IN"}

_audio_cache = {}  # id -> mp3 bytes
_audio_ids = {}  # (text, lang, pace) -> id


class SpeechError(Exception):
    pass


def available():
    return bool(config.SARVAM_API_KEY)


def _headers():
    return {"api-subscription-key": config.SARVAM_API_KEY}


def speech_to_text(audio_bytes, filename="turn.wav", mime="audio/wav"):
    """Transcript of one short clip, in the language it was spoken (auto-detected). Returns (text, seconds)."""
    if not available():
        raise SpeechError("SARVAM_API_KEY is not set")
    started = time.monotonic()
    try:
        response = httpx.post(
            STT_URL,
            headers=_headers(),
            data={"model": STT_MODEL, "language_code": "unknown"},
            # Sarvam rejects a codec suffix: browsers record "audio/webm;codecs=opus", Sarvam wants "audio/webm".
            files={"file": (filename, audio_bytes, mime.split(";")[0].strip())},
            timeout=30,
        )
    except httpx.HTTPError as err:
        raise SpeechError(f"Could not reach Sarvam: {err}") from err
    if response.status_code != 200:
        raise SpeechError(f"Sarvam STT error {response.status_code}: {response.text[:600]}")
    return response.json().get("transcript", "").strip(), round(time.monotonic() - started, 2)


def _tts_request(text, lang, pace):
    body = {
        "text": text,
        "language_code": LANG_CODES.get(lang, "hi-IN"),
        "model": TTS_MODEL,
        "output_audio_codec": "mp3",
    }
    if pace:
        body["pace"] = pace
    response = httpx.post(TTS_URL, headers=_headers(), json=body, timeout=30)
    if response.status_code == 400 and pace:
        # If this model version rejects `pace`, speak at the default pace rather than fail.
        log.info("Sarvam TTS rejected pace=%s, retrying without it", pace)
        body.pop("pace")
        response = httpx.post(TTS_URL, headers=_headers(), json=body, timeout=30)
    return response


def text_to_speech(text, lang="hi", pace=None):
    """Return (audio id, mp3 bytes). Cached, so a repeated line costs nothing."""
    key = (text, lang, pace)
    if key in _audio_ids:
        audio_id = _audio_ids[key]
        return audio_id, _audio_cache[audio_id]
    if not available():
        raise SpeechError("SARVAM_API_KEY is not set")
    try:
        response = _tts_request(text, lang, pace)
    except httpx.HTTPError as err:
        raise SpeechError(f"Could not reach Sarvam: {err}") from err
    if response.status_code != 200:
        raise SpeechError(f"Sarvam TTS error {response.status_code}: {response.text[:200]}")
    audio = b"".join(base64.b64decode(a) for a in response.json().get("audios", []))
    audio_id = hashlib.sha1(f"{text}|{lang}|{pace}".encode()).hexdigest()[:16]
    _audio_cache[audio_id] = audio
    _audio_ids[key] = audio_id
    return audio_id, audio


def cached_audio(audio_id):
    return _audio_cache.get(audio_id)
