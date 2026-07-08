"""
Vector Store Module
===================
ChromaDB integration for storing and managing document embeddings.

Objective:
    - One collection per subject for clean separation
    - Add document chunks with metadata
    - Persist data to disk
    - List/delete collections
"""

from typing import List, Dict, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings
from rag.embeddings import get_embedding_model

# ChromaDB persistence directory
CHROMA_DIR = Path("chroma_db")


def get_chroma_client() -> chromadb.PersistentClient:
    """Get or create the ChromaDB persistent client."""
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(
        path=str(CHROMA_DIR),
        settings=Settings(anonymized_telemetry=False),
    )


def get_or_create_collection(subject: str):
    """
    Get or create a ChromaDB collection for a subject.

    Args:
        subject: Subject name (used as collection name)

    Returns:
        ChromaDB Collection object
    """
    client = get_chroma_client()
    # Sanitize the collection name (ChromaDB requires specific format)
    collection_name = sanitize_collection_name(subject)
    return client.get_or_create_collection(
        name=collection_name,
        metadata={"subject": subject},
    )


def sanitize_collection_name(name: str) -> str:
    """
    Sanitize a name for use as a ChromaDB collection name.
    Must be 3-63 chars, start/end with alphanumeric, contain only
    alphanumeric, underscores, or hyphens.
    """
    # Replace spaces and special chars with underscores
    sanitized = ""
    for char in name:
        if char.isalnum() or char in ("_", "-"):
            sanitized += char
        else:
            sanitized += "_"

    # Ensure it starts and ends with alphanumeric
    sanitized = sanitized.strip("_-")

    # Ensure minimum length
    if len(sanitized) < 3:
        sanitized = sanitized + "_col"

    # Truncate to max length
    sanitized = sanitized[:63]

    return sanitized


def add_documents(subject: str, chunks: List[Dict]) -> int:
    """
    Add document chunks to a subject's collection.

    Args:
        subject: Subject name
        chunks: List of chunk dicts with 'text', 'page', 'source', 'chunk_id'

    Returns:
        Number of chunks added
    """
    if not chunks:
        return 0

    collection = get_or_create_collection(subject)
    embedding_model = get_embedding_model()

    # Prepare data for ChromaDB
    texts = [chunk["text"] for chunk in chunks]
    ids = [chunk["chunk_id"] for chunk in chunks]
    metadatas = [
        {
            "source": chunk["source"],
            "page": chunk["page"],
            "subject": subject,
        }
        for chunk in chunks
    ]

    # Generate embeddings
    embeddings = embedding_model.embed_documents(texts)

    # Add to collection in batches (ChromaDB handles dedup by ID)
    batch_size = 100
    for i in range(0, len(texts), batch_size):
        end = min(i + batch_size, len(texts))
        collection.upsert(
            ids=ids[i:end],
            documents=texts[i:end],
            embeddings=embeddings[i:end],
            metadatas=metadatas[i:end],
        )

    return len(texts)


def get_collection_stats(subject: str) -> Dict:
    """Get statistics about a subject's collection."""
    try:
        collection = get_or_create_collection(subject)
        count = collection.count()
        return {
            "subject": subject,
            "total_chunks": count,
            "exists": count > 0,
        }
    except Exception:
        return {
            "subject": subject,
            "total_chunks": 0,
            "exists": False,
        }


def delete_collection(subject: str) -> bool:
    """Delete a subject's collection entirely."""
    try:
        client = get_chroma_client()
        collection_name = sanitize_collection_name(subject)
        client.delete_collection(name=collection_name)
        return True
    except Exception:
        return False


def list_collections() -> List[str]:
    """List all existing collection names."""
    try:
        client = get_chroma_client()
        collections = client.list_collections()
        return [col.name for col in collections]
    except Exception:
        return []
