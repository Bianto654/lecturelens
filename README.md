# LectureLens — Accessible Real-Time Lecture Captions & AI Study Guides

**STACK 2026 by GDG ITB · Team Info Konsum** (*Ihsan, Dyandra, Vedanta, Sultan*)  
**Selected Case — Case 1: Smarter Campus and Learning**  
> *"How might we help students learn, collaborate, and access campus opportunities more effectively?"*

LectureLens directly addresses **learning materials that are difficult to access** in fast-paced STEM classrooms. A lecturer speaks from a single device while live bilingual captions, automatic KaTeX math rendering, fuzzy technical glossary highlighting, and post-class AI study guides stream straight to every student's phone via a zero-login Direct-Join QR code.

---

## Architecture & Tech Stack

| Layer | Technology | Implementation |
|---|---|---|
| **Frontend & UI** | **Streamlit (`>=1.51.0`) + KaTeX** | `streamlit_app.py`, `frontend/` (Plus Jakarta Sans / Lexend / JetBrains Mono, mobile segmented nav, Full Dark Mode, Focus Mode, live KaTeX components) |
| **Backend & Real-Time Sync** | **FastAPI + WebSockets** | `backend/main.py`, `backend/ws_manager.py` (`/ws/host/{id}`, `/ws/student/{id}`) + standalone embedded fallback (`frontend/local_backend.py`) |
| **Database** | **Supabase PostgreSQL** *(SQLite local fallback)* | `backend/models.py`, `backend/db.py`, `supabase/schema.sql` (courses, sessions, glossaries, transcripts) |
| **Speech-to-Text (STT)** | **Faster-Whisper (`large-v3-turbo`) + Silero VAD** | `backend/services/stt_service.py` (glossary `hotwords` + `initial_prompt`, ONNX Silero VAD) |
| **Math Engine & Refinement** | **Google Gemini Flash API + Rule Parser** | `backend/services/refinement_service.py` + KaTeX rendering in `frontend/components.py` |
| **Study Guide, Quiz & Export** | **Gemini Flash API, `python-docx`, `ReportLab`** | `polish_service.py`, `summary_service.py`, `quiz_service.py`, `export_service.py` (Unicode PDF, DOCX, MD, TXT, SRT, VTT, Anki CSV) |
| **Hosting & Deployment** | **Streamlit Community Cloud + Render** | `render.yaml`, `.streamlit/config.toml`, `.streamlit/secrets.toml.example` |

---

## Demo Access & Local Demonstration Fallback

LectureLens requires **zero student or judge accounts** to test the full core workflow.

### Option A — Reachable Cloud Deployment (Fastest for Judges)
1. Open the live Streamlit deployment URL (e.g., `https://lecturelens.streamlit.app`).
2. **Instant Host Flow:** Click **Launch Quick Demo (Host)** *(or **Create New Session** → load one of the 5 built-in STEM glossary presets → **Start Session & Generate QR**)*.
3. **Live Captioning:** Tap the large microphone button (Chrome/Edge recommended) or press **Send 1 Demo Line** to stream realistic bilingual math utterances live.
4. **Student Flow (Zero Login):** Scan the generated room QR code on any phone — or open **Student View** and paste the room code — to test font scaling (`S–XL`), Full-Page Dark Mode, Focus Mode, Dyslexia Wide Spacing, Tap-to-Copy LaTeX, and Tap-to-Explain Glossary popovers.
5. **Post-Class Study Suite:** Click **End Session** → open **Transcript** to inspect the polished **Study Guide**, **Formulas** cheat sheet, **Self-Check Quiz & Anki CSV**, and lazy **`.docx` / `.pdf` / `.srt` / `.vtt` / `.md`** exports.

