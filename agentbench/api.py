"""FastAPI service exposing run ingestion, history, and comparisons."""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from agentbench.evaluator import evaluate_run
from agentbench.models import AgentRun, EvaluationCase, EvaluationReport
from agentbench.storage import RunStore

app = FastAPI(
    title="AgentBench API",
    description="Capture, evaluate, and compare tool-using AI agent runs.",
    version="0.1.0",
)
store = RunStore()


class RunSubmission(BaseModel):
    run: AgentRun
    evaluation: EvaluationCase = EvaluationCase()


class RunResult(BaseModel):
    run: AgentRun
    report: EvaluationReport


@app.get("/health")
def health():
    return {"status": "ok", "service": "agentbench"}


@app.post("/runs", response_model=RunResult, status_code=201)
def create_run(submission: RunSubmission):
    report = evaluate_run(submission.run, submission.evaluation)
    store.save(submission.run, report)
    return RunResult(run=submission.run, report=report)


@app.get("/runs", response_model=list[RunResult])
def list_runs(limit: int = Query(default=50, ge=1, le=500)):
    return [RunResult(run=run, report=report) for run, report in store.list(limit)]


@app.get("/runs/{run_id}", response_model=RunResult)
def get_run(run_id: str):
    result = store.get(run_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return RunResult(run=result[0], report=result[1])


@app.get("/metrics")
def metrics():
    records = store.all_reports()
    if not records:
        return {"run_count": 0, "average_score": 0.0, "success_rate": 0.0, "average_latency_ms": 0.0}
    runs = [run for run, _ in records]
    reports = [report for _, report in records]
    return {
        "run_count": len(runs),
        "average_score": round(sum(r.overall_score for r in reports) / len(reports), 4),
        "success_rate": round(sum(r.success for r in runs) / len(runs), 4),
        "average_latency_ms": round(sum(r.latency_ms for r in runs) / len(runs), 2),
    }


@app.get("/compare")
def compare(baseline: str, candidate: str):
    records = store.all_reports()

    def summarize(version: str):
        selected = [(run, report) for run, report in records if run.agent_version == version]
        if not selected:
            raise HTTPException(status_code=404, detail=f"No runs found for version '{version}'")
        return {
            "version": version,
            "run_count": len(selected),
            "average_score": round(sum(r.overall_score for _, r in selected) / len(selected), 4),
            "success_rate": round(sum(run.success for run, _ in selected) / len(selected), 4),
            "average_latency_ms": round(sum(run.latency_ms for run, _ in selected) / len(selected), 2),
        }

    before, after = summarize(baseline), summarize(candidate)
    return {
        "baseline": before,
        "candidate": after,
        "score_delta": round(after["average_score"] - before["average_score"], 4),
        "latency_delta_ms": round(
            after["average_latency_ms"] - before["average_latency_ms"], 2
        ),
    }
