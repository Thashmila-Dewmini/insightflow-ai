import streamlit as st

from src.workflow_engine import (
    execute_sales_analysis,
    format_sales_analysis,
)

from src.insight_generator import generate_insights
from src.recommendation_generator import generate_recommendations


# --------------------------------------------------
# Page heading
# --------------------------------------------------

st.title("💡 Insights & Recommendations")

st.caption(
    "Discover meaningful sales patterns and receive "
    "evidence-based business recommendations."
)

st.divider()


# --------------------------------------------------
# Session state initialization
# --------------------------------------------------

if "insights_workflow_results" not in st.session_state:
    st.session_state.insights_workflow_results = None

if "insights_generated_outputs" not in st.session_state:
    st.session_state.insights_generated_outputs = None

if "insights_dataset_key" not in st.session_state:
    st.session_state.insights_dataset_key = None


# --------------------------------------------------
# Retrieve uploaded dataset
# --------------------------------------------------

df = st.session_state.get("dataset")

if df is None:
    st.info(
        "Upload a valid CSV dataset using the sidebar "
        "to generate business insights."
    )
    st.stop()

if df.empty:
    st.warning("Your uploaded dataset is empty.")
    st.stop()


# --------------------------------------------------
# Detect dataset changes
# --------------------------------------------------

current_dataset_key = st.session_state.get("dataset_key")

if (
    st.session_state.insights_dataset_key
    != current_dataset_key
):
    st.session_state.insights_workflow_results = None
    st.session_state.insights_generated_outputs = None
    st.session_state.insights_dataset_key = current_dataset_key


# --------------------------------------------------
# Generate business analysis
# --------------------------------------------------

st.subheader("🚀 Business Intelligence Analysis")

st.write(
    "Run the analysis workflow to evaluate sales performance, "
    "identify business insights, and generate recommendations."
)

if st.button(
    "Generate Business Insights",
    type="primary",
    use_container_width=True,
):
    with st.spinner(
        "Analysing sales performance and generating insights..."
    ):
        try:
            workflow_results = execute_sales_analysis(df)

            st.session_state.insights_workflow_results = (
                workflow_results
            )

        except Exception as error:
            st.session_state.insights_workflow_results = None

            st.error(
                "Unable to execute the sales analysis workflow."
            )

            with st.expander("View error details"):
                st.exception(error)


# --------------------------------------------------
# Retrieve workflow results
# --------------------------------------------------

workflow_results = st.session_state.insights_workflow_results

if workflow_results is None:
    st.info(
        "Click **Generate Business Insights** to start "
        "the analysis workflow."
    )
    st.stop()


# --------------------------------------------------
# Check workflow completion
# --------------------------------------------------

workflow_trace = workflow_results.get("execution_trace", {})
workflow_status = workflow_trace.get("status")

if workflow_status != "completed":

    st.error(
        "The analysis workflow did not complete successfully."
    )

    st.markdown("### Workflow execution status")

    for step in workflow_trace.get("steps", []):

        step_name = step.get("step", "Unknown stage")
        step_status = step.get("status", "unknown")

        if step_status == "completed":
            st.success(
                f"{step_name.replace('_', ' ').title()}: Completed"
            )

        elif step_status == "failed":
            st.error(
                f"{step_name.replace('_', ' ').title()}: Failed"
            )

            if step.get("error"):
                st.caption(step["error"])

        else:
            st.info(
                f"{step_name.replace('_', ' ').title()}: "
                "Not executed"
            )

    if st.button("Retry Analysis"):
        st.session_state.insights_workflow_results = None
        st.rerun()

    st.stop()


# --------------------------------------------------
# Retrieve analysis results
# --------------------------------------------------

results = workflow_results.get("results", {})

required_sections = [
    "product_analysis",
    "regional_analysis",
    "data_quality_analysis",
]

missing_sections = [
    section
    for section in required_sections
    if section not in results
]

if missing_sections:
    st.error(
        "The workflow completed without producing all "
        "required analysis results."
    )

    st.write(
        "Missing results:",
        ", ".join(missing_sections),
    )
    st.stop()


product = results["product_analysis"]
regional = results["regional_analysis"]
quality = results["data_quality_analysis"]


# --------------------------------------------------
# Generate insights and recommendations
# --------------------------------------------------

