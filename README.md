# IDEA LAB X

AI-Powered Research & Knowledge Synthesis Workspace built with **FastAPI**, **PostgreSQL + pgvector**, **LangGraph** (multi-agent workflow with human-in-the-loop approval), **Hybrid RAG (RRF)**, **ReactFlow Knowledge Graph**, **React**, **TypeScript**, and **Tailwind CSS**.

## Architecture Overview

- **Backend (`backend/`)**:
  - **FastAPI** (`app/main.py`, `app/api/v1/`): REST APIs for `projects`, `documents`, `rag`, `agents`, `graph`, and `export`.
  - **PostgreSQL + pgvector** (`migrations/init.sql`): Stores projects, documents, `document_chunks` (with `vector(1536)` + `tsvector` GIN index), hypotheses, solution comparisons, `graph_nodes`, `graph_edges`, `research_notes`, and `note_versions`.
  - **Services (`app/services/`)**:
    - `ingestion.py`: Document parsing, chunking, and embedding generation.
    - `retrieval.py`: Hybrid search combining dense vector similarity (`pgvector`) and full-text search (`tsvector`) via Reciprocal Rank Fusion (RRF).
    - `agent_workflow.py`: Multi-agent LangGraph pipeline (Researcher -> Critic -> Synthesizer) with a human approval checkpoint.
    - `export_service.py`: Export research workspaces to Markdown and PDF.
- **Frontend (`frontend/`)**:
  - **React + TypeScript + Tailwind CSS**:
    - `src/types/research.ts`: Domain interfaces.
    - `src/components/ResearchWorkspace.tsx`: Interactive dashboard featuring ReactFlow Knowledge Graph, Hypothesis & Solution Comparison Matrix, Versioned Research Notes, Human-in-the-Loop Agent Approval Panel, RAG Chat with citations, and MD/PDF Export.
- **Infrastructure**:
  - `docker-compose.yml`: Orchestrates PostgreSQL (`pgvector/pgvector:pg16`), Redis, FastAPI Backend, and React Frontend.

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/amirmahdi9165gobadi-star/idea-lab-x.git
cd idea-lab-x

# 2. Start all services with Docker Compose
docker compose up --build -d
```

- Frontend: http://localhost:3000
- Backend API Docs (Swagger): http://localhost:8000/docs
- PostgreSQL (pgvector): localhost:5432
- Redis: localhost:6379
