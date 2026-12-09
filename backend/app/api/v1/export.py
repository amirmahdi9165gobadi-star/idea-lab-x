from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import List, Dict
from uuid import uuid4
from datetime import datetime

router = APIRouter()

class NoteVersion(BaseModel):
    version: int
    content: str
    edited_at: datetime
    author: str = "researcher"

class Note(BaseModel):
    id: str
    project_id: str
    title: str
    versions: List[NoteVersion]

_NOTES: Dict[str, Note] = {}

@router.post("/notes", response_model=Note)
async def create_or_update_note(project_id: str, title: str, content: str, note_id: str = None):
    if note_id and note_id in _NOTES:
        note = _NOTES[note_id]
        next_ver = len(note.versions) + 1
        note.title = title
        note.versions.append(NoteVersion(version=next_ver, content=content, edited_at=datetime.utcnow()))
        return note
    nid = note_id or str(uuid4())
    note = Note(
        id=nid,
        project_id=project_id,
        title=title,
        versions=[NoteVersion(version=1, content=content, edited_at=datetime.utcnow())],
    )
    _NOTES[nid] = note
    return note

@router.get("/notes/{project_id}", response_model=List[Note])
async def list_notes(project_id: str):
    return [n for n in _NOTES.values() if n.project_id == project_id]

@router.get("/markdown/{project_id}")
async def export_markdown(project_id: str):
    notes = [n for n in _NOTES.values() if n.project_id == project_id]
    lines = [f"# IDEA LAB X - Research Report ({project_id})", ""]
    for n in notes:
        latest = n.versions[-1]
        lines.append(f"## {n.title} (v{latest.version})")
        lines.append(latest.content)
        lines.append("")
    md_content = "\n".join(lines)
    return Response(
        content=md_content,
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename=idealabx_{project_id}.md"},
    )

@router.get("/pdf/{project_id}")
async def export_pdf(project_id: str):
    notes = [n for n in _NOTES.values() if n.project_id == project_id]
    text_body = f"IDEA LAB X Report - Project {project_id}\\n" + "\\n".join(
        f"{n.title} (v{n.versions[-1].version}): {n.versions[-1].content[:120]}" for n in notes
    )
    # Minimal valid PDF 1.4 payload
    pdf_bytes = (
        "%PDF-1.4\n1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj\n"
        "2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj\n"
        "3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>endobj\n"
        f"4 0 obj<< /Length {len(text_body) + 44} >>stream\nBT /F1 12 Tf 50 740 Td ({text_body}) Tj ET\nendstream\nendobj\n"
        "5 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj\n"
        "xref\n0 6\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n"
        "0000000115 00000 n \n0000000241 00000 n \n0000000360 00000 n \n"
        "trailer<< /Size 6 /Root 1 0 R >>\nstartxref\n430\n%%EOF"
    ).encode("latin-1", errors="replace")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=idealabx_{project_id}.pdf"},
    )
