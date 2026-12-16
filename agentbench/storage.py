"""Small SQLite persistence layer for local runs and evaluation reports."""

import json
import os
import sqlite3
from pathlib import Path

from agentbench.models import AgentRun, EvaluationReport

DEFAULT_DB_PATH = "agentbench.db"


class RunStore:
    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or os.getenv("AGENTBENCH_DB_PATH", DEFAULT_DB_PATH)
        if self.db_path != ":memory:":
            Path(self.db_path).expanduser().parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY,
                    agent_name TEXT NOT NULL,
                    agent_version TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    run_json TEXT NOT NULL,
                    report_json TEXT NOT NULL
                )"""
            )

    def save(self, run: AgentRun, report: EvaluationReport) -> None:
        with self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO runs
                   (id, agent_name, agent_version, created_at, run_json, report_json)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    run.id,
                    run.agent_name,
                    run.agent_version,
                    run.started_at.isoformat(),
                    run.model_dump_json(),
                    report.model_dump_json(),
                ),
            )

    def get(self, run_id: str) -> tuple[AgentRun, EvaluationReport] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        if row is None:
            return None
        return AgentRun.model_validate_json(row["run_json"]), EvaluationReport.model_validate_json(
            row["report_json"]
        )

    def list(self, limit: int = 50) -> list[tuple[AgentRun, EvaluationReport]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT run_json, report_json FROM runs ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            (
                AgentRun.model_validate_json(row["run_json"]),
                EvaluationReport.model_validate_json(row["report_json"]),
            )
            for row in rows
        ]

    def all_reports(self) -> list[tuple[AgentRun, EvaluationReport]]:
        return self.list(limit=10000)