### Option B — Reliable Local Demonstration Fallback (Offline / Venue Wi-Fi Backup)
If venue Wi-Fi is congested or disconnected, LectureLens runs 100% locally using SQLite (`./data/lecturelens.db`) and the rule-based math/study-guide fallback:
```powershell
# From the repository root on Windows PowerShell:
.\start.ps1
```
- FastAPI + WebSockets starts on `http://127.0.0.1:8000`
- Streamlit UI starts on `http://localhost:8501`
- To let phones on the same hotspot scan the QR code locally, set `PUBLIC_APP_URL=http://<YOUR_LAN_IP>:8501` and `PUBLIC_BACKEND_WS_URL=ws://<YOUR_LAN_IP>:8000` in `.env`.

---

## Feature Status: Completed Starting Point vs. Final Day Plan

### Completed in Starting Point Prototype
- **Core End-to-End Lecture Flow:** Session creation, 5 bilingual STEM glossary presets, `.csv`/`.txt` glossary upload (deduplicated by `file_id`), instant Direct-Join QR code, Host Live Studio, Student View, and Post-Class Notes.
- **Host Studio & Bilingual Math Engine:** WebSocket PCM16 Faster-Whisper + Silero VAD streaming, browser Web Speech fallback, live mic volume meter (`AnalyserNode`), Screen Wake Lock, session timer, `Space` hotkey toggle, mid-lecture glossary additions, inline caption edit/delete with KaTeX re-parsing, and full audio recording upload (`.mp3`/`.wav`/`.m4a`/`.ogg`/`.webm`/`.flac`).
- **Student Accessibility Suite:** Zero-login QR deep-linking, Full-Page High-Contrast Dark Mode, Focus / Theater Mode, live font scaling (`S–XL`), Dyslexia-friendly Wide Spacing, Screen Wake Lock, Unread Counter badge when scroll is paused, Tap-to-Copy raw LaTeX, and Tap-to-Explain bilingual glossary popovers.
- **Post-Class AI Study Suite & Exports:** Async post-session academic paragraph polishing, transcript-grounded summary with `[#seq]` citations, Auto-Extracted Formula Cheat Sheet tab, Self-Check Quiz & Flip Flashcards with Anki `.csv`, and deferred/cached exports in Unicode `.pdf`, `.docx`, `.txt`, `.md`, `.srt`, and `.vtt`.
- **Hardening & Quality:** Escaped dynamic HTML (`html.escape`), popover delete confirmation, `ALLOW_BULK_DELETE=false` demo protection, compact mobile `st.segmented_control` navigation, full Indonesian/English (`155` keys) parity, and automated `pytest` + `AppTest` verification.

### Planned Substantive Tasks for Final Day Build Session (Intentionally Unfinished at Check-In)
1. **Lecture Slide (`.pdf` / `.pptx`) → Auto-Glossary & Topic Extractor:** Allow lecturers to drop their existing slide deck on the **Create Session** page to automatically extract the lecture topic and technical STEM glossary terms (`pypdf` / `python-pptx` + Gemini Flash with deterministic fallback), cutting pre-class setup to one file drop.
2. **Anonymous Live Student Pace / Clarity Pulse + Personal Bookmarks:** Add one-tap anonymous student clarity signals (`Got It` · `Confused` · `Slow Down`) that aggregate into a calm live Host Studio indicator, plus zero-login `localStorage` caption bookmarking with a *"Bookmarked Only"* filter for exam review.
3. **Transcript-Grounded "Ask This Lecture" Q&A + Offline Resilience Cache:** Add an interactive Q&A box on the **Transcript** page strictly grounded in that session's captions (citing `[#seq]` timestamps to prevent hallucinations), paired with `localStorage` caption caching so student phones stay readable through temporary campus Wi-Fi drops.

---

## Known Limitations & Identification of Simulated / Fallback Functionality

To ensure full transparency during judging and live demonstrations:

