import time


def create_execution_trace(question: str) -> dict:
    """Create a new execution trace for an agent request."""

    return {
        "question": question,
        "resolved_question": question,
        "goal": "",
        "execution_path": "",
        "planner_result": "",
        "planner_steps": [],
        "steps": [],
        "status": "running",
        "error": None,
        "failed_step": None,
        "start_time": time.perf_counter(),
        "duration_ms": None,
    }


def add_trace_step(
    trace: dict,
    tool: str,
    reason: str,
    status: str = "pending",
    duration_ms: float | None = None,
):
    """Add a tool execution step to the trace."""

    trace["steps"].append({
        "tool": tool,
        "reason": reason,
        "status": status,
        "duration_ms": duration_ms,
        "error": None,
    })


def update_trace_step(
    trace: dict,
    tool: str,
    status: str,
    duration_ms: float | None = None,
    error: str | None = None,
):
    """Update the most recent matching execution step."""

    for step in reversed(trace["steps"]):
        if step["tool"] == tool and step["status"] == "pending":
            step["status"] = status
            step["duration_ms"] = duration_ms
            step["error"] = str(error) if error else None
            return step

    return None


def complete_trace(trace: dict):
    """Mark the analysis as successfully completed."""

    trace["status"] = "completed"

    if trace.get("start_time") is not None:
        elapsed = time.perf_counter() - trace["start_time"]
        trace["duration_ms"] = round(elapsed * 1000, 2)


def fail_trace(
    trace: dict,
    error: str,
    failed_step: str | None = None,
):
    """Record an analysis failure."""

    trace["status"] = "failed"
    trace["error"] = str(error)
    trace["failed_step"] = failed_step

    if trace.get("start_time") is not None:
        elapsed = time.perf_counter() - trace["start_time"]
        trace["duration_ms"] = round(elapsed * 1000, 2)
