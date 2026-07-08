"""
Chat Page — Academic Chat Assistant
====================================
Ask questions from uploaded notes with context-based answers,
source references, and multiple answer modes.
"""

import streamlit as st

st.set_page_config(
    page_title="Chat — AI Academic Assistant",
    page_icon="💬",
    layout="wide",
)

from utils.helpers import (
    init_session_state,
    inject_custom_css,
    render_header,
    render_gradient_divider,
    render_status_badge,
    get_all_subjects,
)
from rag.retriever import retrieve, format_sources
from rag.generator import generate_answer
from rag.vector_store import get_collection_stats

# ──────────────────────────────────────────────────────────────
# Initialize
# ──────────────────────────────────────────────────────────────
init_session_state()
inject_custom_css()

# ──────────────────────────────────────────────────────────────
# Sidebar — Settings
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💬 Chat Settings")
    render_gradient_divider()

    # Subject selection
    subjects = get_all_subjects()
    selected_subject = st.selectbox(
        "📚 Subject",
        options=subjects,
        index=(
            subjects.index(st.session_state.selected_subject)
            if st.session_state.selected_subject in subjects
            else 0
        ),
        key="chat_subject",
    )
    st.session_state.selected_subject = selected_subject

    # Collection status
    stats = get_collection_stats(selected_subject)
    if stats["exists"]:
        render_status_badge(
            f"✅ {stats['total_chunks']} chunks ready", ready=True
        )
    else:
        render_status_badge("⚠️ No documents — upload PDFs first", ready=False)

    render_gradient_divider()

    # Answer mode
    st.markdown("### 🎯 Answer Mode")
    answer_mode = st.radio(
        "Select answer format",
        options=[
            "Default",
            "2-Mark Answer",
            "5-Mark Answer",
            "10-Mark Answer",
            "Important Questions",
            "Short Notes",
        ],
        key="answer_mode",
        label_visibility="collapsed",
    )

    # Map display names to internal mode keys
    mode_map = {
        "Default": "default",
        "2-Mark Answer": "2-mark",
        "5-Mark Answer": "5-mark",
        "10-Mark Answer": "10-mark",
        "Important Questions": "important-questions",
        "Short Notes": "short-notes",
    }
    current_mode = mode_map[answer_mode]

    render_gradient_divider()

    # Retrieval settings
    with st.expander("⚙️ Advanced Settings"):
        num_chunks = st.slider(
            "Number of context chunks",
            min_value=3,
            max_value=15,
            value=5,
            key="num_chunks",
        )

    render_gradient_divider()

    # Clear chat
    if st.button(
        "🗑️ Clear Chat History",
        use_container_width=True,
        key="clear_chat",
    ):
        st.session_state.chat_history = []
        st.rerun()


# ──────────────────────────────────────────────────────────────
# Main Content
# ──────────────────────────────────────────────────────────────
render_header("💬 Academic Chat", f"Asking from: {selected_subject}")

# Check if documents are available
if not stats["exists"]:
    st.warning(
        f"📂 No documents indexed for **{selected_subject}**. "
        "Please go to the **Home** page and upload PDFs first."
    )
    st.stop()

render_gradient_divider()

# ── Chat History ──
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Show sources for assistant messages
        if message["role"] == "assistant" and "sources" in message:
            if message["sources"]:
                with st.expander("📚 View Sources", expanded=False):
                    st.markdown(message["sources"])

# ── Chat Input ──
if prompt := st.chat_input(
    f"Ask anything about {selected_subject}...",
    key="chat_input",
):
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Add to history
    st.session_state.chat_history.append(
        {"role": "user", "content": prompt}
    )

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("🔍 Searching documents & generating answer..."):
            # Retrieve relevant context
            context, sources = retrieve(
                query=prompt,
                subject=selected_subject,
                k=num_chunks,
            )

            # Generate answer
            answer = generate_answer(
                query=prompt,
                context=context,
                mode=current_mode,
                subject=selected_subject,
            )

            # Display answer
            st.markdown(answer)

            # Format and display sources
            sources_text = format_sources(sources)
            if sources_text:
                with st.expander("📚 View Sources", expanded=False):
                    st.markdown(sources_text)

    # Add to history
    st.session_state.chat_history.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources_text if sources else "",
        }
    )

# ── Mode Info ──
if not st.session_state.chat_history:
    st.markdown("")

    mode_descriptions = {
        "default": "💡 **Default Mode** — Get clear, concise answers to your questions.",
        "2-mark": "📝 **2-Mark Mode** — Brief answers suitable for 2-mark exam questions (2-4 sentences).",
        "5-mark": "📝 **5-Mark Mode** — Structured answers with definition, key points, and examples.",
        "10-mark": "📝 **10-Mark Mode** — Detailed answers with introduction, explanation, examples, and conclusion.",
        "important-questions": "❓ **Important Questions Mode** — Generate likely exam questions from the material.",
        "short-notes": "📋 **Short Notes Mode** — Get concise revision notes on any topic.",
    }

    st.info(mode_descriptions.get(current_mode, ""))

    st.markdown(
        """
        <div class="feature-card">
            <h3>💡 Tips for Better Results</h3>
            <p>
                • Be specific in your questions (e.g., "Explain the types of joins in SQL" instead of "Tell me about SQL")<br>
                • Use the answer mode selector for exam-specific formats<br>
                • Try "Important Questions" mode to generate potential exam questions<br>
                • Use "Short Notes" mode for quick revision material
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