if st.session_state.insights_generated_outputs is None:

    try:
        insights = generate_insights(workflow_results)

        recommendations = generate_recommendations(
            workflow_results
        )

        report = format_sales_analysis(workflow_results)

        st.session_state.insights_generated_outputs = {
            "insights": insights,
            "recommendations": recommendations,
            "report": report,
        }

    except Exception as error:

        st.error(
            "Unable to generate the insights and recommendations."
        )

        with st.expander("View error details"):
            st.exception(error)

        st.stop()


# Retrieve cached outputs

cached_outputs = st.session_state.insights_generated_outputs

insights = cached_outputs["insights"]
recommendations = cached_outputs["recommendations"]
report = cached_outputs["report"]


# --------------------------------------------------
# Workflow completion summary
# --------------------------------------------------

st.success("Sales analysis completed successfully.")

total_tasks = len(
    workflow_results.get("tasks_completed", [])
)

st.caption(
    f"{total_tasks} workflow stages completed successfully."
)

st.divider()


# --------------------------------------------------
# Business performance summary
# --------------------------------------------------

st.subheader("📈 Business Performance Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Top Revenue Product",
        product["top_revenue_product"],
        f"LKR {product['top_revenue']:,.2f}",
    )

with col2:
    st.metric(
        "Best-Selling Product",
        product["best_selling_product"],
        f"{product['best_selling_units']:,} units",
    )

with col3:
    st.metric(
        "Top Revenue Region",
        regional["highest_region"],
        f"LKR {regional['highest_revenue']:,.2f}",
    )

st.caption(
    "These results provide context for the business insights "
    "and recommendations generated below."
)

st.divider()


# --------------------------------------------------
# Business insights
# --------------------------------------------------

st.subheader("🔍 Key Business Insights")

st.caption(
    "Insights generated from the completed sales analysis."
)

if insights:

    for index, insight in enumerate(insights, start=1):

        with st.container(border=True):

            st.markdown(f"**Insight {index}**")
            st.write(insight)

else:
    st.info(
        "No additional business insights were identified."
    )

st.divider()


# --------------------------------------------------
# Business recommendations
# --------------------------------------------------

st.subheader("🎯 Business Recommendations")

st.caption(
    "Suggested actions based on observed sales performance "
    "and data quality."
)

if recommendations:

    for index, recommendation in enumerate(
        recommendations,
        start=1,
    ):

        with st.container(border=True):

            st.markdown(
                f"**Recommendation {index}**"
            )

            st.write(recommendation)

else:
    st.info(
        "No additional business recommendations are available."
    )

st.divider()


# --------------------------------------------------
# Data quality status
# --------------------------------------------------

st.subheader("🛡️ Data Quality Status")

missing_values = sum(
    quality.get("missing_values", {}).values()
)

duplicate_rows = quality.get("duplicate_rows", 0)
invalid_units = quality.get("invalid_units_sold", 0)
invalid_prices = quality.get("invalid_unit_price", 0)

has_quality_issues = (
    missing_values > 0
    or duplicate_rows > 0
    or invalid_units > 0
    or invalid_prices > 0
)

if has_quality_issues:

    st.warning(
        "Potential data quality issues were detected. "
        "Review the Data Quality page before making "
        "business decisions."
    )

else:

    st.success(
        "No missing values, duplicate rows, invalid units, "
        "or invalid prices were detected."
    )

st.divider()


# --------------------------------------------------
# Downloadable analysis report
# --------------------------------------------------

st.subheader("📄 Download Sales Analysis Report")

st.write(
    "Download the completed analysis report, including "
    "sales performance, business insights, and recommendations."
)

st.download_button(
    label="⬇️ Download Analysis Report",
    data=report,
    file_name="insightflow_sales_analysis.txt",
    mime="text/plain",
    use_container_width=True,
)


# --------------------------------------------------
# Workflow execution details
# --------------------------------------------------

with st.expander("⚙️ View Workflow Execution Details"):

    workflow_steps = workflow_trace.get("steps", [])

    if workflow_steps:

        for step in workflow_steps:

            step_name = step.get("step", "Unknown stage")
            step_status = step.get("status", "unknown")
            duration = step.get("duration_ms")

            col1, col2 = st.columns([3, 1])

            with col1:
                st.write(
                    f"**{step_name.replace('_', ' ').title()}**"
                )

            with col2:

                if step_status == "completed":
                    st.success("Completed")

                elif step_status == "failed":
                    st.error("Failed")

                else:
                    st.info(step_status.title())

            if duration is not None:
                st.caption(
                    f"Execution time: {duration:.2f} ms"
                )

            st.divider()

    else:
        st.info("No workflow execution details are available.")
