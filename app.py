"""
AI Academic Assistant — Main Application
==========================================
Home page with PDF upload, processing pipeline, and feature dashboard.
"""

import streamlit as st
from pathlib import Path

# Page configuration — MUST be the first Streamlit command
st.set_page_config(
    page_title="AI Academic Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "AI Academic Assistant — RAG-based Learning Platform",
    },
)

from utils.helpers import (
    init_session_state,
    inject_custom_css,
    render_header,
    render_gradient_divider,
    render_feature_card,
    render_stat_card,
    render_status_badge,
    get_all_subjects,
    PREDEFINED_SUBJECTS,
)
from rag.pdf_loader import (
    save_uploaded_files,
    load_all_pdfs,
    get_uploaded_files,
    delete_uploaded_file,
)
from rag.text_splitter import split_documents
from rag.vector_store import add_documents, get_collection_stats

# ──────────────────────────────────────────────────────────────
# Initialize
# ──────────────────────────────────────────────────────────────
init_session_state()
inject_custom_css()

# ──────────────────────────────────────────────────────────────
# Sidebar — Subject Selection & File Upload
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎓 Academic Assistant")
    render_gradient_divider()

    # Subject selection
    st.markdown("### 📚 Select Subject")
    subjects = get_all_subjects()

    # Find the index of the currently selected subject
    current = st.session_state.get("selected_subject", subjects[0] if subjects else "")
    try:
        default_idx = subjects.index(current)
    except ValueError:
        default_idx = 0

    selected_subject = st.selectbox(
        "Choose a subject",
        options=subjects,
        index=default_idx,
        label_visibility="collapsed",
    )
    st.session_state.selected_subject = selected_subject

    # Custom subject
    with st.expander("➕ Add Custom Subject"):
        custom_subject = st.text_input(
            "Subject Name",
            placeholder="e.g., Data Structures",
            key="custom_subject_input",
        )
        if st.button("Add Subject", key="add_subject_btn", use_container_width=True):
            if custom_subject and custom_subject.strip():
                name = custom_subject.strip()
                # Ensure custom_subjects exists
                if "custom_subjects" not in st.session_state:
                    st.session_state["custom_subjects"] = []
                # Add to list — must create a NEW list for Streamlit to detect the change
                current = st.session_state["custom_subjects"]
                if name not in current:
                    st.session_state["custom_subjects"] = current + [name]
                # Create the upload directory so it persists
                from rag.pdf_loader import ensure_upload_dir
                ensure_upload_dir(name)
                # Set selected subject and rerun
                st.session_state["selected_subject"] = name
                st.rerun()
            else:
                st.warning("Please enter a subject name.")

    render_gradient_divider()

    # File upload
    st.markdown("### 📄 Upload PDFs")
    uploaded_files = st.file_uploader(
        "Upload academic PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploader",
        label_visibility="collapsed",
    )

    if uploaded_files:
        if st.button(
            "🚀 Process Documents",
            key="process_btn",
            use_container_width=True,
            type="primary",
        ):
            with st.status("Processing documents...", expanded=True) as status:
                subject = st.session_state.selected_subject

                # Step 1: Save files
                st.write("📁 Saving uploaded files...")
                saved_paths = save_uploaded_files(uploaded_files, subject)
                st.write(f"✅ Saved {len(saved_paths)} file(s)")

                # Step 2: Extract text
                st.write("📖 Extracting text from PDFs...")
                documents = load_all_pdfs(subject)
                st.write(f"✅ Extracted {len(documents)} pages")

                if documents:
                    # Step 3: Chunk text
                    st.write("✂️ Splitting into chunks...")
                    chunks = split_documents(documents)
                    st.write(f"✅ Created {len(chunks)} chunks")

                    # Step 4: Generate embeddings & store
                    st.write("🧠 Generating embeddings & storing in vector DB...")
                    num_stored = add_documents(subject, chunks)
                    st.write(f"✅ Stored {num_stored} chunks in ChromaDB")

                    st.session_state.documents_processed = True
                    status.update(
                        label="✅ Processing complete!", state="complete"
                    )
                else:
                    status.update(
                        label="⚠️ No text extracted from PDFs",
                        state="error",
                    )

    render_gradient_divider()

    # Uploaded files list
    st.markdown("### 📋 Uploaded Files")
    current_files = get_uploaded_files(st.session_state.selected_subject)
    if current_files:
        for idx, fname in enumerate(current_files):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"📄 {fname}")
            with col2:
                if st.button(
                    "🗑️",
                    key=f"del_{idx}_{fname}",
                    help=f"Delete {fname}",
                ):
                    delete_uploaded_file(
                        fname, st.session_state.selected_subject
                    )
                    st.rerun()
    else:
        st.markdown(
            '<span class="status-badge status-empty">No files uploaded</span>',
            unsafe_allow_html=True,
        )

    render_gradient_divider()

    # Collection stats
    stats = get_collection_stats(st.session_state.selected_subject)
    if stats["exists"]:
        render_status_badge(
            f"✅ {stats['total_chunks']} chunks indexed", ready=True
        )
    else:
        render_status_badge("⏳ No documents indexed", ready=False)


