# AgentBench

**An open-source evaluation and observability platform for tool-using AI agents.**

AgentBench captures agent runs, records tool activity, evaluates task outcomes, and makes reliability and performance measurable. It is provider-agnostic: instrument an existing agent or use the included deterministic demo without requiring API keys.

## What it does

- **Run tracing:** capture task inputs, final answers, tool calls, errors, timestamps, and metadata.
- **Evaluation:** score task completion, expected-keyword coverage, tool reliability, and latency.
- **Run history:** persist traces and scores in a local SQLite database.
- **Comparison:** compare aggregate metrics across named agent versions.
- **Developer interfaces:** FastAPI endpoints and a command-line demo.
- **No provider lock-in:** bring traces from your own agent framework or model provider.

## Architecture

```text
Agent / your application
        |
        v
  Trace schema + recorder -----> SQLite run store
        |                              |
        v                              v
  Evaluation engine <---------- Run history API
        |
        v
  Scores + version comparisons
```

## Quickstart

Requires Python 3.10+.

```bash
git clone https://github.com/shreya-karna/AgentBench-AI-Agent-Evaluation-Observability-Platform.git
cd AgentBench-AI-Agent-Evaluation-Observability-Platform
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
agentbench demo
```

Start the API:

```bash
uvicorn agentbench.api:app --reload
```

Open the interactive API docs at http://127.0.0.1:8000/docs.

## Example: record and evaluate a run

```python
from agentbench import AgentRun, EvaluationCase, ToolCall, evaluate_run

run = AgentRun(
    agent_name="research-assistant",
    agent_version="v1",
    task="Find the release year of Python 3.0",
    final_answer="Python 3.0 was released in 2008.",
    success=True,
    tool_calls=[
        ToolCall(name="web_search", input="Python 3.0 release date", output="Released in 2008")
    ],
)
case = EvaluationCase(
    expected_keywords=["2008"],
    required_tools=["web_search"],
)
report = evaluate_run(run, case)
print(report.overall_score)
print(report.metrics)
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/runs` | Store an agent run and evaluate it |
| GET | `/runs` | List recent runs |
| GET | `/runs/{run_id}` | Retrieve a run and its evaluation |
| GET | `/metrics` | Aggregate performance metrics |
| GET | `/compare?baseline=v1&candidate=v2` | Compare two agent versions |
| GET | `/health` | Health check |

## Evaluation metrics

| Metric | Meaning |
|---|---|
| Task success | Whether the agent marked the task as completed |
| Keyword coverage | Fraction of expected keywords present in the final answer |
| Tool reliability | Fraction of tool calls without errors |
| Latency | End-to-end run duration in milliseconds |
| Overall score | Weighted quality score (success 50%, keyword coverage 30%, tool reliability 20%) |

These are transparent baseline heuristics, not a substitute for human review or a semantic/LLM judge. Latency is reported separately and is not folded into the quality score.

## Configuration

Set `AGENTBENCH_DB_PATH` to change the SQLite file location. The default is `agentbench.db` in the current working directory.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## Roadmap

- [ ] OpenTelemetry-compatible span ingestion
- [ ] Optional LLM-as-a-judge evaluator with calibrated rubrics
- [ ] Retrieval and grounding evaluators for RAG agents
- [ ] Web dashboard with run timelines and filters
- [ ] PostgreSQL backend for team deployments
- [ ] Dataset-driven batch evaluation and CI regression gates

## Scope and limitations

AgentBench is an extensible portfolio MVP. The included demo is deterministic and does not call a live LLM. Evaluation metrics are intentionally simple and explainable; keyword coverage does not establish factual correctness or groundedness. SQLite is intended for local development and small demos, not concurrent production workloads.

## License

MIT