import pandas as pd

from src.agent import infer_workflow_intent, run_agent


def test_complete_analysis_intent_is_detected():
    question = (
        "Analyze the sales dataset, identify the top-performing "
        "product, compare regional revenue, and check data quality."
    )

    assert infer_workflow_intent(question) == "complete_sales_analysis"


def test_simple_question_is_not_complete_analysis():
    question = "Which product generates the most revenue?"

    assert infer_workflow_intent(question) is None


def test_complete_analysis_workflow_runs():
    df = pd.DataFrame(
        {
            "date": [
                "2026-01-01",
                "2026-01-02",
                "2026-01-03",
            ],
            "product": ["Laptop", "Phone", "Tablet"],
            "region": ["Colombo", "Kandy", "Galle"],
            "units_sold": [2, 4, 3],
            "unit_price": [1000, 600, 200],
        }
    )

    question = (
        "Analyze the sales dataset, identify the top-performing "
        "product, compare regional revenue, and check data quality."
    )

    answer = run_agent(question, df)

    assert "Sales Analysis Report" in answer
    assert "Phone" in answer
    assert "Kandy" in answer
    assert "Galle" in answer
    assert "Data Quality" in answer
    assert "1,800.00" in answer
