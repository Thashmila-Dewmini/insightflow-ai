
import time
import pandas as pd

from src.analysis_tools import (
    total_revenue,
    revenue_by_product,
    best_selling_product,
    revenue_by_region,
    check_data_quality,
)

from src.agent_trace import update_trace_step


# Only these functions can be executed by the planner.
AVAILABLE_TOOLS = {
    "get_total_revenue": total_revenue,
    "get_revenue_by_product": revenue_by_product,
    "get_best_selling_product": best_selling_product,
    "get_revenue_by_region": revenue_by_region,
    "check_data_quality": check_data_quality,
}


def execute_analysis_plan(
    plan: dict,
    df: pd.DataFrame,
    trace: dict | None = None,
) -> dict:
    """Execute approved analysis tools from an LLM-generated plan."""

    if not isinstance(plan, dict):
        raise ValueError("Plan must be a dictionary.")

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Dataset must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Cannot analyze an empty dataset.")

    steps = plan.get("steps")

    if not isinstance(steps, list):
        raise ValueError("Plan must contain a valid steps list.")

    if len(steps) > len(AVAILABLE_TOOLS):
        raise ValueError("Plan contains too many steps.")

    results = {}

    for index, step in enumerate(steps):

        if not isinstance(step, dict):
            raise ValueError("Invalid plan step.")

        tool_name = step.get("tool")

        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Plan step must contain a valid tool name.")

        if tool_name not in AVAILABLE_TOOLS:
            raise ValueError(f"Tool is not allowed: {tool_name}")

        if tool_name in results:
            raise ValueError(f"Duplicate tool: {tool_name}")

        tool_function = AVAILABLE_TOOLS[tool_name]
        start_time = time.perf_counter()

        try:
            result = tool_function(df)

        except Exception as error:
            duration_ms = round(
                (time.perf_counter() - start_time) * 1000,
                2,
            )

            if trace is not None:
                update_trace_step(
                    trace,
                    tool_name,
                    status="failed",
                    duration_ms=duration_ms,
                    error=str(error),
                )

                for remaining_step in steps[index + 1:]:
                    remaining_tool = remaining_step.get("tool")

                    update_trace_step(
                        trace,
                        remaining_tool,
                        status="not_executed",
                    )

            raise

        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        results[tool_name] = result

        if trace is not None:
            update_trace_step(
                trace,
                tool_name,
                status="completed",
                duration_ms=duration_ms,
            )

    return {
        "goal": plan.get("goal", ""),
        "results": results,
        "tasks_completed": len(results),
    }
