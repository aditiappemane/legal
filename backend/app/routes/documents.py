from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from bson import ObjectId
import docx
import pandas as pd
import io
import datetime
from typing import List
from ..models.document import Document, DocumentCreate, Query, QueryResponse
from ..services.auth import get_current_user
from ..db.database import get_db
from ..services.vector_store import vector_store
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

router = APIRouter()

async def process_document(file: UploadFile, document_type: str) -> str:
    """Process uploaded document and extract text content"""
    try:
        if document_type == "doc":
            doc = docx.Document(io.BytesIO(await file.read()))
            return "\n".join([paragraph.text for paragraph in doc.paragraphs])
        elif document_type == "excel":
            df = pd.read_excel(io.BytesIO(await file.read()))
            return df.to_string()
        elif document_type == "pdf":
            if not PyPDF2:
                return "PDF support requires PyPDF2. Please install it in your backend environment."
            try:
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(await file.read()))
                text = "\n".join(page.extract_text() or "" for page in pdf_reader.pages)
                if not text.strip():
                    return "No extractable text found in PDF."
                return text
            except Exception as e:
                return f"Error extracting text from PDF: {e}"
        elif document_type == "txt":
            return (await file.read()).decode("utf-8")
        else:
            return "Unsupported file type or missing parser."
    except Exception as e:
        return f"Error processing document: {e}"

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    title: str = None,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    # Determine document type
    filename = file.filename.lower()
    if filename.endswith((".doc", ".docx")):
        document_type = "doc"
    elif filename.endswith((".xls", ".xlsx")):
        document_type = "excel"
    elif filename.endswith(".pdf"):
        document_type = "pdf"
    elif filename.endswith(".txt"):
        document_type = "txt"
    else:
        document_type = "unknown"

    # Process document
    content = await process_document(file, document_type)

    # Generate embeddings and store in ChromaDB
    doc_id = str(ObjectId())
    embeddings = await vector_store.add_document(
        document_id=doc_id,
        content=content,
        metadata={
            "user_id": str(current_user["_id"]),
            "title": title or file.filename,
            "document_type": document_type
        }
    )

    # Create document record
    document = {
        "_id": ObjectId(doc_id),
        "user_id": current_user["_id"],
        "title": title or file.filename,
        "content": content,
        "document_type": document_type,
        "original_filename": file.filename,
        "created_at": datetime.datetime.utcnow(),
        "embeddings": embeddings
    }

    await db.documents.insert_one(document)

    # Return only document id and title for frontend navigation
    return {
        "id": doc_id,
        "title": document["title"]
    }

@router.get("/list", response_model=List[Document])
async def list_documents(
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    cursor = db.documents.find({"user_id": current_user["_id"]})
    documents = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        # Ensure user_id is a string for Pydantic validation
        if isinstance(doc["user_id"], ObjectId):
            doc["user_id"] = str(doc["user_id"])
        documents.append(doc)
    return documents

@router.get("/{document_id}", response_model=Document)
async def get_document(
    document_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    # Remove any extra quotes from document_id
    clean_id = document_id.strip('"')
    document = await db.documents.find_one({
        "_id": ObjectId(clean_id),
        "user_id": current_user["_id"]
    })
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    document["id"] = str(document.pop("_id"))
    # Ensure user_id is a string for Pydantic validation
    if isinstance(document["user_id"], ObjectId):
        document["user_id"] = str(document["user_id"])
    return document