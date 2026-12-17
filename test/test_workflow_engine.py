import pandas as pd
import pytest

from src.workflow_engine import (
    execute_sales_analysis,
    format_sales_analysis,
    WORKFLOW_STEPS,
)


@pytest.fixture
def sample_df():
    return pd.DataFrame(
        {
            "date": [
                "2026-01-01",
                "2026-01-02",
                "2026-01-03",
            ],
            "product": ["Laptop", "Phone", "Tablet"],
            "region": ["Colombo", "Kandy", "Galle"],
            "units_sold": [2, 4, 3],
            "unit_price": [1000, 600, 200],
        }
    )


def test_all_workflow_tasks_are_completed(sample_df):
    results = execute_sales_analysis(sample_df)

    assert results["tasks_completed"] == WORKFLOW_STEPS
    assert len(results["tasks_completed"]) == 3


def test_product_analysis_results(sample_df):
    results = execute_sales_analysis(sample_df)

    product = results["results"]["product_analysis"]

    assert product["top_revenue_product"] == "Phone"
    assert product["top_revenue"] == 2400.0
    assert product["best_selling_product"] == "Phone"
    assert product["best_selling_units"] == 4
    assert product["product_count"] == 3


def test_regional_analysis_results(sample_df):
    results = execute_sales_analysis(sample_df)

    regional = results["results"]["regional_analysis"]

    assert regional["highest_region"] == "Kandy"
    assert regional["lowest_region"] == "Galle"
    assert regional["revenue_difference"] == 1800.0


def test_data_quality_results(sample_df):
    results = execute_sales_analysis(sample_df)

    quality = results["results"]["data_quality_analysis"]

    assert quality["duplicate_rows"] == 0
    assert quality["invalid_units_sold"] == 0
    assert quality["invalid_unit_price"] == 0


def test_report_contains_analysis_results(sample_df):
    results = execute_sales_analysis(sample_df)
    report = format_sales_analysis(results)

    assert "Sales Analysis Report" in report
    assert "Phone" in report
    assert "Kandy" in report
    assert "Galle" in report
    assert "Data Quality" in report


def test_empty_dataset_is_rejected():
    df = pd.DataFrame(
        columns=["date", "product", "region", "units_sold", "unit_price"]
    )

    with pytest.raises(ValueError):
        execute_sales_analysis(df)



def test_workflow_trace_records_all_successful_steps(sample_df):
    results = execute_sales_analysis(sample_df)

    trace = results["execution_trace"]

    assert trace["status"] == "completed"
    assert trace["failed_step"] is None
    assert len(trace["steps"]) == 3

    for step in trace["steps"]:
        assert step["status"] == "completed"
        assert step["duration_ms"] is not None
        assert step["duration_ms"] >= 0


def test_product_analysis_failure_is_recorded(
    sample_df,
    monkeypatch,
):
    import src.workflow_engine as workflow

    def raise_error(df):
        raise RuntimeError("Product analysis failed")

    monkeypatch.setattr(workflow, "revenue_by_product", raise_error)

    results = execute_sales_analysis(sample_df)
    trace = results["execution_trace"]

    assert trace["status"] == "failed"
    assert trace["failed_step"] == "product_analysis"

    assert trace["steps"][0]["status"] == "failed"
    assert trace["steps"][0]["error"] == "Product analysis failed"

    assert trace["steps"][1]["status"] == "not_executed"
    assert trace["steps"][2]["status"] == "not_executed"

    assert results["tasks_completed"] == []


def test_regional_analysis_failure_is_recorded(
    sample_df,
    monkeypatch,
):
    import src.workflow_engine as workflow

    def raise_error(df):
        raise RuntimeError("Regional analysis failed")

    monkeypatch.setattr(
        workflow,
        "compare_regional_revenue",
        raise_error,
    )

    results = execute_sales_analysis(sample_df)
    trace = results["execution_trace"]

    assert trace["status"] == "failed"
    assert trace["failed_step"] == "regional_analysis"

    assert trace["steps"][0]["status"] == "completed"
    assert trace["steps"][1]["status"] == "failed"
    assert trace["steps"][1]["error"] == "Regional analysis failed"
    assert trace["steps"][2]["status"] == "not_executed"

    assert results["tasks_completed"] == ["product_analysis"]


def test_data_quality_failure_is_recorded(
    sample_df,
    monkeypatch,
):
    import src.workflow_engine as workflow

    def raise_error(df):
        raise RuntimeError("Data quality analysis failed")

    monkeypatch.setattr(
        workflow,
        "check_data_quality",
        raise_error,
    )

    results = execute_sales_analysis(sample_df)
    trace = results["execution_trace"]

    assert trace["status"] == "failed"
    assert trace["failed_step"] == "data_quality_analysis"

    assert trace["steps"][0]["status"] == "completed"
    assert trace["steps"][1]["status"] == "completed"
    assert trace["steps"][2]["status"] == "failed"

    assert results["tasks_completed"] == [
        "product_analysis",
        "regional_analysis",
    ]

    for step in trace["steps"]:
        assert step["duration_ms"] is not None
        assert step["duration_ms"] >= 0
