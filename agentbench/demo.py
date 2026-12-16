"""Deterministic example run; no model provider or API key is required."""

from datetime import datetime, timedelta, timezone

from agentbench.evaluator import evaluate_run
from agentbench.models import AgentRun, EvaluationCase, ToolCall
from agentbench.storage import RunStore


def run_demo(db_path: str | None = None) -> dict:
    end = datetime.now(timezone.utc)
    start = end - timedelta(milliseconds=420)
    run = AgentRun(
        agent_name="demo-research-agent",
        agent_version="v1",
        task="Find the release year of Python 3.0.",
        final_answer="Python 3.0 was released in 2008.",
        success=True,
        started_at=start,
        ended_at=end,
        tool_calls=[
            ToolCall(
                name="web_search",
                input="Python 3.0 release date",
                output="Python 3.0 was released in 2008.",
                started_at=start,
                ended_at=end,
            )
        ],
        metadata={"environment": "demo"},
    )
    case = EvaluationCase(expected_keywords=["2008", "Python"], required_tools=["web_search"])
    report = evaluate_run(run, case)
    RunStore(db_path).save(run, report)
    return {"run": run.model_dump(mode="json"), "report": report.model_dump(mode="json")}
