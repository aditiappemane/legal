from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
import google.generativeai as genai
from typing import List
import os
from dotenv import load_dotenv
from ..models.document import Query, QueryResponse
from ..services.auth import get_current_user
from ..db.database import get_db
from ..services.vector_store import vector_store

load_dotenv()

router = APIRouter()

def gemini_generate_content(prompt: str) -> str:
    """
    Robust Gemini content generation: tries several API entrypoints, falls back to echo.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[gemini] GEMINI_API_KEY not set; using fallback response.")
        return "Gemini API key not set. Cannot generate answer."
def gemini_generate_content(prompt: str, context_docs: list | None = None) -> tuple[str, bool]:
    """
    Robust Gemini content generation: tries several API entrypoints.
    Returns a tuple(answer_text, used_gemini_boolean).
    If Gemini is unavailable or fails, returns a synthesized answer built from the
    provided `context_docs` (list of dicts with 'title' and 'content').
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[gemini] GEMINI_API_KEY not set; using local fallback.")
        return _local_summarize_context(prompt, context_docs), False

    try:
        genai.configure(api_key=api_key)
    except Exception as e:
        print(f"[gemini] configure failed: {e}; using local fallback.")
        return _local_summarize_context(prompt, context_docs), False

    # Try multiple SDK entrypoints in a safe order.
    try:
        # genai.generate (newer SDKs)
        if hasattr(genai, "generate"):
            try:
                resp = genai.generate(model=os.getenv("GEMINI_TEXT_MODEL", "gemini-pro"), input=prompt)
                # multiple response shapes exist across SDK versions
                if isinstance(resp, dict):
                    # try extract known path
                    out = resp.get("output")
                    if out and isinstance(out, list) and len(out) > 0:
                        content = out[0].get("content")
                        if content and isinstance(content, list) and len(content) > 0:
                            txt = content[0].get("text")
                            if txt:
                                return txt, True
                    # fallback to stringifying
                    return str(resp), True
                else:
                    try:
                        return resp.output[0].content[0].text, True
                    except Exception:
                        return str(resp), True
            except Exception as e:
                print(f"[gemini] genai.generate failed: {e}")

        # genai.generate_content (older/newer variants)
        if hasattr(genai, "generate_content"):
            try:
                resp = genai.generate_content(model=os.getenv("GEMINI_TEXT_MODEL", "gemini-pro"), input=prompt)
                if hasattr(resp, "text"):
                    return resp.text, True
                return str(resp), True
            except Exception as e:
                print(f"[gemini] generate_content failed: {e}")

        # genai.GenerativeModel (SDKs that expose model objects)
        if hasattr(genai, "GenerativeModel"):
            try:
                model_name = os.getenv("GEMINI_TEXT_MODEL", "gemini-pro")
                model = genai.GenerativeModel(model_name)
                resp = model.generate_content(prompt)
                if hasattr(resp, "text"):
                    return resp.text, True
                return str(resp), True
            except Exception as e:
                print(f"[gemini] GenerativeModel.generate_content failed: {e}")

        # If none of the above worked, attempt a lower-level "generate_text" if present
        if hasattr(genai, "generate_text"):
            try:
                resp = genai.generate_text(model=os.getenv("GEMINI_TEXT_MODEL", "gemini-pro"), text=prompt)
                return getattr(resp, "text", str(resp)), True
            except Exception as e:
                print(f"[gemini] generate_text failed: {e}")

    except Exception as e:
        print(f"[gemini] unexpected failure while generating: {e}")

    # If all attempts failed, fall back to a local summarization of the context docs
    print("[gemini] all generation attempts failed; using local fallback.")
    return _local_summarize_context(prompt, context_docs), False


def _local_summarize_context(prompt: str, context_docs: list | None) -> str:
    """Simple fallback that composes an answer from the retrieved documents.
    This isn't an LLM answer but provides concrete content so the user gets
    an actionable result instead of a generic fallback.
    """
    if not context_docs:
        return "No context documents available to generate an answer."

    parts = [f"Question: {prompt}\n\nSummary from top documents:\n"]
    # include top 3 documents' title and a short extract
    for i, d in enumerate(context_docs[:3]):
        title = d.get("title") or d.get("name") or f"Document {i+1}"
        content = d.get("content") or d.get("text") or ""
        excerpt = (content[:800] + "...") if len(content) > 800 else content
        parts.append(f"{title}: {excerpt}\n---\n")

    parts.append("\nNote: This answer was synthesized from the document texts because the Gemini API was unavailable or returned an error. For a more fluent explanation enable the Gemini API in your .env and ensure the SDK is compatible.")
    return "\n".join(parts)

async def get_relevant_documents(query: str, document_ids: List[str], db) -> List[dict]:
    """Retrieve relevant documents based on query and document IDs using vector similarity"""
    # Get similar documents from ChromaDB
    similar_docs = await vector_store.search_similar(query, n_results=5)
    print(f"[DEBUG] document_ids from frontend: {document_ids}")
    print(f"[DEBUG] similar_docs from vector store: {[doc['id'] for doc in similar_docs]}")
    # Filter by document_ids if provided
    if document_ids:
        # Ensure all IDs are strings for comparison
        document_ids = [str(did) for did in document_ids]
        similar_docs = [doc for doc in similar_docs if str(doc["id"]) in document_ids]
    print(f"[DEBUG] matched_docs after filtering: {[doc['id'] for doc in similar_docs]}")
    # Fetch full documents from MongoDB
    full_docs = []
    for doc in similar_docs:
        mongo_doc = await db.documents.find_one({"_id": ObjectId(str(doc["id"]))})
        if mongo_doc:
            mongo_doc["similarity_score"] = doc["similarity_score"]
            full_docs.append(mongo_doc)
    print(f"[DEBUG] full_docs returned: {[str(doc['_id']) for doc in full_docs]}")
    return full_docs

@router.post("/ask", response_model=QueryResponse)
async def query_documents(
    query: Query,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    # Get relevant documents
    documents = await get_relevant_documents(query.query, query.document_ids, db)
    
    if not documents:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No documents found to query"
        )
    
    # Sort documents by similarity score
    documents.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)
    
    # Prepare context for Gemini with similarity scores
    context_parts = []
    for doc in documents:
        context_parts.append(f"""
        Document: {doc.get('title', 'Untitled')}
        Relevance: {doc.get('similarity_score', 0):.2%}
        Content: {doc['content']}
        ---
        """)
    context = "\n".join(context_parts)
    
    # Prepare prompt
    prompt = f"""
    Based on the following legal documents (sorted by relevance), please answer this question:
    
    Question: {query.query}
    
    Legal Documents:
    {context}
    
    Please provide a detailed answer based on the information in these documents.
    If the information is not available in the documents, please state that clearly.
    Cite specific documents when referencing information.
    """
    
    # Generate response using Gemini (or local fallback). Pass the retrieved
    # documents so the fallback can compose an answer if Gemini fails.
    answer, used_gemini = gemini_generate_content(prompt, documents)

    # Calculate average confidence based on similarity scores
    avg_similarity = sum(doc.get("similarity_score", 0) for doc in documents) / len(documents) if documents else 0
    # Scale and bias the confidence for better user-facing values. This maps
    # similarity (0..1) into a more realistic confidence band and slightly
    # boosts confidence when the Gemini API actually produced the answer.
    confidence = 0.2 + 0.7 * avg_similarity
    if used_gemini:
        confidence += 0.08
    # clamp
    confidence = max(0.0, min(0.99, confidence))

    return QueryResponse(
        answer=answer,
        relevant_documents=[str(doc["_id"]) for doc in documents],
        confidence_score=confidence
    )