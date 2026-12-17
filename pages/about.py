
import streamlit as st


st.title("ℹ️ About InsightFlow AI")

st.markdown(
    """
    **InsightFlow AI** is a local-first Agentic AI research and
    data analysis application designed to transform sales datasets
    into meaningful business insights.

    It combines traditional Python-based data analysis with a
    local Large Language Model (LLM) to interpret user questions,
    plan analysis tasks, execute approved tools, and generate
    evidence-based responses.
    """
)

st.divider()

# --------------------------------------------------
# Project Overview
# --------------------------------------------------

st.header("🎯 Project Overview")

st.write(
    """
    The main objective of InsightFlow AI is to simplify sales
    data analysis through an intelligent agent that can understand
    analytical questions and coordinate multiple analysis steps.

    Instead of relying entirely on an LLM to calculate results,
    the application uses deterministic Python analysis tools
    to produce accurate and verifiable outputs.
    """
)

# --------------------------------------------------
# Key Features
# --------------------------------------------------

st.header("✨ Key Features")

features = [
    (
        "📁 CSV Data Analysis",
        "Upload and analyse sales datasets with automated data validation."
    ),
    (
        "🤖 Agentic AI Analyst",
        "Interpret natural-language questions and plan suitable analysis tasks."
    ),
    (
        "📊 Business Analytics",
        "Explore revenue, product performance, regional performance, "
        "and sales volume."
    ),
    (
        "🔍 Data Quality Assessment",
        "Identify missing values, duplicate records, and invalid data."
    ),
    (
        "💡 Insights and Recommendations",
        "Generate evidence-based business insights and recommendations."
    ),
    (
        "🔄 Multi-Step Workflows",
        "Coordinate multiple approved analysis tools to complete "
        "complex analytical requests."
    ),
    (
        "🕵️ Execution Monitoring",
        "Inspect execution steps, statuses, and processing durations."
    ),
    (
        "🧪 Agent Evaluation",
        "Evaluate agent responses using a predefined evaluation benchmark."
    ),
    (
        "🔒 Local-First Processing",
        "Use a locally running language model through Ollama."
    ),
]

for feature_title, description in features:
    with st.container(border=True):
        st.markdown(f"**{feature_title}**")
        st.write(description)

# --------------------------------------------------
# How It Works
# --------------------------------------------------

st.divider()
st.header("⚙️ How It Works")

st.markdown(
    """
    InsightFlow AI follows an agentic workflow:

    1. **User Input** – The user uploads a sales dataset or asks
       an analytical question.

    2. **Planning** – The local language model interprets the
       request and creates a structured analysis plan when needed.

    3. **Tool Selection** – The application validates the plan
       and selects from its approved analysis tools.

    4. **Execution** – Python-based tools perform the requested
       calculations and data analysis.

    5. **Response Generation** – The results are converted into
       understandable, data-grounded responses.

    6. **Monitoring** – Execution steps and their statuses are
       recorded for inspection.
    """
)

# --------------------------------------------------
# Technologies
# --------------------------------------------------

st.divider()
st.header("🛠️ Technologies Used")

technology_groups = {
    "Programming Language": ["Python"],
    "Data Analysis": ["Pandas", "NumPy"],
    "AI and Language Models": ["Ollama", "Qwen 2.5:3B"],
    "Visualization": ["Streamlit", "Plotly", "Matplotlib"],
    "Testing": ["Pytest"],
    "Development": ["Visual Studio Code", "Git"],
}

for category, technologies in technology_groups.items():
    st.markdown(f"**{category}**")
    st.write(" · ".join(technologies))

# --------------------------------------------------
# Project Scope and Limitations
# --------------------------------------------------

st.divider()
st.header("⚠️ Project Scope and Limitations")

st.markdown(
    """
    - The application is primarily designed for structured sales
      datasets in CSV format.
    - Analysis is limited to the metrics and tools implemented
      in the application.
    - The language model runs locally through Ollama, so the
      required model must be installed separately.
    - AI-generated explanations and recommendations should be
      interpreted alongside the underlying numerical results.
    - The application is a data analysis and decision-support
      tool, not an autonomous business decision-making system.
    """
)

# --------------------------------------------------
# Project Information
# --------------------------------------------------

st.divider()
st.header("📌 Project Information")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Project Name**")
    st.write("InsightFlow AI")

    st.markdown("**Project Type**")
    st.write("Agentic AI / Data Analytics")

with col2:
    st.markdown("**Architecture**")
    st.write("Local-first AI agent with approved tool execution")

    st.markdown("**Interface**")
    st.write("Interactive Streamlit dashboard")

st.divider()

st.caption(
    "InsightFlow AI — Turning sales data into actionable insights."
)
