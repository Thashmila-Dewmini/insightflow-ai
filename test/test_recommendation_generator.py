import pytest

from src.recommendation_generator import (
    generate_recommendations,
    format_recommendations,
)


@pytest.fixture
def sample_workflow_results():
    return {
        "results": {
            "product_analysis": {
                "top_revenue_product": "Laptop",
                "best_selling_product": "Phone",
                "revenue_contribution": [
                    {
                        "product": "Laptop",
                        "revenue": 3500000,
                        "revenue_percentage": 45.57,
                    },
                    {
                        "product": "Phone",
                        "revenue": 3145000,
                        "revenue_percentage": 40.95,
                    },
                    {
                        "product": "Tablet",
                        "revenue": 1035000,
                        "revenue_percentage": 13.48,
                    },
                ],
            },
            "regional_analysis": {
                "highest_region": "Kandy",
                "lowest_region": "Galle",
                "revenue_difference": 480000,
            },
            "data_quality_analysis": {
                "missing_values": {
                    "date": 0,
                    "product": 0,
                },
                "duplicate_rows": 0,
                "invalid_units_sold": 0,
                "invalid_unit_price": 0,
            },
        }
    }


def test_generate_recommendations(sample_workflow_results):
    recommendations = generate_recommendations(
        sample_workflow_results
    )

    assert len(recommendations) == 4
    assert any("86.52%" in item for item in recommendations)
    assert any("Kandy" in item and "Galle" in item for item in recommendations)
    assert any("Phone" in item and "Laptop" in item for item in recommendations)


def test_data_quality_recommendation(sample_workflow_results):
    recommendations = generate_recommendations(
        sample_workflow_results
    )

    assert any(
        "Continue monitoring data quality" in item
        for item in recommendations
    )


def test_data_quality_issues_recommendation(sample_workflow_results):
    sample_workflow_results["results"]["data_quality_analysis"][
        "duplicate_rows"
    ] = 2

    recommendations = generate_recommendations(
        sample_workflow_results
    )

    assert any(
        "Review and resolve" in item
        for item in recommendations
    )


def test_format_recommendations():
    recommendations = [
        "Monitor product revenue concentration.",
        "Review regional performance.",
    ]

    result = format_recommendations(recommendations)

    assert "## Business Recommendations" in result
    assert "- Monitor product revenue concentration." in result
    assert "- Review regional performance." in result


def test_format_empty_recommendations():
    result = format_recommendations([])

    assert result == "No recommendations are currently available."


def test_invalid_workflow_results():
    with pytest.raises(ValueError):
        generate_recommendations({})

    with pytest.raises(ValueError):
        generate_recommendations(None)
