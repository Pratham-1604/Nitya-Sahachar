# Nitya Sahachar

**A daily phone companion for elderly Indians who live alone: one phone number that checks in, keeps them company, gets things done and calls for help, entirely by voice, on any phone.**

Wispr Flow hackathon "India Runs on Voice" · Track: Everyday access

---

## 1. The idea in short

| | |
|---|---|
| **Problem** | Elders who live alone face one problem every day: **nobody notices when something goes wrong.** A missed BP tablet, dizziness, an empty kitchen or a lonely week goes unseen until the next family call |
| **Who** | About 15 crore Indians are over 60, and roughly one in five live alone or only with a spouse (about 3 crore). Many are in small towns on keypad phones, and many have a child in another city |
| **Product** | An AI that **phones the elder every morning** in their language (Hindi, Marathi and more), on any phone. The elder only has to pick up |
| **Why voice** | Answering a ringing phone is the one digital skill every elder has. No app, screen, reading or typing. Assistants like Gemini and Siri wait to be asked; this one **calls first** |
| **Proof it can work** | Naver's CLOVA CareCall (Korea) makes AI check-in calls for over 150 local governments, and a CHI 2023 Best Paper study found it eased loneliness and public health workload |

## 2. Features

**The call**
1. **Daily check-in call**: medicine, meals, sleep, how they feel. One short question at a time.
2. **Built for the ear**: replies under 15 words, at most two choices, every answer repeated back ("मैंने सुना: गोली ले ली। सही है?"). Keypad fallback: press 1 for yes, 2 for no.
3. **Memory**: remembers past conversations and follows up ("कल घुटने में दर्द था, आज कैसा है?").
4. **Companion**: the elder can chat about the news, cricket or old memories, any time.
5. **Call any time**: call directly, or give a missed call for a free callback.
6. **Their own name for it**: "Sahachar" by default; the elder can rename it by asking ("क्या मैं तुम्हें राजू बुलाऊँ?").
7. **Their own language**: Hindi and Marathi first; Sarvam covers more Indian languages. The elder can switch mid-call.

**Getting things done**
8. **Notices before things run out**: counts tablets from daily answers, learns how long atta and milk last, and asks first ("गोलियाँ चार दिन में खत्म होंगी, मँगवा दूँ?").
9. **Errands by voice**: groceries through Swiggy Instamart (cities) or a saved local shop; medicines through a saved chemist. Orders only after a spoken "हाँ".
10. **Reminders**: doctor visits, pension life certificate, bills.

**Safety and family**
11. **Emergency help**: warning words ("चक्कर", "सीने में दर्द", "गिर गया/गई") alert family and a neighbour at once and offer to connect to 112. Two unanswered calls in a row alert family and a neighbour.
12. **Human backup**: pension, legal or emotional help connects to **Elderline 14567**, the government's senior helpline.
13. **Family on WhatsApp**: a three-line daily summary, approvals for bigger orders, and voice notes played to the elder in the next call.

**Rules built in**: says it is an AI and takes consent on the first call; never diagnoses or gives medical advice; never asks for money, OTP or bank details; no order without a confirmed "हाँ"; health details reach family only with consent.

---

## 3. How it works: system overview

```mermaid
flowchart LR
    subgraph Elder["👵 Elder (any phone)"]
        P[Keypad or smartphone]
    end

    subgraph Telephony["Telephony provider<br/>(Exotel / Twilio)"]
        OUT[Outbound call]
        IN[Inbound number<br/>+ missed-call callback]
        STREAM[Live audio stream<br/>WebSocket]
    end

    subgraph Backend["Nitya Sahachar backend (FastAPI, Cloud Run)"]
        SCHED[Scheduler<br/>morning calls, retries]
        CALL[Call manager<br/>state machine]
        VOICE[Voice pipeline<br/>VAD → STT → Claude → TTS]
        GUARD[Action guard<br/>rules in code]
        DB[(Database<br/>profile, stock, memory,<br/>orders, alerts, calls)]
    end

    subgraph AI["AI services"]
        STT[Sarvam saaras<br/>speech to text]
        LLM[Claude<br/>dialogue + JSON]
        TTS[Sarvam bulbul<br/>text to speech]
    end

    subgraph Actions["Connected services"]
        IM[Swiggy Instamart MCP]
        SHOP[Local shop / chemist<br/>via WhatsApp]
        WA[WhatsApp Business API<br/>family summaries + alerts]
        HELP[112 / Elderline 14567<br/>call transfer]
    end

    FAM["👨‍👩‍👧 Family (WhatsApp)"]

    SCHED --> OUT --> P
    P --> IN --> CALL
    P <--> STREAM <--> VOICE
    OUT --> CALL
    CALL <--> VOICE
    VOICE <--> STT
    VOICE <--> LLM
    VOICE <--> TTS
    VOICE --> GUARD
    GUARD --> IM
    GUARD --> SHOP
    GUARD --> WA --> FAM
    GUARD --> HELP
    CALL <--> DB
    GUARD <--> DB
    FAM -- approvals, voice notes --> WA --> DB
```

