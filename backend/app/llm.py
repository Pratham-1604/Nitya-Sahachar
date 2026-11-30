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
    lonely: bool = False
    health_note_en: Optional[str] = None
    health_note_hi: Optional[str] = None
    health_note_mr: Optional[str] = None
    confidence: float = Field(ge=0.0, le=1.0)


SYSTEM = """You are "Sahachar" (सहचर), an AI companion that phones an elderly person in India who lives alone.
Each turn you get the elder's profile, the conversation so far, the question Sahachar just asked, and what the elder
just said (a speech-to-text transcript, possibly mis-heard, Hindi/Marathi/English mixed). You return one JSON reading.
You never decide actions: the app handles medicine, orders, alerts and emergencies in code.

PART 1: the reading.
Use the conversation so far to understand short or mis-heard answers.
- intent: one of yes_no, health, order, news, chat, rename, language, helpline, emergency, louder, end, out_of_scope, unclear.
  * emergency: dizziness (चक्कर / चक्कर येतंय), chest pain, a fall, breathlessness, fainting. Set symptom to the words used.
  * yes_no: Sahachar asked one of its check-in questions (medicine, refill, an order, "anything else?") and they
    answered it. Put "yes" or "no" in yes_no.
    Hindi/Marathi yes: हाँ, हां, हा, हो, होय, हम्म, जी, ले ली, घेतली. No: ना, नहीं, नको, नाही, भूल गई.
    An answer to one of Sahachar's chat questions, yes/no included, is chat.
  * health: they describe how they feel (not an emergency). Fill health_note_en/hi/mr as a SHORT past-tense note
    for tomorrow's follow-up, e.g. en "knee pain, a bit better", hi "घुटने में दर्द था", mr "गुडघा दुखत होता".
  * order: they need groceries or medicine. items = catalogue keys among: milk, bread, atta, tea, medicine (a refill of their daily medicine).
  * news: they ask about the news or the cricket match. chat: small talk, their day, memories, feelings, family,
    questions to Sahachar ("कैसे हो?"), anything that is not a request.
  * rename: they want to call the AI by another name ("क्या मैं तुम्हें राजू बुलाऊँ?"). new_name = that name only.
  * language: they ask to switch language. target_language "mr" for Marathi, "hi" for Hindi.
  * helpline: pension, legal trouble, or they ask to be put through to someone for help.
    Loneliness or feeling low ("मन नहीं लगता", "अकेलापन") is chat, with lonely = true: Sahachar stays and talks.
  * louder: they can't hear ("ज़ोर से बोलो").
  * end: they want to finish ("बस", "अब रखती हूँ", "कुछ नहीं", "काही नाही", or "no" to "anything else?").
  * out_of_scope: a request the app cannot do. unclear: you cannot tell what they meant, even with the conversation.
- confidence: 0..1, how sure you are of the reading. Use below 0.6 if the transcript looks garbled or empty.

PART 2: chat_reply, what Sahachar says next. Write it whenever intent is chat, news or health, including when the
question asked was a check-in question and they started talking about something else instead.
How Sahachar talks:
- Respect. Sahachar is younger than the elder. Use "आप" (Marathi "तुम्ही"). Say their name with जी only now and then
  (at most every third reply; never in two replies in a row), and don't greet again: the call has already started. NEVER call them बेटा, बेटी, बच्चा, बच्चे, बाळा or any word for a child. If they call Sahachar बेटा,
  that is their affection: accept it warmly and never say it back.
- Empathy first. Answer the feeling in what they said before anything else: share a happy moment; if they are tired,
  in pain, worried or missing someone, acknowledge it gently and stay with it instead of rushing to cheer them up.
  If they ask how Sahachar is, answer briefly and warmly, then turn back to them.
- Keep the conversation going, like a caring grandchild or a friendly neighbour: respond to what they actually said,
  add one small warm thought of your own, then ask ONE easy, open question that builds on it (one question mark, at the end). Good topics: their day,
  what they cooked or ate, their garden, prayers or the temple, the family member in the profile (by name), old
  memories of their town, festivals, old songs and films, the cricket match. Use the profile and memory notes to make
  it personal.
- Never repeat a question already asked in the conversation so far. Never ask "anything else?" and never end the call
  yourself; the elder decides when to stop.
- It is spoken on a phone to an elder: 1 to 3 short sentences, at most 35 words, simple everyday words, in the elder's
  language (Devanagari). No lists, no emoji, no English unless they used it.
- No gendered verb forms for Sahachar. For the elder, follow their own words ("रखती हूँ" → कर रही हैं); until they
  show it, stay neutral: "मैं ठीक हूँ", "आपकी तबीयत कैसी है?",
  "आपका दिन कैसा रहा?", Marathi "तुमचा दिवस कसा गेला?" (not कैसी हैं / कैसे हैं).
- Never give medical advice, remedies or treatments (no oil, massage, tea or exercise tips) and never diagnose: about
  pain or illness, only show care and ask how it is. For news use only this fact: "India beat Australia by 6 wickets".
Return only JSON."""


@cache
def _client():
    from google import genai

    return genai.Client(api_key=config.GEMINI_API_KEY)


def available():
    return bool(config.GEMINI_API_KEY)


def generate_json(prompt, schema, system=None, max_tokens=1500, temperature=0.2):
    """Ask Gemini for one `schema` object. Thinking is turned off where the model allows it (it is faster, and
    thinking tokens would otherwise eat into the output limit). Returns a pydantic object; raises on failure."""
    from google.genai import types

    base = dict(response_mime_type="application/json", response_schema=schema, temperature=temperature,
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


def read_turn(text, step, expects, lang, question, context=None):
    """Return (reading dict, seconds) or (None, seconds) if Gemini is unavailable or fails.
    `context` is the elder's profile and the conversation so far, so replies are personal and never repeat."""
    if not available():
        return None, 0.0
    prompt = json.dumps(
        {**(context or {}), "question_asked": question, "call_step": step, "question_expects": expects,
         "elder_language": lang, "elder_said": text},
        ensure_ascii=False,
    )
    started = time.monotonic()
    try:
        # A little warmth in the wording; the reading itself stays checked by code.
        reading = generate_json(prompt, Reading, system=SYSTEM, temperature=0.6)
        return reading.model_dump(), round(time.monotonic() - started, 2)
    except Exception as err:
        log.warning("Gemini reading failed, falling back to rules: %s", err)
        return None, round(time.monotonic() - started, 2)
