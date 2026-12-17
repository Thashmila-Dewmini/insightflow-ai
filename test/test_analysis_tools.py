import pandas as pd
import pytest

from src.analysis_tools import (
    calculate_revenue,
    total_revenue,
    revenue_by_product,
    best_selling_product,
    revenue_by_region,
    check_data_quality,
    revenue_contribution_by_product,
    revenue_contribution_by_region,
)

def sample_data():
    return pd.DataFrame({
        "product": ["Laptop", "Photo", "Tablet"],
        "region": ["Colombo", "Kandy", "Galle"],
        "units_sold": [2, 3, 4],
        "unit_price": [1000, 500, 250],
    })

def test_calculate_revenue():
    result = calculate_revenue(sample_data())
    assert result["revenue"].tolist() == [2000, 1500, 1000]

def test_total_revenue():
    assert total_revenue(sample_data()) == 4500.0

def test_revenue_by_product():
    result = revenue_by_product(sample_data())

    assert result["product"].tolist() == ["Laptop", "Photo", "Tablet"]
    assert result["revenue"].tolist() == [2000, 1500, 1000]

def test_best_selling_product():
    result = best_selling_product(sample_data())
    assert result == {"product": "Tablet", "units_sold": 4}

def test_revenue_by_region():
    result = revenue_by_region(sample_data())
    assert result["region"].tolist() == ["Colombo", "Kandy", "Galle"]
    assert result["revenue"].tolist() == [2000, 1500, 1000]

def test_check_data_quality():
    result = check_data_quality(sample_data())
    assert result["duplicate_rows"] == 0
    assert result["invalid_units_sold"] == 0
    assert result["invalid_unit_price"] == 0
    assert all(value == 0 for value in result["missing_values"].values())

def test_revenue_contribution_by_product():
    df = pd.DataFrame({
        "date": ["2026-01-01", "2026-01-02", "2026-01-03"],
        "product": ["Laptop", "Phone", "Tablet"],
        "region": ["Colombo", "Kandy", "Galle"],
        "units_sold": [14, 37, 23],
        "unit_price": [250000, 85000, 45000],
    })

    result = revenue_contribution_by_product(df)

    assert result.iloc[0]["product"] == "Laptop"
    assert result.iloc[0]["revenue_percentage"] == 45.57
    assert round(result["revenue_percentage"].sum(), 2) == 100.00


def test_revenue_contribution_by_region():
    df = pd.DataFrame({
        "date": ["2026-01-01", "2026-01-02", "2026-01-03"],
        "product": ["Laptop", "Phone", "Tablet"],
        "region": ["Colombo", "Kandy", "Galle"],
        "units_sold": [14, 37, 23],
        "unit_price": [250000, 85000, 45000],
    })

    result = revenue_contribution_by_region(df)

    assert result.iloc[0]["region"] == "Colombo"
    assert round(result["revenue_percentage"].sum(), 2) == 100.00


def test_product_contribution_with_zero_revenue():
    df = pd.DataFrame({
        "date": ["2026-01-01"],
        "product": ["Laptop"],
        "region": ["Colombo"],
        "units_sold": [5],
        "unit_price": [0],
    })

    with pytest.raises(ValueError, match="total revenue is zero"):
        revenue_contribution_by_product(df)


def test_region_contribution_with_zero_revenue():
    df = pd.DataFrame({
        "date": ["2026-01-01"],
        "product": ["Laptop"],
        "region": ["Colombo"],
        "units_sold": [5],
        "unit_price": [0],
    })

    with pytest.raises(ValueError, match="total revenue is zero"):
        revenue_contribution_by_region(df)