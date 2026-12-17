import pandas as pd
import pytest

from src import agent
from src.agent import run_planned_analysis

from unittest.mock import patch
from types import SimpleNamespace


def test_planned_analysis_executes_all_components(monkeypatch):

    df = pd.DataFrame({
        "date": ["2026-01-01"],
        "product": ["Laptop"],
        "region": ["Colombo"],
        "units_sold": [5],
        "unit_price": [250000],
    })

    fake_plan = {
        "goal": "Analyze product revenue",
        "steps": [
            {
                "tool": "get_revenue_by_product",
                "reason": "Compare product revenue",
            }
        ],
    }

    fake_results = {
        "goal": "Analyze product revenue",
        "results": {
            "get_revenue_by_product": [
                {"product": "Laptop", "revenue": 3500000}
            ]
        },
        "tasks_completed": 1,
    }

    monkeypatch.setattr(
        agent,
        "create_analysis_plan",
        lambda question: fake_plan,
    )

    monkeypatch.setattr(
        agent,
        "execute_analysis_plan",
        lambda plan, data, trace=None: fake_results
    )

    monkeypatch.setattr(
        agent,
        "generate_analysis_response",
        lambda question, results: "Laptop generated LKR 3,500,000.",
    )

    answer = agent.run_planned_analysis(
        "Analyze product revenue",
        df,
    )

    assert answer == "Laptop generated LKR 3,500,000."


def test_empty_plan_returns_none(monkeypatch):

    df = pd.DataFrame({
        "product": ["Laptop"],
        "revenue": [3500000],
    })

    fake_plan = {
        "goal": "Unrelated request",
        "steps": [],
    }

    monkeypatch.setattr(
        agent,
        "create_analysis_plan",
        lambda question: fake_plan,
    )

    answer = agent.run_planned_analysis(
        "Tell me a joke",
        df,
    )

    assert answer is None


def test_empty_plan_returns_none_for_unsupported_question():

    plan = {
        "goal": "No relevant sales analysis",
        "steps": [],
    }

    with patch(
        "src.agent.create_analysis_plan",
        return_value=plan,
    ):
        answer = run_planned_analysis(
            "What is the weather today?",
            None,
        )

    assert answer is None


def test_empty_plan_does_not_execute_tools():

    plan = {
        "goal": "No relevant sales analysis",
        "steps": [],
    }

    with patch(
        "src.agent.create_analysis_plan",
        return_value=plan,
    ), patch(
        "src.agent.execute_analysis_plan"
    ) as mock_executor:

        answer = run_planned_analysis(
            "Tell me a joke",
            None,
        )

    mock_executor.assert_not_called()
    assert answer is None


def test_planner_failure_returns_readable_message(monkeypatch):
    df = pd.DataFrame({
        "product": ["Laptop"],
        "revenue": [3500000],
    })

    def raise_error(question):
        raise RuntimeError("Ollama is unavailable")

    monkeypatch.setattr(
        agent,
        "create_analysis_plan",
        raise_error,
    )

    answer = agent.run_planned_analysis(
        "Analyze product revenue",
        df,
    )

    assert isinstance(answer, str)
    assert "planner" in answer.lower()
    assert "try again" in answer.lower()


def test_planner_failure_does_not_execute_tools(monkeypatch):
    df = pd.DataFrame({
        "product": ["Laptop"],
        "revenue": [3500000],
    })

    def raise_error(question):
        raise RuntimeError("Ollama is unavailable")

    monkeypatch.setattr(
        agent,
        "create_analysis_plan",
        raise_error,
    )

    monkeypatch.setattr(
        agent,
        "execute_analysis_plan",
        lambda plan, data: pytest.fail(
            "Tools should not execute after planner failure."
        ),
    )

    answer = agent.run_planned_analysis(
        "Analyze product revenue",
        df,
    )

    assert isinstance(answer, str)


