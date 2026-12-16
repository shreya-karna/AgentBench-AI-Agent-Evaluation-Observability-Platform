"""Deterministic, explainable baseline evaluators."""

from agentbench.models import AgentRun, EvaluationCase, EvaluationReport, MetricResult


def evaluate_run(run: AgentRun, case: EvaluationCase | None = None) -> EvaluationReport:
    """Score task success, expected-keyword coverage, and tool reliability."""
    case = case or EvaluationCase()
    answer = run.final_answer.casefold()
    expected = [word.casefold() for word in case.expected_keywords if word.strip()]
    keyword_score = (
        sum(1 for word in expected if word in answer) / len(expected) if expected else 1.0
    )

    required = {name.casefold() for name in case.required_tools}
    used = {call.name.casefold() for call in run.tool_calls}
    required_score = len(required & used) / len(required) if required else 1.0

    calls = run.tool_calls
    tool_score = (
        sum(1 for call in calls if call.error is None) / len(calls) if calls else 1.0
    )
    # Required-tool coverage and call reliability are combined into one tool metric.
    tool_score = (tool_score + required_score) / 2

    success_score = 1.0 if run.success else 0.0
    overall = 0.5 * success_score + 0.3 * keyword_score + 0.2 * tool_score

    metrics = [
        MetricResult(
            name="task_success",
            score=success_score,
            explanation="1 when the agent marked the task successful; otherwise 0.",
        ),
        MetricResult(
            name="keyword_coverage",
            score=keyword_score,
            explanation=(
                f"Matched {round(keyword_score * len(expected))}/{len(expected)} expected "
                "keywords."
                if expected
                else "No expected keywords supplied; treated as fully covered."
            ),
        ),
        MetricResult(
            name="tool_reliability",
            score=tool_score,
            explanation="Average of successful tool-call ratio and required-tool coverage.",
        ),
    ]
    return EvaluationReport(
        run_id=run.id,
        overall_score=round(overall, 4),
        metrics=metrics,
    )
