
import pandas as pd
import pytest

from src import agent
from src.agent import run_agent, run_agent_with_trace
from src.agent_trace import create_execution_trace


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "date": ["2026-01-01", "2026-01-02"],
        "product": ["Laptop", "Phone"],
        "region": ["Colombo", "Kandy"],
        "units_sold": [5, 10],
        "unit_price": [250000, 85000],
    })


def test_run_agent_with_trace(sample_df):
    answer, trace = run_agent_with_trace(
        "What is the total revenue?",
        sample_df,
    )

    assert "Total revenue" in answer
    assert trace["status"] == "completed"
    assert trace["execution_path"] == "direct_tool"
    assert trace["steps"][0]["tool"] == "get_total_revenue"


def test_trace_contains_original_and_resolved_question(sample_df):
    question = "What is the total revenue?"

    _, trace = run_agent_with_trace(question, sample_df)

    assert trace["question"] == question
    assert trace["resolved_question"] == question


def test_existing_run_agent_returns_string(sample_df):
    answer = run_agent(
        "What is the total revenue?",
        sample_df,
    )

    assert isinstance(answer, str)
    assert "Total revenue" in answer


def test_regional_comparison_records_total_duration(sample_df):
    answer, trace = run_agent_with_trace(
        "Compare the highest and lowest performing regions.",
        sample_df,
    )

    assert "Regional Revenue Comparison" in answer

    assert trace["status"] == "completed"
    assert trace["execution_path"] == "regional_comparison"

    assert trace["duration_ms"] is not None
    assert trace["duration_ms"] >= 0

    assert len(trace["steps"]) == 5

    for step in trace["steps"]:
        assert step["duration_ms"] is not None
        assert step["duration_ms"] >= 0


def test_direct_tool_failure_records_failed_step(
    sample_df,
    monkeypatch,
):
    trace = create_execution_trace("What is the total revenue?")

    monkeypatch.setattr(
        agent,
        "create_execution_trace",
        lambda question: trace,
    )

    def raise_error(tool_name, df):
        raise RuntimeError("Revenue calculation failed")

    monkeypatch.setattr(agent, "execute_tool", raise_error)

    with pytest.raises(RuntimeError, match="Revenue calculation failed"):
        run_agent_with_trace(
            "What is the total revenue?",
            sample_df,
        )

    assert trace["status"] == "failed"
    assert trace["failed_step"] == "direct_tool:get_total_revenue"
    assert trace["error"] == "Revenue calculation failed"
    assert trace["duration_ms"] is not None
    assert trace["duration_ms"] >= 0


def test_regional_comparison_failure_records_failed_step(
    sample_df,
    monkeypatch,
):
    question = "Compare the highest and lowest performing regions."
    trace = create_execution_trace(question)

    monkeypatch.setattr(
        agent,
        "create_execution_trace",
        lambda question: trace,
    )

    def raise_error(df, trace=None, regions=None):
        raise RuntimeError("Regional comparison failed")

    monkeypatch.setattr(
        agent,
        "compare_regional_revenue",
        raise_error,
    )

    with pytest.raises(RuntimeError, match="Regional comparison failed"):
        run_agent_with_trace(question, sample_df)

    assert trace["status"] == "failed"
    assert trace["failed_step"] == "regional_revenue_comparison"
    assert trace["error"] == "Regional comparison failed"
    assert trace["duration_ms"] is not None
    assert trace["duration_ms"] >= 0


def test_complete_workflow_is_attached_to_agent_trace(sample_df):
    answer, trace = run_agent_with_trace(
        "Perform a complete sales analysis.",
        sample_df,
    )

    assert "Sales Analysis Report" in answer
    assert trace["status"] == "completed"

    workflow_trace = trace["workflow_trace"]

    assert workflow_trace["status"] == "completed"
    assert len(workflow_trace["steps"]) == 3

    assert trace["steps"][-1]["tool"] == "complete_sales_analysis"
    assert trace["steps"][-1]["status"] == "completed"


def test_workflow_failure_is_reflected_in_agent_trace(
    sample_df,
    monkeypatch,
):
    import src.workflow_engine as workflow

    def raise_error(df):
        raise RuntimeError("Product analysis failed")

    monkeypatch.setattr(
        workflow,
        "revenue_by_product",
        raise_error,
    )

    answer, trace = run_agent_with_trace(
        "Perform a complete sales analysis.",
        sample_df,
    )

    assert "could not be completed" in answer

    assert trace["status"] == "failed"
    assert trace["failed_step"] == "product_analysis"

    assert trace["workflow_trace"]["status"] == "failed"
    assert trace["workflow_trace"]["failed_step"] == "product_analysis"

    assert trace["steps"][-1]["status"] == "failed"
    assert trace["duration_ms"] is not None
    assert trace["duration_ms"] >= 0


def test_explicit_complete_analysis_bypasses_follow_up_resolution(
    sample_df,
    monkeypatch,
):
    import src.agent as agent

    def unexpected_resolution(question, history):
        raise AssertionError(
            "Explicit complete-analysis requests should not be resolved."
        )

    monkeypatch.setattr(
        agent,
        "resolve_follow_up_question",
        unexpected_resolution,
    )

    answer, trace = run_agent_with_trace(
        "Perform a complete sales analysis.",
        sample_df,
        conversation_history=[
            {
                "role": "assistant",
                "content": "Total revenue is LKR 7,680,000.",
            }
        ],
    )

    assert trace["status"] == "completed"
    assert trace["execution_path"] == "complete_sales_analysis"
    assert trace["workflow_trace"]["status"] == "completed"

    assert len(trace["workflow_trace"]["steps"]) == 3
    assert "Phone: LKR 850,000.00" in answer


def test_planner_failure_is_recorded_in_agent_trace(monkeypatch, sample_df):
    def fail_planner(question):
        raise RuntimeError("Ollama is unavailable")

    monkeypatch.setattr(agent, "create_analysis_plan", fail_planner)
    monkeypatch.setattr(
        agent,
        "resolve_follow_up_question",
        lambda question, history: question,
    )

    answer, trace = agent.run_agent_with_trace(
        "Analyze product revenue",
        sample_df,
    )

    assert "planner could not process" in answer.lower()
    assert trace["status"] == "failed"
    assert trace["failed_step"] == "planned_analysis"
    assert trace["planner_result"] == "failed"
    assert "Ollama is unavailable" in trace["error"]


def test_planned_execution_failure_is_recorded_in_trace(
    monkeypatch,
    sample_df,
):
    plan = {
        "goal": "Analyze product revenue",
        "steps": [
            {
                "tool": "get_revenue_by_product",
                "reason": "Calculate product revenue",
            }
        ],
    }

    monkeypatch.setattr(
        agent,
        "resolve_follow_up_question",
        lambda question, history: question,
    )

    monkeypatch.setattr(
        agent,
        "create_analysis_plan",
        lambda question: plan,
    )

    def fail_execution(plan, data, trace=None):
        raise RuntimeError("Analysis tool failed")

    monkeypatch.setattr(
        agent,
        "execute_analysis_plan",
        fail_execution,
    )

    answer, trace = agent.run_agent_with_trace(
        "Analyze product revenue",
        sample_df,
    )

    assert "analysis could not be completed" in answer.lower()
    assert trace["status"] == "failed"
    assert trace["failed_step"] == "planned_analysis"
    assert trace["planner_result"] == "execution_failed"
    assert trace["error"] == "Analysis tool failed"