def generate_recommendations(workflow_results: dict) -> list[str]:
    """Generate evidence-based business recommendations."""

    if not isinstance(workflow_results, dict):
        raise ValueError("Workflow results must be a dictionary.")

    results = workflow_results.get("results")

    if not isinstance(results, dict):
        raise ValueError("Invalid workflow results structure.")

    product = results.get("product_analysis")
    regional = results.get("regional_analysis")
    quality = results.get("data_quality_analysis")

    if not isinstance(product, dict):
        raise ValueError("Product analysis results are missing.")

    if not isinstance(regional, dict):
        raise ValueError("Regional analysis results are missing.")

    if not isinstance(quality, dict):
        raise ValueError("Data quality results are missing.")

    recommendations = []

    # 1. Product revenue concentration
    product_records = product["revenue_contribution"]

    if len(product_records) >= 2:
        sorted_products = sorted(
            product_records,
            key=lambda row: row["revenue_percentage"],
            reverse=True,
        )

        top_two_percentage = sum(
            row["revenue_percentage"]
            for row in sorted_products[:2]
        )

        if top_two_percentage >= 75:
            recommendations.append(
                f"Finding: The top two products contribute "
                f"{top_two_percentage:.2f}% of total revenue. "
                "Action: Monitor their sales performance and "
                "explore opportunities to diversify revenue."
            )

    # 2. Regional performance
    if regional["revenue_difference"] > 0:
        recommendations.append(
            f"Finding: {regional['highest_region']} generates the "
            f"highest regional revenue, while "
            f"{regional['lowest_region']} generates the lowest. "
            "Action: Examine regional sales patterns to identify "
            "potential improvement opportunities."
        )

    # 3. Sales volume versus revenue
    if (
        product["best_selling_product"]
        != product["top_revenue_product"]
    ):
        recommendations.append(
            f"Finding: {product['best_selling_product']} leads in "
            f"sales volume, while {product['top_revenue_product']} "
            "leads in revenue. Action: Evaluate products using both "
            "units sold and revenue when making business decisions."
        )

    # 4. Data quality
    missing_values = sum(
        quality["missing_values"].values()
    )

    has_quality_issues = (
        missing_values > 0
        or quality["duplicate_rows"] > 0
        or quality["invalid_units_sold"] > 0
        or quality["invalid_unit_price"] > 0
    )

    if has_quality_issues:
        recommendations.append(
            "Finding: The dataset contains data quality issues. "
            "Action: Review and resolve the detected missing values, "
            "duplicate rows, or invalid values before relying on "
            "the analysis for business decisions."
        )
    else:
        recommendations.append(
            "Finding: No missing values, duplicate rows, invalid "
            "units, or invalid prices were detected. "
            "Action: Continue monitoring data quality as new "
            "records are added."
        )

    return recommendations


def format_recommendations(recommendations: list[str]) -> str:
    """Format recommendations as a Markdown section."""

    if not recommendations:
        return "No recommendations are currently available."

    lines = "\n".join(
        f"- {recommendation}"
        for recommendation in recommendations
    )

    return "## Business Recommendations\n\n" + lines
