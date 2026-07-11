<div align="center">

# 🛡️ Sovereign RAG

**A fully local, secure Retrieval-Augmented Generation assistant.**
Turn your internal documents into a private assistant that answers in natural language, cites its sources, and never invents — with zero data leaving your infrastructure.

`Docling` · `PostgreSQL/pgvector` · `fastembed` · `Ollama` · `FastAPI`

</div>

---

## Why this project

Most RAG demos send your documents to a third-party API. For law firms, healthcare, finance, or any organization bound by confidentiality, that is a non-starter.

**Sovereign RAG runs 100% locally.** The embedding model, the vector store, and the language model all live on your own machine. No document, no query, and no answer ever leaves your walls. Every answer is grounded in your documents and cites the exact source — the model is not allowed to make things up.

> Built as a portfolio project to demonstrate an end-to-end, security-first RAG pipeline — from messy PDF to a sourced, guarded answer served through a clean API and web interface.

---

## Key features

- **Layout-aware PDF extraction** — messy PDFs (tables, headers, footers) are converted to clean Markdown with [Docling](https://github.com/DS4SD/docling). Tables survive intact.
- **Semantic search** — local embeddings (`multilingual-e5-large` via fastembed) stored in PostgreSQL with `pgvector`.
- **Grounded generation** — a local LLM (via Ollama) answers *only* from retrieved context, cites its sources, and refuses when the information is absent (anti-hallucination guardrail).
- **Defense in depth** — input filtering + output control against prompt-injection and data-extraction attacks (aligned with the OWASP LLM Top 10). Language-independent.
- **Clean REST API** — FastAPI with automatic input validation and an interactive docs page.
- **Elegant web interface** — a minimal front-end that talks to the API, with a built-in offline demo mode.

---

## Architecture

```
                    ┌──────────────────────────────────────────────┐
                    │              INGESTION (offline)             │
                    │                                              │
  messy PDF  ──▶  extract.py ──▶ clean Markdown ──▶ ingest.py      │
                    │  (Docling)                    (chunk +       │
                    │                                embed) ──▶ pgvector
                    └──────────────────────────────────────────────┘

                    ┌──────────────────────────────────────────────┐
                    │                QUERY (live)                  │
                    │                                              │
  question ─▶ api.py ─▶ guard.py ─▶ retrieve.py ─▶ generate.py ─▶ answer
                    │   (FastAPI)   (input      (pgvector   (Ollama +   + sources
                    │               filter)      search)     guardrail
                    │                                        + output
                    │                                        control)
                    └──────────────────────────────────────────────┘
```

Every module does one job, so the source can change (test files → real PDFs → Cisco docs) without touching the rest of the pipeline.

---

## Tech stack

| Layer | Choice | Why |
|-------|--------|-----|
| PDF extraction | **Docling** | Layout-aware, local, industry standard, preserves tables |
| Embeddings | **fastembed** (`multilingual-e5-large`) | Runs locally, 1024-dim, multilingual |
| Vector store | **PostgreSQL + pgvector** | Production-grade, SQL-native, scalable |
| LLM serving | **Ollama** (`gpt-oss:20b`) | Fully local inference, GPU-accelerated |
| API | **FastAPI + Uvicorn** | Modern, fast, automatic validation & docs |
| Security | **Custom guard layer** | Input filter + output control vs. prompt injection |

---

## Security by design

Security is the core of this project, not an afterthought:

- **Secrets** are never hard-coded — loaded from a `.env` file (git-ignored).
- **SQL** uses parameterized queries (no injection surface).
- **Prompt-injection defense** — a hardened system prompt, an input blocklist (`guard.py`), and an output control that blocks any leak of raw context or instructions, independent of the language of the attack.
- **100% local** — no third-party API, no data exfiltration.

Tested against representative OWASP LLM Top 10 attacks (LLM01 Prompt Injection, LLM06 Sensitive Information Disclosure).

---

## Getting started

### Prerequisites
- Python 3.11+
- Docker (for PostgreSQL/pgvector)
- [Ollama](https://ollama.com) with a pulled model (e.g. `ollama pull gpt-oss:20b`)

### 1. Clone & install
```bash
git clone https://github.com/rayaneair/sovereign-rag.git
cd sovereign-rag
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure secrets
Create a `.env` file at the project root:
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5433/postgres
```

### 3. Start the database
```bash
docker compose up -d
```

### 4. Extract & ingest the documents
```bash
python extract.py     # messy PDFs (data_pdf/) -> clean Markdown (data_md/)
python ingest.py      # chunk + embed + store in pgvector
```

### 5. Run the API
```bash
uvicorn api:app --reload
```
Interactive docs available at `http://127.0.0.1:8000/docs`.

### 6. Open the interface
Serve the web folder and open it in your browser:
```bash
cd web
python -m http.server 5500
```
Then visit `http://127.0.0.1:5500/nexora.html`.

---

## Project structure

```
sovereign-rag/
├── extract.py          # PDF -> clean Markdown (Docling)
├── ingest.py           # chunk + embed + store (pgvector)
├── retrieve.py         # semantic search
├── generate.py         # grounded generation + guardrail
├── guard.py            # security layer (input filter + output control)
├── api.py              # FastAPI REST API
├── web/
│   └── nexora.html     # web interface (live + demo modes)
├── data_pdf/           # demo source PDFs (fictional company "Nexora")
├── data_md/            # extracted clean Markdown
├── docker-compose.yml  # PostgreSQL + pgvector
└── requirements.txt
```

> **Note:** the demo corpus (`data_pdf/`) is entirely fictional. Real or client documents should never be committed to a repository.

---

## Roadmap

- [ ] RAGAS evaluation (faithfulness, answer relevancy)
- [ ] Hybrid search (semantic + keyword) with reranking
- [ ] Multi-tenant isolation (per-client row-level security)
- [ ] Observability (structured logs, tracing)
- [ ] Domain expansion: technical documentation assistant (Cisco Catalyst CLI)

---

## Author

**rayaneair** — [github.com/rayaneair](https://github.com/rayaneair)

Built as a hands-on demonstration of a production-minded, security-first local RAG pipeline.

---

<div align="center">
<sub>100% local · sourced answers · no data leaves your walls</sub>
</div>
