"""Every line Sahachar speaks, in Hindi and Marathi.

Rules for these lines: one question at a time, short, at most two choices, and no gendered verb
forms for the AI itself (so the same line works with a male or female voice).
"""

LINES = {
    "consent": {
        "hi": "नमस्ते {name} जी, मैं {agent}, एक AI साथी। रोज़ सुबह हाल-चाल पूछूँ?",
        "mr": "नमस्कार {name} जी, मी {agent}, एक AI साथी. रोज सकाळी विचारपूस करू का?",
    },
    "consent_declined": {
        "hi": "ठीक है, नमस्ते। ध्यान रखिए।",
        "mr": "ठीक आहे, नमस्कार. काळजी घ्या.",
    },
    "greet": {
        "hi": "नमस्ते {name} जी, मैं {agent}।",
        "mr": "नमस्कार {name} जी, मी {agent}.",
    },
    "greet_inbound": {
        "hi": "नमस्ते {name} जी, बोलिए?",
        "mr": "नमस्कार {name} जी, बोला?",
    },
    "approval_yes": {
        "hi": "{family} ने हाँ कहा, सामान आज आएगा।",
        "mr": "{family}ने होकार दिला, सामान आज येईल.",
    },
    "approval_no": {
        "hi": "{family} ने मना किया।",
        "mr": "{family}ने नकार दिला.",
    },
    # The morning medicine question names what the tablet is for (see med_question_key below).
    "med_question": {
        "hi": "सुबह की BP की गोली ली?",
        "mr": "सकाळची BP ची गोळी घेतली का?",
    },
    "med_question_sugar": {
        "hi": "सुबह की शुगर की गोली ली?",
        "mr": "सकाळची शुगरची गोळी घेतली का?",
    },
    "med_question_heart": {
        "hi": "सुबह की दिल की गोली ली?",
        "mr": "सकाळची हृदयाची गोळी घेतली का?",
    },
    "med_question_any": {
        "hi": "सुबह की दवाई ली?",
        "mr": "सकाळचं औषध घेतलं का?",
    },
    "med_readback": {
        "hi": "मैंने सुना: गोली ले ली। सही है?",
        "mr": "मी ऐकलं: गोळी घेतली. बरोबर?",
    },
    "med_missed": {
        "hi": "अभी ले लीजिए।",
        "mr": "आता घेऊन टाका.",
    },
    "memory_question": {
        "hi": "कल {memory}, आज कैसा है?",
        "mr": "काल {memory}, आज कसं वाटतंय?",
    },
    "memory_question_generic": {
        "hi": "आज तबीयत कैसी है?",
        "mr": "आज तब्येत कशी आहे?",
    },
    "memory_ack": {
        "hi": "अच्छा, ध्यान रखिए।",
        "mr": "बरं, काळजी घ्या.",
    },
    "refill_question": {
        "hi": "गोलियाँ {days} दिन में खत्म होंगी। शर्मा मेडिकल से मँगवा दूँ?",
        "mr": "गोळ्या {days} दिवसांत संपतील. शर्मा मेडिकलमधून मागवू का?",
    },
    "refill_done": {
        "hi": "ठीक है, दवाई मँगवा दी।",
        "mr": "ठीक आहे, औषध मागवलं.",
    },
    "anything_else": {
        "hi": "और कुछ?",
        "mr": "आणखी काही?",
    },
    "order_readback": {
        "hi": "{items}, ₹{total}, कैश पर। मँगवा दूँ?",
        "mr": "{items}, ₹{total}, कॅश. मागवू का?",
    },
    "order_placed": {
        "hi": "ठीक है, ऑर्डर हो गया।",
        "mr": "ठीक आहे, ऑर्डर झाली.",
    },
    "order_needs_approval": {
        "hi": "{family} से पूछकर बताया जाएगा।",
        "mr": "{family}ला विचारून सांगितलं जाईल.",
    },
    "news": {
        "hi": "भारत ने ऑस्ट्रेलिया को 6 विकेट से हराया। आपने देखा?",
        "mr": "भारताने ऑस्ट्रेलियाला 6 विकेटने हरवलं. तुम्ही पाहिलं का?",
    },
    "rename_readback": {
        "hi": "{new} नाम रखूँ? सही है?",
        "mr": "{new} नाव ठेवू का? बरोबर?",
    },
    "rename_done": {
        "hi": "ठीक है, अब से मैं {new}।",
        "mr": "ठीक आहे, आतापासून मी {new}.",
    },
    "rename_rejected": {
        "hi": "यह नाम नहीं रखा जा सकता। कोई और नाम?",
        "mr": "हे नाव ठेवता येणार नाही. दुसरं नाव?",
    },
    "language_readback_mr": {
        "hi": "मराठीत बोलू का?",
        "mr": "मराठीत बोलू का?",
    },
    "language_readback_hi": {
        "hi": "हिंदी में बात करूँ?",
        "mr": "हिंदी में बात करूँ?",
    },
    "elderline_offer": {
        "hi": "Elderline 14567 से जोड़ूँ?",
        "mr": "Elderline 14567 ला जोडू का?",
    },
    "elderline_transfer": {
        "hi": "Elderline से जोड़ा जा रहा है।",
        "mr": "Elderline ला जोडलं जात आहे.",
    },
    "out_of_scope": {
        "hi": "यह अभी नहीं हो पाएगा। {family} को बता दूँ?",
        "mr": "हे आत्ता होणार नाही. {family}ला सांगू का?",
    },
    "family_told": {
        "hi": "ठीक है, {family} को बता दिया।",
        "mr": "ठीक आहे, {family}ला कळवलं.",
    },
    "goodbye": {
        "hi": "ठीक है, कल सुबह फिर बात होगी। ध्यान रखिए।",
        "mr": "ठीक आहे, उद्या सकाळी पुन्हा बोलू. काळजी घ्या.",
    },
    "emergency": {
        "hi": "आप बैठ जाइए। {family} और {neighbour} को खबर भेज दी। 112 से जोड़ूँ?",
        "mr": "तुम्ही बसून घ्या. {family} आणि {neighbour} यांना कळवलं आहे. 112 ला जोडू का?",
    },
    "emergency_family_only": {
        "hi": "आप बैठ जाइए। {family} को खबर भेज दी। 112 से जोड़ूँ?",
        "mr": "तुम्ही बसून घ्या. {family}ला कळवलं आहे. 112 ला जोडू का?",
    },
    "calling_112": {
        "hi": "112 से जोड़ा जा रहा है।",
        "mr": "112 ला जोडलं जात आहे.",
    },
    "resume": {
        "hi": "ठीक है, मैं यहीं हूँ।",
        "mr": "ठीक आहे, मी इथेच आहे.",
    },
    "unclear": {
        "hi": "आवाज़ साफ़ नहीं आई, एक बार फिर बोलिए?",
        "mr": "आवाज स्पष्ट आला नाही, पुन्हा सांगाल का?",
    },
    "clarify_yesno": {
        "hi": "हाँ या ना?",
        "mr": "हो की नाही?",
    },
    "clarify_open": {
        "hi": "दूध मँगाना है या दवाई?",
        "mr": "दूध मागवायचं की औषध?",
    },
    "keypad": {
        "hi": "हाँ के लिए 1, ना के लिए 2 दबाइए।",
        "mr": "होसाठी 1, नाहीसाठी 2 दाबा.",
    },
    "call_later": {
        "hi": "बाद में फिर फ़ोन आएगा।",
        "mr": "नंतर पुन्हा फोन येईल.",
    },
    "redflag_confirm": {
        "hi": "क्या तबीयत ठीक नहीं लग रही? हाँ या ना?",
        "mr": "तब्येत बरी नाही का? हो की नाही?",
    },
    "louder": {
        "hi": "ठीक है, अब धीरे और ज़ोर से बात होगी।",
        "mr": "ठीक आहे, आता हळू आणि मोठ्याने बोललं जाईल.",
    },
}