| Area | Live Production Behavior | Simulated / Fallback Behavior | Known Limitation |
|---|---|---|---|
| **Speech-to-Text (STT)** | FastAPI backend runs **Faster-Whisper (`large-v3-turbo`) + Silero VAD** over WebSockets with glossary `hotwords` and `initial_prompt`. | In **Standalone Streamlit Cloud mode** (no external FastAPI server), Host mic uses browser **Web Speech API** (Chrome/Edge). Host Studio also provides a **Send 1 Demo Line** simulator using synthetic Calculus utterances for noisy demo venues. | Running `large-v3-turbo` on CPU-only laptops has higher latency than GPU; `WHISPER_MODEL_SIZE=base` or `small` is recommended for CPU-only local demos. Browser Web Speech requires Chrome/Edge and internet access. |
| **Math & Glossary Refinement** | **Google Gemini Flash API** verifies complex spoken math and bilingual jargon when `GEMINI_API_KEY` is configured. | Deterministic **ID/EN rule-based regex math parser + fuzzy Levenshtein glossary matcher** runs automatically with zero API latency when Gemini is unavailable or disabled. | Spoken math parsing covers core calculus/STEM patterns (integrals, derivatives, limits, roots, powers, fractions); highly nested multi-line matrices or custom symbolic notation may still need manual Host inline editing. |
| **Post-Session Polish, Summary & Quiz** | **Google Gemini Flash API** rewrites choppy STT segments into cohesive study paragraphs, grounded summaries, and MCQs/flashcards. | Local deterministic academic editor (`local-academic-editor`) strips oral fillers (`eh`/`um`/`anu`), stitches paragraphs, and builds extractive summaries/quizzes directly from transcript segments. | Local fallback summaries and quizzes are extractive rather than deeply generative when `GEMINI_API_KEY` is not provided. |
| **Database & Real-Time Sync** | **Supabase PostgreSQL** + FastAPI WebSockets (`<1s` push sync). | Local **SQLite (`./data/lecturelens.db`)** when `DATABASE_URL` is blank; **1.5s Streamlit fragment polling** when running in standalone embedded cloud mode without FastAPI. | Embedded Streamlit Cloud mode uses ephemeral container storage if `DATABASE_URL` is unset (sessions reset on container sleep); connect Supabase PostgreSQL for durable cloud storage. |
| **Access Control** | Zero-login room code / QR access optimized for frictionless classroom entry; `ALLOW_BULK_DELETE=false` hides bulk deletion on public demos. | No institutional SSO / lecturer authentication layer in the hackathon prototype. | Any user with a room URL can open the Host route if navigated manually; university SSO / host PIN authentication is planned post-hackathon. |

---

## Final Day Build Session Log & Member Contributions

| Field | Value |
|---|---|
| **Starting Repository Tag / Commit (Check-In)** | `final-day-start` *(record exact commit hash at check-in)* |
| **Final Repository Commit (Cutoff)** | *[Record final commit hash at Build Session cutoff]* |
| **Archived Pre-Final-Day Original Tag** | `original-v1` (`aa18a68`) |

### Final Day Session Changes Summary *(Update at Cutoff)*
- *[Task 1 — Slide (`.pdf`/`.pptx`) Auto-Glossary Extractor: status, files changed, verification]*
- *[Task 2 — Anonymous Live Student Pace Pulse + Personal Bookmarks: status, files changed, verification]*
- *[Task 3 — Transcript-Grounded "Ask This Lecture" Q&A + Offline Resilience Cache: status, files changed, verification]*

### Team Member Contributions — Team Info Konsum *(Fill Roles & Final Day Contributions Before Cutoff)*

| Member | Primary Focus / Role | Pre-Final-Day & Final Day Contributions |
|---|---|---|
| **Ihsan** | *[Role TBD]* | *[Fill specific modules & Final Day tasks owned]* |
| **Dyandra** | *[Role TBD]* | *[Fill specific modules & Final Day tasks owned]* |
| **Vedanta** | *[Role TBD]* | *[Fill specific modules & Final Day tasks owned]* |
| **Sultan** | *[Role TBD]* | *[Fill specific modules & Final Day tasks owned]* |

---

## Project Structure

