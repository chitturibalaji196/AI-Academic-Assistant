"""
Embeddings Module
=================
Provides embedding generation using Sentence Transformers.

Objective:
    - Load the all-MiniLM-L6-v2 model (384-dimensional, fast, CPU-friendly)
    - Singleton pattern to avoid reloading on every call
    - LangChain-compatible interface for ChromaDB integration
"""

from langchain_huggingface import HuggingFaceEmbeddings

# Model configuration
MODEL_NAME = "all-MiniLM-L6-v2"
MODEL_KWARGS = {"device": "cpu"}
ENCODE_KWARGS = {"normalize_embeddings": True}

# Singleton instance
_embedding_model = None


def get_embedding_model() -> HuggingFaceEmbeddings:
    """
    Get or create the embedding model (singleton).

    Returns:
        HuggingFaceEmbeddings instance ready for use with ChromaDB.

    The model is loaded once and reused across all calls.
    First call may take ~5-10 seconds to download the model (~80MB).
    """
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = HuggingFaceEmbeddings(
            model_name=MODEL_NAME,
            model_kwargs=MODEL_KWARGS,
            encode_kwargs=ENCODE_KWARGS,
        )

    return _embedding_model


def embed_texts(texts: list) -> list:
    """
    Generate embeddings for a list of text strings.

    Args:
        texts: List of text strings to embed

    Returns:
        List of embedding vectors (each 384-dimensional)
    """
    model = get_embedding_model()
    return model.embed_documents(texts)


def embed_query(query: str) -> list:
    """
    Generate embedding for a single query string.

    Args:
        query: The query text

    Returns:
        384-dimensional embedding vector
    """
    model = get_embedding_model()
    return model.embed_query(query)
