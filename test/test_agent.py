import pandas as pd
from src.agent import (
    infer_obvious_intent,
    execute_tool,
    format_tool_result,
)
from main import validate_dataset


def sample_data():
    return pd.read_csv("data/sample_sales.csv")


def test_revenue_question_selects_product_revenue():
    assert (
        infer_obvious_intent("Which product brings in the most money?")
        == "get_revenue_by_product"
    )


def test_units_question_selects_best_selling_product():
    assert (
        infer_obvious_intent("Which item sold the most units?")
        == "get_best_selling_product"
    )


def test_region_question_selects_regional_revenue():
    assert (
        infer_obvious_intent("Compare revenue across all regions.")
        == "get_revenue_by_region"
    )


def test_total_revenue_is_correct():
    df = sample_data()

    result = execute_tool("get_total_revenue", df)

    assert result["total_revenue"] == 7_680_000.0
    assert result["currency"] == "LKR"


def test_product_revenue_ranking_is_correct():
    df = sample_data()

    result = execute_tool("get_revenue_by_product", df)

    assert result["data"][0]["product"] == "Laptop"
    assert result["data"][0]["revenue"] == 3_500_000


def test_region_revenue_ranking_is_correct():
    df = sample_data()

    result = execute_tool("get_revenue_by_region", df)

    assert result["data"][0]["region"] == "Kandy"
    assert result["data"][0]["revenue"] == 2_775_000


def test_best_selling_product_is_correct():
    df = sample_data()

    result = execute_tool("get_best_selling_product", df)

    assert result["product"] == "Phone"
    assert result["units_sold"] == 37


def test_formatted_answer_uses_correct_revenue():
    answer = format_tool_result(
        "get_total_revenue",
        {"total_revenue": 7_680_000.0, "currency": "LKR"},
    )

    assert answer == "Total revenue is LKR 7,680,000.00."



def test_valid_dataset_passes_validation():
    df = sample_data()

    assert validate_dataset(df) == []


def test_missing_required_column_is_detected():
    df = sample_data().drop(columns=["region"])

    errors = validate_dataset(df)

    assert len(errors) == 1
    assert "region" in errors[0]


def test_missing_values_are_detected():
    df = sample_data()
    df.loc[0, "product"] = None

    errors = validate_dataset(df)

    assert any("product" in error for error in errors)
