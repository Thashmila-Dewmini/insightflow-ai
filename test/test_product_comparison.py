import pandas as pd
import pytest

from src.agent import (
    infer_product_comparison_intent,
    format_product_comparison,
)


@pytest.fixture
def sales_data():
    return pd.DataFrame({
        "product": [
            "Laptop",
            "Phone",
            "Tablet",
        ],
        "units_sold": [14, 37, 23],
        "unit_price": [250000, 85000, 45000],
    })


def test_detect_product_comparison(sales_data):
    question = "How does Laptop compare with Phone?"

    result = infer_product_comparison_intent(
        question,
        sales_data,
    )

    assert result == ["Laptop", "Phone"]


def test_non_comparison_question_returns_none(sales_data):
    question = "Which product generates the most revenue?"

    result = infer_product_comparison_intent(
        question,
        sales_data,
    )

    assert result is None


def test_product_comparison_results(sales_data):
    result = format_product_comparison(
        sales_data,
        ["Laptop", "Phone"],
    )

    assert "Laptop: LKR 3,500,000.00" in result
    assert "Phone: LKR 3,145,000.00" in result
    assert "LKR 355,000.00 more revenue" in result
