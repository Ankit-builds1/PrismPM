# PrismPM — AI Product Manager Copilot

**PrismPM** is an evidence-grounded AI Product Manager Copilot built following the [Project Brief](AI_Product_Manager_Copilot_Project_Brief.md) and [System Design & Technology Guide](AI_PM_Copilot_System_Design_Guide%20(1).pdf).

> **Core Principle:** The AI acts as a *copilot*, not a replacement for the Product Manager. Every insight, priority score, PRD requirement, and chat answer traces back to real customer feedback and product analytics, with human-in-the-loop controls at every decision point.

---

## Architecture Overview

- **Frontend (`frontend/`)**: Streamlit + Plotly interactive dashboard (7 tabs: Ingest, Themes & Evidence, HITL Prioritization, PRDs & User Stories, Roadmap, AI Copilot Chat, Executive Summary).
- **Backend (`backend/`)**: FastAPI REST API with PBKDF2 password hashing, JWT authentication, and strict `workspace_id` data isolation.
- **Ingestion & Preprocessing (`ingestion/`, `preprocessing/`)**: Supports CSV, Excel (`.xlsx`), PDF, Word (`.docx`), JSON, and TXT; includes PII redaction, customer-aware deduplication, and spam/invalid record filtering.
- **Database (`database/`)**: SQLAlchemy ORM supporting SQLite (zero-config default) or PostgreSQL (`DATABASE_URL`), plus `AuditLog` tracking.
- **RAG Layer (`rag/`)**: Workspace-isolated ChromaDB vector store (`ws_<workspace_id>`) with Gemini/OpenAI embeddings and a deterministic local embedding fallback.
- **Agents & Orchestration (`agents/`, `orchestration/`)**: LangGraph `StateGraph` coordinating Sentiment, Theme Extraction, Feature Aggregation, Prioritization + Analytics Conflict Detection, PRD & User Story Generation, Roadmap Planning, and Conversational Intelligence. Works with `GEMINI_API_KEY` / `OPENAI_API_KEY` or completely offline via the deterministic fallback engine.
- **MCP Integration (`mcp_servers/`)**: FastMCP tool definitions (`search_feedback`, `get_product_metrics`, `get_prioritized_features`, `save_prd`).

---

## Quick Start

### 1. Create Virtual Environment & Install Dependencies
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configure Environment (Optional)
Copy `.env.example` to `.env` and optionally add `GEMINI_API_KEY` or `OPENAI_API_KEY` (or `DATABASE_URL` for PostgreSQL). PrismPM runs out of the box with local SQLite and offline-capable fallback intelligence if no API key is set.

### 3. Run the FastAPI Backend
```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```
API docs will be available at `http://127.0.0.1:8000/docs`.

### 4. Run the Streamlit Dashboard
In a second terminal:
```powershell
.\.venv\Scripts\python.exe -m streamlit run frontend/app.py
```

### 5. Try the Sample Dataset
1. Register an account in the Streamlit UI.
2. In **Tab 1 (Ingest Data)**, upload `data/sample_feedback.csv` and `data/sample_analytics.csv`.
3. Click **Run PrismPM Analysis & Prioritization**.
4. Explore **Themes & Evidence**, **Conflict Alerts**, **HITL Prioritization**, **PRDs & Stories**, **Roadmap**, and **AI Copilot Chat**.

---

## Running Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```
