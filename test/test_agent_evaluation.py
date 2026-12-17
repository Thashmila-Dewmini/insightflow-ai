import os

import pandas as pd
import pytest

from src.agent_evaluation import (
    BENCHMARK_CASES,
    check_answer_correctness,
    evaluate_agent,
    evaluate_single_case,
    evaluate_chart,
    evaluate_workflow,
    get_executed_tool,
)


@pytest.fixture
def sample_df():
    return pd.read_csv("data/sample_sales.csv")


# --------------------------------------------------
# 1. Benchmark structure
# --------------------------------------------------

def test_benchmark_contains_thirteen_cases():
    assert len(BENCHMARK_CASES) == 13
    

def test_benchmark_ids_are_unique():
    ids = [case["id"] for case in BENCHMARK_CASES]

    assert len(ids) == len(set(ids))


def test_benchmark_contains_all_evaluation_types():
    evaluation_types = {
        case["evaluation_type"]
        for case in BENCHMARK_CASES
    }

    expected_types = {
        "direct_tool",
        "product_comparison",
        "regional_comparison",
        "contribution",
        "workflow",
        "chart",
    }

    assert expected_types.issubset(evaluation_types)


# --------------------------------------------------
# 2. Answer correctness
# --------------------------------------------------

def test_answer_correctness():
    answer = (
        "Laptop generated the highest revenue: "
        "LKR 3,500,000.00."
    )

    assert check_answer_correctness(
        answer,
        ["Laptop", "LKR 3,500,000.00"],
    )


def test_answer_correctness_fails_for_wrong_answer():
    answer = "Phone generated the highest revenue."

    assert not check_answer_correctness(
        answer,
        ["Laptop"],
    )


def test_answer_correctness_with_empty_expected_items():
    assert check_answer_correctness(
        "Chart generated successfully.",
        [],
    )


# --------------------------------------------------
# 3. Execution trace helpers
# --------------------------------------------------

def test_get_executed_tool():
    trace = {
        "steps": [
            {"tool": "first_tool"},
            {"tool": "second_tool"},
        ]
    }

    assert get_executed_tool(trace) == "second_tool"


def test_get_executed_tool_without_steps():
    assert get_executed_tool({}) is None


# --------------------------------------------------
# 4. Chart evaluation
# --------------------------------------------------

def test_chart_evaluation_with_existing_file(tmp_path):
    chart_file = tmp_path / "revenue_chart.png"
    chart_file.write_bytes(b"test image")

    answer = (
        f"Chart generated successfully. "
        f"Saved to: {chart_file}"
    )

    trace = {
        "execution_path": "chart_generation",
        "steps": [
            {
                "tool": "revenue_by_product_chart",
                "status": "completed",
            }
        ],
    }

    execution_success, answer_correct, chart_path = (
        evaluate_chart(trace, answer)
    )

    assert execution_success
    assert answer_correct
    assert chart_path == str(chart_file)


def test_chart_evaluation_fails_when_file_is_missing():
    answer = (
        "Chart generated successfully. "
        "Saved to: outputs/charts/missing_chart.png"
    )

    trace = {
        "execution_path": "chart_generation",
        "steps": [
            {
                "tool": "revenue_by_product_chart",
                "status": "completed",
            }
        ],
    }

    execution_success, answer_correct, chart_path = (
        evaluate_chart(trace, answer)
    )

    assert not execution_success
    assert not answer_correct


# --------------------------------------------------
# 5. Workflow evaluation
# --------------------------------------------------

def test_workflow_evaluation_success():
    trace = {
        "workflow_trace": {
            "status": "completed",
            "steps": [
                {"step": "product_analysis", "status": "completed"},
                {"step": "regional_analysis", "status": "completed"},
                {"step": "data_quality_analysis", "status": "completed"},
            ],
        }
    }

    answer = (
        "Laptop was the highest revenue product. "
        "Kandy had the highest regional revenue. "
        "Data Quality analysis completed."
    )

    workflow_success, answer_correct = evaluate_workflow(
        trace,
        answer,
        ["Laptop", "Kandy", "Data Quality"],
    )

    assert workflow_success
    assert answer_correct