```text
lecturelens/
├── backend/
│   ├── config.py                     # Pydantic Settings (.env loader)
│   ├── db.py                         # SQLAlchemy engine (Supabase PostgreSQL / local SQLite fallback)
│   ├── main.py                       # FastAPI REST endpoints & WebSockets
│   ├── models.py                     # courses, sessions, glossaries, transcripts
│   ├── schemas.py                    # Pydantic request/response models
│   ├── ws_manager.py                 # Low-latency room WebSocket broadcast & presence manager
│   └── services/
│       ├── stt_service.py            # Faster-Whisper (large-v3-turbo) + Silero VAD + hotwords/initial_prompt
│       ├── refinement_service.py     # Google Gemini Flash API + rule-based ID/EN spoken math & fuzzy glossary
│       ├── polish_service.py         # Post-session async academic transcript polish (Gemini Flash + local fallback)
│       ├── summary_service.py        # Transcript-grounded post-session summary (Gemini Flash)
│       ├── quiz_service.py           # Transcript-grounded self-check quiz, flashcards & glossary definitions
│       └── export_service.py         # .docx (python-docx), Unicode .pdf (ReportLab), .srt, .vtt, .md, .txt
├── frontend/
│   ├── assets/
│   │   └── lecturelens_logo_icon.png # Official LectureLens graduation cap + lens icon
│   ├── api_client.py                 # Typed httpx client for FastAPI backend + automatic cloud fallback
│   ├── local_backend.py              # Standalone embedded backend adapter for zero-cost Streamlit Cloud
│   ├── bidi_mic.py                   # Bidirectional st.components.v2 tactile live mic, volume meter & QR card
│   ├── components.py                 # Live WebSocket + KaTeX Host & Student HTML components
│   ├── presets.py                    # Built-in bilingual STEM course glossary presets
│   └── i18n.py                       # Full Indonesian (default) & English UI labels (155 paired keys)
├── supabase/
│   └── schema.sql                    # PostgreSQL DDL for Supabase SQL Editor
├── tests/
│   └── test_pipeline_and_api.py      # End-to-end pytest suite (math, glossary, WebSockets, polish, docx/pdf)
├── .streamlit/
│   ├── config.toml                   # Streamlit theme & server config
│   └── secrets.toml.example          # Streamlit Community Cloud secrets template
├── glossary_calculus1_integral_tak_tentu.txt  # Sample bilingual Calculus 1 glossary (.txt)
├── start.ps1                         # One-click Windows local launcher (FastAPI :8000 + Streamlit :8501)
├── streamlit_app.py                  # Streamlit Community Cloud entry point
├── render.yaml                       # Render backend deployment blueprint
├── requirements.txt                  # Streamlit Cloud & embedded frontend dependencies
├── requirements-backend.txt          # FastAPI, WebSockets, Faster-Whisper & pytest backend dependencies
└── .env.example                      # Environment variable template
```

---

## Supported Environment & Local Development

- **Supported Environment:** Python `3.11+` (tested on Python `3.14` / Windows 11 and Linux containers), modern Chromium browser (Chrome / Edge) for live Web Speech / Web Audio microphone capture, and any mobile browser (iOS Safari / Android Chrome) for Student View.

### 1. Setup Virtual Environment & Install Packages
```bash
python -m venv .venv
# Windows PowerShell (installs both Streamlit frontend and FastAPI/Faster-Whisper backend packages):
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-backend.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` (never commit `.env` or `.streamlit/secrets.toml`):
- Add **`DATABASE_URL`** from Supabase PostgreSQL *(or leave blank to run immediately with local SQLite `./data/lecturelens.db`)*.
- Add **`GEMINI_API_KEY`** from Google AI Studio for Gemini Flash refinement & summaries.
- Adjust **`WHISPER_MODEL_SIZE`** (`large-v3-turbo` on GPU/server, or `base`/`small` for fast CPU laptops).
- Keep **`ALLOW_BULK_DELETE=false`** on shared or public demos *(set `true` locally if you want the bulk history wipe option visible)*.

### 3. Run Locally (One-Click or Two Terminals)
```powershell
# One-click launcher (starts FastAPI on :8000 and Streamlit on :8501):
.\start.ps1
```
Or run separately:
```bash
# Terminal 1 — FastAPI Backend
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 — Streamlit Frontend
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.port 8501
```
Open **http://localhost:8501**.

