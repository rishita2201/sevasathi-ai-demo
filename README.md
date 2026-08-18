# SevaSathi AI

**"One AI. Every Service. Zero Compliance Confusion."**

A multilingual AI assistant that unifies two problem statements:

- **PS21** — Multilingual AI Assistant for Government Services
- **PS22** — AI-powered MSME Compliance Assistant

Built entirely on **free, open-source, locally-run technology** — no paid APIs, no API keys required for the core demo.

---

## 1. Project Structure

```
sevasathi-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI entrypoint
│   │   ├── core/                   # config, security
│   │   ├── database/                # SQLAlchemy session
│   │   ├── models/                  # 13 SQLAlchemy models across separate files
│   │   ├── schemas/                 # Pydantic request/response schemas
│   │   ├── api/routes/              # auth, chat, services, compliance, documents,
│   │   │                            # dashboard, notifications, profile, admin/health/rag
│   │   ├── services/                # intent classifier, compliance engine, scheme engine
│   │   ├── rag/                     # embeddings, ChromaDB vectorstore, Ollama client, pipeline
│   │   └── documents/                # OCR/PDF/DOCX extraction + obligation detection
│   ├── scripts/
│   │   ├── seed_db.py               # seeds demo user, services, schemes, compliance, notifications
│   │   ├── ingest_knowledge.py      # chunks + embeds knowledge base into ChromaDB
│   │   └── generate_sample_pdfs.py  # turns sample notices into real uploadable PDFs
│   ├── tests/                       # pytest suite (compliance, schemes, documents, intent, API)
│   ├── requirements.txt
│   └── .env.example
├── frontend/                        # React + Vite + TypeScript + Tailwind
│   └── src/
│       ├── pages/                   # Landing, Dashboard, Assistant, Services, Compliance,
│       │                            # Documents, Analytics, Admin
│       ├── components/              # 15+ reusable UI components
│       ├── layouts/                 # AppLayout (sidebar + topbar)
│       ├── hooks/                   # useAuth, useTheme
│       ├── i18n/                    # 8-language translation dictionary
│       └── services/api.ts          # typed API client
├── data/
│   ├── government/                  # 15 services + English/Tamil/Hindi knowledge base
│   ├── schemes/                     # 15 government schemes with structured eligibility rules
│   ├── compliance/                  # 20 demo MSME compliance items
│   ├── sample_documents/            # 5 sample notices + multilingual sample queries
├── start.bat / start.sh             # one-command startup
├── docker-compose.yml               # optional
└── README.md
```

---

## 2. Technologies Used

| Layer | Technology | Why |
|---|---|---|
| Frontend | React 18 + Vite + TypeScript + Tailwind CSS | Fast, modern SaaS-grade UI |
| Charts | Recharts | Analytics dashboards |
| Animation | Framer Motion | Subtle, professional micro-animations |
| Backend | FastAPI + Pydantic + SQLAlchemy | Clean, modular, async-capable REST API |
| Database | SQLite | Zero-config, file-based, free |
| LLM | **Ollama** (local) — Qwen2.5 7B, with Llama 3.2 / Mistral / Gemma fallback | Free, runs entirely on your laptop, no API key |
| Embeddings | Sentence-Transformers — `BAAI/bge-small-en-v1.5` | Free, lightweight, local |
| Vector DB | ChromaDB (persisted locally) | Free, embedded, no external service |
| OCR / Extraction | PyMuPDF, python-docx, pytesseract, OpenCV | Free, local document intelligence |
| Voice | Browser Web Speech API (STT + TTS) | Zero-install, works out of the box; optional Whisper/faster-whisper hook point documented below |
| Auth | JWT (python-jose) + bcrypt | Simple, standard, free |

**No OpenAI, Gemini, Claude, or any paid cloud API is used anywhere in this codebase.**

---

## 3. Installation (Windows-first, Linux/macOS included)

