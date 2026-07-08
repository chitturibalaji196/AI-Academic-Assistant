"""
Quiz Generator Page
====================
Generate MCQ quizzes from uploaded study material.
Interactive quiz with scoring and explanations.
"""

import streamlit as st
import re

st.set_page_config(
    page_title="Quiz Generator — AI Academic Assistant",
    page_icon="📝",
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
from rag.retriever import retrieve_for_topic
from rag.generator import generate_quiz
from rag.vector_store import get_collection_stats

# ──────────────────────────────────────────────────────────────
# Initialize
# ──────────────────────────────────────────────────────────────
init_session_state()
inject_custom_css()

# ──────────────────────────────────────────────────────────────
# Sidebar — Quiz Settings
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📝 Quiz Settings")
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
        key="quiz_subject",
    )
    st.session_state.selected_subject = selected_subject

    # Status
    stats = get_collection_stats(selected_subject)
    if stats["exists"]:
        render_status_badge(
            f"✅ {stats['total_chunks']} chunks ready", ready=True
        )
    else:
        render_status_badge("⚠️ Upload PDFs first", ready=False)

    render_gradient_divider()

    # Topic input
    topic = st.text_input(
        "📖 Topic / Chapter (optional)",
        placeholder="e.g., Normalization, Neural Networks",
        key="quiz_topic",
    )

    # Number of questions
    num_questions = st.select_slider(
        "📊 Number of Questions",
        options=[5, 10, 15, 20],
        value=5,
        key="num_quiz_questions",
    )

    render_gradient_divider()

    # Generate button
    generate_btn = st.button(
        "🚀 Generate Quiz",
        use_container_width=True,
        type="primary",
        key="generate_quiz_btn",
    )

    # Clear quiz
    if st.button(
        "🗑️ Clear Quiz",
        use_container_width=True,
        key="clear_quiz_btn",
    ):
        st.session_state.quiz_data = None
        st.session_state.pop("quiz_answers", None)
        st.session_state.pop("quiz_submitted", None)
        st.rerun()


# ──────────────────────────────────────────────────────────────
# Main Content
# ──────────────────────────────────────────────────────────────
render_header("📝 Quiz Generator", f"Test your knowledge in {selected_subject}")

if not stats["exists"]:
    st.warning(
        f"📂 No documents indexed for **{selected_subject}**. "
        "Please go to the **Home** page and upload PDFs first."
    )
    st.stop()

render_gradient_divider()

# ── Generate Quiz ──
if generate_btn:
    with st.spinner("🧠 Generating quiz questions from your notes..."):
        # Retrieve relevant context
        search_query = topic if topic else selected_subject
        context = retrieve_for_topic(
            topic=search_query,
            subject=selected_subject,
            k=10,
        )

        if not context:
            st.error("No relevant content found. Try a different topic.")
        else:
            # Generate quiz
            quiz_text = generate_quiz(
                context=context,
                subject=selected_subject,
                topic=topic,
                num_questions=num_questions,
            )

            st.session_state.quiz_data = quiz_text
            st.session_state.pop("quiz_answers", None)
            st.session_state.pop("quiz_submitted", None)

# ── Display Quiz ──
if st.session_state.quiz_data:
    quiz_text = st.session_state.quiz_data

    # Split quiz into questions and answer key
    parts = re.split(r"(?i)\*?\*?ANSWER\s*KEY\*?\*?:?", quiz_text, maxsplit=1)

    questions_section = parts[0] if parts else quiz_text
    answer_key = parts[1].strip() if len(parts) > 1 else ""

    # Display questions
    st.markdown("### 📋 Quiz Questions")
    st.markdown("")

    # Parse individual questions
    question_blocks = re.split(r"\*\*Q\d+\.", questions_section)
    question_blocks = [q.strip() for q in question_blocks if q.strip()]

    if "quiz_answers" not in st.session_state:
        st.session_state.quiz_answers = {}

    for i, block in enumerate(question_blocks, 1):
        # Clean up the block
        block = block.strip().rstrip("*").strip()

        with st.container():
            st.markdown(
                f"""
                <div class="feature-card">
                    <h3>Question {i}</h3>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Display question text (before options)
            lines = block.split("\n")
            question_text = ""
            options = []

            for line in lines:
                line = line.strip()
                if re.match(r"^-?\s*[A-D]\)", line):
                    options.append(line.lstrip("- "))
                elif line:
                    if not options:
                        question_text += line + " "

            if question_text:
                st.markdown(f"**{question_text.strip()}**")

            if options:
                answer = st.radio(
                    f"Select your answer for Q{i}",
                    options=options,
                    key=f"q_{i}",
                    label_visibility="collapsed",
                    index=None,
                )
                if answer:
                    st.session_state.quiz_answers[i] = answer

            st.markdown("")

    # Submit button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button(
            "✅ Submit Quiz",
            use_container_width=True,
            type="primary",
            key="submit_quiz",
        ):
            st.session_state.quiz_submitted = True

    # Show answer key after submission
    if st.session_state.get("quiz_submitted"):
        render_gradient_divider()
        st.markdown("### 🔑 Answer Key & Explanations")

        if answer_key:
            st.markdown(
                f"""
                <div class="feature-card">
                    <h3>📖 Answers & Explanations</h3>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(answer_key)
        else:
            st.info(
                "Answer key was not generated separately. "
                "Review the quiz content above for answers."
            )

        # Score summary
        answered = len(st.session_state.quiz_answers)
        total = len(question_blocks)
        st.markdown(
            f"""
            <div class="stat-card" style="margin-top: 1rem;">
                <div class="stat-number">{answered}/{total}</div>
                <div class="stat-label">Questions Answered</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

else:
    # Empty state
    st.markdown(
        """
        <div class="feature-card">
            <h3>🎯 How to Use the Quiz Generator</h3>
            <p>
                1. Select a subject from the sidebar<br>
                2. Optionally enter a specific topic or chapter<br>
                3. Choose the number of questions (5, 10, 15, or 20)<br>
                4. Click "Generate Quiz" to create MCQs from your notes<br>
                5. Answer the questions and submit to see explanations
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
