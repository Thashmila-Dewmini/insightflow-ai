import streamlit as st
import pandas as pd

from src.analysis_tools import (
    revenue_contribution_by_product,
    revenue_contribution_by_region,
)


# --------------------------------------------------
# Page heading
# --------------------------------------------------

st.title("📊 InsightFlow AI")
st.caption(
    "Your AI-powered data analyst for exploring "
    "sales data and discovering business insights."
)

st.divider()


# --------------------------------------------------
# Retrieve uploaded dataset
# --------------------------------------------------

df = st.session_state.dataset

if df is None:
    st.info(
        "Upload a valid CSV file using the sidebar "
        "to get started."
    )
    st.stop()


# --------------------------------------------------
# Prepare dataset
# --------------------------------------------------

data = df.copy()

data["units_sold"] = pd.to_numeric(
    data["units_sold"], errors="coerce"
)

data["unit_price"] = pd.to_numeric(
    data["unit_price"], errors="coerce"
)

data["revenue"] = (
    data["units_sold"] * data["unit_price"]
)

total_revenue = data["revenue"].sum()
total_units = data["units_sold"].sum()

total_products = data["product"].nunique()
total_regions = data["region"].nunique()

total_records = len(data)


# --------------------------------------------------
# Calculate data quality metrics
# --------------------------------------------------

missing_values = int(data.isna().sum().sum())

duplicate_rows = int(data.duplicated().sum())

invalid_units = int(
    (
        data["units_sold"].isna()
        | (data["units_sold"] < 0)
    ).sum()
)

invalid_prices = int(
    (
        data["unit_price"].isna()
        | (data["unit_price"] < 0)
    ).sum()
)


# --------------------------------------------------
# KPI dashboard
# --------------------------------------------------

st.subheader("📈 Business Performance")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Revenue",
        f"LKR {total_revenue / 1_000_000:.2f}M",
    )

with col2:
    st.metric(
        "Units Sold",
        f"{total_units:,.0f}",
    )

with col3:
    st.metric(
        "Products",
        f"{total_products:,}",
    )

with col4:
    st.metric(
        "Regions",
        f"{total_regions:,}",
    )

st.divider()


# --------------------------------------------------
# Revenue analysis charts
# --------------------------------------------------

st.subheader("📊 Revenue Analysis")

product_data = revenue_contribution_by_product(data)

region_data = revenue_contribution_by_region(data)

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("#### Revenue by Product")

    product_chart = (
        product_data
        .sort_values("revenue", ascending=False)
        .set_index("product")[["revenue"]]
    )

    st.bar_chart(
        product_chart,
        y_label="Revenue (LKR)",
    )

with chart_col2:
    st.markdown("#### Revenue by Region")

    region_chart = (
        region_data
        .sort_values("revenue", ascending=False)
        .set_index("region")[["revenue"]]
    )

    st.bar_chart(
        region_chart,
        y_label="Revenue (LKR)",
    )

st.divider()


# --------------------------------------------------
# Business insights
# --------------------------------------------------

st.subheader("💡 Key Business Insights")

if total_revenue > 0 and not product_data.empty and not region_data.empty:

    best_product = product_data.iloc[0]
    best_region = region_data.iloc[0]

    insight_col1, insight_col2 = st.columns(2)

    with insight_col1:
        st.markdown("#### 🏆 Top Revenue-Generating Product")

        st.metric(
            "Product",
            best_product["product"],
            delta=(
                f'{best_product["revenue_percentage"]:.2f}% '
                "of total revenue"
            ),
        )

        st.write(
            f'Revenue: LKR {best_product["revenue"]:,.2f}'
        )

    with insight_col2:
        st.markdown("#### 🌍 Top Revenue-Generating Region")

        st.metric(
            "Region",
            best_region["region"],
            delta=(
                f'{best_region["revenue_percentage"]:.2f}% '
                "of total revenue"
            ),
        )

        st.write(
            f'Revenue: LKR {best_region["revenue"]:,.2f}'
        )

else:
    st.warning(
        "Revenue insights cannot be generated "
        "because the dataset has no positive revenue."
    )

st.divider()


# --------------------------------------------------
# Data quality overview
# --------------------------------------------------

st.subheader("🔍 Data Quality Overview")

quality_col1, quality_col2, quality_col3, quality_col4 = (
    st.columns(4)
)

with quality_col1:
    st.metric("Missing Values", missing_values)

with quality_col2:
    st.metric("Duplicate Rows", duplicate_rows)

with quality_col3:
    st.metric("Invalid Units", invalid_units)

with quality_col4:
    st.metric("Invalid Prices", invalid_prices)

if (
    missing_values == 0
    and duplicate_rows == 0
    and invalid_units == 0
    and invalid_prices == 0
):
    st.success("No data quality issues detected.")

else:
    st.warning(
        "Potential data quality issues were detected. "
        "Review the dataset before using it for analysis."
    )

st.divider()


# --------------------------------------------------
# Dataset information
# --------------------------------------------------

st.subheader("📁 Dataset Information")

dataset_key = st.session_state.get("dataset_key")

dataset_name = (
    dataset_key[0]
    if dataset_key
    else "Uploaded dataset"
)

info_col1, info_col2, info_col3 = st.columns(3)

with info_col1:
    st.metric("Total Records", f"{total_records:,}")

with info_col2:
    st.metric("Total Columns", f"{len(data.columns):,}")

with info_col3:
    st.metric(
        "Dataset Size",
        f"{data.memory_usage(deep=True).sum() / 1024:.1f} KB",
    )

st.write(f"**Dataset name:** {dataset_name}")

st.write(
    f"**Available columns:** {', '.join(df.columns)}"
)

with st.expander("Preview Dataset", expanded=False):
    st.dataframe(
        df.head(20),
        use_container_width=True,
    )
