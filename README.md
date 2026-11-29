# Nitya Sahachar 🪔

**A daily phone companion for elderly Indians who live alone.** Every morning an AI agent phones the elder, on any phone (including a keypad phone), in Hindi or Marathi. It checks their medicine and health, remembers yesterday, reorders medicine before it runs out, orders groceries by voice, and alerts family and a neighbour when something sounds wrong. The elder only has to pick up.

**This app is the family's side:** log in to see how your parent is doing. It shows signs to watch over the last two weeks, how things changed from the first week to now, week-by-week trends, every call with its transcript, and the WhatsApp updates. Admins see everyone, check setup, and trigger the morning calls.

Wispr Flow hackathon "India Runs on Voice" · Track: Everyday access · Full idea and design: [docs/idea.md](docs/idea.md)

---

## Run it (one command)

```bash
docker compose up --build
```

Open **http://localhost:3000** and log in with a test account (they are listed on the login screen):

| Who | Email | Password |
|---|---|---|
| Admin: everyone, setup, run calls | `admin@example.com` | `admin1234` |
| Anjali, care volunteer: helps **Kamla and Vasant** | `anjali@example.com` | `demo1234` |
| Kavita and Rahul: **both** help their mother Sushila (day 1) | `kavita@example.com`, `rahul@example.com` | `demo1234` |
| Vikram, Ganesh's son (day 4) | `vikram@example.com` | `demo1234` |
| Ayesha, Fatima's daughter (day 14) | `ayesha@example.com` | `demo1234` |
| Sanjay, Prakash's son (day 30) | `sanjay@example.com` | `demo1234` |
| Neha, Vasant's daughter (day 45) | `neha@example.com` | `demo1234` |
| Rohan, Shanta's grandson (day 60) | `rohan@example.com` | `demo1234` |
| Amit, Kamla's son (day 90) | `amit@example.com` | `demo1234` |
| Priya, Ramesh's daughter (day 90) | `priya@example.com` | `demo1234` |

**Registration works in steps and can be done by voice:**
1. **Create an account:** name, email and password only.
2. **Who will Sahachar call?** Press the mic and describe them in Hindi, Marathi or English, for example "My mother Kamla Patil, 72, lives in Jalna, speaks Hindi, takes Telma 40 for BP once a day". Sarvam transcribes it and Gemini fills in the form; check it, then save. Only name, relation and language are required.
3. **Details on a need basis:** the elder's page asks for what's missing and says why, for example a neighbour (needed before Sahachar can alert someone nearby) or the medicine (needed for the daily check and refills). Each card can be filled by voice too.

**Elders and helpers are many-to-many:** one elder can have several helpers, and one helper can look after several elders. Add a helper by email from the elder's page. If they don't have an account yet, they're connected as soon as they sign up with that email.

**No keys are needed.** Docker runs MongoDB alongside the app. On first start, the app seeds 4 elders with 89 days of call history, so today is day 90. Each elder has a story:
- **Kamla** takes her medicine more regularly over time.
- **Ramesh** mentions dizziness more in the last three weeks, which shows up as "Act soon".
- **Shanta's** loneliness eases.
- **Vasant** often misses calls and uses the keypad.

As admin, press **Run this morning's calls** to have the agent call everyone. Without Twilio the calls are simulated through the same call flow, and the results appear on each family page.

**Or trigger it from the API:** open **http://localhost:3000/docs** and follow these steps:
1. Run `POST /api/login` with `{"email": "admin@example.com", "password": "admin1234"}`. This sets the login cookie for the page.
2. Run `POST /api/admin/morning-calls` to call everyone, or `POST /api/admin/elders/{id}/call` for one elder (`kamla`, `ramesh`, `shanta` or `vasant`).

**Starting over:** delete the data in MongoDB (for example, drop the `sahachar` database) and refresh the page. The test data is seeded again.

### Optional keys (`.env`)

Copy `.env.example` to `.env`. Every value is optional.

