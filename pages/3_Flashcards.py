"""
Flashcards Page
================
Generate and display Q&A flashcards for exam revision.
Features card flip animation and navigation controls.
"""

import streamlit as st
import re

st.set_page_config(
    page_title="Flashcards — AI Academic Assistant",
    page_icon="🗂️",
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
from rag.generator import generate_flashcards
from rag.vector_store import get_collection_stats

# ──────────────────────────────────────────────────────────────
# Initialize
# ──────────────────────────────────────────────────────────────
init_session_state()
inject_custom_css()


def parse_flashcards(text: str) -> list:
    """
    Parse generated flashcard text into structured cards.

    Returns list of dicts with 'question' and 'answer' keys.
    """
    cards = []

    # Try to split by Card N pattern
    card_blocks = re.split(r"\*\*Card\s+\d+\*\*", text)
    card_blocks = [b.strip() for b in card_blocks if b.strip()]

    for block in card_blocks:
        question = ""
        answer = ""

        # Extract Q and A
        q_match = re.search(
            r"[❓]?\s*\*?\*?Q:?\*?\*?\s*(.+?)(?=[✅]|\*?\*?A:?\*?\*?)",
            block,
            re.DOTALL,
        )
        a_match = re.search(
            r"[✅]?\s*\*?\*?A:?\*?\*?\s*(.+)",
            block,
            re.DOTALL,
        )

        if q_match:
            question = q_match.group(1).strip()
        if a_match:
            answer = a_match.group(1).strip().rstrip("-").strip()

        if question and answer:
            cards.append({"question": question, "answer": answer})

    return cards


# ──────────────────────────────────────────────────────────────
# Sidebar — Flashcard Settings
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🗂️ Flashcard Settings")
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
        key="flash_subject",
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
        placeholder="e.g., OSI Model, B+ Trees",
        key="flash_topic",
    )

    # Number of cards
    num_cards = st.select_slider(
        "📊 Number of Flashcards",
        options=[5, 10, 15, 20],
        value=10,
        key="num_flashcards",
    )

    render_gradient_divider()

    # Generate button
    generate_btn = st.button(
        "🚀 Generate Flashcards",
        use_container_width=True,
        type="primary",
        key="generate_flash_btn",
    )

    # Clear flashcards
    if st.button(
        "🗑️ Clear Flashcards",
        use_container_width=True,
        key="clear_flash_btn",
    ):
        st.session_state.flashcard_data = None
        st.session_state.flashcard_index = 0
        st.session_state.pop("parsed_cards", None)
        st.session_state.pop("show_answer", None)
        st.rerun()


# ──────────────────────────────────────────────────────────────
# Main Content
# ──────────────────────────────────────────────────────────────
render_header("🗂️ Flashcards", f"Quick revision for {selected_subject}")

if not stats["exists"]:
    st.warning(
        f"📂 No documents indexed for **{selected_subject}**. "
        "Please go to the **Home** page and upload PDFs first."
    )
    st.stop()

render_gradient_divider()

# ── Generate Flashcards ──
if generate_btn:
    with st.spinner("🧠 Creating flashcards from your notes..."):
        search_query = topic if topic else selected_subject
        context = retrieve_for_topic(
            topic=search_query,
            subject=selected_subject,
            k=10,
        )

        if not context:
            st.error("No relevant content found. Try a different topic.")
        else:
            flash_text = generate_flashcards(
                context=context,
                subject=selected_subject,
                topic=topic,
                num_cards=num_cards,
            )

            st.session_state.flashcard_data = flash_text
            st.session_state.flashcard_index = 0
            st.session_state.show_answer = False

            # Parse cards
            parsed = parse_flashcards(flash_text)
            st.session_state.parsed_cards = parsed

