
import pandas as pd
import time

from src.analysis_tools import (
    revenue_by_product,
    best_selling_product,
    revenue_contribution_by_product,
    revenue_contribution_by_region,
    check_data_quality,
)

from src.multi_step_analysis import compare_regional_revenue

from src.insight_generator import (
    generate_insights,
    format_insights,
)

from src.recommendation_generator import (
    generate_recommendations,
    format_recommendations,
)


WORKFLOW_STEPS = [
    "product_analysis",
    "regional_analysis",
    "data_quality_analysis",
]


def execute_sales_analysis(df: pd.DataFrame) -> dict:
    """Execute a complete sales analysis workflow with step tracking."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Dataset must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Cannot analyze an empty dataset.")

    results = {}
    step_traces = []
    workflow_error = None

    def execute_step(step_name, operation):
        start_time = time.perf_counter()

        step = {
            "step": step_name,
            "status": "running",
            "duration_ms": None,
            "error": None,
        }
        step_traces.append(step)

        try:
            result = operation()
            step["status"] = "completed"
            return result

        except Exception as error:
            step["status"] = "failed"
            step["error"] = str(error)
            raise

        finally:
            elapsed = time.perf_counter() - start_time
            step["duration_ms"] = round(elapsed * 1000, 2)

    try:
        # Step 1: Product analysis
        def run_product_analysis():
            product_data = revenue_by_product(df)
            product_contribution = revenue_contribution_by_product(df)
            best_seller = best_selling_product(df)

            if product_data.empty:
                raise ValueError("No product revenue data available.")

            top_revenue_product = product_data.loc[
                product_data["revenue"].idxmax()
            ]

            return {
                "top_revenue_product": str(top_revenue_product["product"]),
                "top_revenue": float(top_revenue_product["revenue"]),
                "best_selling_product": str(best_seller["product"]),
                "best_selling_units": int(best_seller["units_sold"]),
                "product_count": int(len(product_data)),
                "revenue_contribution": product_contribution.to_dict(
                    orient="records"
                ),
            }

        results["product_analysis"] = execute_step(
            "product_analysis",
            run_product_analysis,
        )

        # Step 2: Regional analysis
        def run_regional_analysis():
            regional_comparison = compare_regional_revenue(df)
            regional_contribution = revenue_contribution_by_region(df)

            return {
                **regional_comparison,
                "revenue_contribution": regional_contribution.to_dict(
                    orient="records"
                ),
            }

        results["regional_analysis"] = execute_step(
            "regional_analysis",
            run_regional_analysis,
        )

        # Step 3: Data quality analysis
        results["data_quality_analysis"] = execute_step(
            "data_quality_analysis",
            lambda: check_data_quality(df),
        )

    except Exception as error:
        workflow_error = str(error)

    # Mark workflow stages that were not reached.
    recorded_steps = {step["step"] for step in step_traces}

    for step_name in WORKFLOW_STEPS:
        if step_name not in recorded_steps:
            step_traces.append({
                "step": step_name,
                "status": "not_executed",
                "duration_ms": None,
                "error": None,
            })

    completed_tasks = [
        step["step"]
        for step in step_traces
        if step["status"] == "completed"
    ]

    failed_step = next(
        (
            step["step"]
            for step in step_traces
            if step["status"] == "failed"
        ),
        None,
    )

    return {
        "tasks_completed": completed_tasks,
        "results": results,
        "error": workflow_error,
        "execution_trace": {
            "steps": step_traces,
            "status": "failed" if failed_step else "completed",
            "failed_step": failed_step,
            "error": workflow_error,
        },
    }


def format_sales_analysis(results: dict) -> str:
    """Generate a readable report from complete or partial workflow results."""

    analysis_results = results.get("results", {})

    product = analysis_results.get("product_analysis")
    regional = analysis_results.get("regional_analysis")
    quality = analysis_results.get("data_quality_analysis")

    report_sections = ["# Sales Analysis Report"]

    # Product performance
    if product:
        product_lines = "\n".join(
            f"- {row['product']}: "
            f"LKR {row['revenue']:,.2f} "
            f"({row['revenue_percentage']:.2f}%)"
            for row in product["revenue_contribution"]
        )

        report_sections.append(
            "## 1. Product Performance\n"
            f"- Highest revenue product: {product['top_revenue_product']} "
            f"(LKR {product['top_revenue']:,.2f})\n"
            f"- Best-selling product: {product['best_selling_product']} "
            f"({product['best_selling_units']} units)\n"
            f"- Products analyzed: {product['product_count']}\n\n"
            "### Revenue Contribution by Product\n"
            f"{product_lines}"
        )
    else:
        report_sections.append(
            "## 1. Product Performance\n"
            "Product analysis was not completed."
        )

    # Regional performance
    if regional:
        region_lines = "\n".join(
            f"- {row['region']}: "
            f"LKR {row['revenue']:,.2f} "
            f"({row['revenue_percentage']:.2f}%)"
            for row in regional["revenue_contribution"]
        )

        report_sections.append(
            "## 2. Regional Performance\n"
            f"- Highest revenue region: {regional['highest_region']} "
            f"(LKR {regional['highest_revenue']:,.2f})\n"
            f"- Lowest revenue region: {regional['lowest_region']} "
            f"(LKR {regional['lowest_revenue']:,.2f})\n"
            f"- Revenue difference: "
            f"LKR {regional['revenue_difference']:,.2f}\n\n"
            "### Revenue Contribution by Region\n"
            f"{region_lines}"
        )
    else:
        report_sections.append(
            "## 2. Regional Performance\n"
            "Regional analysis was not completed."
        )

    # Data quality
    if quality:
        missing_count = sum(quality["missing_values"].values())

        report_sections.append(
            "## 3. Data Quality\n"
            f"- Missing values: {missing_count}\n"
            f"- Duplicate rows: {quality['duplicate_rows']}\n"
            f"- Invalid units sold: {quality['invalid_units_sold']}\n"
            f"- Invalid unit prices: {quality['invalid_unit_price']}"
        )
    else:
        report_sections.append(
            "## 3. Data Quality\n"
            "Data quality analysis was not completed."
        )

    # Generate insights and recommendations only when all analyses succeeded.
    all_analyses_completed = all(
        section is not None
        for section in (product, regional, quality)
    )

    if all_analyses_completed:
        insights = generate_insights(results)
        recommendations = generate_recommendations(results)

        report_sections.append(
            "## 4. Key Business Insights\n"
            f"{format_insights(insights).split(chr(10) + chr(10), 1)[-1]}"
        )

        report_sections.append(
            "## 5. Business Recommendations\n"
            f"{format_recommendations(recommendations).split(chr(10) + chr(10), 1)[-1]}"
        )
    else:
        report_sections.append(
            "## 4. Key Business Insights\n"
            "Insights were not generated because the complete analysis "
            "workflow did not finish."
        )

        report_sections.append(
            "## 5. Business Recommendations\n"
            "Recommendations were not generated because the complete "
            "analysis workflow did not finish."
        )

    # Workflow summary
    completed_count = len(results.get("tasks_completed", []))
    total_count = len(WORKFLOW_STEPS)

    report_sections.append(
        "## 6. Workflow Summary\n"
        f"- Completed tasks: {completed_count}/{total_count}\n"
        f"- Workflow status: "
        f"{results.get('execution_trace', {}).get('status', 'unknown')}"
    )

    workflow_error = results.get("error")

    if workflow_error:
        report_sections.append(
            "### Workflow Error\n"
            f"{workflow_error}"
        )

    return "\n\n".join(report_sections)
