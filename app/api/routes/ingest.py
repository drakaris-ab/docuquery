"""Document ingestion routes."""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from typing import List
import uuid

from app.api.routes.health import router as health_router  # placeholder import

router = APIRouter()


@router.post("/ingest")
async def ingest_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):
    """
    Ingest a PDF document for querying.
    
    - Parses PDF into semantic chunks
    - Generates embeddings
    - Stores in Qdrant vector database
    - Stores metadata in PostgreSQL
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    document_id = str(uuid.uuid4())
    
    # TODO: Implement actual ingestion
    # background_tasks.add_task(process_document, document_id, file)
    
    return {
        "document_id": document_id,
        "filename": file.filename,
        "status": "processing",
        "message": "Document uploaded successfully. Processing in background.",
    }


@router.post("/ingest/batch")
async def ingest_batch(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
):
    """Ingest multiple PDF documents."""
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 files per batch")

    document_ids = []
    for file in files:
        if not file.filename.endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"{file.filename}: Only PDF files supported")
        document_ids.append(str(uuid.uuid4()))

    return {
        "document_ids": document_ids,
        "count": len(document_ids),
        "status": "processing",
    }


@router.get("/ingest/status/{document_id}")
async def ingest_status(document_id: str):
    """Check ingestion status for a document."""
    # TODO: Implement status check
    return {
        "document_id": document_id,
        "status": "completed",
        "chunks_created": 0,
        "embeddings_generated": 0,
    }
