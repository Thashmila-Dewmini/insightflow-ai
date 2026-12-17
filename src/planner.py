import json
import ollama


ALLOWED_PLANNER_TOOLS = {
    "get_total_revenue",
    "get_revenue_by_product",
    "get_best_selling_product",
    "get_revenue_by_region",
    "check_data_quality",
}


def create_analysis_plan(question: str) -> dict:
    """Generate and validate an analysis plan using the local LLM."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    system_prompt = """
    You are an AI sales data analysis planner.

    Your task is to understand the user's question and create
    a plan using only the available tools.

    Available tools:
    1. get_total_revenue
    2. get_revenue_by_product
    3. get_best_selling_product
    4. get_revenue_by_region
    5. check_data_quality

    Rules:
    - Select only tools relevant to the user's question.
    - You may select multiple tools.
    - Do not invent tools.
    - Do not generate Python code.
    - Do not include tool arguments.
    - If the question is unrelated to sales data analysis,
      return an empty steps list.
    - Return valid JSON only.

    Required JSON structure:
    {
        "goal": "A short description of the user's goal",
        "steps": [
            {
                "tool": "available_tool_name",
                "reason": "Why this tool is needed"
            }
        ]
    }
    """

    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
        ],
        format="json",
        options={"temperature": 0},
    )

    content = response["message"]["content"]

    try:
        plan = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("The LLM returned invalid JSON.") from exc

    if not isinstance(plan, dict):
        raise ValueError("The generated plan must be a JSON object.")

    goal = plan.get("goal")
    steps = plan.get("steps")

    if not isinstance(goal, str) or not goal.strip():
        raise ValueError("The plan must contain a valid goal.")

    if not isinstance(steps, list):
        raise ValueError("The plan must contain a steps list.")

    if len(steps) > len(ALLOWED_PLANNER_TOOLS):
        raise ValueError("The plan contains too many steps.")

    validated_steps = []
    used_tools = set()

    for step in steps:
        if not isinstance(step, dict):
            raise ValueError("Each plan step must be an object.")

        tool = step.get("tool")
        reason = step.get("reason")

        if tool not in ALLOWED_PLANNER_TOOLS:
            raise ValueError(f"Unapproved tool requested: {tool}")

        if tool in used_tools:
            raise ValueError(f"Duplicate tool requested: {tool}")

        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Each step must contain a valid reason.")

        used_tools.add(tool)

        validated_steps.append({
            "tool": tool,
            "reason": reason,
        })

    return {
        "goal": goal.strip(),
        "steps": validated_steps,
    }
