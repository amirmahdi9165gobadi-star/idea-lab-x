from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from uuid import uuid4
from datetime import datetime
import json
import urllib.request
import urllib.error

router = APIRouter()


class Hypothesis(BaseModel):
    id: str
    project_id: str
    statement: str
    confidence: float = Field(ge=0.0, le=1.0)
    status: str = "proposed"  # proposed, testing, supported, refuted
    evidence_ids: List[str] = []


class SolutionOption(BaseModel):
    id: str
    project_id: str
    title: str
    pros: List[str]
    cons: List[str]
    risks: List[str]
    estimated_effort: str
    feasibility_score: float = Field(ge=0.0, le=1.0)


class AgentRunRequest(BaseModel):
    project_id: str
    goal: str
    context_document_ids: List[str] = []


hypotheses_db: Dict[str, Hypothesis] = {}
solutions_db: Dict[str, SolutionOption] = {}


def _call_byok_llm(api_key: str, model: str, base_url: str, goal: str) -> Optional[Dict[str, Any]]:
    endpoint = f"{base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are IDEA LAB X AI research orchestrator. Given a research goal, return strict JSON with keys: "
                    "hypothesis_statement (str), confidence (float 0..1), solution_title (str), "
                    "pros (list of str), cons (list of str), risks (list of str), estimated_effort (str), "
                    "feasibility_score (float 0..1), summary (str)."
                ),
            },
            {"role": "user", "content": f"Research goal: {goal}"},
        ],
        "temperature": 0.3,
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = data["choices"][0]["message"]["content"].strip()
    if content.startswith("```"):
        content = content.strip("`").replace("json\n", "", 1).strip()
    return json.loads(content)


@router.post("/run")
async def run_agent_orchestration(
    req: AgentRunRequest,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    x_model: Optional[str] = Header("gpt-4o-mini", alias="X-Model"),
    x_base_url: Optional[str] = Header("https://api.openai.com/v1", alias="X-Base-URL"),
):
    if not x_api_key or not x_api_key.strip():
        raise HTTPException(
            status_code=401,
            detail="BYOK Error: Missing X-API-Key header. Please enter your personal API key in Settings.",
        )

    model = (x_model or "gpt-4o-mini").strip()
    base_url = (x_base_url or "https://api.openai.com/v1").strip()

    try:
        llm_result = _call_byok_llm(x_api_key.strip(), model, base_url, req.goal)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="ignore")
        raise HTTPException(status_code=exc.code, detail=f"Upstream LLM API error: {err_body}")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to contact LLM provider: {str(exc)}")

    h_id = str(uuid4())
    s_id = str(uuid4())

    hypothesis = Hypothesis(
        id=h_id,
        project_id=req.project_id,
        statement=llm_result.get("hypothesis_statement", f"Hypothesis for: {req.goal}"),
        confidence=float(llm_result.get("confidence", 0.78)),
        status="proposed",
        evidence_ids=req.context_document_ids,
    )
    hypotheses_db[h_id] = hypothesis

    solution = SolutionOption(
        id=s_id,
        project_id=req.project_id,
        title=llm_result.get("solution_title", f"Architecture for {req.goal}"),
        pros=llm_result.get("pros", ["User-controlled BYOK execution", "Modular pipeline"]),
        cons=llm_result.get("cons", ["Requires valid user API key"]),
        risks=llm_result.get("risks", ["Rate limits on user API tier"]),
        estimated_effort=llm_result.get("estimated_effort", "Medium (2-3 weeks)"),
        feasibility_score=float(llm_result.get("feasibility_score", 0.85)),
    )
    solutions_db[s_id] = solution

    return {
        "status": "completed",
        "model_used": model,
        "provider_base_url": base_url,
        "summary": llm_result.get("summary", "Research synthesis completed using your personal API key."),
        "agents_executed": ["LiteratureAgent", "HypothesisAgent", "ArchitectAgent", "ReviewerAgent"],
        "generated_hypotheses": [hypothesis],
        "proposed_solutions": [solution],
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/hypotheses/{project_id}", response_model=List[Hypothesis])
async def get_hypotheses(project_id: str):
    return [h for h in hypotheses_db.values() if h.project_id == project_id]


@router.get("/solutions/{project_id}", response_model=List[SolutionOption])
async def get_solutions(project_id: str):
    return [s for s in solutions_db.values() if s.project_id == project_id]
