from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from uuid import uuid4

router = APIRouter()

class GraphNode(BaseModel):
    id: str
    project_id: str
    label: str
    node_type: str  # concept, entity, hypothesis, document, solution
    properties: Dict[str, Any] = {}

class GraphEdge(BaseModel):
    id: str
    project_id: str
    source_id: str
    target_id: str
    relation: str
    weight: float = 1.0

class CreateNodeRequest(BaseModel):
    project_id: str
    label: str
    node_type: str = "concept"
    properties: Dict[str, Any] = {}

class CreateEdgeRequest(BaseModel):
    project_id: str
    source_id: str
    target_id: str
    relation: str
    weight: float = 1.0

_NODES: Dict[str, GraphNode] = {}
_EDGES: Dict[str, GraphEdge] = {}

@router.post("/nodes", response_model=GraphNode)
async def add_node(payload: CreateNodeRequest):
    node = GraphNode(
        id=str(uuid4()),
        project_id=payload.project_id,
        label=payload.label,
        node_type=payload.node_type,
        properties=payload.properties,
    )
    _NODES[node.id] = node
    return node

@router.post("/edges", response_model=GraphEdge)
async def add_edge(payload: CreateEdgeRequest):
    if payload.source_id not in _NODES or payload.target_id not in _NODES:
        raise HTTPException(status_code=404, detail="Source or target node not found")
    edge = GraphEdge(
        id=str(uuid4()),
        project_id=payload.project_id,
        source_id=payload.source_id,
        target_id=payload.target_id,
        relation=payload.relation,
        weight=payload.weight,
    )
    _EDGES[edge.id] = edge
    return edge

@router.get("/{project_id}")
async def get_project_graph(project_id: str):
    nodes = [n for n in _NODES.values() if n.project_id == project_id]
    edges = [e for e in _EDGES.values() if e.project_id == project_id]
    return {"project_id": project_id, "nodes": nodes, "edges": edges}

@router.post("/extract/{project_id}")
async def extract_entities(project_id: str, text: str):
    words = [w.strip(".,:;!?") for w in text.split() if len(w) > 4 and w[0].isupper()]
    created_nodes = []
    for w in dict.fromkeys(words):
        node = GraphNode(id=str(uuid4()), project_id=project_id, label=w, node_type="entity")
        _NODES[node.id] = node
        created_nodes.append(node)
    return {"extracted_count": len(created_nodes), "nodes": created_nodes}
