import pandas as pd
import pytest

from src.multi_step_analysis import (
    compare_regional_revenue,
    format_regional_comparison,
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


def test_regional_comparison(sample_df):
    result = compare_regional_revenue(sample_df)

    assert result["highest_region"] == "Kandy"
    assert result["highest_revenue"] == 2400.0

    assert result["lowest_region"] == "Galle"
    assert result["lowest_revenue"] == 600.0

    assert result["revenue_difference"] == 1800.0
    assert result["regions_analyzed"] == 3


def test_comparison_format_contains_results(sample_df):
    result = compare_regional_revenue(sample_df)
    answer = format_regional_comparison(result)

    assert "Kandy" in answer
    assert "Galle" in answer
    assert "1,800.00" in answer


def test_empty_dataset_is_rejected():
    empty_df = pd.DataFrame(
        columns=[
            "date",
            "product",
            "region",
            "units_sold",
            "unit_price",
        ]
    )

    with pytest.raises(ValueError):
        compare_regional_revenue(empty_df)



def test_regional_comparison_records_step_durations(sample_df):
    trace = {"steps": []}

    result = compare_regional_revenue(
        sample_df,
        trace=trace,
    )

    format_regional_comparison(
        result,
        trace=trace,
    )

    assert len(trace["steps"]) == 5

    expected_steps = [
        "revenue_by_region",
        "identify_highest_region",
        "identify_lowest_region",
        "calculate_revenue_difference",
        "format_regional_comparison",
    ]

    actual_steps = [step["tool"] for step in trace["steps"]]

    assert actual_steps == expected_steps

    for step in trace["steps"]:
        assert step["status"] == "completed"
        assert step["duration_ms"] is not None
        assert step["duration_ms"] >= 0



def test_compare_only_two_selected_regions(sample_df):
    result = compare_regional_revenue(
        sample_df,
        regions=["Kandy", "Galle"],
    )

    assert result["highest_region"] == "Kandy"
    assert result["highest_revenue"] == 2400.0

    assert result["lowest_region"] == "Galle"
    assert result["lowest_revenue"] == 600.0

    assert result["revenue_difference"] == 1800.0
    assert result["regions_analyzed"] == 2


def test_selected_regions_are_case_insensitive(sample_df):
    result = compare_regional_revenue(
        sample_df,
        regions=["kandy", "galle"],
    )

    assert result["regions_analyzed"] == 2
    assert result["highest_region"] == "Kandy"
    assert result["lowest_region"] == "Galle"


def test_comparison_rejects_unknown_region(sample_df):
    with pytest.raises(ValueError, match="Region not found"):
        compare_regional_revenue(
            sample_df,
            regions=["Kandy", "Jaffna"],
        )


def test_comparison_requires_two_different_regions(sample_df):
    with pytest.raises(ValueError, match="two different regions"):
        compare_regional_revenue(
            sample_df,
            regions=["Kandy", "Kandy"],
        )
