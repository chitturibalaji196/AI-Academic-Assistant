"""
Study Planner Page
===================
Generate personalized study schedules based on subjects,
exam dates, and available study hours.
"""

import streamlit as st
from datetime import datetime, date, timedelta

st.set_page_config(
    page_title="Study Planner — AI Academic Assistant",
    page_icon="📅",
    layout="wide",
)

from utils.helpers import (
    init_session_state,
    inject_custom_css,
    render_header,
    render_gradient_divider,
    get_all_subjects,
    PREDEFINED_SUBJECTS,
)
from rag.generator import generate_study_plan

# ──────────────────────────────────────────────────────────────
# Initialize
# ──────────────────────────────────────────────────────────────
init_session_state()
inject_custom_css()

# ──────────────────────────────────────────────────────────────
# Sidebar — Planner Info
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📅 Study Planner")
    render_gradient_divider()

    st.markdown(
        """
        <div class="feature-card">
            <h3>📖 About</h3>
            <p>
                The Study Planner uses AI to create 
                a personalized day-by-day study schedule 
                based on your subjects, exam dates, and 
                available study hours.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_gradient_divider()

    st.markdown(
        """
        <div class="feature-card">
            <h3>💡 Tips</h3>
            <p>
                • Be realistic about study hours<br>
                • Include all subjects you need<br>
                • Set the exam date accurately<br>
                • Add notes about difficult subjects
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────
# Main Content
# ──────────────────────────────────────────────────────────────
render_header("📅 Study Planner", "AI-powered personalized study schedules")
render_gradient_divider()

# ── Input Form ──
st.markdown("### 📝 Plan Your Study Schedule")
st.markdown("")

col1, col2 = st.columns(2)

with col1:
    # Subject selection
    st.markdown("**📚 Select Subjects to Study**")
    available_subjects = get_all_subjects()

    selected_subjects = st.multiselect(
        "Choose subjects",
        options=available_subjects,
        default=[available_subjects[0]] if available_subjects else [],
        key="planner_subjects",
        label_visibility="collapsed",
    )

    # Custom subjects
    custom_subjects = st.text_input(
        "➕ Add custom subjects (comma-separated)",
        placeholder="e.g., Data Structures, Algorithms",
        key="planner_custom_subjects",
    )

    if custom_subjects:
        custom_list = [
            s.strip()
            for s in custom_subjects.split(",")
            if s.strip()
        ]
        selected_subjects = list(set(selected_subjects + custom_list))

with col2:
    # Exam date
    st.markdown("**📆 Exam Date**")
    exam_date = st.date_input(
        "When is your exam?",
        value=date.today() + timedelta(days=14),
        min_value=date.today() + timedelta(days=1),
        key="exam_date",
        label_visibility="collapsed",
    )

    # Days until exam
    days_left = (exam_date - date.today()).days
    st.markdown(
        f"""
        <div class="stat-card" style="margin-top: 0.5rem;">
            <div class="stat-number">{days_left}</div>
            <div class="stat-label">Days Until Exam</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("")

col3, col4 = st.columns(2)

with col3:
    # Study hours
    hours_per_day = st.slider(
        "⏰ Available Study Hours Per Day",
        min_value=1.0,
        max_value=16.0,
        value=6.0,
        step=0.5,
        key="hours_per_day",
    )

    # Total study hours
    total_hours = hours_per_day * days_left
    st.markdown(
        f"""
        <div class="stat-card" style="margin-top: 0.5rem;">
            <div class="stat-number">{total_hours:.0f}</div>
            <div class="stat-label">Total Study Hours Available</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col4:
    # Additional notes
    additional_notes = st.text_area(
        "📝 Additional Notes (optional)",
        placeholder=(
            "e.g., I find DBMS harder than other subjects, "
            "I need more time for practicals, "
            "I have a part-time job on weekends..."
        ),
        height=150,
        key="planner_notes",
    )

st.markdown("")
render_gradient_divider()

# ── Generate Button ──
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    generate_btn = st.button(
        "🚀 Generate Study Plan",
        use_container_width=True,
        type="primary",
        key="generate_plan_btn",
        disabled=len(selected_subjects) == 0,
    )

if len(selected_subjects) == 0:
    st.info("👆 Please select at least one subject to generate a study plan.")

# ── Generate Plan ──
if generate_btn and selected_subjects:
    with st.spinner("🧠 Creating your personalized study plan..."):
        plan = generate_study_plan(
            subjects=selected_subjects,
            exam_date=exam_date.strftime("%B %d, %Y"),
            hours_per_day=hours_per_day,
            additional_notes=additional_notes,
        )
        st.session_state.study_plan = plan

# ── Display Plan ──
if st.session_state.study_plan:
    render_gradient_divider()

    st.markdown("### 📋 Your Study Plan")
    st.markdown("")

    # Plan summary
    st.markdown(
        f"""
        <div class="feature-card">
            <h3>📊 Plan Summary</h3>
            <p>
                <strong>Subjects:</strong> {', '.join(selected_subjects) if selected_subjects else 'N/A'}<br>
                <strong>Exam Date:</strong> {exam_date.strftime('%B %d, %Y')}<br>
                <strong>Days Available:</strong> {days_left} days<br>
                <strong>Hours/Day:</strong> {hours_per_day} hours<br>
                <strong>Total Hours:</strong> {total_hours:.0f} hours
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("")

    # Display the generated plan
    st.markdown(st.session_state.study_plan)

    render_gradient_divider()

    # Download option
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.download_button(
            label="📥 Download Study Plan",
            data=st.session_state.study_plan,
            file_name=f"study_plan_{exam_date.strftime('%Y%m%d')}.md",
            mime="text/markdown",
            use_container_width=True,
            key="download_plan",
        )

    # Clear plan
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button(
            "🗑️ Clear Plan",
            use_container_width=True,
            key="clear_plan_btn",
        ):
            st.session_state.study_plan = None
            st.rerun()

else:
    if not generate_btn:
        st.markdown(
            """
            <div class="feature-card">
                <h3>🎯 How to Use the Study Planner</h3>
                <p>
                    1. Select the subjects you need to study<br>
                    2. Set your exam date<br>
                    3. Enter your available study hours per day<br>
                    4. Add any additional preferences or notes<br>
                    5. Click "Generate Study Plan" to get your personalized schedule<br>
                    6. Download the plan as a markdown file for offline use
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
