from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class Document(BaseModel):
    id: str
    user_id: str
    title: str
    content: str
    document_type: str  # 'doc' or 'excel'
    original_filename: str
    created_at: datetime = datetime.now()
    embeddings: Optional[List[float]] = None

class DocumentCreate(BaseModel):
    title: str
    document_type: str
    original_filename: str

class Query(BaseModel):
    query: str
    document_ids: Optional[List[str]] = None  # If None, search across all documents

class QueryResponse(BaseModel):
    answer: str
    relevant_documents: List[str]
    confidence_score: float