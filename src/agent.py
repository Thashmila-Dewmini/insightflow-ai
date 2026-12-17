import json
import re

from ollama import chat

from src.analysis_tools import (
    total_revenue,
    revenue_by_product,
    revenue_by_region,
    best_selling_product,
    check_data_quality,
    revenue_contribution_by_product,
    revenue_contribution_by_region,
)

from src.visualization import (
    plot_revenue_by_product,
    plot_revenue_by_region,
)

from src.multi_step_analysis import (
    compare_regional_revenue,
    format_regional_comparison,
)

from src.workflow_engine import (
    execute_sales_analysis,
    format_sales_analysis,
)

from src.planner import create_analysis_plan
from src.tool_executor import execute_analysis_plan
from src.response_generator import generate_analysis_response
from src.conversation_context import resolve_follow_up_question

from src.agent_trace import(
    create_execution_trace,
    add_trace_step,
    complete_trace,
    fail_trace,
)

MODEL = "qwen2.5:3b"


def record_execution(
    trace: dict | None,
    execution_path: str,
    tool: str,
    reason: str,
):
    """Record an executed analysis step when tracing is enabled."""

    if trace is None:
        return

    trace["execution_path"] = execution_path

    add_trace_step(trace, tool, reason, status="completed")


def record_custom_step(
        trace: dict | None,
        execution_path: str,
        tool: str,
        reason: str,
): 
    """Record a non-standard analysis operation."""

    if trace is None:
        return

    trace["execution_path"] = execution_path

    add_trace_step(
        trace,
        tool,
        reason,
        status="completed",
    )


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_total_revenue",
            "description": "Calculate the total revenue from all sales.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_revenue_by_product",
            "description": (
                "Calculate revenue for each product. Use for questions "
                "about money earned, highest revenue, or most profitable "
                "product. Revenue equals units sold multiplied by unit price."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_revenue_by_region",
            "description": (
                "Calculate revenue for each region. Use for questions "
                "about regional sales, locations, or where revenue is highest."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_best_selling_product",
            "description": (
                "Find the product with the highest total number of units sold. "
                "Use for quantity or unit-sales questions, not revenue questions."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_data_quality",
            "description": (
                "Check missing values, duplicate rows, non-positive units "
                "sold, and negative unit prices."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]


def infer_obvious_intent(question: str):
    """Identify clear requests that need a particular analysis tool."""
    q = question.lower().strip()

    if any(word in q for word in [
        "missing value", "data quality", "duplicate",
        "invalid data", "quality problem",
    ]):
        return "check_data_quality"

    if any(word in q for word in [
        "by region", "across regions", "which region",
        "which area", "which location", "where are sales",
        "regional sales", "compare revenue across",
    ]):
        return "get_revenue_by_region"

    if any(word in q for word in [
        "best-selling", "best selling", "most units",
        "most items sold", "sold the most", "highest units",
    ]):
        return "get_best_selling_product"

    if "total revenue" in q or "revenue overall" in q:
        return "get_total_revenue"

    if any(word in q for word in [
        "by product", "most money", "brings in the most",
        "highest revenue", "most revenue", "highest earning",
        "earns the most",
    ]):
        return "get_revenue_by_product"

    return None


def infer_chart_intent(question: str):
    """Identify supported chart requests."""

    q = question.lower().strip()

    chart_words = [
        "chart",
        "plot",
        "graph",
        "visualize",
        "visualise",
    ]

    if not any(word in q for word in chart_words):
        return None

    if any(word in q for word in [
        "product",
        "products",
        "item",
        "items",
    ]):
        return "revenue_by_product_chart"

    if any(word in q for word in [
        "region",
        "regions",
        "location",
        "locations",
    ]):
        return "revenue_by_region_chart"

    return None


def execute_chart(chart_name: str, df) -> str:
    """Generate a supported chart and return its file path."""

    if chart_name == "revenue_by_product_chart":
        return plot_revenue_by_product(df)

    if chart_name == "revenue_by_region_chart":
        return plot_revenue_by_region(df)

    raise ValueError(f"Unsupported chart: {chart_name}")


def execute_tool(tool_name: str, df) -> dict:
    """Execute only approved tools and return structured results."""

    if tool_name == "get_total_revenue":
        return {
            "total_revenue": total_revenue(df),
            "currency": "LKR",
        }

    if tool_name == "get_revenue_by_product":
        return {
            "currency": "LKR",
            "data": revenue_by_product(df).to_dict(orient="records"),
        }

    if tool_name == "get_revenue_by_region":
        return {
            "currency": "LKR",
            "data": revenue_by_region(df).to_dict(orient="records"),
        }

    if tool_name == "get_best_selling_product":
        return best_selling_product(df)

    if tool_name == "check_data_quality":
        return check_data_quality(df)

    raise ValueError(f"Tool is not approved: {tool_name}")


def format_tool_result(tool_name: str, result: dict) -> str:
    """Create factual answers directly from Python tool results."""

    if tool_name == "get_total_revenue":
        return f"Total revenue is LKR {result['total_revenue']:,.2f}."

    if tool_name == "get_revenue_by_product":
        rows = result["data"]
        if not rows:
            return "No product revenue data is available."

        top = max(rows, key=lambda row: row["revenue"])
        lines = [
            f"{row['product']}: LKR {row['revenue']:,.2f}"
            for row in rows
        ]
        return (
            f"{top['product']} generated the highest revenue: "
            f"LKR {top['revenue']:,.2f}.\n"
            "Revenue by product:\n- " + "\n- ".join(lines)
        )

    if tool_name == "get_revenue_by_region":
        rows = result["data"]
        if not rows:
            return "No regional revenue data is available."

        top = max(rows, key=lambda row: row["revenue"])
        lines = [
            f"{row['region']}: LKR {row['revenue']:,.2f}"
            for row in rows
        ]
        return (
            f"{top['region']} generated the highest revenue: "
            f"LKR {top['revenue']:,.2f}.\n"
            "Revenue by region:\n- " + "\n- ".join(lines)
        )

    if tool_name == "get_best_selling_product":
        return (
            f"{result['product']} is the best-selling product, "
            f"with {result['units_sold']} units sold."
        )

    if tool_name == "check_data_quality":
        missing = result["missing_values"]
        missing_total = sum(missing.values())

        return (
            f"Missing values: {missing_total}. "
            f"Duplicate rows: {result['duplicate_rows']}. "
            f"Invalid unit quantities: {result['invalid_units_sold']}. "
            f"Negative unit prices: {result['invalid_unit_price']}."
        )

    return "The selected tool has no answer formatter."


def format_product_contribution(df) -> str:
    """Format product revenue contribution results."""

    results = revenue_contribution_by_product(df)

    if results.empty:
        return "No product revenue contribution data is available."

    top = results.loc[results["revenue_percentage"].idxmax()]

    lines = [
        f"{row['product']}: {row['revenue_percentage']:.2f}%"
        for _, row in results.iterrows()
    ]

    return (
        f"{top['product']} contributes the highest percentage "
        f"of total revenue: {top['revenue_percentage']:.2f}%.\n"
        "Revenue contribution by product:\n- "
        + "\n- ".join(lines)
    )


def format_region_contribution(df) -> str:
    """Format regional revenue contribution results."""

    results = revenue_contribution_by_region(df)

    if results.empty:
        return "No regional revenue contribution data is available."

    top = results.loc[results["revenue_percentage"].idxmax()]

    lines = [
        f"{row['region']}: {row['revenue_percentage']:.2f}%"
        for _, row in results.iterrows()
    ]

    return (
        f"{top['region']} contributes the highest percentage "
        f"of total revenue: {top['revenue_percentage']:.2f}%.\n"
        "Revenue contribution by region:\n- "
        + "\n- ".join(lines)
    )



def infer_multi_step_intent(question: str, df=None):
    """Identify regional comparison requests."""

    q = question.casefold()

    comparison_words = [
        "compare",
        "comparison",
        "difference",
        "how much more",
        "how much less",
        "versus",
        " vs ",
    ]

    regional_words = [
        "region",
        "regions",
        "regional",
        "location",
        "locations",
    ]

    has_comparison = any(word in q for word in comparison_words)
    has_region_reference = any(word in q for word in regional_words)

    # Detect region names explicitly mentioned in the question.
    mentioned_regions = []

    if df is not None and "region" in df.columns:
        for region in df["region"].dropna().unique():
            region_name = str(region)

            pattern = (
                r"(?<!\w)"
                + re.escape(region_name.casefold())
                + r"(?!\w)"
            )

            if re.search(pattern, q):
                mentioned_regions.append(region_name)

    # A comparison between two named regions is also a
    # regional comparison, even without the word "region".
    has_two_named_regions = len(mentioned_regions) >= 2

    if has_comparison and (
        has_region_reference or has_two_named_regions
    ):
        return "regional_revenue_comparison"

    return None




def extract_mentioned_regions(question: str, df) -> list[str]:
    """Extract region names explicitly mentioned in a question."""

    q = question.casefold()
    mentioned_regions = []

    for region in df["region"].dropna().unique():
        region_name = str(region)

        pattern = (
            r"(?<!\w)"
            + re.escape(region_name.casefold())
            + r"(?!\w)"
        )

        if re.search(pattern, q):
            mentioned_regions.append(region_name)

    return mentioned_regions


def infer_product_comparison_intent(question: str, df):
    """Identify comparisons between two explicitly mentioned products."""

    q = question.casefold()

    comparison_words = [
        "compare",
        "comparison",
        "compared with",
        "versus",
        " vs ",
        "difference between",
        "how much more",
        "how much less",
    ]

    if not any(word in q for word in comparison_words):
        return None

    mentioned_products = []

    for product in df["product"].dropna().unique():
        product_name = str(product)

        if product_name.casefold() in q:
            mentioned_products.append(product_name)

    if len(mentioned_products) < 2:
        return None

    return mentioned_products[:2]



def format_product_comparison(df, products: list) -> str:
    """Compare revenue generated by two products."""

    if len(products) != 2:
        raise ValueError("Exactly two products are required.")

    results = revenue_by_product(df)

    revenue_lookup = {
        str(row["product"]).casefold(): float(row["revenue"])
        for _, row in results.iterrows()
    }

    product_a, product_b = products

    if (
        product_a.casefold() not in revenue_lookup
        or product_b.casefold() not in revenue_lookup
    ):
        return "Revenue data is unavailable for one or both products."

    revenue_a = revenue_lookup[product_a.casefold()]
    revenue_b = revenue_lookup[product_b.casefold()]

    difference = abs(revenue_a - revenue_b)

    if revenue_a > revenue_b:
        comparison = (
            f"{product_a} generated LKR {difference:,.2f} "
            f"more revenue than {product_b}."
        )
    elif revenue_b > revenue_a:
        comparison = (
            f"{product_b} generated LKR {difference:,.2f} "
            f"more revenue than {product_a}."
        )
    else:
        comparison = (
            f"Both {product_a} and {product_b} generated "
            "the same revenue."
        )

    return (
        "Product Revenue Comparison:\n"
        f"- {product_a}: LKR {revenue_a:,.2f}\n"
        f"- {product_b}: LKR {revenue_b:,.2f}\n\n"
        f"{comparison}"
    )
 


def infer_workflow_intent(question: str):
    """Identify requests for a complete sales analysis workflow."""

    q = question.lower()

    full_analysis_phrases = [
        "complete sales analysis",
        "full sales analysis",
        "analyze the entire dataset",
        "analyse the entire dataset",
        "comprehensive sales analysis",
    ]

    if any(phrase in q for phrase in full_analysis_phrases):
        return "complete_sales_analysis"

    has_analysis_request = any(
        word in q
        for word in ["analyze", "analyse", "review"]
    )

    analysis_categories = [
        ["product", "products"],
        ["region", "regions", "regional"],
        ["data quality", "missing values", "duplicates"],
    ]

    categories_mentioned = sum(
        any(term in q for term in category)
        for category in analysis_categories
    )

    if has_analysis_request and categories_mentioned >= 2:
        return "complete_sales_analysis"

    return None


def infer_contribution_intent(question: str):
    """Identify questions about product or regional revenue contribution."""

    q = question.lower().strip()

    contribution_phrases = [
        "percentage of total revenue",
        "percentage of revenue",
        "revenue contribution",
        "contribution to revenue",
        "share of total revenue",
        "revenue share",
    ]

    if not any(phrase in q for phrase in contribution_phrases):
        return None

    regional_words = [
        "region",
        "regions",
        "regional",
        "location",
        "locations",
    ]

    if any(word in q for word in regional_words):
        return "region_revenue_contribution"

    return "product_revenue_contribution"



def run_planned_analysis(
    question: str,
    df,
    trace: dict | None = None,
) -> str | None:
    """Run the complete LLM planning and analysis pipeline."""

    # Step 1: Generate an analysis plan.
    try:
        plan = create_analysis_plan(question)
    except Exception as error:
        if trace is not None:
            trace["execution_path"] = "llm_planner"
            trace["planner_result"] = "failed"
            trace["planner_error"] = str(error)

        return(
           "The AI planner could not process your request. " 
           "Please check whether Ollama is running and try again."
        )

    if trace is not None:
        trace["execution_path"] = "llm_planner"
        trace["goal"] = plan["goal"]

    # Step 2: Allow the LLM fallback when no suitable tools are identified.
    if not plan["steps"]:
        if trace is not None:
            trace["planner_result"] = "no_relevant_tools"

        return None

    # Step 3: Record planned tools.
    if trace is not None:
        for step in plan["steps"]:
            add_trace_step(
                trace,
                step["tool"],
                step["reason"],
                status="pending",
            )

    # Step 4: Execute approved tools.
    try:
        execution_results = execute_analysis_plan(
            plan, 
            df, 
            trace=trace,
        )
    except Exception as error:
        if trace is not None:
            trace["planner_result"] = "execution_failed"
            trace["execution_error"] = str(error)

        return (
            "The analysis could not be completed because one of the "
            "analysis tools encountered an error. Please try again."
        )

    if trace is not None:
        for step in trace["steps"]:
            if step["status"] == "pending":
                step["status"] = "completed"

    # Step 5: Generate a grounded response.
    answer = generate_analysis_response(
        question,
        execution_results,
    )

    return answer


def _execute_agent(
    question: str,
    df,
    conversation_history: list | None = None,
    trace: dict | None = None,
) -> str:
    """Execute the agent and optionally record its execution trace."""

    if trace is not None:
        trace["current_step"] = "prepare_conversation_history"

    # Step 1: Prepare conversation history.
    history = list(conversation_history or [])

    if (
        history
        and history[-1].get("role") == "user"
        and history[-1].get("content", "").strip() == question.strip()
    ):
        history = history[:-1]

    # Step 2: Resolve follow-up questions.
    if trace is not None:
        trace["current_step"] = "resolve_follow_up_question"

    # Detect explicit complete-analysis requests before
    # conversation resolution changes their meaning.
    original_workflow_intent = infer_workflow_intent(question)

    if (
        original_workflow_intent == "complete_sales_analysis"
        or "total revenue" in question.casefold()
    ):
        resolved_question = question.strip()

    else:
        resolved_question = resolve_follow_up_question(
            question, history
        )

    if trace is not None:
        trace["resolved_question"] = resolved_question

    # Step 3: Identify chart requests.
    chart_intent = infer_chart_intent(resolved_question)

    if chart_intent is not None:
        if trace is not None:
            trace["current_step"] = "chart_generation"

        chart_path = execute_chart(chart_intent, df)

        record_custom_step(
            trace,
            "chart_generation",
            chart_intent,
            "Generate a visualization from the dataset.",
        )

        return f"Chart generated successfully. Saved to: {chart_path}"

    # Step 4: Identify complete analysis workflows.
    workflow_intent = (
        original_workflow_intent
        or infer_workflow_intent(resolved_question)
    )

    if workflow_intent == "complete_sales_analysis":
        if trace is not None:
            trace["current_step"] = "complete_sales_analysis"
            trace["goal"] = "Perform a complete sales dataset analysis."

        results = execute_sales_analysis(df)

        workflow_trace = results["execution_trace"]

        if trace is not None:
            trace["workflow_trace"] = workflow_trace

            workflow_failed = workflow_trace["status"] == "failed"

            trace["execution_path"] = "complete_sales_analysis"

            trace["steps"].append({
                "tool": "complete_sales_analysis",
                "reason": "Analyze product performance, regional performance, and data quality.",
                "status": "failed" if workflow_failed else "completed",
                "duration_ms": None,
            })

        if workflow_trace["status"] == "failed":
            failed_step = workflow_trace["failed_step"]
            completed = ", ".join(results["tasks_completed"]) or "None"

            return (
                "The sales analysis could not be completed.\n"
                f"Failed stage: {failed_step}\n"
                f"Completed stages: {completed}\n"
                "Check the execution trace for more details."
            )

        return format_sales_analysis(results)

    # Step 5: Identify product comparisons.
    product_comparison = infer_product_comparison_intent(
        resolved_question,
        df,
    )

    if product_comparison is not None:
        if trace is not None:
            trace["current_step"] = "product_comparison"

        result = format_product_comparison(
            df,
            product_comparison,
        )

        record_custom_step(
            trace,
            "product_comparison",
            "format_product_comparison",
            "Compare revenue generated by the selected products.",
        )

        return result

    
    # Step 6: Identify regional comparisons.
    multi_step_intent = infer_multi_step_intent(resolved_question, df)

    if multi_step_intent == "regional_revenue_comparison":
        if trace is not None:
            trace["current_step"] = "regional_revenue_comparison"
            trace["execution_path"] = "regional_comparison"
            trace["goal"] = "Compare revenue performance across regions."

        mentioned_regions = extract_mentioned_regions(resolved_question, df)

        # Compare the selected pair when two regions are named.
        # Otherwise, compare all available regions.
        selected_regions = (
            mentioned_regions[:2]
            if len(mentioned_regions) >= 2
            else None
        )
        
        result = compare_regional_revenue(
            df,
            trace=trace,
            regions=selected_regions,
        )

        answer = format_regional_comparison(
            result,
            trace=trace,
        )

        return answer


    # Step 7: Identify revenue contribution requests.
    contribution_intent = infer_contribution_intent(
        resolved_question
    )

    if contribution_intent == "product_revenue_contribution":
        if trace is not None:
            trace["current_step"] = "product_revenue_contribution"

        result = format_product_contribution(df)

        record_custom_step(
            trace,
            "contribution_analysis",
            "revenue_contribution_by_product",
            "Calculate each product's percentage contribution to revenue.",
        )

        return result

    if contribution_intent == "region_revenue_contribution":
        if trace is not None:
            trace["current_step"] = "region_revenue_contribution"

        result = format_region_contribution(df)

        record_custom_step(
            trace,
            "contribution_analysis",
            "revenue_contribution_by_region",
            "Calculate each region's percentage contribution to revenue.",
        )

        return result

    # Step 8: Handle questions with obvious intent.
    expected_tool = infer_obvious_intent(resolved_question)

    if expected_tool is not None:
        if trace is not None:
            trace["current_step"] = f"direct_tool:{expected_tool}"

        result = execute_tool(expected_tool, df)

        record_execution(
            trace,
            "direct_tool",
            expected_tool,
            "Execute the tool selected from the question's intent.",
        )

        return format_tool_result(expected_tool, result)

    # Step 9: Try LLM-based planning.
    if trace is not None:
        trace["current_step"] = "planned_analysis"

    planned_answer = run_planned_analysis(
        resolved_question,
        df,
        trace,
    )

    if planned_answer is not None:
        return planned_answer

    # Step 10: Use the LLM tool-selection fallback.
    if trace is not None:
        trace["execution_path"] = "llm_fallback"
        trace["goal"] = "Select an appropriate tool for the user's question."

    if trace is not None:
        trace["current_step"] = "llm_tool_selection"

    messages = [
        {
            "role": "system",
            "content": (
                "You are InsightFlow AI. Select the single most appropriate "
                "available tool for the user's question. "
                "Revenue means money earned. Units sold means quantity. "
                "Never use the unit-sales tool to answer a revenue question. "
                "Use regional revenue for regional comparisons. "
                "Use total revenue only when the user asks for the overall total. "
                "If no tool fits, do not call a tool."
            ),
        },
        {
            "role": "user",
            "content": resolved_question,
        },
    ]

    response = chat(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        options={"temperature": 0},
    )

    calls = response.message.tool_calls or []
    selected_tool = None

    if calls:
        proposed_tool = calls[0].function.name

        allowed_tools = {
            tool["function"]["name"]
            for tool in TOOLS
        }

        if proposed_tool in allowed_tools:
            selected_tool = proposed_tool

    # Correct clear intent mismatches.
    expected_tool = infer_obvious_intent(resolved_question)

    if expected_tool is not None:
        selected_tool = expected_tool

    if selected_tool is None:
        return (
            "I couldn't confidently identify the required analysis. "
            "Try asking about total revenue, revenue by product, "
            "revenue by region, units sold, or data quality."
        )

    if trace is not None:
        trace["current_step"] = f"llm_fallback:{selected_tool}"

    result = execute_tool(selected_tool, df)

    record_execution(
        trace,
        "llm_fallback",
        selected_tool,
        "Execute the tool selected by the LLM.",
    )

    return format_tool_result(selected_tool, result)


def run_agent_with_trace(
    question: str,
    df,
    conversation_history: list | None = None,
) -> tuple[str, dict]:
    """Run the agent and return both its answer and execution trace."""

    trace = create_execution_trace(question)

    try:
        answer = _execute_agent(
            question,
            df,
            conversation_history,
            trace,
        )

        trace.pop("current_step", None)

        workflow_trace = trace.get("workflow_trace")

        if trace.get("planner_result") == "failed":
            fail_trace(
                trace,
                trace.get("planner_error", "Planner failed."),
                failed_step="planned_analysis",
            )
        elif trace.get("planner_result") == "execution_failed":
            fail_trace(
                trace,
                trace.get("execution_error", "Analysis execution failed."),
                failed_step="planned_analysis",
            )
        elif workflow_trace and workflow_trace["status"] == "failed":
            fail_trace(
                trace,
                workflow_trace.get("error", "Workflow failed."),
                failed_step=workflow_trace.get("failed_step"),
            )
        else:
            complete_trace(trace)

        return answer, trace

    except Exception as error:
        failed_step = trace.pop("current_step", None)
        fail_trace(
            trace, 
            str(error),
            failed_step=failed_step,
        )
        raise


def run_agent(
    question: str,
    df,
    conversation_history: list | None = None,
) -> str:
    """Maintain backward compatibility with existing agent callers."""

    answer, _ = run_agent_with_trace(
        question,
        df,
        conversation_history,
    )

    return answer
