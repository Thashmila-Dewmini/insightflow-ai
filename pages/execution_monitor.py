
import streamlit as st
import pandas as pd


st.title("🕵️ Agent Execution Monitor")

st.caption(
    "Explore how InsightFlow processes questions, "
    "selects tools, and executes analysis workflows."
)

st.divider()


# --------------------------------------------------
# Retrieve execution history
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

execution_records = []

for message in st.session_state.messages:

    if message.get("role") != "assistant":
        continue

    trace = message.get("trace")

    if trace:
        execution_records.append({
            "answer": message.get("content", ""),
            "trace": trace,
        })


# --------------------------------------------------
# Empty state
# --------------------------------------------------

if not execution_records:

    st.info(
        "No execution history is available yet. "
        "Go to AI Analyst and ask a question about your dataset."
    )

    st.stop()


# --------------------------------------------------
# Overall execution metrics
# --------------------------------------------------

total_executions = len(execution_records)

completed_executions = sum(
    record["trace"].get("status") == "completed"
    for record in execution_records
)

failed_executions = sum(
    record["trace"].get("status") == "failed"
    for record in execution_records
)

col1, col2, col3 = st.columns(3)

col1.metric("Total executions", total_executions)
col2.metric("Completed", completed_executions)
col3.metric("Failed", failed_executions)

st.divider()


# --------------------------------------------------
# Select an execution
# --------------------------------------------------

st.subheader("📋 Execution History")

selected_index = st.selectbox(
    "Select an execution to inspect",
    options=list(range(total_executions)),
    format_func=lambda index: (
        f"{index + 1}. "
        f"{execution_records[index]['trace'].get('question', 'Unknown question')[:65]}"
    ),
)

selected_record = execution_records[selected_index]
trace = selected_record["trace"]


# --------------------------------------------------
# Execution overview
# --------------------------------------------------

st.subheader("Execution Overview")

status = trace.get("status", "unknown")
duration = trace.get("duration_ms")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Status", status.title())

with col2:
    st.metric(
        "Execution time",
        f"{duration:.2f} ms" if duration is not None else "N/A",
    )

with col3:
    st.metric(
        "Execution path",
        trace.get("execution_path") or "N/A",
    )

st.markdown("**Original question**")
st.write(trace.get("question", "N/A"))

resolved_question = trace.get("resolved_question")

if resolved_question and resolved_question != trace.get("question"):
    st.markdown("**Resolved question**")
    st.write(resolved_question)

if trace.get("goal"):
    st.markdown("**Analysis goal**")
    st.write(trace["goal"])


# --------------------------------------------------
# Tool execution details
# --------------------------------------------------

st.divider()
st.subheader("🔧 Tool Execution Timeline")

steps = trace.get("steps", [])

if not steps:
    st.info("No tool execution steps were recorded.")

else:

    for index, step in enumerate(steps, start=1):

        tool_name = step.get("tool", "Unknown")
        step_status = step.get("status", "unknown")
        reason = step.get("reason", "")
        step_duration = step.get("duration_ms")

        with st.container(border=True):

            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(
                    f"**{index}. `{tool_name}`**"
                )

                if reason:
                    st.caption(reason)

            with col2:

                if step_status == "completed":
                    st.success("Completed")

                elif step_status == "failed":
                    st.error("Failed")

                elif step_status == "not_executed":
                    st.warning("Not executed")

                else:
                    st.info(step_status.title())

            if step_duration is not None:
                st.caption(
                    f"Execution duration: {step_duration:.2f} ms"
                )

            if step.get("error"):
                st.error(step["error"])


# --------------------------------------------------
# Workflow execution details
# --------------------------------------------------

workflow_trace = trace.get("workflow_trace")

if workflow_trace:

    st.divider()
    st.subheader("🔄 Workflow Execution")

    workflow_status = workflow_trace.get("status", "unknown")

    if workflow_status == "completed":
        st.success("Workflow completed successfully.")

    elif workflow_status == "failed":
        st.error(
            f"Workflow failed at: "
            f"{workflow_trace.get('failed_step', 'Unknown')}"
        )
        if workflow_trace.get("error"):
            st.error(
                f"Workflow error: {workflow_trace['error']}"
            )

    workflow_steps = workflow_trace.get("steps", [])

    for index, step in enumerate(workflow_steps, start=1):

        step_name = step.get("step", "Unknown stage")
        step_status = step.get("status", "unknown")

        with st.expander(
            f"{index}. {step_name.replace('_', ' ').title()}"
        ):

            if step_status == "completed":
                st.success("Stage completed")

            elif step_status == "failed":
                st.error("Stage failed")

            elif step_status == "not_executed":
                st.warning("Stage not executed")

            else:
                st.info(step_status.title())

            if step.get("duration_ms") is not None:
                st.metric(
                    "Duration",
                    f"{step['duration_ms']:.2f} ms",
                )

            if step.get("error"):
                st.error(step["error"])


# --------------------------------------------------
# Error information
# --------------------------------------------------

if trace.get("error"):

    st.divider()
    st.subheader("⚠️ Error Details")
    st.error(trace["error"])

if trace.get("failed_step"):
    st.write(f"**Failed step:** {trace['failed_step']}")


# --------------------------------------------------
# Final response
# --------------------------------------------------

st.divider()
st.subheader("💬 Agent Response")

st.write(selected_record["answer"])
