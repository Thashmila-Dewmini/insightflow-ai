from src.agent_trace import (
    create_execution_trace,
    add_trace_step,
    complete_trace,
    fail_trace,
)


def test_create_execution_trace():
    trace = create_execution_trace("Check total revenue")

    assert trace["question"] == "Check total revenue"
    assert trace["status"] == "running"
    assert trace["steps"] == []


def test_add_trace_step():
    trace = create_execution_trace("Check revenue")

    add_trace_step(
        trace,
        "get_total_revenue",
        "Calculate total revenue",
        "completed",
    )

    assert len(trace["steps"]) == 1
    assert trace["steps"][0]["tool"] == "get_total_revenue"
    assert trace["steps"][0]["status"] == "completed"


def test_complete_trace():
    trace = create_execution_trace("Check revenue")

    complete_trace(trace)

    assert trace["status"] == "completed"


def test_fail_trace():
    trace = create_execution_trace("Check revenue")

    fail_trace(trace, "Test error")

    assert trace["status"] == "failed"
    assert trace["error"] == "Test error"
