
import pandas as pd
import streamlit as st

from src.analysis_tools import check_data_quality


# --------------------------------------------------
# Page heading
# --------------------------------------------------

st.title("🔍 Data Quality Dashboard")

st.caption(
    "Evaluate dataset completeness, consistency, "
    "and data validity before performing analysis."
)

st.divider()


# --------------------------------------------------
# Retrieve uploaded dataset
# --------------------------------------------------

df = st.session_state.dataset

if df is None:
    st.info(
        "Upload a valid CSV file using the sidebar "
        "to perform data quality analysis."
    )
    st.stop()


# --------------------------------------------------
# Calculate data quality results
# --------------------------------------------------

quality_results = check_data_quality(df)

missing_values = sum(
    quality_results["missing_values"].values()
)

duplicate_rows = quality_results["duplicate_rows"]

invalid_units = quality_results["invalid_units_sold"]

invalid_prices = quality_results["invalid_unit_price"]

total_records = len(df)
total_cells = df.shape[0] * df.shape[1]

missing_percentage = (
    (missing_values / total_cells) * 100
    if total_cells > 0
    else 0
)

duplicate_percentage = (
    (duplicate_rows / total_records) * 100
    if total_records > 0
    else 0
)

has_quality_issues = (
    missing_values > 0
    or duplicate_rows > 0
    or invalid_units > 0
    or invalid_prices > 0
)


# --------------------------------------------------
# Overall quality status
# --------------------------------------------------

st.subheader("📊 Overall Dataset Status")

if has_quality_issues:
    st.warning(
        "Data quality issues were detected. "
        "Review the validation results below."
    )
else:
    st.success(
        "Excellent! No data quality issues were detected."
    )


# --------------------------------------------------
# Data quality KPI metrics
# --------------------------------------------------

st.subheader("📈 Quality Summary")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Missing Values",
        f"{missing_values:,}",
    )

with col2:
    st.metric(
        "Duplicate Rows",
        f"{duplicate_rows:,}",
    )

with col3:
    st.metric(
        "Invalid Units",
        f"{invalid_units:,}",
    )

with col4:
    st.metric(
        "Invalid Prices",
        f"{invalid_prices:,}",
    )

st.divider()


# --------------------------------------------------
# Dataset completeness
# --------------------------------------------------

st.subheader("📋 Dataset Completeness")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Records",
        f"{total_records:,}",
    )

with col2:
    st.metric(
        "Total Columns",
        f"{len(df.columns):,}",
    )

with col3:
    st.metric(
        "Missing Value Percentage",
        f"{missing_percentage:.2f}%",
    )

if total_cells > 0:
    completeness = 100 - missing_percentage

    st.markdown("**Dataset Completeness**")

    st.progress(
        completeness / 100,
        text=f"{completeness:.2f}% of dataset cells contain values.",
    )

st.divider()


# --------------------------------------------------
# Missing values by column
# --------------------------------------------------

st.subheader("🔎 Missing Values by Column")

missing_data = pd.DataFrame({
    "Column": list(
        quality_results["missing_values"].keys()
    ),
    "Missing Values": list(
        quality_results["missing_values"].values()
    ),
})

if total_records > 0:

    missing_data["Missing Percentage"] = (
        missing_data["Missing Values"]
        / total_records
        * 100
    )

else:
    missing_data["Missing Percentage"] = 0.0

st.dataframe(
    missing_data,
    use_container_width=True,
    hide_index=True,
)

columns_with_missing = missing_data[
    missing_data["Missing Values"] > 0
]

if not columns_with_missing.empty:

    st.markdown("#### Missing Values Distribution")

    missing_chart = (
        columns_with_missing
        .set_index("Column")[["Missing Values"]]
    )

    st.bar_chart(missing_chart)

else:
    st.success(
        "No missing values were found in any column."
    )

st.divider()


# --------------------------------------------------
# Quality issue distribution
# --------------------------------------------------

st.subheader("📊 Quality Issue Distribution")

issue_data = pd.DataFrame({
    "Issue": [
        "Missing Values",
        "Duplicate Rows",
        "Invalid Units",
        "Invalid Prices",
    ],
    "Count": [
        missing_values,
        duplicate_rows,
        invalid_units,
        invalid_prices,
    ],
})

st.bar_chart(
    issue_data.set_index("Issue"),
    y_label="Number of Issues",
)

st.divider()


# --------------------------------------------------
# Detailed quality assessment
# --------------------------------------------------

st.subheader("📝 Validation Results")

validation_data = pd.DataFrame({
    "Validation": [
        "Missing Values",
        "Duplicate Rows",
        "Invalid Units Sold",
        "Invalid Unit Prices",
    ],
    "Detected Issues": [
        missing_values,
        duplicate_rows,
        invalid_units,
        invalid_prices,
    ],
})

validation_data["Status"] = validation_data[
    "Detected Issues"
].apply(
    lambda count: "Issue Detected" if count > 0 else "Passed"
)

st.dataframe(
    validation_data,
    use_container_width=True,
    hide_index=True,
)

st.divider()


# --------------------------------------------------
# Dataset information
# --------------------------------------------------

st.subheader("📁 Dataset Information")

info_col1, info_col2, info_col3 = st.columns(3)

with info_col1:
    st.metric(
        "Total Records",
        f"{total_records:,}",
    )

with info_col2:
    st.metric(
        "Total Columns",
        f"{len(df.columns):,}",
    )

with info_col3:
    st.metric(
        "Duplicate Percentage",
        f"{duplicate_percentage:.2f}%",
    )

dataset_key = st.session_state.get("dataset_key")

dataset_name = (
    dataset_key[0]
    if dataset_key
    else "Uploaded dataset"
)

st.write(f"**Dataset name:** {dataset_name}")

st.write(
    f"**Available columns:** {', '.join(df.columns)}"
)

st.divider()


# --------------------------------------------------
# Detailed quality report
# --------------------------------------------------

st.subheader("📄 Detailed Quality Report")

with st.expander("View complete quality report"):

    st.json(quality_results)


# --------------------------------------------------
# Dataset preview
# --------------------------------------------------

with st.expander("Preview Uploaded Dataset"):

    st.dataframe(
        df.head(100),
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        f"Showing up to 100 records out of "
        f"{total_records:,} total records."
    )
