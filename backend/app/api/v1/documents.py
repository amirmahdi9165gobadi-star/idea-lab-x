from fastapi import APIRouter, UploadFile, File, Form
from app.services.ingestion import IngestionService

router = APIRouter()
ingestion_service = IngestionService()


@router.post("/upload")
async def upload_document(
    project_id: str = Form(...),
    file: UploadFile = File(...),
):
    raw_bytes = await file.read()
    result = await ingestion_service.ingest_file(
        project_id=project_id,
        filename=file.filename or "untitled.txt",
        content_bytes=raw_bytes,
    )
    return {"status": "ingested", "document": result}


@router.get("/{project_id}")
async def list_documents(project_id: str):
    return ingestion_service.list_project_documents(project_id)
