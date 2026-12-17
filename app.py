import streamlit as st

from src.dashboard_utils import (
    initialize_session_state,
    render_dataset_uploader,
)


# Page configuration
st.set_page_config(
    page_title="InsightFlow AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize shared application state
initialize_session_state()

# Shared sidebar
uploaded_dataset = render_dataset_uploader()

# Page navigation
overview_page = st.Page(
    "pages/overview.py",
    title="Overview",
    icon="🏠",
    default=True,
)

revenue_page = st.Page(
    "pages/revenue_analysis.py",
    title="Revenue Analysis",
    icon="📊",
)

quality_page = st.Page(
    "pages/data_quality.py",
    title="Data Quality",
    icon="🔍",
)

analyst_page = st.Page(
    "pages/ai_analyst.py",
    title="AI Analyst",
    icon="🤖",
)

evaluation_page = st.Page(
    "pages/agent_evaluation.py",
    title="Agent Evaluation",
    icon="🧪",
)

execution_monitor_page = st.Page(
    "pages/execution_monitor.py",
    title="Execution Monitor",
    icon="🕵️",
)

insights_page = st.Page(
    "pages/insights.py",
    title="Insights & Recommendations",
    icon="💡",
)


about_page = st.Page(
    "pages/about.py",
    title="About Project",
    icon="ℹ️",
)


navigation = st.navigation(
    {
        "Dashboard": [overview_page],
        "Analysis": [
            revenue_page, 
            quality_page, 
            analyst_page,
            insights_page,
            execution_monitor_page,
            evaluation_page,
        ],
        "Information": [about_page],
    }
)

navigation.run()
