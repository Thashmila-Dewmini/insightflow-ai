
import os
import streamlit as st

from src.agent import (
    run_agent_with_trace,
    infer_chart_intent,
    execute_chart,
)


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.title("🤖 InsightFlow AI Analyst")

st.caption(
    "Your AI-powered sales analyst. Ask questions, "
    "explore your data, and generate actionable insights."
)

st.divider()


# --------------------------------------------------
# Session state initialization
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "dataset" not in st.session_state:
    st.session_state.dataset = None


# --------------------------------------------------
# Execution trace renderer
# --------------------------------------------------

def render_execution_trace(trace: dict):
    """Display the agent's execution trace."""

    with st.expander("🔍 View analysis execution details"):

        status = trace.get("status", "unknown")

        if status == "completed":
            st.success("Analysis completed successfully.")
        elif status == "failed":
            st.error("Analysis failed.")
        else:
            st.info(f"Execution status: {status}")

        # Request understanding
        st.markdown("### Request understanding")

        st.write(
            f"**Original question:** "
            f"{trace.get('question', 'N/A')}"
        )

        resolved_question = trace.get("resolved_question")

        if resolved_question and (
            resolved_question != trace.get("question")
        ):
            st.write(
                f"**Resolved question:** {resolved_question}"
            )

        # Analysis goal
        if trace.get("goal"):
            st.markdown("### Analysis goal")
            st.write(trace["goal"])

        # Execution overview
        st.markdown("### Execution overview")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Execution path",
                trace.get("execution_path", "N/A"),
            )

        with col2:
            duration = trace.get("duration_ms")

            st.metric(
                "Execution time",
                (
                    f"{duration:.2f} ms"
                    if duration is not None
                    else "N/A"
                ),
            )

        # Main execution steps
        st.markdown("### Tools executed")

        steps = trace.get("steps", [])

        if not steps:
            st.info("No analysis tools were executed.")

        for index, step in enumerate(steps, start=1):

            tool_name = step.get("tool", "Unknown")
            step_status = step.get("status", "pending")

            with st.container(border=True):

                st.markdown(
                    f"**{index}. `{tool_name}`**"
                )

                if step.get("reason"):
                    st.caption(step["reason"])

                if step_status == "completed":
                    st.success("Completed")
                elif step_status == "failed":
                    st.error("Failed")
                else:
                    st.info(step_status.title())

                duration = step.get("duration_ms")

                if duration is not None:
                    st.caption(
                        f"Execution time: {duration:.2f} ms"
                    )

        # Detailed workflow
        workflow_trace = trace.get("workflow_trace")

        if workflow_trace:

            st.divider()
            st.markdown("### Complete workflow")

            workflow_status = workflow_trace.get("status")

            if workflow_status == "completed":
                st.success("All workflow stages completed.")
            elif workflow_status == "failed":
                st.error(
                    "Workflow failed at: "
                    f"{workflow_trace.get('failed_step', 'Unknown')}"
                )

            workflow_steps = workflow_trace.get("steps", [])

            for index, step in enumerate(
                workflow_steps,
                start=1,
            ):

                step_name = step.get(
                    "step",
                    "Unknown stage",
                )

                step_status = step.get(
                    "status",
                    "pending",
                )

                with st.expander(
                    f"{index}. "
                    f"{step_name.replace('_', ' ').title()}"
                ):

                    if step_status == "completed":
                        st.success("Stage completed")

                    elif step_status == "failed":
                        st.error("Stage failed")

                    elif step_status == "not_executed":
                        st.info("Stage not executed")

                    else:
                        st.info("Stage pending")

                    duration = step.get("duration_ms")

                    if duration is not None:
                        st.metric(
                            "Stage execution time",
                            f"{duration:.2f} ms",
                        )

                    if step.get("error"):
                        st.error(step["error"])

        # Error information
        error = trace.get("error")

        if error:
            st.divider()
            st.markdown("### Error details")
            st.error(error)

        if trace.get("failed_step"):
            st.caption(
                f"Failed step: {trace['failed_step']}"
            )


