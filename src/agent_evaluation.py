import os

from src import agent


# --------------------------------------------------
# 1. Evaluation benchmark
# --------------------------------------------------

BENCHMARK_CASES = [
    # Direct analysis benchmarks
    {
        "id": "EV001",
        "category": "Total Revenue",
        "evaluation_type": "direct_tool",
        "question": "What is the total revenue?",
        "expected_tool": "get_total_revenue",
        "expected_answer": ["LKR 7,680,000.00"],
    },
    {
        "id": "EV002",
        "category": "Product Revenue",
        "evaluation_type": "direct_tool",
        "question": "Which product brings in the most money?",
        "expected_tool": "get_revenue_by_product",
        "expected_answer": ["Laptop", "LKR 3,500,000.00"],
    },
    {
        "id": "EV003",
        "category": "Regional Revenue",
        "evaluation_type": "direct_tool",
        "question": "Which region has the highest revenue?",
        "expected_tool": "get_revenue_by_region",
        "expected_answer": ["Kandy", "LKR 2,775,000.00"],
    },
    {
        "id": "EV004",
        "category": "Best-Selling Product",
        "evaluation_type": "direct_tool",
        "question": "Which item sold the most units?",
        "expected_tool": "get_best_selling_product",
        "expected_answer": ["Phone", "37 units"],
    },
    {
        "id": "EV005",
        "category": "Data Quality",
        "evaluation_type": "direct_tool",
        "question": "Are there any missing values or duplicate rows?",
        "expected_tool": "check_data_quality",
        "expected_answer": [
            "Missing values: 0",
            "Duplicate rows: 0",
        ],
    },

    # Comparison benchmarks
    {
        "id": "EV006",
        "category": "Product Comparison",
        "evaluation_type": "product_comparison",
        "question": "Compare Laptop and Phone revenue.",
        "expected_tool": None,
        "expected_answer": [
            "Laptop",
            "Phone",
            "3,500,000.00",
            "3,145,000.00",
            "355,000.00",
        ],
    },
    {
        "id": "EV007",
        "category": "Regional Comparison",
        "evaluation_type": "regional_comparison",
        "question": "Compare revenue across regions. Which region has the highest and lowest revenue?",
        "expected_tool": None,
        "expected_answer": [
            "Kandy",
            "Galle",
            "480,000.00",
        ],
    },

    # Contribution benchmark
    {
        "id": "EV008",
        "category": "Revenue Contribution",
        "evaluation_type": "contribution",
        "question": "Which product contributes the highest percentage of total revenue?",
        "expected_tool": None,
        "expected_answer": [
            "Laptop",
            "45.57%",
        ],
    },

    # Complete workflow benchmark
    {
        "id": "EV009",
        "category": "Complete Sales Analysis",
        "evaluation_type": "workflow",
        "question": "Perform a complete sales analysis.",
        "expected_tool": None,
        "expected_answer": [
            "Laptop",
            "Kandy",
            "Data Quality",
        ],
    },

    # Chart generation benchmark
    {
        "id": "EV010",
        "category": "Chart Generation",
        "evaluation_type": "chart",
        "question": "Generate a chart of revenue by product.",
        "expected_tool": None,
        "expected_answer": [],
    },
    {
        "id": "EV011",
        "category": "Regional Comparison",
        "evaluation_type": "regional_comparison",
        "question": "Compare revenue between Kandy and Galle.",
        "expected_tool": None,
        "expected_answer": [
            "Kandy",
            "Galle",
            "480,000.00",
            "Regions analyzed: 2",
        ],
    },
    {
        "id": "EV012",
        "category": "Regional Comparison",
        "evaluation_type": "regional_comparison",
        "question": "Compare revenue between Colombo and Kandy.",
        "expected_tool": None,
        "expected_answer": [
            "Colombo",
            "Kandy",
            "165,000.00",
            "Regions analyzed: 2",
        ],
    },
    {
        "id": "EV013",
        "category": "Regional Comparison",
        "evaluation_type": "regional_comparison",
        "question": "Compare revenue between Galle and Kandy.",
        "expected_tool": None,
        "expected_answer": [
            "Galle",
            "Kandy",
            "480,000.00",
            "Regions analyzed: 2",
        ],
    },
]


