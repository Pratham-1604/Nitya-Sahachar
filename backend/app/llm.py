"""Understanding with Gemini: one structured reading per elder turn.

Gemini only *reads* what the elder said and suggests companion replies. It never acts:
the call flow in engine.py decides what happens, and code checks every action.
If Gemini is not configured or fails, engine.py falls back to rules.py.
"""

import json
import logging
import time
from functools import cache
from typing import Literal, Optional

from pydantic import BaseModel, Field

from app import config

log = logging.getLogger("sahachar.llm")

Intent = Literal[
    "yes_no", "health", "order", "news", "chat", "rename", "language", "helpline",
    "emergency", "louder", "end", "out_of_scope", "unclear",
]


class Reading(BaseModel):
    intent: Intent
    yes_no: Optional[Literal["yes", "no"]] = None
    items: list[str] = Field(default_factory=list, description="catalogue keys mentioned: milk, bread, atta, tea, medicine")
    new_name: Optional[str] = None
    target_language: Optional[Literal["hi", "mr"]] = None
    symptom: Optional[str] = None
    chat_reply: Optional[str] = None
    health_note_en: Optional[str] = None
    health_note_hi: Optional[str] = None
    health_note_mr: Optional[str] = None
    confidence: float = Field(ge=0.0, le=1.0)


SYSTEM = """You are the listening part of "Sahachar", an AI that phones an elderly person in India every morning.
You read ONE thing the elder just said (a speech-to-text transcript, possibly mis-heard, Hindi/Marathi/English mixed)
and return a JSON reading. You never decide actions; the app does.

Fields:
- intent: one of yes_no, health, order, news, chat, rename, language, helpline, emergency, louder, end, out_of_scope, unclear.
  * emergency: dizziness (चक्कर / चक्कर येतंय), chest pain, a fall, breathlessness, fainting. Set symptom to the words used.
  * yes_no: the question expects yes/no and they answered it. Put "yes" or "no" in yes_no.
    Hindi/Marathi yes: हाँ, हां, हा, हो, होय, हम्म, जी, ले ली, घेतली. No: ना, नहीं, नको, नाही, भूल गई.
  * health: they describe how they feel (not an emergency). Fill health_note_en/hi/mr as a SHORT past-tense note
    for tomorrow's follow-up, e.g. en "knee pain, a bit better", hi "घुटने में दर्द था", mr "गुडघा दुखत होता".
  * order: they need groceries or medicine. items = catalogue keys among: milk, bread, atta, tea, medicine (a refill of their daily medicine).
  * news: they ask about the news or the cricket match. chat: small talk, memories, feelings that are not a request.
    For news and chat, write chat_reply: max 15 words, warm, in the elder's language, ending with ONE short question back.
    Only use this fact for news: "India beat Australia by 6 wickets". Never give medical advice.
  * rename: they want to call the AI by another name ("क्या मैं तुम्हें राजू बुलाऊँ?"). new_name = that name only.
  * language: they ask to switch language. target_language "mr" for Marathi, "hi" for Hindi.
  * helpline: pension, legal trouble, loneliness or feeling low ("मन नहीं लग रहा").
  * louder: they can't hear ("ज़ोर से बोलो").
  * end: nothing more needed ("बस", "कुछ नहीं", "काही नाही", or "no" to "anything else?").
  * out_of_scope: a request the app cannot do. unclear: you cannot tell what they meant.
- confidence: 0..1, how sure you are of the reading. Use below 0.6 if the transcript looks garbled or empty.
Return only JSON."""


@cache
def _client():
    from google import genai

    return genai.Client(api_key=config.GEMINI_API_KEY)


def available():
    return bool(config.GEMINI_API_KEY)


def generate_json(prompt, schema, system=None, max_tokens=1500):
    """Ask Gemini for one `schema` object. Thinking is turned off where the model allows it (it is faster, and
    thinking tokens would otherwise eat into the output limit). Returns a pydantic object; raises on failure."""
    from google.genai import types

    base = dict(response_mime_type="application/json", response_schema=schema, temperature=0.2,
                max_output_tokens=max_tokens)
    if system:
        base["system_instruction"] = system
    try:
        cfg = types.GenerateContentConfig(**base, thinking_config=types.ThinkingConfig(thinking_budget=0))
        response = _client().models.generate_content(model=config.GEMINI_MODEL, contents=prompt, config=cfg)
    except Exception as err:  # some models don't accept a thinking budget of 0
        log.info("retrying without thinking config: %s", err)
        cfg = types.GenerateContentConfig(**base)
        response = _client().models.generate_content(model=config.GEMINI_MODEL, contents=prompt, config=cfg)
    return response.parsed or schema.model_validate_json(response.text)


def read_turn(text, step, expects, lang, question):
    """Return (reading dict, seconds) or (None, seconds) if Gemini is unavailable or fails."""
    if not available():
        return None, 0.0
    prompt = json.dumps(
        {"question_asked": question, "call_step": step, "question_expects": expects, "elder_language": lang,
         "elder_said": text},
        ensure_ascii=False,
    )
    started = time.monotonic()
    try:
        reading = generate_json(prompt, Reading, system=SYSTEM)
        return reading.model_dump(), round(time.monotonic() - started, 2)
    except Exception as err:
        log.warning("Gemini reading failed, falling back to rules: %s", err)
        return None, round(time.monotonic() - started, 2)
