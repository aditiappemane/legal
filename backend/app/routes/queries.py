from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from typing import List
import google.generativeai as genai
import traceback
import os
from dotenv import load_dotenv
from ..models.document import Query, QueryResponse
from ..services.auth import get_current_user
from ..db.database import get_db
from ..services.vector_store import vector_store
from ..agents.compliance_agent import analyze_compliance
from ..agents.summary_agent import analyze_document_summary

load_dotenv()

router = APIRouter()

# ==========================================================
# Gemini API Helper
# ==========================================================

def gemini_generate_content(prompt: str, context_docs: list | None = None) -> tuple[str, bool]:
    """
    Generate text using Gemini API (google-generativeai>=0.8.5).
    If it fails, returns a locally summarized fallback.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[gemini] GEMINI_API_KEY not set; using fallback.")
        return _local_summarize_context(prompt, context_docs), False

    try:
        # ✅ Configure Gemini
        genai.configure(api_key=api_key)
        model_name = os.getenv("GEMINI_TEXT_MODEL", "gemini-2.5-flash")

        print(f"[gemini] Using GenerativeModel: {model_name}")
        model = genai.GenerativeModel(model_name)

        # ✅ Generate response
        response = model.generate_content(prompt)

        # ✅ Return text safely
        if hasattr(response, "text") and response.text:
            return response.text, True
        return str(response), True

    except Exception as e:
        print(f"[gemini] Error: {e}")
        traceback.print_exc()
        print("[gemini] Fallback to local summarization.")
        return _local_summarize_context(prompt, context_docs), False


def _local_summarize_context(prompt: str, context_docs: list | None) -> str:
    """Fallback summarization when Gemini API fails."""
    if not context_docs:
        return "No context documents available to generate an answer."

    parts = [f"Question: {prompt}\n\nSummary from top documents:\n"]
    for i, d in enumerate(context_docs[:3]):
        title = d.get("title") or d.get("name") or f"Document {i+1}"
        content = d.get("content") or d.get("text") or ""
        excerpt = (content[:800] + "...") if len(content) > 800 else content
        parts.append(f"{title}:\n{excerpt}\n---\n")

    return "\n".join(parts)


# ==========================================================
# Document Retrieval Helper
# ==========================================================

async def get_relevant_documents(query: str, document_ids: List[str], db, current_user=None) -> List[dict]:
    """Retrieve relevant documents based on query and document IDs using vector similarity."""

    # If frontend provided specific document IDs
    if document_ids:
        print(f"[DEBUG] Fetching MongoDB documents for IDs: {document_ids}")
        docs = []
        for did in document_ids:
            try:
                mongo_doc = await db.documents.find_one({
                    "_id": ObjectId(str(did)),
                    "user_id": current_user["_id"] if current_user else None
                })
            except Exception as e:
                print(f"[DEBUG] Invalid document id {did}: {e}")
                mongo_doc = None
            if mongo_doc:
                mongo_doc["similarity_score"] = 1.0
                docs.append(mongo_doc)
        return docs

    # Otherwise use ChromaDB similarity
    similar_docs = await vector_store.search_similar(query, n_results=5)
    print(f"[DEBUG] Found similar docs: {[doc['id'] for doc in similar_docs]}")

    # Fetch full docs from MongoDB
    full_docs = []
    for doc in similar_docs:
        mongo_doc = await db.documents.find_one({"_id": ObjectId(str(doc["id"]))})
        if mongo_doc:
            mongo_doc["similarity_score"] = doc.get("similarity_score", 0)
            full_docs.append(mongo_doc)
    return full_docs


# ==========================================================
# Main Query Endpoint
# ==========================================================

@router.post("/ask", response_model=QueryResponse)
async def query_documents(
    query: Query,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Handles RAG-based query answering using Gemini + MongoDB + ChromaDB."""
    
    documents = await get_relevant_documents(query.query, query.document_ids, db, current_user)

    if not documents:
        raise HTTPException(status_code=404, detail="No documents found to query")

    # Sort by similarity
    documents.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)

    # Build context string
    context = "\n".join([
        f"Document: {doc.get('title', 'Untitled')}\n"
        f"Relevance: {doc.get('similarity_score', 0):.2%}\n"
        f"Content: {doc.get('content', '')}\n---\n"
        for doc in documents
    ])

    # Build prompt
    prompt = f"""
    Based on the following legal documents, answer the question accurately.

    Question: {query.query}

    Legal Documents:
    {context}

    Please provide a detailed and law-based answer.
    If info is missing, say 'The provided documents do not contain enough information.'
    """

    # Generate response
    answer, used_gemini = gemini_generate_content(prompt, documents)

    # Confidence calculation
    avg_similarity = sum(d.get("similarity_score", 0) for d in documents) / len(documents)
    confidence = 0.2 + 0.7 * avg_similarity + (0.08 if used_gemini else 0)
    confidence = max(0.0, min(0.99, confidence))

    return QueryResponse(
        answer=answer,
        relevant_documents=[str(d["_id"]) for d in documents],
        confidence_score=confidence
    )


# ==========================================================
# Compliance Check Endpoint
# ==========================================================

from fastapi import UploadFile, File

@router.post("/compliance-check")
async def compliance_check(
    document_id: str = None,
    query: str = None,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """
    Run compliance check on a document or query context.
    """
    # Retrieve document text using RAG or direct fetch
    if document_id:
        doc = await db.documents.find_one({"_id": ObjectId(document_id), "user_id": current_user["_id"]})
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        document_text = doc.get("content", "")
    elif query:
        # Use RAG retriever to get context for the query
        from .queries import get_relevant_documents
        docs = await get_relevant_documents(query, [], db, current_user)
        document_text = "\n".join([d.get("content", "") for d in docs])
    else:
        raise HTTPException(status_code=400, detail="Must provide document_id or query")

    api_key = os.getenv("GEMINI_API_KEY")
    result = analyze_compliance(document_text, api_key)
    return result


@router.post("/document-summary")
async def document_summary(
    document_id: str = None,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """
    Generate an executive summary for a legal document.
    """
    if not document_id:
        raise HTTPException(status_code=400, detail="Document ID is required")

    doc = await db.documents.find_one({"_id": ObjectId(document_id), "user_id": current_user["_id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    document_text = doc.get("content", "")
    api_key = os.getenv("GEMINI_API_KEY")
    
    result = analyze_document_summary(document_text, api_key)
    return result


@router.post("/document-summary-debug")
async def document_summary_debug(payload: dict):
    """
    Temporary debug route for local testing only.
    Accepts JSON body: { "document_text": "..." }
    No authentication. Remove in production.
    """
    document_text = payload.get("document_text")
    if not document_text:
        raise HTTPException(status_code=400, detail="document_text is required in request body")
    api_key = os.getenv("GEMINI_API_KEY")
    result = analyze_document_summary(document_text, api_key)
    return result

