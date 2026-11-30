"""Rule-based understanding. Always on.

It is the whole understanding layer when no Gemini key is set, and a safety net when one is:
warning words are matched here in code, so an alert never depends on the language model alone.
"""

import re

from app.catalog import ITEMS

YES_WORDS = {
    "हाँ", "हां", "हा", "हो", "होय", "हम्म", "हम", "जी", "yes", "haan", "han", "ha", "ho", "hoy",
    "ok", "okay", "ओके", "बरोबर", "सही", "हांजी", "हाँजी", "ठीक", "theek", "हो ना", "जरूर", "बिल्कुल",
}
YES_PHRASES = ["ले ली", "ले लिया", "खा ली", "घेतली", "घेतले", "घेतलं", "हाँ जी", "जी हाँ", "हो घेतली", "ठीक है", "मँगवा दो", "मागवा"]
NO_WORDS = {"ना", "नहीं", "नही", "नको", "नाही", "नाय", "no", "nahi", "nahin", "na", "nako", "nahi."}
NO_PHRASES = ["नहीं ली", "नही ली", "भूल गई", "भूल गया", "विसरले", "विसरलो", "नाही घेतली", "मत मँगा", "रहने दो", "राहू दे"]

RED_FLAG_PHRASES = [
    "चक्कर", "chakkar", "सीने में दर्द", "छाती में दर्द", "छातीत दुख", "chest pain", "गिर गई", "गिर गया",
    "गिर पड़", "पडलो", "पडले", "पडली", "साँस नहीं", "सांस नहीं", "साँस फूल", "सांस फूल", "श्वास घ्यायला",
    "धाप लाग", "बेहोश", "dizzy", "can't breathe", "fell down",
]
MILD_HEALTH_WORDS = ["तबीयत", "ठीक नहीं", "बरं नाही", "बरी नाही", "दर्द", "दुखत", "कमजोरी", "थकान", "थकवा", "बुखार", "ताप"]

END_WORDS = {"बस", "बस्स", "bas", "nothing", "नहीं", "ना", "नाही", "no", "नको"}
END_PHRASES = ["कुछ नहीं", "कुछ नही", "काही नाही", "बाकी कुछ नहीं", "बस इतना", "इतकंच"]

NEWS_WORDS = ["मैच", "मॅच", "match", "खबर", "ख़बर", "न्यूज़", "न्यूज", "news", "बातमी", "क्रिकेट", "cricket", "स्कोर"]
HELPLINE_WORDS = [
    "पेंशन", "पेन्शन", "pension", "कानूनी", "वकील", "legal", "मन नहीं लग", "अकेला", "अकेली", "अकेलापन",
    "एकटं", "एकटी", "एकटा", "करमत नाही", "उदास", "lonely",
]
LOUDER_WORDS = ["ज़ोर से", "जोर से", "मोठ्याने", "louder", "सुनाई नहीं", "ऐकू येत नाही", "धीरे बोल", "हळू बोल"]
MARATHI_SWITCH = ["मराठी", "marathi", "मराठीत"]
HINDI_SWITCH = ["हिंदी", "hindi", "हिन्दी"]
RENAME_PATTERNS = [
    r"तुम्हें\s+(\S+)\s+बुला",
    r"तुम्हारा\s+नाम\s+(\S+)",
    r"तुला\s+(\S+)\s+म्हण",
    r"तुझं\s+नाव\s+(\S+)",
    r"call you\s+(\S+)",
    r"name (?:you|is)\s+(\S+)",
]

BLOCKED_NAMES = {
    "अमित", "amit", "सुनीता", "sunita", "कौशल्या", "kaushalya", "doctor", "डॉक्टर", "डाक्टर", "police", "पुलिस", "पोलीस",
    "bank", "बैंक", "बँक", "sarkar", "सरकार", "cbi", "सीबीआई", "judge", "जज", "पागल", "गधा", "बेवकूफ", "मूर्ख",
}

