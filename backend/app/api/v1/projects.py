from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from uuid import uuid4
from datetime import datetime

router = APIRouter()


class ProjectCreate(BaseModel):
    title: str
    description: Optional[str] = None


class HypothesisCreate(BaseModel):
    statement: str
    confidence: float = 0.5
    evidence_summary: Optional[str] = None


class SolutionCreate(BaseModel):
    name: str
    description: Optional[str] = None
    pros: List[str] = []
    cons: List[str] = []
    feasibility_score: float = 0.7
    impact_score: float = 0.8
    cost_estimate: Optional[str] = None


class NoteUpdate(BaseModel):
    title: str
    content: str
    change_summary: str = "Updated note"


_PROJECTS = {}
_HYPOTHESES = {}
_SOLUTIONS = {}
_NOTES = {}


@router.get("/")
async def list_projects():
    return list(_PROJECTS.values())


@router.post("/")
async def create_project(payload: ProjectCreate):
    pid = str(uuid4())
    project = {
        "id": pid,
        "title": payload.title,
        "description": payload.description,
        "status": "active",
        "created_at": datetime.utcnow().isoformat(),
    }
    _PROJECTS[pid] = project
    return project


@router.get("/{project_id}/hypotheses")
async def list_hypotheses(project_id: str):
    return _HYPOTHESES.get(project_id, [])


@router.post("/{project_id}/hypotheses")
async def add_hypothesis(project_id: str, payload: HypothesisCreate):
    item = {"id": str(uuid4()), "project_id": project_id, "status": "proposed", **payload.model_dump()}
    _HYPOTHESES.setdefault(project_id, []).append(item)
    return item


@router.get("/{project_id}/solutions")
async def list_solutions(project_id: str):
    return _SOLUTIONS.get(project_id, [])


@router.post("/{project_id}/solutions")
async def add_solution(project_id: str, payload: SolutionCreate):
    item = {"id": str(uuid4()), "project_id": project_id, **payload.model_dump()}
    _SOLUTIONS.setdefault(project_id, []).append(item)
    return item


@router.post("/{project_id}/notes")
async def save_note_version(project_id: str, payload: NoteUpdate):
    versions = _NOTES.setdefault(project_id, [])
    version_num = len(versions) + 1
    entry = {
        "version_number": version_num,
        "title": payload.title,
        "content": payload.content,
        "change_summary": payload.change_summary,
        "created_at": datetime.utcnow().isoformat(),
    }
    versions.append(entry)
    return entry


@router.get("/{project_id}/notes/versions")
async def get_note_versions(project_id: str):
    return _NOTES.get(project_id, [])
