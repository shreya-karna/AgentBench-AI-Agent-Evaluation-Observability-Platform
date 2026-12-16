from datetime import datetime, timedelta, timezone

from agentbench.evaluator import evaluate_run
from agentbench.models import AgentRun, EvaluationCase, ToolCall


def make_run(**overrides):
    now = datetime.now(timezone.utc)
    values = {
        "agent_name": "test-agent",
        "task": "Answer the test task",
        "final_answer": "The answer is 42.",
        "success": True,
        "started_at": now,
        "ended_at": now + timedelta(milliseconds=100),
        "tool_calls": [ToolCall(name="calculator", output="42")],
    }
    values.update(overrides)
    return AgentRun(**values)


def test_perfect_run_scores_one():
    report = evaluate_run(
        make_run(),
        EvaluationCase(expected_keywords=["42"], required_tools=["calculator"]),
    )
    assert report.overall_score == 1.0


def test_failed_run_scores_zero_point_five():
    report = evaluate_run(make_run(success=False))
    assert report.overall_score == 0.5


def test_missing_expected_keyword_reduces_score():
    report = evaluate_run(make_run(), EvaluationCase(expected_keywords=["missing"]))
    assert report.overall_score == 0.7


def test_tool_error_reduces_tool_reliability():
    run = make_run(tool_calls=[ToolCall(name="calculator", error="timeout")])
    report = evaluate_run(run)
    tool_metric = next(metric for metric in report.metrics if metric.name == "tool_reliability")
    assert tool_metric.score == 0.5


def test_latency_is_non_negative():
    assert make_run().latency_ms >= 0
