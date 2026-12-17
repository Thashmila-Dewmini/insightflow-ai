import pandas as pd
import pytest

from src.workflow_engine import execute_sales_analysis
from src.insight_generator import (
    generate_insights,
    format_insights,
)


@pytest.fixture
def sample_workflow_results():
    df = pd.DataFrame(
        {
            "date": [
                "2026-01-01",
                "2026-01-02",
                "2026-01-03",
                "2026-01-04",
            ],
            "product": ["Laptop", "Phone", "Laptop", "Phone"],
            "region": ["Colombo", "Kandy", "Galle", "Kandy"],
            "units_sold": [5, 10, 3, 8],
            "unit_price": [1000, 500, 1000, 500],
        }
    )

    return execute_sales_analysis(df)


def test_generate_insights(sample_workflow_results):
    insights = generate_insights(sample_workflow_results)

    assert len(insights) == 5

    assert any("Laptop" in insight for insight in insights)
    assert any("Phone" in insight for insight in insights)
    assert any("Kandy" in insight for insight in insights)
    assert any("Galle" in insight for insight in insights)


def test_product_revenue_concentration(sample_workflow_results):
    insights = generate_insights(sample_workflow_results)

    assert any("100.00%" in insight for insight in insights)


def test_format_insights():
    insights = [
        "Laptop generated the highest revenue.",
        "Phone sold the most units.",
    ]

    report = format_insights(insights)

    assert "Key Business Insights" in report
    assert "Laptop generated the highest revenue." in report
    assert "Phone sold the most units." in report


def test_format_empty_insights():
    report = format_insights([])

    assert report == "No additional insights could be generated."


def test_invalid_workflow_results():
    with pytest.raises(ValueError):
        generate_insights({})