### 4. Run Automated Tests
```bash
.\.venv\Scripts\python.exe -m pytest -v
```

---

## Deployment Guide

### 1. Database — Supabase PostgreSQL
1. Create a project at https://supabase.com.
2. Open **SQL Editor** and run `supabase/schema.sql`.
3. Copy the **Connection String (URI)** from **Project Settings → Database** for `DATABASE_URL`.

### 2. Backend — Render
1. Connect this GitHub repository on https://dashboard.render.com via **New → Blueprint** (`render.yaml`).
2. Set `DATABASE_URL` and `GEMINI_API_KEY` in Render Environment Variables.
3. Note your live backend URL (e.g., `https://lecturelens-api.onrender.com`).

### 3. Frontend — Streamlit Community Cloud
1. On https://share.streamlit.io, deploy `streamlit_app.py` from this GitHub repo.
2. Under **App Settings → Secrets**, paste `.streamlit/secrets.toml.example` filled with your Render `https://` and `wss://` URLs *(or leave `BACKEND_URL` unset to run immediately in standalone embedded cloud mode)*.

---

## Disclosure of Third-Party Resources and Material AI Assistance

In accordance with **STACK 2026 (GDG ITB)** Technology and AI Usage guidelines, **Team Info Konsum** (*Ihsan, Dyandra, Vedanta, Sultan*) transparently discloses all third-party libraries, cloud services, and AI tools used in developing **LectureLens**:

| Resource / AI Tool | Usage Category | Specific Role & Team Verification |
|---|---|---|
| **Faster-Whisper (`large-v3-turbo`) & Silero VAD** | In-Product AI Runtime | Real-time voice activity segmentation and bilingual Speech-to-Text boosted by team-curated course glossaries (`backend/services/stt_service.py`). |
| **Google Gemini Flash API** | In-Product AI Runtime | Post-utterance glossary/formula verification, asynchronous post-session academic paragraph polishing (`polish_service.py`), transcript-grounded summarization (`summary_service.py`), and quiz/flashcard generation (`quiz_service.py`). |
| **Streamlit, FastAPI, Supabase, KaTeX, `python-docx`, `ReportLab`** | Open-Source Libraries & Cloud Services | Web interface, WebSocket broadcasting, relational database, math rendering, and `.docx`/Unicode `.pdf`/`.srt`/`.vtt` study-guide document generation. |
| **Google Gemini** | Design & Proposal Preparation Assistance | Used during the planning and writing phases to structure the system architecture, organize proposal sections against STACK 2026 rubrics, and proofread English grammar; all technical specifications, empirical citations, and claims were verified by Team Info Konsum. |
| **Google Antigravity** *(Agentic Coding Assistant)* | Prototype Development, Debugging & UI Iteration Assistance | Used during development to scaffold and refactor the Streamlit/FastAPI codebase, expand the Indonesian/English spoken-math parser, implement the post-session asynchronous Study Guide and export pipeline, adapt UI styling and typography, assist with deck/demo preparation, and run automated `pytest`/Streamlit checks; all architectural decisions, feature scoping, live mobile testing, and deployments were directed and verified by Team Info Konsum. |

### Team Accountability, Privacy & Data Integrity
- **Human Responsibility & Verification:** Team Info Konsum reviewed, tested on live mobile and desktop devices, and remains fully responsible for understanding, correcting, and maintaining all code and documentation in this repository.
- **Security & Credential Protection:** No personal data, API keys, or database credentials are stored in Git. Local `.env` and `.streamlit/secrets.toml` files are gitignored; only sanitized `.example` templates are committed. Lecture audio is processed transiently and never stored permanently.
- **Synthetic & Authorized Demo Data:** All built-in demo utterances, test cases (`tests/test_pipeline_and_api.py`), built-in STEM glossary presets (`frontend/presets.py`), and sample Calculus glossaries (`glossary_calculus1_integral_tak_tentu.txt`) use synthetic, team-authored academic examples.
