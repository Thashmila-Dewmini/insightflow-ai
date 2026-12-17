import json
import ollama


def prepare_results_for_llm(execution_results: dict) -> str:
    """Convert execution results into JSON-friendly text."""

    serializable_results = {}

    for tool_name, result in execution_results["results"].items():

        if hasattr(result, "to_dict"):
            serializable_results[tool_name] = result.to_dict(
                orient="records"
            )
        else:
            serializable_results[tool_name] = result

    return json.dumps(
        serializable_results,
        indent=2,
        default=str,
    )


def generate_analysis_response(
    question: str,
    execution_results: dict,
) -> str:
    """Generate a natural-language response from actual tool results."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not isinstance(execution_results, dict):
        raise ValueError("Execution results must be a dictionary.")

    results = execution_results.get("results")

    if not isinstance(results, dict) or not results:
        raise ValueError("No analysis results are available.")

    formatted_results = prepare_results_for_llm(
        execution_results
    )

    system_prompt = """
    You are InsightFlow AI, a professional sales data analyst.

    Explain the actual Python analysis results provided to you.

    STRICT RULES:
    - Use only facts explicitly present in the analysis results.
    - Never invent numbers, statistics, percentages, or comparisons.
    - Do not estimate missing values.
    - Do not calculate ratios or percentages unless the required
      values and calculation are explicitly supported by the results.
    - Do not make assumptions about customer preferences,
      market conditions, business causes, or previous periods.
    - Never confuse revenue (money earned) with units sold (quantity).
    - Use LKR as the currency.
    - If the results do not answer the question, explain the limitation.
    - Keep the answer concise and relevant.
    - Do not add unrelated recommendations or explanations.
    """

    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": (
                    f"User question:\n{question}\n\n"
                    f"Actual analysis results:\n{formatted_results}\n\n"
                    "Explain these results to the user."
                ),
            },
        ],
        options={"temperature": 0},
    )

    answer = response["message"]["content"].strip()

    if not answer:
        raise ValueError("The LLM returned an empty response.")

    return answer
