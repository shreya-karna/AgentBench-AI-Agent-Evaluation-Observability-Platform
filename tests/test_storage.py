from datetime import datetime, timezone

from agentbench.evaluator import evaluate_run
from agentbench.models import AgentRun
from agentbench.storage import RunStore


def test_store_round_trip(tmp_path):
    store = RunStore(str(tmp_path / "runs.db"))
    run = AgentRun(
        agent_name="storage-agent",
        task="test persistence",
        final_answer="persisted",
        success=True,
        started_at=datetime.now(timezone.utc),
    )
    report = evaluate_run(run)
    store.save(run, report)
    loaded = store.get(run.id)
    assert loaded is not None
    assert loaded[0].id == run.id
    assert loaded[1].overall_score == report.overall_score
