import pandas as pd


def calculate_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate revenue for every sales record."""
    result = df.copy()
    result["revenue"] = result["units_sold"] * result["unit_price"]
    return result


def total_revenue(df: pd.DataFrame) -> float:
    """Calculate total revenue across all sales records."""
    sales_df = calculate_revenue(df)
    return float(sales_df["revenue"].sum())


def revenue_by_product(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue for each product."""
    sales_df = calculate_revenue(df)

    return (
        sales_df.groupby("product", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )


def best_selling_product(df: pd.DataFrame) -> dict:
    """Find the product with the highest total units sold."""
    sales = df.groupby("product")["units_sold"].sum()
    product = sales.idxmax()

    return {
        "product": product,
        "units_sold": int(sales[product]),
    }


def revenue_by_region(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue for each region."""
    sales_df = calculate_revenue(df)

    return (
        sales_df.groupby("region", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )


def check_data_quality(df: pd.DataFrame) -> dict:
    """Check for missing values and invalid sales records."""
    return {
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "invalid_units_sold": int((df["units_sold"] <= 0).sum()),
        "invalid_unit_price": int((df["unit_price"] < 0).sum()),
    }


def revenue_contribution_by_product(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate each product's percentage contribution to total revenue."""
    result = revenue_by_product(df)
    total = result["revenue"].sum()

    if total == 0:
        raise ValueError("Revenue contribution cannot be calculated because total revenue is zero.")

    result["revenue_percentage"] = (
        result["revenue"] / total * 100
    ).round(2)

    return result


def revenue_contribution_by_region(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate each region's percentage contribution to total revenue."""
    result = revenue_by_region(df)
    total = result["revenue"].sum()

    if total == 0:
        raise ValueError("Revenue contribution cannot be calculated because total revenue is zero.")

    result["revenue_percentage"] = (
        result["revenue"] / total * 100
    ).round(2)

    return result