def test_tool_execution_failure_returns_readable_message(monkeypatch):
    df = pd.DataFrame({
        "product": ["Laptop"],
        "revenue": [3500000],
    })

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
        "create_analysis_plan",
        lambda question: plan,
    )

    def fail_execution(plan, data):
        raise RuntimeError("Analysis tool failed")

    monkeypatch.setattr(
        agent,
        "execute_analysis_plan",
        fail_execution,
    )

    answer = agent.run_planned_analysis(
        "Analyze product revenue",
        df,
    )

    assert isinstance(answer, str)
    assert "analysis could not be completed" in answer.lower()


def test_tool_execution_failure_does_not_generate_response(monkeypatch):
    df = pd.DataFrame({
        "product": ["Laptop"],
        "revenue": [3500000],
    })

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
        "create_analysis_plan",
        lambda question: plan,
    )

    def fail_execution(plan, data):
        raise RuntimeError("Analysis tool failed")

    monkeypatch.setattr(
        agent,
        "execute_analysis_plan",
        fail_execution,
    )

    def unexpected_response(question, results):
        pytest.fail(
            "Response generation must not run after execution failure."
        )

    monkeypatch.setattr(
        agent,
        "generate_analysis_response",
        unexpected_response,
    )

    answer = agent.run_planned_analysis(
        "Analyze product revenue",
        df,
    )

    assert "analysis could not be completed" in answer.lower()


def test_execution_trace_records_partial_failure():
    from src.tool_executor import execute_analysis_plan

    df = pd.DataFrame({
        "date": ["2026-01-01"],
        "product": ["Laptop"],
        "region": ["Colombo"],
        "units_sold": [5],
        "unit_price": [250000],
    })

    plan = {
        "goal": "Analyze sales",
        "steps": [
            {
                "tool": "get_total_revenue",
                "reason": "Calculate total revenue",
            },
            {
                "tool": "get_revenue_by_product",
                "reason": "Calculate product revenue",
            },
            {
                "tool": "get_best_selling_product",
                "reason": "Identify best-selling product",
            },
        ],
    }

    trace = {
        "steps": [
            {
                "tool": step["tool"],
                "status": "pending",
            }
            for step in plan["steps"]
        ]
    }

    from src import tool_executor

    original_tool = tool_executor.AVAILABLE_TOOLS[
        "get_revenue_by_product"
    ]

    def fail_tool(df):
        raise RuntimeError("Simulated tool failure")

    tool_executor.AVAILABLE_TOOLS[
        "get_revenue_by_product"
    ] = fail_tool

    try:
        with pytest.raises(RuntimeError, match="Simulated tool failure"):
            execute_analysis_plan(plan, df, trace=trace)
    finally:
        tool_executor.AVAILABLE_TOOLS[
            "get_revenue_by_product"
        ] = original_tool

    assert trace["steps"][0]["status"] == "completed"
    assert trace["steps"][1]["status"] == "failed"
    assert trace["steps"][2]["status"] == "not_executed"


def test_empty_plan_triggers_llm_fallback(monkeypatch):

    df = pd.DataFrame({
        "date": ["2026-01-01"],
        "product": ["Laptop"],
        "region": ["Colombo"],
        "units_sold": [5],
        "unit_price": [250000],
    })

    empty_plan = {
        "goal": "No suitable planned analysis",
        "steps": [],
    }

    # Make the planner return an empty plan.
    monkeypatch.setattr(
        agent,
        "create_analysis_plan",
        lambda question: empty_plan,
    )

    # Avoid depending on the conversation-resolution model.
    monkeypatch.setattr(
        agent,
        "resolve_follow_up_question",
        lambda question, history: question,
    )

    # Simulate the LLM selecting the total revenue tool.
    fake_response = SimpleNamespace(
        message=SimpleNamespace(
            tool_calls=[
                SimpleNamespace(
                    function=SimpleNamespace(
                        name="get_total_revenue"
                    )
                )
            ]
        )
    )

    monkeypatch.setattr(
        agent,
        "chat",
        lambda **kwargs: fake_response,
    )

    answer, trace = agent.run_agent_with_trace(
        "How much money was generated?",
        df,
    )

    assert "LKR 1,250,000.00" in answer

    assert trace["execution_path"] == "llm_fallback"

    assert any(
        step["tool"] == "get_total_revenue"
        and step["status"] == "completed"
        for step in trace["steps"]
    )