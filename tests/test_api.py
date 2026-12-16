from fastapi.testclient import TestClient

from agentbench.api import app, store

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_get_run():
    payload = {
        "run": {
            "id": "api-test-run",
            "agent_name": "api-agent",
            "agent_version": "test",
            "task": "Return 42",
            "final_answer": "42",
            "success": True,
            "tool_calls": [],
        },
        "evaluation": {"expected_keywords": ["42"]},
    }
    created = client.post("/runs", json=payload)
    assert created.status_code == 201
    assert created.json()["report"]["overall_score"] == 1.0

    fetched = client.get("/runs/api-test-run")
    assert fetched.status_code == 200
    assert fetched.json()["run"]["final_answer"] == "42"


def test_missing_run_returns_404():
    response = client.get("/runs/not-a-real-run")
    assert response.status_code == 404


def test_metrics_include_saved_run():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert response.json()["run_count"] >= 1
