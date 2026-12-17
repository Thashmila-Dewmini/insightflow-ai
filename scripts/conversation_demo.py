import pandas as pd

from src.agent import run_agent_with_trace


def main():
    # Load the sample sales dataset.
    df = pd.read_csv("data/sample_sales.csv")

    # Simulate the conversation that happened earlier.
    conversation_history = [
        {
            "role": "user",
            "content": "Which product generated the highest revenue?",
        },
        {
            "role": "assistant",
            "content": (
                "Laptop generated the highest revenue: "
                "LKR 3,500,000.00."
            ),
        },
    ]

    # Ask a follow-up question using conversational context.
    follow_up_question = (
        "How much more did it generate than Phone?"
    )

    print("\n" + "=" * 60)
    print("INSIGHTFLOW AI - CONVERSATION INTEGRATION TEST")
    print("=" * 60)

    print("\nPrevious conversation:")
    for message in conversation_history:
        print(f"{message['role'].capitalize()}: {message['content']}")

    print(f"\nFollow-up question: {follow_up_question}")

    # Execute the actual agent with conversation history.
    answer, trace = run_agent_with_trace(
        follow_up_question,
        df,
        conversation_history,
    )

    print("\nResolved question:")
    print(trace.get("resolved_question", "Not available"))

    print("\nAgent answer:")
    print(answer)

    print("\nExecution details:")
    print(f"Execution path: {trace.get('execution_path')}")
    print(f"Trace status: {trace.get('status')}")

    # Validate the expected outcome.
    print("\n" + "=" * 60)
    print("EVALUATION")
    print("=" * 60)

    resolved_question = trace.get("resolved_question", "").casefold()
    answer_lower = answer.casefold()

    checks = {
        "Laptop reference resolved": "laptop" in resolved_question,
        "Phone reference preserved": "phone" in resolved_question,
        "Correct comparison executed": (
            trace.get("execution_path") == "product_comparison"
        ),
        "Correct difference calculated": "355,000" in answer_lower,
    }

    for check, passed in checks.items():
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {check}")

    passed_count = sum(checks.values())

    print(f"\nResult: {passed_count}/{len(checks)} checks passed.")

    if passed_count != len(checks):
        raise AssertionError(
            "Conversation integration test did not pass all checks."
        )


if __name__ == "__main__":
    main()
