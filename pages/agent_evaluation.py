
import json

import pandas as pd
import streamlit as st

from src.agent_evaluation import evaluate_agent


# --------------------------------------------------
# 1. Page configuration
# --------------------------------------------------

st.title("🧪 Agent Evaluation")

st.markdown(
    """
    Evaluate InsightFlow AI using a predefined benchmark.
    Measure intent recognition, tool selection, execution,
    answer correctness, and execution time across different
    agent capabilities.
    """
)

st.caption(
    "Current benchmark: 10 predefined cases covering direct analysis, "
    "comparisons, contribution analysis, workflows, and chart generation."
)


# --------------------------------------------------
# 2. Dataset validation
# --------------------------------------------------

df = st.session_state.get("dataset")

if df is None or df.empty:
    st.warning(
        "Please upload a valid sales dataset using the sidebar "
        "before running the evaluation."
    )
    st.stop()


# --------------------------------------------------
# 3. Dataset information
# --------------------------------------------------

st.subheader("📁 Evaluation Dataset")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Dataset Rows", f"{len(df):,}")

with col2:
    st.metric("Dataset Columns", len(df.columns))

with col3:
    st.metric("Benchmark Cases", "10")

st.divider()


# --------------------------------------------------
# 4. Run evaluation
# --------------------------------------------------

st.subheader("🚀 Run Agent Evaluation")

st.write(
    "Run all ten benchmark cases against the currently "
    "uploaded dataset."
)

if "agent_evaluation_results" not in st.session_state:
    st.session_state.agent_evaluation_results = None

if "agent_evaluation_dataset_key" not in st.session_state:
    st.session_state.agent_evaluation_dataset_key = None


current_dataset_key = st.session_state.get("dataset_key")

# Clear previous evaluation when the dataset changes.
if (
    st.session_state.agent_evaluation_dataset_key
    != current_dataset_key
):
    st.session_state.agent_evaluation_results = None
    st.session_state.agent_evaluation_dataset_key = current_dataset_key


col1, col2 = st.columns([1, 5])

with col1:
    run_evaluation = st.button(
        "▶ Run Evaluation",
        type="primary",
        use_container_width=True,
    )

with col2:
    if st.session_state.agent_evaluation_results is not None:

        if st.button("Clear Results"):
            st.session_state.agent_evaluation_results = None
            st.rerun()


if run_evaluation:

    try:
        with st.spinner("Evaluating InsightFlow AI..."):

            evaluation = evaluate_agent(df)

            st.session_state.agent_evaluation_results = evaluation
            st.session_state.agent_evaluation_dataset_key = (
                current_dataset_key
            )

        st.success("Agent evaluation completed successfully.")

    except Exception as error:
        st.error(f"Evaluation failed: {error}")


# --------------------------------------------------
# 5. Display evaluation results
# --------------------------------------------------

evaluation = st.session_state.agent_evaluation_results

if evaluation is None:

    st.info(
        "Click **Run Evaluation** to generate the evaluation report."
    )

    st.stop()


metrics = evaluation["metrics"]
results = evaluation["results"]


# --------------------------------------------------
# 6. Overall performance
# --------------------------------------------------

st.divider()
st.subheader("📊 Overall Performance")

pass_rate = metrics["overall_pass_rate"]

st.metric(
    label="Overall Pass Rate",
    value=f"{pass_rate:.2f}%",
    delta=(
        f"{metrics['passed_cases']} / "
        f"{metrics['total_cases']} cases passed"
    ),
)

st.progress(
    min(max(pass_rate / 100, 0.0), 1.0)
)


def format_percentage(value):
    """Format optional percentage metrics safely."""

    if value is None:
        return "N/A"

    return f"{value:.2f}%"


metric_col1, metric_col2, metric_col3 = st.columns(3)

with metric_col1:
    st.metric(
        "Intent Accuracy",
        format_percentage(metrics["intent_accuracy"]),
    )

with metric_col2:
    st.metric(
        "Tool Selection Accuracy",
        format_percentage(metrics["tool_selection_accuracy"]),
    )

with metric_col3:
    st.metric(
        "Execution Success Rate",
        format_percentage(metrics["execution_success_rate"]),
    )


metric_col4, metric_col5, metric_col6 = st.columns(3)

with metric_col4:
    st.metric(
        "Answer Accuracy",
        format_percentage(metrics["answer_accuracy"]),
    )

with metric_col5:
    duration = metrics["average_duration_ms"]

    st.metric(
        "Average Execution Time",
        (
            f"{duration:.2f} ms"
            if duration is not None
            else "N/A"
        ),
    )

with metric_col6:
    st.metric(
        "Passed Cases",
        f"{metrics['passed_cases']} / {metrics['total_cases']}",
    )


# --------------------------------------------------
# 7. Category performance
# --------------------------------------------------

st.divider()
st.subheader("📊 Category Performance")

st.caption(
    "Performance grouped by the type of agent capability being tested."
)

category_metrics = metrics.get("category_metrics", {})

if category_metrics:

    category_data = []

    for category, values in category_metrics.items():

        category_data.append(
            {
                "Category": category,
                "Passed Cases": values["passed_cases"],
                "Total Cases": values["total_cases"],
                "Accuracy (%)": values["accuracy"],
            }
        )

    category_df = pd.DataFrame(category_data)

    st.dataframe(
        category_df,
        use_container_width=True,
        hide_index=True,
    )

    st.bar_chart(
        category_df.set_index("Category")["Accuracy (%)"],
        y_label="Accuracy (%)",
    )

