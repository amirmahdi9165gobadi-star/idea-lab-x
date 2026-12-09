from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from uuid import uuid4
from datetime import datetime

router = APIRouter()

class Hypothesis(BaseModel):
    id: str
    project_id: str
    statement: str
    confidence: float = Field(ge=0.0, le=1.0)
    status: str = "proposed"  # proposed, testing, validated, rejected
    evidence_ids: List[str] = []

class SolutionOption(BaseModel):
    id: str
    project_id: str
    title: str
    pros: List[str]
    cons: List[str]
    feasibility_score: float = Field(ge=0.0, le=10.0)
    impact_score: float = Field(ge=0.0, le=10.0)
    cost_estimate: str

class WorkflowRun(BaseModel):
    run_id: str
    project_id: str
    goal: str
    status: str  # running, awaiting_human_approval, approved, rejected, completed
    steps: List[Dict[str, Any]]
    pending_action: Optional[str] = None
    updated_at: datetime

_HYPOTHESES: Dict[str, Hypothesis] = {}
_SOLUTIONS: Dict[str, SolutionOption] = {}
_RUNS: Dict[str, WorkflowRun] = {}

@router.post("/hypotheses", response_model=Hypothesis)
async def create_hypothesis(project_id: str, statement: str, confidence: float = 0.7):
    h = Hypothesis(id=str(uuid4()), project_id=project_id, statement=statement, confidence=confidence)
    _HYPOTHESES[h.id] = h
    return h

@router.get("/hypotheses/{project_id}", response_model=List[Hypothesis])
async def list_hypotheses(project_id: str):
    return [h for h in _HYPOTHESES.values() if h.project_id == project_id]

@router.post("/solutions", response_model=SolutionOption)
async def add_solution(payload: SolutionOption):
    _SOLUTIONS[payload.id] = payload
    return payload

@router.get("/solutions/compare/{project_id}")
async def compare_solutions(project_id: str):
    opts = [s for s in _SOLUTIONS.values() if s.project_id == project_id]
    ranked = sorted(opts, key=lambda s: (s.impact_score * 0.6 + s.feasibility_score * 0.4), reverse=True)
    return {"project_id": project_id, "ranked_solutions": ranked}

@router.post("/workflow/start", response_model=WorkflowRun)
async def start_multi_agent_workflow(project_id: str, goal: str):
    run = WorkflowRun(
        run_id=str(uuid4()),
        project_id=project_id,
        goal=goal,
        status="awaiting_human_approval",
        steps=[
            {"agent": "ResearcherAgent", "output": f"Gathered literature & RAG citations for: {goal}"},
            {"agent": "CriticAgent", "output": "Identified 2 key risks and 3 testable hypotheses."},
            {"agent": "PlannerAgent", "output": "Prepared proposed action plan awaiting human sign-off."},
        ],
        pending_action="Approve hypothesis testing and external synthesis export",
        updated_at=datetime.utcnow(),
    )
    _RUNS[run.run_id] = run
    return run

@router.post("/workflow/{run_id}/approve", response_model=WorkflowRun)
async def human_approve_workflow(run_id: str, approved: bool, feedback: str = ""):
    run = _RUNS.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found")
    run.status = "completed" if approved else "rejected"
    run.steps.append({"agent": "HumanReviewer", "approved": approved, "feedback": feedback})
    run.pending_action = None
    run.updated_at = datetime.utcnow()
    return run
