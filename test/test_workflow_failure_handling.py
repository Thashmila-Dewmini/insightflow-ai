
import pandas as pd

from unittest.mock import patch

from src.workflow_engine import execute_sales_analysis


def test_workflow_preserves_results_when_regional_analysis_fails():

    df = pd.DataFrame({
        "date": ["2026-01-01", "2026-01-02"],
        "product": ["Laptop", "Phone"],
        "region": ["Colombo", "Kandy"],
        "units_sold": [2, 3],
        "unit_price": [250000, 85000],
    })

    with patch(
        "src.workflow_engine.compare_regional_revenue",
        side_effect=ValueError("Simulated regional analysis failure"),
    ):

        result = execute_sales_analysis(df)

    # Product analysis should be preserved.
    assert "product_analysis" in result["results"]

    # Regional analysis should not be available.
    assert "regional_analysis" not in result["results"]

    # Data quality should not execute after the failure.
    assert "data_quality_analysis" not in result["results"]

    # Workflow should report the failure.
    assert result["execution_trace"]["status"] == "failed"

    assert (
        result["execution_trace"]["failed_step"]
        == "regional_analysis"
    )

    assert (
        result["execution_trace"]["error"]
        == "Simulated regional analysis failure"
    )

    # Check the stage statuses.
    steps = {
        step["step"]: step["status"]
        for step in result["execution_trace"]["steps"]
    }

    assert steps["product_analysis"] == "completed"
    assert steps["regional_analysis"] == "failed"
    assert steps["data_quality_analysis"] == "not_executed"



from src.workflow_engine import format_sales_analysis


def test_partial_workflow_report_does_not_crash():

    partial_result = {
        "tasks_completed": ["product_analysis"],
        "results": {
            "product_analysis": {
                "top_revenue_product": "Laptop",
                "top_revenue": 500000.0,
                "best_selling_product": "Phone",
                "best_selling_units": 10,
                "product_count": 2,
                "revenue_contribution": [
                    {
                        "product": "Laptop",
                        "revenue": 500000.0,
                        "revenue_percentage": 70.0,
                    },
                    {
                        "product": "Phone",
                        "revenue": 214285.71,
                        "revenue_percentage": 30.0,
                    },
                ],
            }
        },
        "error": "Simulated regional analysis failure",
        "execution_trace": {
            "status": "failed",
            "failed_step": "regional_analysis",
        },
    }

    report = format_sales_analysis(partial_result)

    assert "Laptop" in report
    assert "Product Performance" in report
    assert "Regional analysis was not completed." in report
    assert "Data quality analysis was not completed." in report
    assert "Simulated regional analysis failure" in report