**Key design choice:** Claude decides *what to say* and *what the elder wants*. **Code decides what actually happens.** Every real-world action (placing an order, sending an alert, transferring a call) goes through the action guard, which checks the rules (confirmed "हाँ", amount limits, consent) before acting.

---

## 4. The call flow

```mermaid
flowchart TD
    START([Scheduler: morning call]) --> RING{Elder answers?}
    RING -- No --> RETRY[Retry later that morning]
    RETRY --> RING2{Answers?}
    RING2 -- No --> MISS[Count unanswered]
    MISS --> TWO{2 in a row?}
    TWO -- Yes --> ALERTNA[Alert family + neighbour]
    TWO -- No --> ENDX([Try tomorrow])
    RING2 -- Yes --> CONSENT
    RING -- Yes --> CONSENT{First call?}

    CONSENT -- Yes --> S1["STEP 1: 'मैं सहचर, एक AI साथी।<br/>रोज़ सुबह हाल-चाल पूछूँ?'"]
    S1 -- No --> STOP([End politely, no future calls,<br/>family sees 'Consent declined'])
    S1 -- Yes --> S2
    CONSENT -- No --> GREET["'नमस्ते कमला जी, मैं {name}।'<br/>+ approval results"] --> S2

    S2["STEP 2: 'सुबह की BP की गोली ली?'"] -- "हाँ" --> RB2["Read-back: 'गोली ले ली। सही है?'"]
    RB2 -- Yes --> DEC[Stock −1, once per day]
    S2 -- "नहीं" --> MISSED["'अभी ले लीजिए।'<br/>mark missed in summary"]
    DEC --> S3
    MISSED --> S3

    S3["STEP 3: memory follow-up<br/>'कल घुटने में दर्द था, आज कैसा है?'"] --> S4{Stock ≤ 4 days?}
    S4 -- Yes --> REFILL["STEP 4: 'गोलियाँ {days} दिन में खत्म होंगी।<br/>मँगवा दूँ?'"]
    REFILL --> S5
    S4 -- No --> S5

    S5["STEP 5: 'और कुछ?'"] --> INTENT{What did they say?}
    INTENT -- order --> ORD[Read back items, price, cash<br/>→ order or family approval]
    INTENT -- news / chat --> NEWS[Short answer + a question back]
    INTENT -- rename --> REN[Validate name → read back → save]
    INTENT -- language --> LANG[Read back → switch language]
    INTENT -- pension / legal / lonely --> ELD[Offer Elderline 14567 → transfer]
    INTENT -- other --> OOS["'यह अभी नहीं हो पाएगा।<br/>बेटे को बता दूँ?'"]
    ORD --> S5
    NEWS --> S5
    REN --> S5
    LANG --> S5
    OOS --> S5
    INTENT -- "ना / बस / कुछ नहीं" --> S6

    S6["STEP 6: 'कल सुबह फिर बात होगी।'"] --> SUM[Post WhatsApp summary to family]

    RED{{"Any step: red-flag phrase<br/>चक्कर / सीने में दर्द / गिर गया"}} --> EMG["'आप बैठ जाइए। अमित और सुनीता को<br/>खबर भेज दी। 112 से जोड़ूँ?'"]
    EMG --> ALERT[Urgent alert to family + neighbour]
    EMG -- Yes --> T112[Transfer to 112]
    EMG -- No --> RESUME[Resume current step]
```

---

## 5. One conversational turn, step by step

```mermaid
sequenceDiagram
    participant E as Elder
    participant T as Telephony stream
    participant V as VAD
    participant S as Sarvam STT
    participant R as Red-flag check (code)
    participant C as Claude
    participant G as Action guard (code)
    participant B as Sarvam TTS

    E->>T: speaks ("दूध और ब्रेड खत्म हो गए")
    T->>V: audio frames
    V->>V: wait for 1.8 s silence (end of turn)
    V->>S: audio clip
    S-->>R: transcript (original language)
    R->>R: match warning words list (Hindi, Marathi, variants)
    R->>C: transcript + call state + memory + red-flag hint
    C-->>G: JSON {intent, slots, reply, reply_language, confidence, action}
    G->>G: check confidence bands, read-back rule, limits, consent
    G->>B: reply text ("अमूल दूध दो पैकेट और ब्रेड, ₹112, कैश पर। मँगवा दूँ?")
    B-->>T: audio (streamed)
    T-->>E: plays reply
    Note over E,T: If the elder talks over the reply, playback stops (barge-in)
```

