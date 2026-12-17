
from typing import Any
import time

import pandas as pd

from src.analysis_tools import revenue_by_region
from src.agent_trace import add_trace_step


def _record_timed_step(
    trace: dict | None,
    tool: str,
    reason: str,
    start_time: float,
):
    """Record a completed step with its measured execution duration."""

    if trace is not None:
        duration_ms = (time.perf_counter() - start_time) * 1000

        add_trace_step(
            trace,
            tool,
            reason,
            status="completed",
            duration_ms=round(duration_ms, 2),
        )


def compare_regional_revenue(
    df: pd.DataFrame,
    trace: dict | None = None,
    regions: list[str] | None = None,
) -> dict[str, Any]:
    """ Compare revenue across all regions or between two selected regions. """

    # Step 1: Calculate revenue for each region.
    step_start = time.perf_counter()
    regional_data = revenue_by_region(df)

    if regional_data.empty:
        raise ValueError("Cannot compare regions in an empty dataset.")

    _record_timed_step(
        trace,
        "revenue_by_region",
        "Calculate total revenue for each region.",
        step_start,
    )

    # Optionally restrict the comparison to two requested regions.
    if regions is not None:
        if len(regions) != 2:
            raise ValueError("Exactly two regions are required.")

        available_regions = {
            str(region).casefold(): str(region)
            for region in regional_data["region"]
        }

        selected_regions = []

        for requested_region in regions:
            matched_region = available_regions.get(
                str(requested_region).casefold()
            )

            if matched_region is None:
                raise ValueError(
                    f"Region not found in the dataset: {requested_region}"
                )

            if matched_region not in selected_regions:
                selected_regions.append(matched_region)

        if len(selected_regions) != 2:
            raise ValueError("Please select two different regions.")

        regional_data = regional_data[
            regional_data["region"].isin(selected_regions)
        ]

    # Step 2: Identify the highest-revenue region in the comparison.
    step_start = time.perf_counter()
    highest = regional_data.loc[regional_data["revenue"].idxmax()]

    _record_timed_step(
        trace,
        "identify_highest_region",
        "Find the region with the highest revenue.",
        step_start,
    )

    # Step 3: Identify the lowest-revenue region in the comparison.
    step_start = time.perf_counter()
    lowest = regional_data.loc[regional_data["revenue"].idxmin()]

    _record_timed_step(
        trace,
        "identify_lowest_region",
        "Find the region with the lowest revenue.",
        step_start,
    )

    # Step 4: Calculate the revenue difference.
    step_start = time.perf_counter()
    revenue_difference = float(
        highest["revenue"] - lowest["revenue"]
    )

    _record_timed_step(
        trace,
        "calculate_revenue_difference",
        "Calculate the difference between the highest and lowest regional revenue.",
        step_start,
    )

    return {
        "highest_region": str(highest["region"]),
        "highest_revenue": float(highest["revenue"]),
        "lowest_region": str(lowest["region"]),
        "lowest_revenue": float(lowest["revenue"]),
        "revenue_difference": revenue_difference,
        "regions_analyzed": int(len(regional_data)),
    }


def format_regional_comparison(
    result: dict[str, Any],
    trace: dict | None = None,
) -> str:
    """Convert the calculated comparison into a readable answer."""

    step_start = time.perf_counter()

    answer = (
        f"**Regional Revenue Comparison**\n\n"
        f"- Highest revenue: {result['highest_region']} "
        f"(LKR {result['highest_revenue']:,.2f})\n"
        f"- Lowest revenue: {result['lowest_region']} "
        f"(LKR {result['lowest_revenue']:,.2f})\n"
        f"- Revenue difference: "
        f"LKR {result['revenue_difference']:,.2f}\n"
        f"- Regions analyzed: {result['regions_analyzed']}"
    )

    _record_timed_step(
        trace,
        "format_regional_comparison",
        "Format the comparison results into a readable response.",
        step_start,
    )

    return answer