# ──────────────────────────────────────────────────────────────
# Main Content — Dashboard
# ──────────────────────────────────────────────────────────────
render_header(
    "🎓 AI Academic Assistant",
    "Your intelligent study companion powered by RAG & Google Gemini",
)

render_gradient_divider()

# ── Stats Row ──
st.markdown("### 📊 Dashboard")
col1, col2, col3, col4 = st.columns(4)

all_subjects = get_all_subjects()
total_subjects = len(all_subjects)
total_files = sum(
    len(get_uploaded_files(s)) for s in all_subjects
)
stats = get_collection_stats(st.session_state.selected_subject)
total_chunks = stats["total_chunks"]
chat_count = len(st.session_state.get("chat_history", []))

with col1:
    render_stat_card(str(total_subjects), "Subjects")
with col2:
    render_stat_card(str(total_files), "PDFs Uploaded")
with col3:
    render_stat_card(str(total_chunks), "Chunks Indexed")
with col4:
    render_stat_card(str(chat_count // 2), "Conversations")

st.markdown("")

# ── Feature Cards ──
st.markdown("### ✨ Features")

col1, col2 = st.columns(2)

with col1:
    render_feature_card(
        "💬",
        "Academic Chat",
        "Ask questions from your uploaded notes and get precise answers with "
        "source references. Supports 2-mark, 5-mark, and 10-mark answer formats.",
    )
    render_feature_card(
        "📝",
        "Quiz Generator",
        "Generate multiple-choice questions from your study material. "
        "Test your knowledge with auto-generated quizzes and explanations.",
    )

with col2:
    render_feature_card(
        "🗂️",
        "Flashcards",
        "Create question-answer flashcards from your notes for quick "
        "revision. Navigate through cards with flip animations.",
    )
    render_feature_card(
        "📅",
        "Study Planner",
        "Generate personalized day-by-day study schedules based on your "
        "subjects, exam dates, and available study hours.",
    )

render_gradient_divider()

# ── Quick Start Guide ──
st.markdown("### 🚀 Quick Start")

st.markdown(
    """
    <div class="feature-card">
        <h3>Getting Started in 3 Steps</h3>
        <p>
            <strong>Step 1:</strong> Select a subject from the sidebar (or create a custom one)<br>
            <strong>Step 2:</strong> Upload your PDF documents (notes, syllabi, question papers)<br>
            <strong>Step 3:</strong> Click "Process Documents" and start using any feature!
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Current Subject Status ──
st.markdown("")
current = st.session_state.selected_subject
files = get_uploaded_files(current)

if files:
    st.success(
        f"📚 **{current}** — {len(files)} PDF(s) uploaded, "
        f"{stats['total_chunks']} chunks indexed. Ready to use! "
        f"Navigate to **Chat**, **Quiz**, **Flashcards**, or **Study Planner** from the sidebar."
    )
else:
    st.info(
        f"📂 **{current}** — No PDFs uploaded yet. "
        f"Upload your study materials using the sidebar to get started."
    )

# ── Footer ──
st.markdown("")
render_gradient_divider()
st.markdown(
    """
    <div style="text-align: center; color: #64748B; font-size: 0.85rem; padding: 1rem 0;">
        Built with ❤️ using Streamlit, LangChain, ChromaDB & Google Gemini<br>
        <span style="color: #6C63FF;">AI Academic Assistant</span> — Your Smart Study Companion
    </div>
    """,
    unsafe_allow_html=True,
)