# --------------------------------------------------
# 2. Helper functions
# --------------------------------------------------

def check_answer_correctness(
    answer: str,
    expected_items: list,
) -> bool:
    """Check whether all expected text appears in the answer."""

    normalized_answer = answer.casefold()

    return all(
        str(item).casefold() in normalized_answer
        for item in expected_items
    )


def get_executed_tool(trace: dict):
    """Return the last recorded execution step."""

    steps = trace.get("steps", [])

    if not steps:
        return None

    return steps[-1].get("tool")


def evaluate_workflow(trace: dict, answer: str, expected_items: list):
    """Evaluate complete workflow execution and its report."""

    workflow_trace = trace.get("workflow_trace")

    if not workflow_trace:
        return False, False

    workflow_steps = workflow_trace.get("steps", [])

    required_steps = {
        "product_analysis",
        "regional_analysis",
        "data_quality_analysis",
    }

    completed_steps = {
        step["step"]
        for step in workflow_steps
        if step.get("status") == "completed"
    }

    all_steps_completed = (
        required_steps.issubset(completed_steps)
        and workflow_trace.get("status") == "completed"
    )

    answer_correct = check_answer_correctness(
        answer,
        expected_items,
    )

    return all_steps_completed, answer_correct


def evaluate_chart(trace: dict, answer: str):
    """Check whether the requested chart was generated successfully."""

    execution_path = trace.get("execution_path")

    chart_step_found = any(
        step.get("tool") == "revenue_by_product_chart"
        and step.get("status") == "completed"
        for step in trace.get("steps", [])
    )

    chart_path = None

    if "Saved to:" in answer:
        chart_path = answer.split("Saved to:", 1)[1].strip()

    chart_file_exists = (
        bool(chart_path)
        and os.path.isfile(chart_path)
    )

    execution_success = (
        execution_path == "chart_generation"
        and chart_step_found
        and chart_file_exists
    )

    return execution_success, execution_success, chart_path


# --------------------------------------------------
# 3. Evaluate one benchmark case
# --------------------------------------------------

def evaluate_single_case(case: dict, df) -> dict:
    """Run and evaluate one benchmark case."""

    question = case["question"]
    evaluation_type = case["evaluation_type"]
    expected_tool = case.get("expected_tool")

    inferred_tool = (
        agent.infer_obvious_intent(question)
        if evaluation_type == "direct_tool"
        else None
    )

    try:
        # An empty history means the resolver returns the
        # original question without making an Ollama request.
        answer, trace = agent.run_agent_with_trace(
            question,
            df,
            conversation_history=[],
        )

    except Exception as error:
        return {
            "id": case["id"],
            "category": case["category"],
            "evaluation_type": evaluation_type,
            "question": question,
            "expected_tool": expected_tool,
            "inferred_tool": inferred_tool,
            "executed_tool": None,
            "intent_correct": (
                inferred_tool == expected_tool
                if expected_tool
                else None
            ),
            "tool_selection_correct": (
                False if expected_tool else None
            ),
            "execution_success": False,
            "answer_correct": False,
            "duration_ms": None,
            "execution_path": None,
            "answer": "",
            "chart_path": None,
            "error": str(error),
            "status": "failed",
            "passed": False,
        }

    executed_tool = get_executed_tool(trace)

    execution_success = (
        trace.get("status") == "completed"
    )

    answer_correct = check_answer_correctness(
        answer,
        case["expected_answer"],
    )

    intent_correct = None
    tool_selection_correct = None
    chart_path = None

    # Evaluate each benchmark according to its type.
    if evaluation_type == "direct_tool":

        intent_correct = (
            inferred_tool == expected_tool
        )

        tool_selection_correct = (
            executed_tool == expected_tool
            and trace.get("execution_path") == "direct_tool"
        )

    elif evaluation_type == "product_comparison":

        tool_selection_correct = (
            trace.get("execution_path") == "product_comparison"
            and executed_tool == "format_product_comparison"
        )

    elif evaluation_type == "regional_comparison":

        tool_selection_correct = (
            trace.get("execution_path") == "regional_comparison"
        )

        # Verify that selected-region comparisons analyze
        # exactly two regions.

        if "between" in question.casefold():
            answer_correct = (
                answer_correct
                and "Regions analyzed: 2" in answer
            )

    elif evaluation_type == "contribution":

        tool_selection_correct = (
            trace.get("execution_path") == "contribution_analysis"
        )

    elif evaluation_type == "workflow":

        workflow_success, answer_correct = evaluate_workflow(
            trace,
            answer,
            case["expected_answer"],
        )

        execution_success = (
            execution_success and workflow_success
        )

        tool_selection_correct = (
            trace.get("execution_path") == "complete_sales_analysis"
        )

    elif evaluation_type == "chart":

        (
            execution_success,
            answer_correct,
            chart_path,
        ) = evaluate_chart(trace, answer)

        tool_selection_correct = (
            trace.get("execution_path") == "chart_generation"
        )

    # Determine whether the benchmark passed.
    passed = (
        execution_success
        and answer_correct
        and (
            tool_selection_correct is None
            or tool_selection_correct
        )
        and (
            intent_correct is None
            or intent_correct
        )
    )

    return {
        "id": case["id"],
        "category": case["category"],
        "evaluation_type": evaluation_type,
        "question": question,
        "expected_tool": expected_tool,
        "inferred_tool": inferred_tool,
        "executed_tool": executed_tool,
        "intent_correct": intent_correct,
        "tool_selection_correct": tool_selection_correct,
        "execution_success": execution_success,
        "answer_correct": answer_correct,
        "duration_ms": trace.get("duration_ms"),
        "execution_path": trace.get("execution_path"),
        "answer": answer,
        "chart_path": chart_path,
        "error": trace.get("error"),
        "status": trace.get("status"),
        "passed": passed,
    }