PUNCT = re.compile(r"[।.,!?\"'()\[\]{}:;…–-]+")


def normalise(text):
    return PUNCT.sub(" ", (text or "").lower()).strip()


def tokens(text):
    return normalise(text).split()


def _has_phrase(text, phrases):
    t = normalise(text)
    return any(p.lower() in t for p in phrases)


def yes_no(text):
    """'yes', 'no' or None. No-phrases win over yes-words ("नहीं ली" contains "ली")."""
    if _has_phrase(text, NO_PHRASES):
        return "no"
    toks = set(tokens(text))
    if toks & NO_WORDS:
        return "no"
    if _has_phrase(text, YES_PHRASES) or toks & YES_WORDS:
        return "yes"
    return None


def red_flag(text):
    """The warning phrase found in `text`, or None."""
    t = normalise(text)
    for phrase in RED_FLAG_PHRASES:
        if phrase.lower() in t:
            return phrase
    return None


def mild_health(text):
    return _has_phrase(text, MILD_HEALTH_WORDS)


def items(text):
    """Catalogue items mentioned in `text`, e.g. ['milk', 'bread']."""
    t = normalise(text)
    return [key for key, item in ITEMS.items() if any(w.lower() in t for w in item["words"])]


def rename_target(text):
    for pattern in RENAME_PATTERNS:
        match = re.search(pattern, text or "", flags=re.IGNORECASE)
        if match:
            return PUNCT.sub("", match.group(1)).strip()
    return None


def name_allowed(name, contact_names):
    """A new name for the AI must be a short, respectful first name that isn't a family contact or a title."""
    if not name or len(name) < 2 or len(name) > 15 or any(ch.isdigit() for ch in name):
        return False
    lowered = name.lower()
    if lowered in BLOCKED_NAMES or lowered in {c.lower() for c in contact_names}:
        return False
    return True


def interpret(text, step):
    """Rule-based reading of one elder turn. Returns the same shape as the Gemini reading."""
    result = {
        "intent": "unclear",
        "yes_no": yes_no(text),
        "items": items(text),
        "new_name": rename_target(text),
        "target_language": None,
        "symptom": red_flag(text),
        "chat_reply": None,
        "health_note_en": None,
        "health_note_hi": None,
        "health_note_mr": None,
        "confidence": 0.0,
    }
    if not normalise(text):
        return result

    if result["symptom"]:
        result.update(intent="emergency", confidence=0.9)
        return result
    if _has_phrase(text, LOUDER_WORDS):
        result.update(intent="louder", confidence=0.9)
        return result

    if step in ("open",):
        if result["new_name"] or _has_phrase(text, ["बुलाऊँ", "बुलाऊं", "नाम रख", "नाव ठेव", "म्हणू"]):
            result.update(intent="rename", confidence=0.85 if result["new_name"] else 0.65)
        elif _has_phrase(text, MARATHI_SWITCH):
            result.update(intent="language", target_language="mr", confidence=0.9)
        elif _has_phrase(text, HINDI_SWITCH):
            result.update(intent="language", target_language="hi", confidence=0.9)
        elif result["items"]:
            result.update(intent="order", confidence=0.85)
        elif _has_phrase(text, NEWS_WORDS):
            result.update(intent="news", confidence=0.85)
        elif _has_phrase(text, HELPLINE_WORDS):
            result.update(intent="helpline", confidence=0.85)
        elif _has_phrase(text, END_PHRASES) or set(tokens(text)) & END_WORDS:
            result.update(intent="end", confidence=0.85)
        else:
            result.update(intent="out_of_scope", confidence=0.75)
        return result

    if step == "memory":
        result.update(intent="health", confidence=0.8, health_note_en=text.strip()[:120])
        return result

    # Yes/no steps
    if result["yes_no"]:
        result.update(intent="yes_no", confidence=0.9)
    elif mild_health(text):
        result.update(intent="health", confidence=0.65)
    else:
        result.update(intent="unclear", confidence=0.4)
    return result
