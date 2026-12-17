
from pathlib import Path

import pandas as pd

from src.visualization import (
    plot_revenue_by_product,
    plot_revenue_by_region,
    create_product_contribution_figure,
    create_region_contribution_figure,
)


def sample_data():
    return pd.read_csv("data/sample_sales.csv")


def test_product_chart_is_created():
    output = Path(plot_revenue_by_product(sample_data()))

    assert output.exists()
    assert output.stat().st_size > 0


def test_region_chart_is_created():
    output = Path(plot_revenue_by_region(sample_data()))

    assert output.exists()
    assert output.stat().st_size > 0


def test_product_contribution_chart_is_created():
    df = pd.DataFrame({
        "date": ["2026-01-01", "2026-01-02", "2026-01-03"],
        "product": ["Laptop", "Phone", "Tablet"],
        "region": ["Colombo", "Kandy", "Galle"],
        "units_sold": [14, 37, 23],
        "unit_price": [250000, 85000, 45000],
    })

    fig = create_product_contribution_figure(df)

    assert fig is not None
    assert fig.data[0].type == "pie"
    assert fig.layout.title.text == "Revenue Contribution by Product"


def test_region_contribution_chart_is_created():
    df = pd.DataFrame({
        "date": ["2026-01-01", "2026-01-02", "2026-01-03"],
        "product": ["Laptop", "Phone", "Tablet"],
        "region": ["Colombo", "Kandy", "Galle"],
        "units_sold": [14, 37, 23],
        "unit_price": [250000, 85000, 45000],
    })

    fig = create_region_contribution_figure(df)

    assert fig is not None
    assert fig.data[0].type == "pie"
    assert fig.layout.title.text == "Revenue Contribution by Region"