# ── Display Flashcards ──
if st.session_state.flashcard_data and st.session_state.get("parsed_cards"):
    cards = st.session_state.parsed_cards

    if not cards:
        st.warning(
            "Could not parse flashcards. Showing raw output below."
        )
        st.markdown(st.session_state.flashcard_data)
    else:
        total = len(cards)
        idx = st.session_state.flashcard_index

        # Ensure index is in bounds
        idx = max(0, min(idx, total - 1))
        st.session_state.flashcard_index = idx

        current_card = cards[idx]

        # ── Card Counter ──
        st.markdown(
            f"""
            <div style="text-align: center; margin-bottom: 1rem;">
                <span class="status-badge status-ready" style="font-size: 1rem; padding: 0.5rem 1.2rem;">
                    📇 Card {idx + 1} of {total}
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Flashcard Display ──
        show_answer = st.session_state.get("show_answer", False)

        if not show_answer:
            # Show question
            st.markdown(
                f"""
                <div class="flashcard">
                    <div style="color: #6C63FF; font-size: 0.85rem; font-weight: 600; 
                                margin-bottom: 1rem; text-transform: uppercase; letter-spacing: 0.05em;">
                        Question
                    </div>
                    <div class="flashcard-question">{current_card['question']}</div>
                    <div style="margin-top: 1.5rem; color: #64748B; font-size: 0.85rem;">
                        Click "Show Answer" to reveal
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            # Show answer
            st.markdown(
                f"""
                <div class="flashcard" style="border-color: rgba(34, 197, 94, 0.3);">
                    <div style="color: #22C55E; font-size: 0.85rem; font-weight: 600; 
                                margin-bottom: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em;">
                        Question
                    </div>
                    <div class="flashcard-question" style="font-size: 1.1rem; margin-bottom: 1rem;">
                        {current_card['question']}
                    </div>
                    <div style="height: 1px; background: rgba(108, 99, 255, 0.2); 
                                width: 80%; margin: 0.5rem 0 1rem 0;"></div>
                    <div style="color: #22C55E; font-size: 0.85rem; font-weight: 600; 
                                margin-bottom: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em;">
                        Answer
                    </div>
                    <div class="flashcard-answer">{current_card['answer']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("")

        # ── Navigation Controls ──
        col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])

        with col1:
            if st.button(
                "⏮️ First",
                use_container_width=True,
                disabled=idx == 0,
                key="first_card",
            ):
                st.session_state.flashcard_index = 0
                st.session_state.show_answer = False
                st.rerun()

        with col2:
            if st.button(
                "⬅️ Previous",
                use_container_width=True,
                disabled=idx == 0,
                key="prev_card",
            ):
                st.session_state.flashcard_index = idx - 1
                st.session_state.show_answer = False
                st.rerun()

        with col3:
            btn_label = "🙈 Hide Answer" if show_answer else "👁️ Show Answer"
            if st.button(
                btn_label,
                use_container_width=True,
                type="primary",
                key="flip_card",
            ):
                st.session_state.show_answer = not show_answer
                st.rerun()

        with col4:
            if st.button(
                "➡️ Next",
                use_container_width=True,
                disabled=idx >= total - 1,
                key="next_card",
            ):
                st.session_state.flashcard_index = idx + 1
                st.session_state.show_answer = False
                st.rerun()

        with col5:
            if st.button(
                "⏭️ Last",
                use_container_width=True,
                disabled=idx >= total - 1,
                key="last_card",
            ):
                st.session_state.flashcard_index = total - 1
                st.session_state.show_answer = False
                st.rerun()

        # ── Progress Bar ──
        st.progress((idx + 1) / total, text=f"Progress: {idx + 1}/{total}")

        # ── View All Cards ──
        render_gradient_divider()
        with st.expander("📋 View All Flashcards", expanded=False):
            for i, card in enumerate(cards, 1):
                st.markdown(
                    f"**Card {i}**\n\n"
                    f"❓ **Q:** {card['question']}\n\n"
                    f"✅ **A:** {card['answer']}"
                )
                if i < len(cards):
                    st.markdown("---")

else:
    # Empty state
    st.markdown(
        """
        <div class="feature-card">
            <h3>🎯 How to Use Flashcards</h3>
            <p>
                1. Select a subject from the sidebar<br>
                2. Optionally enter a specific topic or chapter<br>
                3. Choose the number of flashcards to generate<br>
                4. Click "Generate Flashcards" to create Q&A cards<br>
                5. Use navigation buttons to browse through cards<br>
                6. Click "Show Answer" to reveal the answer
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
