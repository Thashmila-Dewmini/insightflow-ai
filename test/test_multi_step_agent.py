import pandas as pd

from src.agent import infer_multi_step_intent, run_agent


def test_multi_step_intent_is_detected():
    question = (
        "Compare revenue across regions, identify the "
        "highest and lowest regions, and explain the difference."
    )

    result = infer_multi_step_intent(question)

    assert result == "regional_revenue_comparison"


def test_simple_regional_question_is_not_multi_step():
    question = "Which region generated the most revenue?"

    result = infer_multi_step_intent(question)

    assert result is None


def test_multi_step_agent_answer():
    df = pd.DataFrame(
        {
            "date": ["2026-01-01", "2026-01-02", "2026-01-03"],
            "product": ["Laptop", "Phone", "Tablet"],
            "region": ["Colombo", "Kandy", "Galle"],
            "units_sold": [2, 4, 3],
            "unit_price": [1000, 600, 200],
        }
    )

    question = (
        "Compare revenue across regions, identify the "
        "highest and lowest regions, and explain the difference."
    )

    answer = run_agent(question, df)

    assert "Kandy" in answer
    assert "Galle" in answer
    assert "1,800.00" in answer

