"""Pydantic schemas for API request/response validation."""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


class DocumentBase(BaseModel):
    """Base document schema."""
    filename: str = Field(..., max_length=255)
    content_type: str = Field(default="application/pdf")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DocumentCreate(DocumentBase):
    """Schema for creating a document."""
    pass


class DocumentResponse(DocumentBase):
    """Schema for document response."""
    id: UUID
    status: str
    chunks_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChunkBase(BaseModel):
    """Base chunk schema."""
    document_id: UUID
    chunk_index: int
    text: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChunkCreate(ChunkBase):
    """Schema for creating a chunk."""
    pass


class ChunkResponse(ChunkBase):
    """Schema for chunk response."""
    id: UUID
    embedding: Optional[List[float]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class QueryRequest(BaseModel):
    """Query request schema."""
    question: str = Field(..., min_length=1, max_length=2000)
    top_k: int = Field(10, ge=1, le=50)
    rerank_top_k: int = Field(5, ge=1, le=20)
    stream: bool = True
    filters: Optional[Dict[str, Any]] = None


class Citation(BaseModel):
    """Citation schema."""
    doc_id: UUID
    chunk_id: int
    text: str
    score: float


class QueryResponse(BaseModel):
    """Query response schema."""
    answer: str
    citations: List[Citation]
    latency_ms: int
    request_id: str


class HealthResponse(BaseModel):
    """Health check response schema."""
    status: str
    database: str
    version: str


class StatsResponse(BaseModel):
    """Collection statistics schema."""
    total_documents: int
    total_chunks: int
    vector_dimension: int
    collection_name: str
