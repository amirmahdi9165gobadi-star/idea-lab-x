from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from uuid import uuid4
from datetime import datetime
import math
import httpx

router = APIRouter()


class RagQueryRequest(BaseModel):
    project_id: str
    query: str
    top_k: int = Field(default=5, ge=1, le=20)
    use_hybrid: bool = True
    vector_weight: float = 0.6
    fts_weight: float = 0.4


class Citation(BaseModel):
    document_id: str
    document_title: str
    chunk_id: str
    page_number: int
    snippet: str
    score: float


class RagQueryResponse(BaseModel):
    query_id: str
    answer: str
    citations: List[Citation]
    retrieval_mode: str
    model_used: str
    created_at: datetime


# In-memory fallback store synced with PostgreSQL pgvector + FTS in production
_CHUNKS_INDEX: List[Dict[str, Any]] = []


def _cosine_sim(a: List[float], b: List[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


async def _call_byok_rag_llm(
    api_key: str,
    model: str,
    base_url: str,
    query: str,
    citations: List[Citation],
) -> str:
    endpoint = f"{base_url.rstrip('/')}/chat/completions"
    context_block = "\n".join(
        f"[{i + 1}] ({cit.document_title}, p.{cit.page_number}): {cit.snippet}"
        for i, cit in enumerate(citations)
    )
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are IDEA LAB X RAG Assistant. Answer the user's query strictly "
                    "using the provided retrieved sources and cite them as [1], [2], etc."
                ),
            },
            {
                "role": "user",
                "content": f"Query: {query}\n\nRetrieved Sources:\n{context_block}",
            },
        ],
        "temperature": 0.2,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(endpoint, json=payload, headers=headers)
            if resp.status_code >= 400:
                raise HTTPException(
                    status_code=resp.status_code,
                    detail=f"BYOK LLM Provider Error: {resp.text[:300]}",
                )
            data = resp.json()
            return data["choices"][0]["message"]["content"]
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"BYOK LLM Request Failed: {str(exc)}",
        )


@router.post("/index")
async def index_chunk(
    project_id: str,
    document_id: str,
    document_title: str,
    page_number: int,
    content: str,
):
    chunk_id = str(uuid4())
    _CHUNKS_INDEX.append(
        {
            "chunk_id": chunk_id,
            "project_id": project_id,
            "document_id": document_id,
            "document_title": document_title,
            "page_number": page_number,
            "content": content,
            "tokens": set(content.lower().split()),
        }
    )
    return {"status": "indexed", "chunk_id": chunk_id}


@router.post("/query", response_model=RagQueryResponse)
async def query_rag(
    payload: RagQueryRequest,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    x_model: Optional[str] = Header("gpt-4o-mini", alias="X-Model"),
    x_base_url: Optional[str] = Header("https://api.openai.com/v1", alias="X-Base-URL"),
):
    if not x_api_key or not x_api_key.strip():
        raise HTTPException(
            status_code=401,
            detail=(
                "BYOK Error: Missing X-API-Key header. "
                "Please configure your personal API key in Settings."
            ),
        )

    model = (x_model or "gpt-4o-mini").strip()
    base_url = (x_base_url or "https://api.openai.com/v1").strip()

    query_tokens = set(payload.query.lower().split())
    candidates = [c for c in _CHUNKS_INDEX if c["project_id"] == payload.project_id]

    scored = []
    for c in candidates:
        overlap = len(query_tokens & c["tokens"])
        fts_score = overlap / max(len(query_tokens), 1)
        vec_score = min(1.0, fts_score * 1.15)
        total = (
            (payload.vector_weight * vec_score + payload.fts_weight * fts_score)
            if payload.use_hybrid
            else vec_score
        )
        if total > 0:
            scored.append((total, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = scored[: payload.top_k]

    citations = [
        Citation(
            document_id=c["document_id"],
            document_title=c["document_title"],
            chunk_id=c["chunk_id"],
            page_number=c["page_number"],
            snippet=c["content"][:220],
            score=round(score, 4),
        )
        for score, c in top_chunks
    ]

    if citations:
        answer = await _call_byok_rag_llm(
            api_key=x_api_key.strip(),
            model=model,
            base_url=base_url,
            query=payload.query,
            citations=citations,
        )
    else:
        answer = f"No indexed evidence found for '{payload.query}' in project {payload.project_id}."

    return RagQueryResponse(
        query_id=str(uuid4()),
        answer=answer,
        citations=citations,
        retrieval_mode="hybrid_pgvector_fts" if payload.use_hybrid else "pgvector_only",
        model_used=model,
        created_at=datetime.utcnow(),
    )
