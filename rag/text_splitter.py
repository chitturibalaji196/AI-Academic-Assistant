"""
Text Splitter Module
====================
Splits extracted PDF text into overlapping chunks for embedding.

Objective:
    - Break large documents into manageable chunks
    - Maintain overlap for context continuity
    - Preserve metadata (source file, page number) on each chunk
"""

from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Default chunking parameters
DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 200


def create_text_splitter(
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> RecursiveCharacterTextSplitter:
    """
    Create a text splitter with specified parameters.

    Uses RecursiveCharacterTextSplitter which tries to split on
    paragraph breaks, then sentences, then words — preserving
    semantic coherence as much as possible.
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
        is_separator_regex=False,
    )


def split_documents(
    documents: List[Dict],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> List[Dict]:
    """
    Split a list of page documents into smaller chunks.

    Args:
        documents: List of dicts with 'text', 'page', 'source' keys
                   (output from pdf_loader.extract_text_from_pdf)
        chunk_size: Maximum characters per chunk
        chunk_overlap: Overlap between consecutive chunks

    Returns:
        List of chunk dicts with keys:
            - 'text': The chunk text
            - 'page': Original page number
            - 'source': Source filename
            - 'chunk_id': Unique chunk identifier
    """
    splitter = create_text_splitter(chunk_size, chunk_overlap)
    chunks = []
    chunk_counter = 0

    for doc in documents:
        text = doc["text"]
        page = doc["page"]
        source = doc["source"]

        # Split the page text into chunks
        text_chunks = splitter.split_text(text)

        for chunk_text in text_chunks:
            chunks.append(
                {
                    "text": chunk_text,
                    "page": page,
                    "source": source,
                    "chunk_id": f"{source}_p{page}_c{chunk_counter}",
                }
            )
            chunk_counter += 1

    return chunks
