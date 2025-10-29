import chromadb
import os
from typing import List, Dict
import google.generativeai as genai
from dotenv import load_dotenv
import numpy as np

load_dotenv()

class VectorStore:
    def __init__(self):
        # Initialize ChromaDB client with new architecture
        try:
            self.client = chromadb.PersistentClient(path="chroma_db")
        except:
            # Fallback to old API if PersistentClient is not available
            self.client = chromadb.Client(path="chroma_db")
        
        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name="legal_documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize Gemini (optional). If the API key is not set we won't fail
        # at import time; the code will fall back to a deterministic embedding.
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model = None
        # Allow override via env; default to legacy embedding model
        self.embedding_model_name = os.getenv("GEMINI_EMBEDDING_MODEL", "models/embedding-001")
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                # Try to obtain a model object if the SDK exposes it
                try:
                    self.model = genai.get_embedding_model(self.embedding_model_name)
                except Exception:
                    # older sdk may expose a get_embeddings entrypoint; keep model None and rely on get_embeddings later
                    self.model = None
            except Exception as e:
                print(f"[vector_store] Gemini embedding API not available or failed, using hash fallback: {e}")
                self.model = None

        # Do not instantiate a model object at import-time. The google.generativeai
        # package exposes different interfaces across versions (embeddings, generate, etc.).
        # We'll call the embeddings API dynamically inside `get_embedding` and fall
        # back to a deterministic hash if the embedding API is not available.
        self.embedding_dimension = int(os.getenv("EMBEDDING_DIMENSION", "768"))

    def _get_hash_embedding(self, text: str) -> List[float]:
        """Generate a deterministic embedding using hash function"""
        import hashlib
        hash_object = hashlib.sha256(text.encode())
        hash_bytes = hash_object.digest()
        
        embedding = []
        for i in range(self.embedding_dimension):
            byte_val = hash_bytes[i % len(hash_bytes)]
            embedding.append((byte_val / 128.0) - 1.0)
        return embedding

    async def get_embedding(self, text: str) -> List[float]:
        """
        Get embeddings using Gemini Flash model or fallback to hash-based if API fails
        """
        if not self.model:
            # If model object wasn't constructed above, try using genai.get_embeddings fallback
            try:
                if hasattr(genai, "get_embeddings"):
                    resp = genai.get_embeddings(model=self.embedding_model_name, input=text)
                    # response shape may vary
                    if isinstance(resp, dict) and "data" in resp:
                        return resp["data"][0]["embedding"]
                    elif hasattr(resp, "embedding"):
                        return resp.embedding
            except Exception:
                pass
            print("[vector_store] Using hash-based fallback for embeddings (no API key or model)")
            return self._get_hash_embedding(text)
            
        try:
            # Use Gemini embedding API if available
            if self.model:
                embedding = self.model.embed(text)
                return embedding["embedding"]
            # Fallback to hash if embedding API is not available
            print("[vector_store] Gemini embedding API not available or failed, using hash fallback")
            return self._get_hash_embedding(text)
        except Exception as e:
            print(f"[vector_store] embedding generation failed: {e}")
            return self._get_hash_embedding(text)
    
    async def add_document(self, document_id: str, content: str, metadata: Dict = None):
        """
        Add a document to the vector store
        """
        # Generate embeddings for the content
        embeddings = await self.get_embedding(content)
        
        # Add to ChromaDB
        self.collection.add(
            embeddings=[embeddings],  # ChromaDB expects a list of embeddings
            documents=[content],
            ids=[document_id],
            metadatas=[metadata or {}]
        )
        
        # Only persist if method exists (handle both old and new ChromaDB versions)
        if hasattr(self.client, 'persist'):
            self.client.persist()
        
        return embeddings

    async def search_similar(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for similar documents using the query
        """
        # Generate query embedding
        query_embedding = await self.get_embedding(query)
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results
        documents = []
        for idx, (doc_id, document, distance) in enumerate(zip(
            results['ids'][0],
            results['documents'][0],
            results['distances'][0]
        )):
            documents.append({
                "id": doc_id,
                "content": document,
                "similarity_score": 1 - distance  # Convert distance to similarity score
            })
        
        return documents

    def delete_document(self, document_id: str):
        """
        Delete a document from the vector store
        """
        self.collection.delete(ids=[document_id])
        self.client.persist()

# Create a singleton instance
vector_store = VectorStore()