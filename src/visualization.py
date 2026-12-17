from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px

from src.analysis_tools import (
    revenue_by_product, 
    revenue_by_region,
    revenue_contribution_by_product,
    revenue_contribution_by_region,
)


OUTPUT_DIR = Path("outputs/charts")


def plot_revenue_by_product(df: pd.DataFrame) -> str:
    """Save a bar chart showing revenue by product."""

    data = revenue_by_product(df)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.bar(data["product"], data["revenue"])
    ax.set_title("Revenue by Product")
    ax.set_xlabel("Product")
    ax.set_ylabel("Revenue (LKR)")
    ax.ticklabel_format(axis="y", style="plain")
    ax.grid(axis="y", alpha=0.3)

    fig.tight_layout()

    output_path = OUTPUT_DIR / "revenue_by_product.png"
    fig.savefig(output_path, dpi=150)
    plt.close(fig)

    return str(output_path)


def plot_revenue_by_region(df: pd.DataFrame) -> str:
    """Save a bar chart showing revenue by region."""

    data = revenue_by_region(df)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.bar(data["region"], data["revenue"])
    ax.set_title("Revenue by Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Revenue (LKR)")
    ax.ticklabel_format(axis="y", style="plain")
    ax.grid(axis="y", alpha=0.3)

    fig.tight_layout()

    output_path = OUTPUT_DIR / "revenue_by_region.png"
    fig.savefig(output_path, dpi=150)
    plt.close(fig)

    return str(output_path)


def create_product_revenue_figure(df: pd.DataFrame):
    """Create an interactive product revenue chart."""

    data = revenue_by_product(df)

    data = data.sort_values(
        by="revenue",
        ascending=False,
    )

    fig = px.bar(
        data,
        x="product",
        y="revenue",
        title="Revenue by Product",
        labels={
            "product": "Product",
            "revenue": "Revenue (LKR)",
        },
    )

    fig.update_traces(
        text=[
            f"LKR {value:,.0f}"
            for value in data["revenue"]
        ],
        textposition="outside",
        hovertemplate=(
            "%{x}<br>"
            "Revenue: LKR %{y:,.2f}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        showlegend=False,
        yaxis_tickformat=",.0f",
        xaxis_title=None,
        yaxis_title="Revenue (LKR)",
        margin=dict(t=60, b=30),
    )

    return fig


def create_region_revenue_figure(df: pd.DataFrame):
    """Create an interactive regional revenue chart."""

    data = revenue_by_region(df)

    data = data.sort_values(
        by="revenue",
        ascending=False,
    )

    fig = px.bar(
        data,
        x="region",
        y="revenue",
        title="Revenue by Region",
        labels={
            "region": "Region",
            "revenue": "Revenue (LKR)",
        },
    )

    fig.update_traces(
        text=[
            f"LKR {value:,.0f}"
            for value in data["revenue"]
        ],
        textposition="outside",
        hovertemplate=(
            "%{x}<br>"
            "Revenue: LKR %{y:,.2f}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        showlegend=False,
        yaxis_tickformat=",.0f",
        xaxis_title=None,
        yaxis_title="Revenue (LKR)",
        margin=dict(t=60, b=30),
    )

    return fig


def create_product_contribution_figure(df):
    """Create a donut chart showing product revenue contribution."""

    data = revenue_contribution_by_product(df)

    fig = px.pie(
        data,
        names="product",
        values="revenue",
        title="Revenue Contribution by Product",
        hole=0.45,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="label+percent",
        hovertemplate=(
            "%{label}<br>"
            "Revenue: LKR %{value:,.0f}<br>"
            "Contribution: %{percent}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        margin=dict(t=60, b=20, l=20, r=20),
    )

    return fig


def create_region_contribution_figure(df):
    """Create a donut chart showing regional revenue contribution."""

    data = revenue_contribution_by_region(df)

    fig = px.pie(
        data,
        names="region",
        values="revenue",
        title="Revenue Contribution by Region",
        hole=0.45,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="label+percent",
        hovertemplate=(
            "%{label}<br>"
            "Revenue: LKR %{value:,.0f}<br>"
            "Contribution: %{percent}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        margin=dict(t=60, b=20, l=20, r=20),
    )

    return fig