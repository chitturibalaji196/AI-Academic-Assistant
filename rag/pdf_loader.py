"""
PDF Loader Module
=================
Handles uploading, saving, and extracting text from PDF files.

Objective:
    - Save uploaded PDFs to organized subject folders
    - Extract text from each page with metadata (source, page number)
    - Handle large documents and error cases gracefully
    - Use PyMuPDF (fitz) as primary extractor with pypdf fallback
"""

import os
from pathlib import Path
from typing import List, Dict, Optional
import streamlit as st

# Base upload directory
UPLOAD_DIR = Path("uploads")


def ensure_upload_dir(subject: str = "General") -> Path:
    """Create and return the upload directory for a given subject."""
    subject_dir = UPLOAD_DIR / subject
    subject_dir.mkdir(parents=True, exist_ok=True)
    return subject_dir


def save_uploaded_files(
    uploaded_files: list, subject: str = "General"
) -> List[str]:
    """
    Save uploaded Streamlit files to disk.

    Args:
        uploaded_files: List of Streamlit UploadedFile objects
        subject: Subject category for organization

    Returns:
        List of saved file paths
    """
    saved_paths = []
    subject_dir = ensure_upload_dir(subject)

    for uploaded_file in uploaded_files:
        file_path = subject_dir / uploaded_file.name

        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        saved_paths.append(str(file_path))

    return saved_paths


def _extract_with_fitz(pdf_path: str) -> List[Dict]:
    """
    Extract text using PyMuPDF (fitz) — handles complex layouts,
    embedded fonts, and text layers on scanned PDFs much better than pypdf.
    """
    import fitz  # PyMuPDF

    documents = []
    file_name = Path(pdf_path).name

    doc = fitz.open(pdf_path)
    total_pages = len(doc)

    for page_num in range(total_pages):
        page = doc[page_num]
        text = page.get_text("text")

        if text and text.strip():
            documents.append(
                {
                    "text": text.strip(),
                    "page": page_num + 1,
                    "source": file_name,
                    "total_pages": total_pages,
                }
            )

    doc.close()
    return documents


def _extract_with_pypdf(pdf_path: str) -> List[Dict]:
    """Fallback text extraction using pypdf."""
    from pypdf import PdfReader

    documents = []
    file_name = Path(pdf_path).name

    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text and text.strip():
            documents.append(
                {
                    "text": text.strip(),
                    "page": page_num,
                    "source": file_name,
                    "total_pages": total_pages,
                }
            )

    return documents


def extract_text_from_pdf(pdf_path: str) -> List[Dict]:
    """
    Extract text from a PDF file, page by page.

    Tries PyMuPDF (fitz) first for better extraction quality,
    then falls back to pypdf if fitz is not available.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        List of dicts with keys: 'text', 'page', 'source'

    Each dict represents one page of extracted content.
    """
    file_name = Path(pdf_path).name

    # Try PyMuPDF first (much better for complex/scanned PDFs)
    try:
        documents = _extract_with_fitz(pdf_path)
        if documents:
            return documents
    except ImportError:
        pass  # fitz not installed, fall through to pypdf
    except Exception as e:
        st.warning(f"⚠️ PyMuPDF failed for **{file_name}**, trying pypdf... ({e})")

    # Fallback to pypdf
    try:
        documents = _extract_with_pypdf(pdf_path)
        if documents:
            return documents
    except Exception as e:
        st.warning(f"⚠️ Could not read **{file_name}**: {str(e)}")

    return []


def load_all_pdfs(subject: str = "General") -> List[Dict]:
    """
    Load and extract text from all PDFs in a subject directory.

    Args:
        subject: Subject folder to load from

    Returns:
        Combined list of page documents from all PDFs
    """
    subject_dir = ensure_upload_dir(subject)
    all_documents = []

    pdf_files = list({p.resolve(): p for p in subject_dir.glob("*.pdf")}.values())

    if not pdf_files:
        return all_documents

    for pdf_path in sorted(pdf_files):
        docs = extract_text_from_pdf(str(pdf_path))
        all_documents.extend(docs)

    return all_documents


def get_uploaded_files(subject: str = "General") -> List[str]:
    """Return list of uploaded PDF filenames for a subject."""
    subject_dir = ensure_upload_dir(subject)
    files = list({p.resolve(): p for p in subject_dir.glob("*.pdf")}.values())
    # Deduplicate by filename (case-insensitive on Windows)
    seen = set()
    unique = []
    for f in sorted(files):
        key = f.name.lower()
        if key not in seen:
            seen.add(key)
            unique.append(f.name)
    return unique


def delete_uploaded_file(filename: str, subject: str = "General") -> bool:
    """Delete a specific uploaded file."""
    file_path = UPLOAD_DIR / subject / filename
    if file_path.exists():
        file_path.unlink()
        return True
    return False


def get_all_subjects() -> List[str]:
    """Return list of subjects that have directories in UPLOAD_DIR."""
    if not UPLOAD_DIR.exists():
        return []
    return [
        d.name
        for d in sorted(UPLOAD_DIR.iterdir())
        if d.is_dir()
    ]