# --------------------------------------------------
# Dataset validation
# --------------------------------------------------

df = st.session_state.dataset

if df is None:

    st.info(
        "Upload a valid CSV file using the sidebar "
        "before interacting with your AI analyst."
    )

    st.stop()

if df.empty:

    st.warning(
        "Your dataset is empty. Please upload a CSV "
        "containing valid sales records."
    )

    st.stop()


# --------------------------------------------------
# Example questions
# --------------------------------------------------

with st.expander("💡 Example questions", expanded=True):

    st.markdown(
        """
        **Revenue analysis**
        - What is the total revenue?
        - Which product generates the most revenue?
        - Compare revenue across all regions.

        **Product analysis**
        - Which product sold the most units?
        - Show revenue contribution by product.

        **Data quality**
        - Check the data quality of my dataset.

        **Visualizations**
        - Show revenue by product as a chart.
        - Show revenue by region as a chart.

        **Complete analysis**
        - Perform a complete sales analysis.
        """
    )


st.divider()


# --------------------------------------------------
# Chat heading and controls
# --------------------------------------------------

header_col1, header_col2 = st.columns([5, 1])

with header_col1:
    st.subheader("💬 Chat with Your Data Analyst")

with header_col2:

    if st.button(
        "Clear chat",
        use_container_width=True,
    ):

        st.session_state.messages = []
        st.rerun()


# --------------------------------------------------
# Conversation history
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        chart_path = message.get("chart")

        if chart_path:

            if os.path.exists(chart_path):
                st.image(
                    chart_path,
                    use_container_width=True,
                )
            else:
                st.warning(
                    "The previously generated chart "
                    "is no longer available."
                )

        trace = message.get("trace")

        if trace:
            render_execution_trace(trace)


# --------------------------------------------------
# User input
# --------------------------------------------------

question = st.chat_input(
    "Ask something about your sales dataset..."
)


# --------------------------------------------------
# Process user question
# --------------------------------------------------

if question:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        try:

            with st.spinner(
                "InsightFlow is analysing your question..."
            ):

                chart_intent = infer_chart_intent(question)

                # --------------------------------------
                # Chart generation
                # --------------------------------------

                if chart_intent is not None:

                    chart_path = execute_chart(
                        chart_intent,
                        df,
                    )

                    if not chart_path or not os.path.exists(
                        chart_path
                    ):
                        raise FileNotFoundError(
                            "Chart generation did not produce "
                            "a valid image file."
                        )

                    answer = (
                        "Your chart has been generated "
                        "successfully."
                    )

                    trace = {
                        "question": question,
                        "resolved_question": question,
                        "goal": (
                            "Generate a sales data visualization."
                        ),
                        "execution_path": "chart_generation",
                        "steps": [
                            {
                                "tool": chart_intent,
                                "reason": (
                                    "Generate a chart using "
                                    "the uploaded dataset."
                                ),
                                "status": "completed",
                            }
                        ],
                        "status": "completed",
                        "error": None,
                    }

                # --------------------------------------
                # Agent execution
                # --------------------------------------

                else:

                    answer, trace = run_agent_with_trace(
                        question,
                        df,
                        st.session_state.messages,
                    )

                    chart_path = None

            # ------------------------------------------
            # Display response
            # ------------------------------------------

            st.markdown(answer)

            if chart_path:
                st.image(
                    chart_path,
                    use_container_width=True,
                )

            if trace:
                render_execution_trace(trace)

            # Save assistant response
            assistant_message = {
                "role": "assistant",
                "content": answer,
                "trace": trace,
            }

            if chart_path:
                assistant_message["chart"] = chart_path

            st.session_state.messages.append(
                assistant_message
            )

        except Exception as error:

            answer = (
                "I couldn't process that request. "
                "Please check your question and dataset, "
                "then try again."
            )

            st.error(answer)

            with st.expander("Technical error details"):
                st.exception(error)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                }
            )