# --------------------------------------------------
# 4. Evaluate complete agent
# --------------------------------------------------

def evaluate_agent(df) -> dict:
    """Run all benchmark cases and calculate evaluation metrics."""

    if df is None or df.empty:
        raise ValueError(
            "Cannot evaluate the agent using an empty dataset."
        )

    results = [
        evaluate_single_case(case, df)
        for case in BENCHMARK_CASES
    ]

    total_cases = len(results)

    def calculate_percentage(metric):
        applicable_results = [
            result
            for result in results
            if result.get(metric) is not None
        ]

        if not applicable_results:
            return None

        passed = sum(
            bool(result[metric])
            for result in applicable_results
        )

        return round(
            (passed / len(applicable_results)) * 100,
            2,
        )

    durations = [
        result["duration_ms"]
        for result in results
        if result["duration_ms"] is not None
    ]

    average_duration = (
        round(sum(durations) / len(durations), 2)
        if durations
        else None
    )

    passed_cases = sum(
        result["passed"]
        for result in results
    )

    # Calculate accuracy separately for each category.
    category_metrics = {}

    categories = {
        result["category"]
        for result in results
    }

    for category in categories:
        category_results = [
            result
            for result in results
            if result["category"] == category
        ]

        category_passed = sum(
            result["passed"]
            for result in category_results
        )

        category_metrics[category] = {
            "total_cases": len(category_results),
            "passed_cases": category_passed,
            "accuracy": round(
                category_passed / len(category_results) * 100,
                2,
            ),
        }

    metrics = {
        "total_cases": total_cases,
        "passed_cases": passed_cases,
        "intent_accuracy": calculate_percentage(
            "intent_correct"
        ),
        "tool_selection_accuracy": calculate_percentage(
            "tool_selection_correct"
        ),
        "execution_success_rate": calculate_percentage(
            "execution_success"
        ),
        "answer_accuracy": calculate_percentage(
            "answer_correct"
        ),
        "average_duration_ms": average_duration,
        "overall_pass_rate": round(
            (passed_cases / total_cases) * 100,
            2,
        ),
        "category_metrics": category_metrics,
    }

    return {
        "metrics": metrics,
        "results": results,
    }