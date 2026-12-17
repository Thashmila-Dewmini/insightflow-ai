from typing import Any


def _get_contribution_records(
    analysis: dict,
    key: str = "revenue_contribution",
) -> list[dict]:
    """Return revenue contribution records from an analysis result."""

    records = analysis.get(key, [])

    if hasattr(records, "to_dict"):
        records = records.to_dict(orient="records")

    if not isinstance(records, list):
        raise ValueError(
            f"Expected '{key}' to contain a list of records."
        )

    return records


def generate_insights(workflow_results: dict) -> list[str]:
    """
    Generate evidence-based insights from completed sales analysis.

    The function uses existing calculated results.
    It does not generate predictions or unsupported explanations.
    """

    if not isinstance(workflow_results, dict):
        raise ValueError("Workflow results must be a dictionary.")

    results = workflow_results.get("results")

    if not isinstance(results, dict):
        raise ValueError("Invalid workflow results structure.")

    product = results.get("product_analysis")
    regional = results.get("regional_analysis")

    if not isinstance(product, dict):
        raise ValueError("Product analysis results are missing.")

    if not isinstance(regional, dict):
        raise ValueError("Regional analysis results are missing.")

    insights = []

    # 1. Highest revenue product
    top_product = product.get("top_revenue_product")
    top_revenue = product.get("top_revenue")

    if top_product is not None and top_revenue is not None:
        insights.append(
            f"{top_product} generated the highest product revenue "
            f"at LKR {top_revenue:,.2f}."
        )

    # 2. Best-selling product by units
    best_seller = product.get("best_selling_product")
    best_selling_units = product.get("best_selling_units")

    if best_seller is not None and best_selling_units is not None:
        insights.append(
            f"{best_seller} was the best-selling product "
            f"with {best_selling_units:,} units sold."
        )

    # 3. Product revenue concentration
    product_contributions = _get_contribution_records(product)

    if product_contributions:
        product_contributions = sorted(
            product_contributions,
            key=lambda item: float(item["revenue_percentage"]),
            reverse=True,
        )

        if len(product_contributions) >= 2:
            top_two = product_contributions[:2]

            combined_percentage = sum(
                float(item["revenue_percentage"])
                for item in top_two
            )

            product_names = " and ".join(
                str(item["product"]) for item in top_two
            )

            insights.append(
                f"{product_names} together account for "
                f"{combined_percentage:.2f}% of total revenue."
            )

    # 4. Highest and lowest revenue regions
    highest_region = regional.get("highest_region")
    lowest_region = regional.get("lowest_region")
    revenue_difference = regional.get("revenue_difference")

    if (
        highest_region is not None
        and lowest_region is not None
        and revenue_difference is not None
    ):
        insights.append(
            f"{highest_region} generated the highest regional revenue, "
            f"while {lowest_region} generated the lowest. "
            f"The difference was LKR {revenue_difference:,.2f}."
        )

    # 5. Highest regional revenue contribution
    region_contributions = _get_contribution_records(regional)

    if region_contributions:
        top_region = max(
            region_contributions,
            key=lambda item: float(item["revenue_percentage"]),
        )

        insights.append(
            f"{top_region['region']} contributed "
            f"{float(top_region['revenue_percentage']):.2f}% "
            f"of total revenue."
        )

    return insights


def format_insights(insights: list[str]) -> str:
    """Format generated insights as a readable Markdown section."""

    if not insights:
        return "No additional insights could be generated."

    formatted_insights = "\n".join(
        f"- {insight}" for insight in insights
    )

    return (
        "## Key Business Insights\n\n"
        f"{formatted_insights}"
    )