**Two safety layers for warnings:** a fixed keyword list in code catches known warning words even if Claude misses them, and Claude catches the ones the list doesn't know. Either one triggers the emergency path.

---

## 6. When things go wrong

| Situation | What happens |
|---|---|
| Confidence below 0.6, empty transcript or clipped audio | "आवाज़ साफ़ नहीं आई, एक बार फिर बोलिए?" |
| Confidence 0.6 to below 0.7 | Two-choice question: "दूध मँगाना है या दवाई?" |
| Confidence 0.7 or more | Act, after any required read-back |
| Two failures on a yes/no question | Keypad: "हाँ के लिए 1, ना के लिए 2 दबाइए।" |
| Two failures on an open question | Skip it, log "no answer" |
| 7 s of silence | Repeat once, slower (pace 0.75), then keypad, then "बाद में फिर फ़ोन आएगा।" |
| Accents and dialects | Yes/no judged by meaning: हाँ, हां, हा, हो, होय, हम्म, जी, yes / ना, नहीं, नको, no |
| Mixed languages | Hinglish and Marathi-Hindi accepted; reply in the elder's main language |
| Possible warning heard unclearly | Confirm ("क्या चक्कर आ रहा है? हाँ या ना?"); unclear or silent → alert anyway |
| "ज़ोर से बोलो" | Louder, pace 0.75 for the rest of the call |
| Confident mishearing (the hardest case) | Weekly human review of every flagged call plus a random 10% of others |

---

## 7. Data model

```mermaid
erDiagram
    ELDER ||--o{ CONTACT : has
    ELDER ||--o{ MEDICINE : takes
    ELDER ||--o{ MEMORY_NOTE : remembers
    ELDER ||--o{ CALL : receives
    ELDER ||--o{ ORDER : places
    ELDER ||--o{ ALERT : triggers
    ORDER }o--|| SHOP : "sent to"
    CALL ||--o{ TURN : contains

    ELDER {
        string name
        string phone
        string languages
        string agent_name
        string consent_status
        time call_time
        int no_answer_count
    }
    CONTACT {
        string name
        string relation
        string phone
        bool emergency
    }
    MEDICINE {
        string name
        int dose_per_day
        int tablets_left
        date last_decrement
    }
    MEMORY_NOTE {
        date day
        string summary
    }
    ORDER {
        string items
        int amount
        string status
        string channel
    }
    ALERT {
        string level
        string reason
        bool resolved
    }
    CALL {
        datetime started
        string outcome
        string summary
    }
    TURN {
        string transcript
        float confidence
        string intent
        string reply
    }
```

**Memory:** after each call, Claude writes a short English summary (health, mood, events, preferences). The next call loads the latest summaries, so memory works even if the elder switches language.

---

## 8. Tech stack

