"""
Retriever Module
================
Semantic search over ChromaDB to find relevant document chunks.

Objective:
    - Query a subject's collection with a natural language question
    - Return top-k most relevant chunks with metadata
    - Format context for LLM consumption
"""

from typing import List, Dict, Tuple, Optional
from rag.vector_store import get_or_create_collection
from rag.embeddings import get_embedding_model


def retrieve(
    query: str,
    subject: str,
    k: int = 5,
) -> Tuple[str, List[Dict]]:
    """
    Retrieve relevant document chunks for a query.

    Args:
        query: Natural language question
        subject: Subject collection to search
        k: Number of top results to return

    Returns:
        Tuple of:
            - context_str: Combined text of relevant chunks (for LLM)
            - sources: List of source metadata dicts
    """
    collection = get_or_create_collection(subject)

    # Check if collection has documents
    if collection.count() == 0:
        return "", []

    # Generate query embedding
    embedding_model = get_embedding_model()
    query_embedding = embedding_model.embed_query(query)

    # Query ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    # Process results
    context_parts = []
    sources = []
    seen_sources = set()

    if results and results["documents"] and results["documents"][0]:
        for idx, (doc, metadata, distance) in enumerate(
            zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            )
        ):
            # Build context string with source attribution
            context_parts.append(
                f"[Source: {metadata['source']}, Page: {metadata['page']}]\n{doc}"
            )

            # Track unique sources
            source_key = f"{metadata['source']}_p{metadata['page']}"
            if source_key not in seen_sources:
                seen_sources.add(source_key)
                sources.append(
                    {
                        "source": metadata["source"],
                        "page": metadata["page"],
                        "relevance_score": round(1 - distance, 4),
                    }
                )

    context_str = "\n\n---\n\n".join(context_parts)

    # Sort sources by relevance
    sources.sort(key=lambda x: x["relevance_score"], reverse=True)

    return context_str, sources


def retrieve_for_topic(
    topic: str,
    subject: str,
    k: int = 10,
) -> str:
    """
    Retrieve broader context for a topic (used for quiz/flashcard generation).

    Args:
        topic: Topic or chapter name
        subject: Subject collection to search
        k: Number of chunks to retrieve (higher for broader context)

    Returns:
        Combined context string
    """
    context_str, _ = retrieve(topic, subject, k=k)
    return context_str


def format_sources(sources: List[Dict]) -> str:
    """
    Format source references for display.

    Args:
        sources: List of source metadata dicts

    Returns:
        Formatted markdown string of sources
    """
    if not sources:
        return ""

    formatted = "📚 **Sources:**\n"
    for src in sources:
        score_pct = int(src["relevance_score"] * 100)
        formatted += (
            f"- **{src['source']}** — Page {src['page']} "
            f"(Relevance: {score_pct}%)\n"
        )

    return formatted
