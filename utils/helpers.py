"""
Helpers Module
==============
Shared utilities for the Streamlit application.

Provides:
    - Session state initialization
    - Subject management
    - Custom CSS injection for premium styling
    - Common UI components
"""

import streamlit as st
from typing import List

# ──────────────────────────────────────────────────────────────
# Predefined Subjects
# ──────────────────────────────────────────────────────────────

PREDEFINED_SUBJECTS = [
    "AIML",
    "DBMS",
    "Hadoop",
    "Computer Networks",
    "Operating Systems",
]


def get_all_subjects() -> List[str]:
    """
    Get all subjects (predefined + custom + uploaded).

    Returns:
        Combined sorted list of all available subjects
    """
    import streamlit as st
    from rag.pdf_loader import get_all_subjects as get_uploaded_subjects

    uploaded = get_uploaded_subjects()
    custom = list(st.session_state.get("custom_subjects", []))
    all_subjects = list(set(PREDEFINED_SUBJECTS + uploaded + custom))
    return sorted(all_subjects)


# ──────────────────────────────────────────────────────────────
# Session State
# ──────────────────────────────────────────────────────────────

def init_session_state():
    """Initialize all Streamlit session state variables."""
    defaults = {
        "chat_history": [],
        "selected_subject": PREDEFINED_SUBJECTS[0],
        "documents_processed": False,
        "quiz_data": None,
        "flashcard_data": None,
        "flashcard_index": 0,
        "study_plan": None,
        "processing": False,
        "custom_subjects": [],
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ──────────────────────────────────────────────────────────────
# Custom CSS
# ──────────────────────────────────────────────────────────────

def inject_custom_css():
    """Inject premium custom CSS styling into the Streamlit app."""
    st.markdown(
        """
        <style>
        /* ── Google Fonts ── */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

        /* ── Global ── */
        .stApp {
            font-family: 'Inter', sans-serif;
        }

        /* ── Gradient Header ── */
        .main-header {
            font-size: 2.8rem;
            font-weight: 800;
            text-align: center;
            padding: 1rem 0 0.5rem 0;
            letter-spacing: -0.02em;
            margin: 0;
        }

        .main-header-text {
            background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 50%, #8B5CF6 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .sub-header {
            text-align: center;
            color: #94A3B8;
            font-size: 1.1rem;
            font-weight: 400;
            margin-bottom: 2rem;
        }

        /* ── Feature Cards ── */
        .feature-card {
            background: linear-gradient(145deg, #1E2130 0%, #171923 100%);
            border: 1px solid rgba(108, 99, 255, 0.2);
            border-radius: 16px;
            padding: 1.5rem;
            margin: 0.5rem 0;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }

        .feature-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #6C63FF, #3B82F6, #8B5CF6);
            opacity: 0;
            transition: opacity 0.3s ease;
        }

        .feature-card:hover {
            border-color: rgba(108, 99, 255, 0.5);
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(108, 99, 255, 0.15);
        }

        .feature-card:hover::before {
            opacity: 1;
        }

        .feature-card h3 {
            margin: 0 0 0.5rem 0;
            font-size: 1.15rem;
            font-weight: 600;
            color: #F1F5F9;
        }

        .feature-card p {
            margin: 0;
            color: #94A3B8;
            font-size: 0.9rem;
            line-height: 1.5;
        }

        /* ── Stats Card ── */
        .stat-card {
            background: linear-gradient(145deg, #1E2130 0%, #171923 100%);
            border: 1px solid rgba(108, 99, 255, 0.15);
            border-radius: 12px;
            padding: 1.2rem;
            text-align: center;
        }

        .stat-number {
            font-size: 2rem;
            font-weight: 700;
            background: linear-gradient(135deg, #6C63FF, #3B82F6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .stat-label {
            color: #94A3B8;
            font-size: 0.85rem;
            margin-top: 0.25rem;
        }

        /* ── Sidebar Styling ── */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #13151F 0%, #0E1117 100%);
            border-right: 1px solid rgba(108, 99, 255, 0.1);
        }

        /* ── Chat Messages ── */
        .stChatMessage {
            border-radius: 12px !important;
            margin-bottom: 0.75rem !important;
        }

        /* ── Buttons ── */
        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            font-family: 'Inter', sans-serif;
            transition: all 0.2s ease;
            border: 1px solid rgba(108, 99, 255, 0.3);
        }

        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 15px rgba(108, 99, 255, 0.3);
        }

        /* ── Upload Area ── */
        .stFileUploader {
            border-radius: 12px;
        }

        /* ── Flashcard Styling ── */
        .flashcard {
            background: linear-gradient(145deg, #1E2130 0%, #252840 100%);
            border: 1px solid rgba(108, 99, 255, 0.3);
            border-radius: 20px;
            padding: 2.5rem;
            min-height: 250px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            cursor: pointer;
            position: relative;
            overflow: hidden;
        }

        .flashcard::after {
            content: '';
            position: absolute;
            inset: 0;
            border-radius: 20px;
            padding: 2px;
            background: linear-gradient(135deg, #6C63FF, #3B82F6, #8B5CF6);
            -webkit-mask: linear-gradient(#fff 0 0) content-box,
                          linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            opacity: 0;
            transition: opacity 0.3s ease;
        }

        .flashcard:hover::after {
            opacity: 1;
        }

        .flashcard:hover {
            transform: scale(1.02);
            box-shadow: 0 12px 40px rgba(108, 99, 255, 0.2);
        }

        .flashcard-question {
            font-size: 1.3rem;
            font-weight: 600;
            color: #F1F5F9;
            line-height: 1.6;
        }

        .flashcard-answer {
            font-size: 1.1rem;
            color: #CBD5E1;
            line-height: 1.6;
        }

        /* ── Progress/Status Badge ── */
        .status-badge {
            display: inline-block;
            padding: 0.35rem 0.85rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }

        .status-ready {
            background: rgba(34, 197, 94, 0.15);
            color: #22C55E;
            border: 1px solid rgba(34, 197, 94, 0.3);
        }

        .status-empty {
            background: rgba(234, 179, 8, 0.15);
            color: #EAB308;
            border: 1px solid rgba(234, 179, 8, 0.3);
        }

        /* ── Divider ── */
        .gradient-divider {
            height: 2px;
            background: linear-gradient(90deg, transparent, #6C63FF, transparent);
            margin: 1.5rem 0;
            border: none;
        }

        /* ── Animations ── */
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .animate-in {
            animation: fadeInUp 0.5s ease-out forwards;
        }

        /* ── Scrollbar ── */
        ::-webkit-scrollbar {
            width: 6px;
        }

        ::-webkit-scrollbar-track {
            background: #0E1117;
        }

        ::-webkit-scrollbar-thumb {
            background: #6C63FF;
            border-radius: 3px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #8B5CF6;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────
# Common UI Components
# ──────────────────────────────────────────────────────────────

def render_header(title: str, subtitle: str = ""):
    """Render a gradient header with optional subtitle."""
    parts = title.split(" ", 1)
    if len(parts) == 2 and any(ord(char) > 127 for char in parts[0]):
        emoji, text = parts
        st.markdown(
            f'<h1 class="main-header">'
            f'<span style="-webkit-text-fill-color: initial; text-shadow: none;">{emoji}</span> '
            f'<span class="main-header-text">{text}</span>'
            f'</h1>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f'<h1 class="main-header">{title}</h1>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(
            f'<p class="sub-header">{subtitle}</p>',
            unsafe_allow_html=True,
        )


def render_gradient_divider():
    """Render a gradient horizontal divider."""
    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)


def render_feature_card(icon: str, title: str, description: str):
    """Render a styled feature card."""
    st.markdown(
        f"""
        <div class="feature-card">
            <h3>{icon} {title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(number: str, label: str):
    """Render a statistics card."""
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-number">{number}</div>
            <div class="stat-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_badge(text: str, ready: bool = True):
    """Render a status badge."""
    cls = "status-ready" if ready else "status-empty"
    st.markdown(
        f'<span class="status-badge {cls}">{text}</span>',
        unsafe_allow_html=True,
    )