| Key | Turns on |
|---|---|
| `MONGODB_URI` | Your own database, e.g. **MongoDB Atlas (free tier)** for a deployed app. Without it, docker compose's MongoDB is used |
| `SARVAM_API_KEY` | Sarvam listening and speaking in Hindi and Marathi on real calls |
| `GEMINI_API_KEY` (+ `GEMINI_MODEL`) | Gemini understanding of free speech and companion chat. Warning words are still checked in code |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`, `DEMO_ELDER_PHONE`, `PUBLIC_BASE_URL` | **Real phone calls**: "Call phone now" (Kamla) rings `DEMO_ELDER_PHONE`, and the call shows up live in the dashboard |

`PUBLIC_BASE_URL` must be a public https address of this server, so Twilio can reach it (the Cloud Run URL, or a tunnel locally).

---

## How it works

```
Scheduler / admin ──► simulate.py ──► engine.py (one call flow) ◄── Twilio (real phone: play → record → webhook)
                                           │  rules.py   warning words, yes/no, items (always on)
                                           │  llm.py     Gemini reading → JSON (optional)
                                           │  speech.py  Sarvam speech-to-text and text-to-speech (real calls)
                                           ▼
                         MongoDB: elders · calls · messages · orders · users · sessions · care_links
                                           ▲
                         insights.py: day 1 vs 30 vs latest, weekly trends, signs to watch
                                           ▲
                          React dashboard: login → family page / admin people + setup
```

- **One call flow for real and simulated calls.** STEP 1 consent, 2 medicine (with read-back), 3 memory follow-up, 4 refill when 4 or fewer days are left, 5 "और कुछ?" (orders, news, rename, language, Elderline), 6 goodbye and family summary. Warning words interrupt any step.
- **The model reads; code acts.** Gemini only interprets what the elder said. Orders, alerts and transfers happen in code, and only after a confirmed "हाँ".
- **Every call is saved** with its transcript, medicine status, mood, warning signs and outcome. `insights.py` turns that history into what a family wants to know, using plain rules over the last two weeks compared with the two before. It never diagnoses.
- **Login:** email and password (bcrypt), with sessions stored in MongoDB and an http-only cookie. Family members see only their own elder.
- Calls to 112 and Elderline 14567 are simulated in this prototype.

## Develop

```bash
# backend on :3000 (needs MongoDB: docker compose up mongo, or MONGODB_URI)
cd backend && uv sync && uv run uvicorn app.main:app --reload --port 3000
# no MongoDB handy? run on an in-memory database instead (data is lost on stop)
cd backend && PYTHONPATH=. uv run python scripts/dev_memory_db.py
# dashboard on :5173 (proxies /api to :3000)
cd frontend && npm install && npm run dev
# tests (in-memory MongoDB, no keys needed)
cd backend && uv run pytest -q
```

## Project layout

```
backend/app/engine.py     the call flow (steps, fallbacks, emergency, orders, memory, summaries); saves to MongoDB
backend/app/simulate.py   the morning-call agent: real call for the demo phone, simulated calls for everyone else
backend/app/insights.py   history → day 1 vs 30 vs latest, weekly numbers, signs to watch
backend/app/seed.py       test data: 4 elders × 89 days, and the test logins
backend/app/auth.py       email + password login, sessions
backend/app/accounts.py   registration in steps: account, elder (minimum to start), details when needed
backend/app/care.py       elders <-> helpers, many-to-many (care_links), invites by email
backend/app/voice_forms.py  a spoken or typed description -> form fields (Sarvam + Gemini)
backend/app/rules.py      rule-based understanding + warning-word safety net
backend/app/llm.py        Gemini structured reading
backend/app/speech.py     Sarvam speech-to-text and text-to-speech
backend/app/telephony.py  Twilio outbound calls and TwiML
backend/app/texts.py      every spoken line in Hindi and Marathi (gender-neutral for the AI)
backend/app/main.py       API routes, Twilio webhooks, serves the dashboard
frontend/src/components/  Login, Signup, AddElder, VoiceInput, CarePanel, Overview, ElderPage, Charts, CallHistory,
                          FamilyFeed, LiveCall, Setup
docs/idea.md              the idea, research and technical design
```