NUMBER_WORDS = {
    "hi": {1: "एक", 2: "दो", 3: "तीन", 4: "चार", 5: "पाँच"},
    "mr": {1: "एक", 2: "दोन", 3: "तीन", 4: "चार", 5: "पाच"},
}


def line(key, lang, **values):
    """The line `key` in `lang` ('hi' or 'mr'), with {placeholders} filled in."""
    variants = LINES[key]
    template = variants.get(lang) or variants["hi"]
    return template.format(**values)


# What the medicine is for, as a family or a care worker types it, -> which morning question to ask.
_CONDITION_WORDS = {
    "med_question": ("bp", "b.p", "pressure", "hypertension", "बीपी", "रक्तदाब", "ब्लड प्रेशर"),
    "med_question_sugar": ("diabet", "sugar", "शुगर", "मधुमेह", "डायबिटीज"),
    "med_question_heart": ("heart", "cardiac", "दिल", "हृदय", "हार्ट"),
}


def med_question_key(condition):
    """The line key for the morning medicine question: BP, sugar, heart, or a plain "your medicine"."""
    text = (condition or "").strip().lower()
    for key, words in _CONDITION_WORDS.items():
        if any(w in text for w in words):
            return key
    return "med_question_any"


def number_word(n, lang):
    return NUMBER_WORDS.get(lang, NUMBER_WORDS["hi"]).get(n, str(n))
