
import streamlit as st
import pandas as pd

from src.visualization import (
    create_product_revenue_figure,
    create_region_revenue_figure,
    create_product_contribution_figure,
    create_region_contribution_figure,
)


# --------------------------------------------------
# Page heading
# --------------------------------------------------

st.title("📊 Revenue Analysis")

st.caption(
    "Explore revenue distribution, compare business "
    "performance, and understand revenue contributions."
)

st.divider()


# --------------------------------------------------
# Retrieve uploaded dataset
# --------------------------------------------------

df = st.session_state.dataset

if df is None:
    st.info(
        "Upload a valid CSV file using the sidebar "
        "to explore revenue analysis."
    )
    st.stop()


# --------------------------------------------------
# Prepare dataset
# --------------------------------------------------

data = df.copy()

data["revenue"] = (
    data["units_sold"] * data["unit_price"]
)

total_revenue = data["revenue"].sum()
total_units = data["units_sold"].sum()

average_revenue = (
    total_revenue / total_units
    if total_units > 0
    else 0
)


# --------------------------------------------------
# Overall revenue summary
# --------------------------------------------------

st.subheader("📈 Overall Revenue Performance")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Revenue",
        f"LKR {total_revenue:,.2f}",
    )

with col2:
    st.metric(
        "Total Units Sold",
        f"{total_units:,.0f}",
    )

with col3:
    st.metric(
        "Average Revenue per Unit",
        (
            f"LKR {average_revenue:,.2f}"
            if total_units > 0
            else "N/A"
        ),
    )

st.divider()


# --------------------------------------------------
# Interactive filters
# --------------------------------------------------

st.subheader("🔎 Explore Revenue")

filter_col1, filter_col2 = st.columns(2)

with filter_col1:
    selected_products = st.multiselect(
        "Filter by Product",
        options=sorted(data["product"].dropna().unique()),
        default=sorted(data["product"].dropna().unique()),
    )

with filter_col2:
    selected_regions = st.multiselect(
        "Filter by Region",
        options=sorted(data["region"].dropna().unique()),
        default=sorted(data["region"].dropna().unique()),
    )


# Apply filters

filtered_df = data[
    data["product"].isin(selected_products)
    & data["region"].isin(selected_regions)
].copy()

if filtered_df.empty:
    st.warning(
        "No records match the selected filters. "
        "Please select at least one product and region."
    )
    st.stop()


# Filtered metrics

filtered_revenue = filtered_df["revenue"].sum()
filtered_units = filtered_df["units_sold"].sum()

filtered_average = (
    filtered_revenue / filtered_units
    if filtered_units > 0
    else 0
)

st.markdown("#### Selected Dataset Performance")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Filtered Revenue",
        f"LKR {filtered_revenue:,.2f}",
    )

with col2:
    st.metric(
        "Filtered Units Sold",
        f"{filtered_units:,.0f}",
    )

with col3:
    st.metric(
        "Average Revenue per Unit",
        (
            f"LKR {filtered_average:,.2f}"
            if filtered_units > 0
            else "N/A"
        ),
    )

st.divider()


# --------------------------------------------------
# Revenue distribution charts
# --------------------------------------------------

st.subheader("📊 Revenue Distribution")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("#### Revenue by Product")

    product_figure = create_product_revenue_figure(
        filtered_df
    )

    st.plotly_chart(
        product_figure,
        use_container_width=True,
    )

with chart_col2:
    st.markdown("#### Revenue by Region")

    region_figure = create_region_revenue_figure(
        filtered_df
    )

    st.plotly_chart(
        region_figure,
        use_container_width=True,
    )

st.divider()


# --------------------------------------------------
# Revenue contribution analysis
# --------------------------------------------------

st.subheader("🎯 Revenue Contribution Analysis")

contribution_col1, contribution_col2 = st.columns(2)

if filtered_revenue > 0:

    with contribution_col1:
        st.markdown("#### Product Contribution")

        product_contribution_figure = (
            create_product_contribution_figure(
                filtered_df
            )
        )

        st.plotly_chart(
            product_contribution_figure,
            use_container_width=True,
        )

    with contribution_col2:
        st.markdown("#### Regional Contribution")

        region_contribution_figure = (
            create_region_contribution_figure(
                filtered_df
            )
        )

        st.plotly_chart(
            region_contribution_figure,
            use_container_width=True,
        )

else:
    st.info(
        "Contribution charts are unavailable because "
        "the selected records have zero total revenue."
    )

st.divider()


# --------------------------------------------------
# Product and regional rankings
# --------------------------------------------------

st.subheader("🏆 Revenue Rankings")

ranking_col1, ranking_col2 = st.columns(2)

product_ranking = (
    filtered_df.groupby("product", as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        units_sold=("units_sold", "sum"),
    )
    .sort_values("revenue", ascending=False)
)

region_ranking = (
    filtered_df.groupby("region", as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        units_sold=("units_sold", "sum"),
    )
    .sort_values("revenue", ascending=False)
)

with ranking_col1:
    st.markdown("#### Product Performance")

    product_ranking_display = product_ranking.copy()

    product_ranking_display["revenue"] = (
        product_ranking_display["revenue"].map(
            lambda value: f"LKR {value:,.2f}"
        )
    )

    st.dataframe(
        product_ranking_display,
        use_container_width=True,
        hide_index=True,
    )

with ranking_col2:
    st.markdown("#### Regional Performance")

    region_ranking_display = region_ranking.copy()

    region_ranking_display["revenue"] = (
        region_ranking_display["revenue"].map(
            lambda value: f"LKR {value:,.2f}"
        )
    )

    st.dataframe(
        region_ranking_display,
        use_container_width=True,
        hide_index=True,
    )

st.divider()


# --------------------------------------------------
# Key revenue insights
# --------------------------------------------------

st.subheader("💡 Revenue Insights")

if filtered_revenue > 0:

    best_product = product_ranking.iloc[0]
    best_region = region_ranking.iloc[0]

    insight_col1, insight_col2 = st.columns(2)

    with insight_col1:
        st.markdown("#### Top Revenue Product")

        st.metric(
            "Product",
            best_product["product"],
            delta=(
                f"{best_product['revenue'] / filtered_revenue * 100:.2f}% "
                "of selected revenue"
            ),
        )

        st.write(
            f"Revenue: LKR {best_product['revenue']:,.2f}"
        )

    with insight_col2:
        st.markdown("#### Top Revenue Region")

        st.metric(
            "Region",
            best_region["region"],
            delta=(
                f"{best_region['revenue'] / filtered_revenue * 100:.2f}% "
                "of selected revenue"
            ),
        )

        st.write(
            f"Revenue: LKR {best_region['revenue']:,.2f}"
        )

else:
    st.info(
        "No positive revenue was generated by the selected records."
    )

st.divider()


# --------------------------------------------------
# Detailed revenue breakdown
# --------------------------------------------------

st.subheader("📋 Detailed Revenue Breakdown")

breakdown = filtered_df[
    ["date", "product", "region", "units_sold", "unit_price", "revenue"]
].copy()

breakdown["unit_price"] = breakdown["unit_price"].map(
    lambda value: f"LKR {value:,.2f}"
)

breakdown["revenue"] = breakdown["revenue"].map(
    lambda value: f"LKR {value:,.2f}"
)

st.dataframe(
    breakdown,
    use_container_width=True,
    hide_index=True,
)

st.caption(
    f"Showing {len(filtered_df):,} records "
    f"out of {len(data):,} total records."
)