def test_workflow_evaluation_fails_for_incomplete_steps():
    trace = {
        "workflow_trace": {
            "status": "failed",
            "steps": [
                {"step": "product_analysis", "status": "completed"},
                {"step": "regional_analysis", "status": "failed"},
                {"step": "data_quality_analysis", "status": "not_executed"},
            ],
        }
    }

    workflow_success, answer_correct = evaluate_workflow(
        trace,
        "Laptop and Kandy",
        ["Laptop", "Kandy"],
    )

    assert not workflow_success
    assert answer_correct


# --------------------------------------------------
# 6. Individual benchmark evaluation
# --------------------------------------------------

def test_total_revenue_benchmark(sample_df):
    case = next(
        case for case in BENCHMARK_CASES
        if case["id"] == "EV001"
    )

    result = evaluate_single_case(case, sample_df)

    assert result["intent_correct"]
    assert result["tool_selection_correct"]
    assert result["execution_success"]
    assert result["answer_correct"]


def test_product_comparison_benchmark(sample_df):
    case = next(
        case for case in BENCHMARK_CASES
        if case["id"] == "EV006"
    )

    result = evaluate_single_case(case, sample_df)

    assert result["execution_path"] == "product_comparison"
    assert result["tool_selection_correct"]
    assert result["answer_correct"]


def test_revenue_contribution_benchmark(sample_df):
    case = next(
        case for case in BENCHMARK_CASES
        if case["id"] == "EV008"
    )

    result = evaluate_single_case(case, sample_df)

    assert result["execution_success"]
    assert result["answer_correct"]


# --------------------------------------------------
# 7. Complete agent evaluation
# --------------------------------------------------

def test_evaluate_agent_returns_all_metrics(sample_df):
    evaluation = evaluate_agent(sample_df)

    assert "metrics" in evaluation
    assert "results" in evaluation

    metrics = evaluation["metrics"]

    assert metrics["total_cases"] == 13
    assert len(evaluation["results"]) == 13

    assert "intent_accuracy" in metrics
    assert "tool_selection_accuracy" in metrics
    assert "execution_success_rate" in metrics
    assert "answer_accuracy" in metrics
    assert "average_duration_ms" in metrics
    assert "overall_pass_rate" in metrics
    assert "category_metrics" in metrics


def test_direct_evaluation_uses_expected_tools(sample_df):
    evaluation = evaluate_agent(sample_df)

    direct_results = [
        result
        for result in evaluation["results"]
        if result["expected_tool"] is not None
    ]

    assert len(direct_results) == 5

    for result in direct_results:
        assert (
            result["expected_tool"]
            == result["executed_tool"]
        )


def test_all_results_contain_pass_status(sample_df):
    evaluation = evaluate_agent(sample_df)

    for result in evaluation["results"]:
        assert "passed" in result
        assert isinstance(result["passed"], bool)


# --------------------------------------------------
# 8. Invalid dataset
# --------------------------------------------------

def test_empty_dataset_is_rejected():
    empty_df = pd.DataFrame()

    with pytest.raises(ValueError):
        evaluate_agent(empty_df)


# --------------------------------------------------
# 9. Regional comparison benchmarks
# --------------------------------------------------

@pytest.mark.parametrize(
    "case_id",
    ["EV007", "EV011", "EV012", "EV013"],
)
def test_regional_comparison_benchmarks(sample_df, case_id):
    case = next(
        case for case in BENCHMARK_CASES
        if case["id"] == case_id
    )

    result = evaluate_single_case(case, sample_df)

    assert result["execution_path"] == "regional_comparison"
    assert result["execution_success"]
    assert result["tool_selection_correct"]
    assert result["answer_correct"]
    assert result["passed"]