else:
    st.info("No category-level metrics are available.")


# --------------------------------------------------
# 8. Benchmark results table
# --------------------------------------------------

st.divider()
st.subheader("📋 Benchmark Results")

table_data = []

for result in results:

    table_data.append(
        {
            "ID": result["id"],
            "Category": result["category"],
            "Intent": (
                "N/A"
                if result["intent_correct"] is None
                else "✅" if result["intent_correct"] else "❌"
            ),
            "Tool Selection": (
                "N/A"
                if result["tool_selection_correct"] is None
                else "✅" if result["tool_selection_correct"] else "❌"
            ),
            "Execution": (
                "✅" if result["execution_success"] else "❌"
            ),
            "Answer": (
                "✅" if result["answer_correct"] else "❌"
            ),
            "Status": (
                "Passed" if result["passed"] else "Failed"
            ),
            "Time (ms)": result["duration_ms"],
        }
    )

results_df = pd.DataFrame(table_data)

st.dataframe(
    results_df,
    use_container_width=True,
    hide_index=True,
)


# --------------------------------------------------
# 9. Detailed benchmark inspection
# --------------------------------------------------

st.divider()
st.subheader("🔎 Detailed Benchmark Inspection")

for result in results:

    passed = result["passed"]

    status_icon = "✅" if passed else "❌"

    with st.expander(
        f"{status_icon} {result['id']} — {result['category']}"
    ):

        st.markdown("**Question**")
        st.write(result["question"])

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Expected Tool / Operation**")
            st.code(
                str(result["expected_tool"] or "N/A"),
                language="text",
            )

            st.markdown("**Inferred Tool**")
            st.code(
                str(result["inferred_tool"] or "N/A"),
                language="text",
            )

        with col2:
            st.markdown("**Executed Tool**")
            st.code(
                str(result["executed_tool"] or "N/A"),
                language="text",
            )

            st.markdown("**Execution Path**")
            st.write(result["execution_path"] or "N/A")

        st.markdown("**Correctness Checks**")

        check_col1, check_col2 = st.columns(2)

        with check_col1:

            intent_value = result["intent_correct"]

            st.write(
                "Intent Recognition:",
                (
                    "N/A — Not applicable"
                    if intent_value is None
                    else "✅ Correct" if intent_value
                    else "❌ Incorrect"
                ),
            )

            tool_value = result["tool_selection_correct"]

            st.write(
                "Tool / Route Selection:",
                (
                    "N/A"
                    if tool_value is None
                    else "✅ Correct" if tool_value
                    else "❌ Incorrect"
                ),
            )

        with check_col2:

            st.write(
                "Execution:",
                (
                    "✅ Successful"
                    if result["execution_success"]
                    else "❌ Failed"
                ),
            )

            st.write(
                "Answer:",
                (
                    "✅ Correct"
                    if result["answer_correct"]
                    else "❌ Incorrect"
                ),
            )

        st.markdown("**Agent Answer**")

        if result["answer"]:
            st.info(result["answer"])
        else:
            st.warning("No answer was generated.")

        if result.get("chart_path"):
            st.markdown("**Generated Chart Path**")
            st.code(result["chart_path"], language="text")

        if result["duration_ms"] is not None:
            st.caption(
                f"Execution time: {result['duration_ms']:.2f} ms"
            )

        if result["error"]:
            st.error(f"Error: {result['error']}")


# --------------------------------------------------
# 10. Failed case summary
# --------------------------------------------------

failed_results = [
    result
    for result in results
    if not result["passed"]
]

st.divider()
st.subheader("⚠️ Evaluation Summary")

if not failed_results:

    st.success(
        "All benchmark cases passed. "
        "No failures were detected in this evaluation."
    )

else:

    st.warning(
        f"{len(failed_results)} benchmark case(s) did not pass."
    )

    for result in failed_results:

        st.write(
            f"**{result['id']} — {result['category']}**"
        )

        if result["intent_correct"] is False:
            st.write("- Intent recognition needs improvement.")

        if result["tool_selection_correct"] is False:
            st.write("- Tool or route selection needs improvement.")

        if not result["execution_success"]:
            st.write("- Execution was unsuccessful.")

        if not result["answer_correct"]:
            st.write("- Answer did not contain all expected values.")

        if result["error"]:
            st.error(result["error"])


# --------------------------------------------------
# 11. Export evaluation report
# --------------------------------------------------

st.divider()
st.subheader("📥 Export Evaluation Report")

report = {
    "evaluation_metrics": metrics,
    "benchmark_results": results,
}

report_json = json.dumps(
    report,
    indent=4,
    ensure_ascii=False,
    default=str,
)

st.download_button(
    label="⬇ Download Evaluation Report (JSON)",
    data=report_json,
    file_name="insightflow_agent_evaluation.json",
    mime="application/json",
)

st.caption(
    "Note: This benchmark evaluates predefined questions and expected "
    "results. It now covers direct analysis, comparisons, revenue "
    "contribution, complete workflows, and chart generation. "
    "Follow-up conversation handling and broader reasoning evaluation "
    "are planned for a future benchmark expansion."
)