| Layer | Choice | Notes |
|---|---|---|
| Phone calls | **Exotel** (India) or **Twilio** | Outbound calls, inbound number, missed-call callback, live audio stream over WebSocket, call transfer to 112 / 14567. Phone audio is 8 kHz |
| Turn-taking | Server-side voice activity detection | End of turn after 1.8 s silence (older speakers pause more); barge-in stops playback |
| Speech to text | **Sarvam saaras** (v3) | Indian languages, code-mixed speech. Use transcribe mode (keep the original language) |
| Dialogue | **Claude** (`claude-opus-5-5`, low effort) | Returns strict JSON. System prompt + elder profile cached between turns |
| Text to speech | **Sarvam bulbul** (v3) | One fixed voice per elder (male or female, family's choice), pace 0.85 |
| Backend | **FastAPI** (Python, uv) on **Cloud Run**, asia-south1 | Reused from VisitCoach |
| Database | Postgres (or Firestore) | Profile, stock, memory, orders, alerts, call logs |
| Scheduler | Cloud Scheduler / cron | Morning calls, retries, refill checks |
| Groceries | **Swiggy Instamart MCP** | Our code, not Claude, calls checkout, and only after a confirmed "हाँ". Builder access is invite-only |
| Family channel | **WhatsApp Business API** | Summaries, alerts, Approve/Decline, voice notes |
| News | Fixed headlines (prototype) → news feed or web search (later) | |
| Family dashboard | React + Vite | Optional; WhatsApp is the main family surface |

**Reused from VisitCoach:** Sarvam speech in Hindi and Marathi, the single `services/llm.py` Claude wrapper with structured output, FastAPI + React structure, Cloud Run deployment, API keys kept server-side.

---

## 9. Hackathon prototype vs. real product

| | Prototype (demo) | Real product |
|---|---|---|
| Phone call | Simulated in the browser (keypad-phone screen, mic) | Real calls through Exotel / Twilio |
| Family | "Family WhatsApp" panel on the same page | WhatsApp Business API |
| Orders | Seeded catalogue; Instamart test environment if access is granted | Instamart MCP + local shops |
| 112 / Elderline | Banner "Calling 112 (simulated)" | Real call transfer |
| Data | Local JSON file | Database |
| Demo controls | Buttons: Start morning call, Elder calls in, Simulate no answer, Next day | Scheduler |

The Activity 2 prompt is the full build spec for the prototype.

### Build order

```mermaid
flowchart LR
    A[1. Voice loop in browser<br/>mic → Sarvam STT → Claude → TTS] --> B[2. Call state machine<br/>STEPs 1–6]
    B --> C[3. Fallbacks<br/>confidence bands, keypad, silence]
    C --> D[4. Memory + stock<br/>Next day button]
    D --> E[5. Orders + family panel<br/>approvals, summary]
    E --> F[6. Emergency path<br/>red flags, alerts]
    F --> G[7. Marathi switch<br/>+ rename]
    G --> H[8. Stretch: real phone call<br/>via Exotel / Twilio]
```

---

## 10. Before launch (not needed for the demo)

- **TRAI rules:** calls placed by software are automated calls and need explicit consent and a registered telecom setup. Disclose that it is an AI on every first call.
- **Spam labelling:** call from one fixed number, have the family save it as "Sahachar", and register for a verified caller name.
- **Data protection (DPDP Act):** consent from the elder at enrolment; health details shared with family only with consent; keep transcripts short-lived and store summaries.
- **Not a medical device:** no diagnosis or advice; it notices, asks and connects.

## 11. Open questions and things to verify

- [ ] Does Sarvam saaras v3 have a "transcribe" mode that keeps the original language? Check the current docs.
- [ ] How well do Sarvam STT and TTS work on **8 kHz phone audio** with older voices? Test early with real recordings.
- [ ] Claude latency with low effort: is the full turn under about 2.5 s from end of speech to first audio?
- [ ] Swiggy Instamart MCP builder access (invite-only); does the test environment cover our demo?
- [ ] Does the hackathon give Wispr Flow API access? Otherwise Wispr Flow is used only to build (dictating code, prompts and Hindi/Marathi scripts).
- [ ] Elderline 14567: which states is it live in, and can calls be transferred to it?
- [ ] Pilot city: Jalna is used in the impact answer; the Activity 2 seed data says Nashik. Make them match.

## 12. Sources

- [LASI Wave 1 (IIPS)](https://www.iipsindia.ac.in/sites/default/files/other_files/LASI_W1_Elderly_India.pdf): older adults living alone
- [Older adults living alone or with a spouse (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8046240)
- [Meta-analysis: non-adherence to BP medicines in India (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10351531/)
- [LASI-based study: difficulty with daily tasks among over-60s (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10502995)
- [CLOVA CareCall adopted by 150+ local governments (Asiae, Dec 2025)](https://www.asiae.co.kr/en/article/2025120516160790864)
- [CHI 2023 paper on CLOVA CareCall](https://www.csee.umbc.edu/courses/graduate/691/spring24/pdf/3544548.3581503.pdf)
- [CHI 2024 follow-up on long-term memory](https://arxiv.org/html/2402.11353v1)
- [Elderline 14567 (Vikaspedia)](https://en.vikaspedia.in/viewcontent/social-welfare/senior-citizens-welfare/national-helpline-for-senior-citizens-elderline-14567?lgn=en)
- [Swiggy Instamart MCP docs](https://mcp.swiggy.com/builders/docs/)
- [Sarvam models](https://docs.sarvam.ai/api/getting-started/models)
- [Google scam detection in India: Pixel-only, English-only (TechCrunch)](https://techcrunch.com/2025/11/20/google-steps-up-ai-scam-protection-in-india-but-gaps-remain)
- [TRAI rules for software-placed calls (CXOToday)](https://cxotoday.com/corner-office/ending-the-telephony-grey-zone-navigating-trais-a2p-mandates-for-ai-voice-infrastructure/)