### Prerequisites
- Python 3.10+ (3.11 recommended)
- Node.js 18+ (20 recommended)
- [Ollama](https://ollama.com) installed
- ~6GB free disk space for the LLM model

### Step 1 — Install Ollama and pull a model
```bash
# After installing Ollama from https://ollama.com
ollama pull qwen2.5:7b
# If your laptop is lower-spec, use a smaller fallback instead:
# ollama pull llama3.2
```

### Step 2 — One-command startup (Windows)
```bat
start.bat
```
This will: check/start Ollama → create a Python venv → install backend deps → seed the
database → ingest the knowledge base into ChromaDB → generate sample PDFs → start the
backend on `:8000` → install frontend deps → start the frontend on `:5173`.

### Step 2 (alternative) — Linux/macOS
```bash
chmod +x start.sh
./start.sh
```

### Manual setup (if you prefer step-by-step control)
```bash
# Backend
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # adjust if needed

python scripts/seed_db.py
python scripts/ingest_knowledge.py
python scripts/generate_sample_pdfs.py

uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

### Running tests
```bash
cd backend
pytest -v
```

---

## 4. Demo Credentials

Click **"🚀 Launch Demo"** on the landing page — no registration needed. This creates/logs
into a demo account:

- Email: `demo@sevasathi.ai`
- Password: `demo1234`
- Pre-loaded profile: **Aruna Textiles**, Coimbatore, Tamil Nadu, Textile Manufacturing,
  18 employees, ₹45 lakh turnover.

---

## 5. Ollama Model Setup & Configuration

The LLM is fully swappable via `backend/.env` — nothing is hardcoded:

```env
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=qwen2.5:7b
FALLBACK_MODELS=llama3.2,mistral,gemma
```

If `qwen2.5:7b` isn't pulled, the app automatically falls back through the list, then to
any model you do have pulled. If **Ollama itself isn't running**, the app does not crash —
the AI Assistant and Document Intelligence features degrade gracefully to a
retrieval-only response (still grounded, still cited, just without LLM-generated prose).

---

## 6. Main Features

1. **AI Assistant** — ChatGPT-style interface with structured, cited, actionable responses.
2. **RAG pipeline** — Intent detection → query rewriting → ChromaDB retrieval → grounded
   LLM generation → source citations → recommended actions. See Section 8.
3. **Multilingual support** — English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali,
   Marathi UI + knowledge base content in English/Tamil/Hindi (architecture supports adding
   more languages by adding rows to the knowledge base JSON and the i18n dictionary).
4. **Government Service Explorer** — 15 seeded services across 10 categories.
5. **Scheme Recommendation Engine** — rule-based, explainable match scoring (`app/services/scheme_engine.py`) across 15 seeded schemes.
6. **MSME Compliance Center** — dashboard, interactive calendar, 20 demo compliance items.
7. **Compliance Risk Engine** — deterministic scoring (`app/services/compliance_engine.py`), never delegated to the LLM.
8. **Document Intelligence** — upload PDF/DOCX/JPG/PNG → OCR/extraction → dates, obligations, entities (masked), risk level.
9. **AI Action Plan** — every significant AI response ends with "Your Next 3 Actions."
10. **"Explain Like I'm New to Business"** toggle — simplifies AI language.
11. **Admin / Knowledge Base page** — LLM/vector DB/database health, indexed documents.
12. **Analytics** — query categories, confidence distribution, language usage, document stats.
13. **Voice** — 🎙 voice input and 🔊 read-aloud via the browser's built-in Speech APIs.
14. **Dark mode**, responsive design (390px → 1920px), notifications, toasts, empty states.

---

## 7. Architecture Explanation

```
React (Vite/TS/Tailwind)  ⇄  FastAPI REST API  ⇄  SQLite (users, compliance, chat, docs)
                                    │
                                    ├── RAG pipeline ⇄ ChromaDB (local vector store)
                                    │                 ⇄ Sentence-Transformers (embeddings)
                                    │                 ⇄ Ollama (local LLM, swappable)
                                    │
                                    ├── Deterministic compliance risk engine
                                    ├── Deterministic scheme recommendation engine
                                    └── Document extraction (PyMuPDF/docx/pytesseract)
```

**Core principle:** the LLM is used only where language understanding matters — answer
generation, explanation, translation, summarization. Everything safety/business-critical —
deadline math, risk scoring, auth, validation — is deterministic Python code, never LLM
output. This is why `compliance_engine.py` and `scheme_engine.py` contain no LLM calls at all.

---

## 8. AI / RAG Pipeline Explanation

```
User Query
   │
   ▼
Intent Detection (deterministic regex rules — app/services/intent.py)
   │
   ▼
Query Rewriting (adds business-profile context — app/rag/pipeline.py)
   │
   ▼
Embedding (BAAI/bge-small-en-v1.5, cached in-process)
   │
   ▼
ChromaDB similarity search (top-k, cosine similarity)
   │
   ▼
Hallucination gate: similarity < 0.28 → "I could not verify this from the
available government documents." (Low confidence, no LLM call)
   │
   ▼
Ollama LLM generation, grounded ONLY in retrieved context
   │
   ▼
Structured response: answer + sources + confidence + recommended actions
   │
   ▼
Rendered as rich UI (source cards, confidence badge, action-plan card)
```

Every knowledge-base document is tagged `is_verified_source: "verified"` (real government
sources with URLs) or `"demo"` (illustrative/synthetic, since state-level rules vary and
official URLs were not fabricated). The UI always shows this distinction.

---

## 9. Exact Judge Demo Flow

1. Open the app → click **🚀 Launch Demo**.
2. Dashboard shows: Compliance Health score, upcoming deadlines, recommended schemes,
   documents needing attention.
3. Open **AI Assistant** → ask: *"I run a textile business in Tamil Nadu. What government
   support can I get?"* → see grounded answer with source citations.
4. Click a scheme recommendation → **Check Eligibility** on the Services page → see
   explainable match scores.
5. Ask: *"What compliances do I need to handle this month?"* → see structured compliance
   tasks.
6. Go to **Documents** → upload a sample PDF from `data/sample_documents/` (generated via
   `generate_sample_pdfs.py`) → AI extracts deadline, risk level, obligations.
7. Switch language to **தமிழ்** using the top-right language selector.
8. Ask a Tamil question (see `data/multilingual_sample_queries.json`) → get a Tamil answer.
9. Every assistant response ends with **Your Next 3 Actions**.
10. Visit **Admin** to show LLM/Vector DB/Database health — proving this is a real,
    running system, not a mockup.

---

## 10. Known Limitations

- Compliance rules are **clearly labeled demo/synthetic data** (`is_demo_data: true`) —
  they illustrate the product experience, not verified legal advice. Real deployment would
  integrate an official, continuously-updated compliance rules source.
- State-specific rules (Shops & Establishment, Trade License, Pollution Control) vary by
  state; the seeded content is illustrative and flagged as `"demo"` source.
- Knowledge base currently ships with English + Tamil + Hindi source documents; other UI
  languages exist in the interface but the underlying RAG corpus needs the same content
  translated and ingested for full grounded answers in those languages.
- Voice uses the browser's built-in Web Speech API rather than a bundled Whisper model, to
  keep the default install lightweight; see below for upgrading to local Whisper.
- Runs comfortably with a 7B-class model on a mid-range laptop; very low-spec machines
  should use `ollama pull llama3.2` (3B) via `FALLBACK_MODELS`.

---

## 11. Future Scalability Ideas

- Swap SQLite → PostgreSQL for multi-tenant production use (SQLAlchemy already abstracts this — change `DATABASE_URL`).
- Replace demo compliance rules with a licensed/official compliance rules feed, versioned and dated.
- Add `faster-whisper` for fully offline speech-to-text (drop-in: install the package, add a `/api/voice/transcribe` endpoint using the existing `documents` upload pattern).
- Add a local TTS engine (e.g. Piper) for offline read-aloud instead of the browser API.
- Horizontal scaling: run Ollama on a dedicated GPU box and point `OLLAMA_BASE_URL` at it — no application code changes needed.
- Add more languages by extending `data/government/knowledge_base_multilingual.json` and `frontend/src/i18n/index.tsx`.
- Add role-based access (citizen vs MSME officer vs admin) on top of the existing JWT auth.

---

## 12. Troubleshooting

| Problem | Fix |
|---|---|
| "AI service is currently unavailable" | Run `ollama serve` in a terminal, confirm `ollama list` shows a pulled model. |
| Chat gives low-confidence/"could not verify" answers | Run `python scripts/ingest_knowledge.py` to populate ChromaDB. |
| `ModuleNotFoundError` on backend start | Activate the venv and re-run `pip install -r requirements.txt`. |
| OCR on images returns empty text | Install the Tesseract binary (not just the Python package): Windows installer at https://github.com/UB-Mannheim/tesseract/wiki, macOS: `brew install tesseract`, Linux: `apt install tesseract-ocr`. |
| Port 8000/5173 already in use | Change `--port` in the uvicorn command / Vite `server.port` in `vite.config.ts`. |
| CORS errors in browser console | Confirm `CORS_ORIGINS` in `backend/.env` includes your frontend URL. |

---

*Demo/synthetic government and compliance data is clearly marked throughout the UI. Always
verify official requirements with the relevant government department before acting on any
information from this prototype.*
