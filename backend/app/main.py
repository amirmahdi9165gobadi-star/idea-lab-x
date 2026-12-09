from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import projects, documents, rag, agents, graph, export

app = FastAPI(
    title="IDEA LAB X API",
    description="AI Research Workspace Backend with Hybrid RAG, Knowledge Graph & LangGraph Multi-Agent Workflow",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router, prefix="/api/v1/projects", tags=["Projects"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["Documents"])
app.include_router(rag.router, prefix="/api/v1/rag", tags=["Hybrid RAG"])
app.include_router(agents.router, prefix="/api/v1/agents", tags=["Multi-Agent Workflow"])
app.include_router(graph.router, prefix="/api/v1/graph", tags=["Knowledge Graph"])
app.include_router(export.router, prefix="/api/v1/export", tags=["Export"])


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "idea-lab-x-backend"}
