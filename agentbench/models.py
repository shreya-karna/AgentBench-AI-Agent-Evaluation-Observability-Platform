"""Validated data contracts for agent runs and evaluations."""

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ToolCall(BaseModel):
    """A single tool invocation captured during an agent run."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=120)
    input: str = ""
    output: str = ""
    started_at: datetime | None = None
    ended_at: datetime | None = None
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentRun(BaseModel):
    """A completed agent execution and its observable trace."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(default_factory=lambda: str(uuid4()))
    agent_name: str = Field(min_length=1, max_length=120)
    agent_version: str = Field(default="local", max_length=80)
    task: str = Field(min_length=1)
    final_answer: str = ""
    success: bool
    started_at: datetime = Field(default_factory=utc_now)
    ended_at: datetime = Field(default_factory=utc_now)
    tool_calls: list[ToolCall] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("ended_at")
    @classmethod
    def end_not_before_start(cls, value: datetime, info):
        start = info.data.get("started_at")
        if start and value < start:
            raise ValueError("ended_at must not be earlier than started_at")
        return value

    @property
    def latency_ms(self) -> float:
        return max(0.0, (self.ended_at - self.started_at).total_seconds() * 1000)


class EvaluationCase(BaseModel):
    """Optional expectations used to score a run."""

    model_config = ConfigDict(extra="forbid")

    expected_keywords: list[str] = Field(default_factory=list)
    required_tools: list[str] = Field(default_factory=list)


class MetricResult(BaseModel):
    name: str
    score: float
    explanation: str


class EvaluationReport(BaseModel):
    run_id: str
    overall_score: float
    metrics: list[MetricResult]
    evaluated_at: datetime = Field(default_factory=utc_now)
