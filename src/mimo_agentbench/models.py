from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict


class TaskDomain(str, Enum):
    phone = "phone"
    home = "home"
    browser = "browser"
    code = "code"
    mixed = "mixed"


class BenchmarkTask(BaseModel):
    id: str
    domain: str = "mixed"
    goal: str
    initial_state: Dict[str, Any] = Field(default_factory=dict)
    expected: Dict[str, Any] = Field(default_factory=dict)
    max_steps: int = 12
    tags: List[str] = Field(default_factory=list)


class ToolCall(BaseModel):
    tool: str
    args: Dict[str, Any] = Field(default_factory=dict)


class Plan(BaseModel):
    thought: str = ""
    steps: List[ToolCall] = Field(default_factory=list)


class ToolResult(BaseModel):
    tool: str
    ok: bool
    output: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None


class ExecutionTrace(BaseModel):
    task_id: str
    goal: str
    plan: Plan
    tool_results: List[ToolResult] = Field(default_factory=list)
    state: Dict[str, Any] = Field(default_factory=dict)
    tokens_prompt: int = 0
    tokens_completion: int = 0


class CriticResult(BaseModel):
    passed: bool = False
    score: float = 0.0
    issues: List[str] = Field(default_factory=list)
    repair_hint: str = ""


class RunRecord(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    task: BenchmarkTask
    final_trace: ExecutionTrace
    critic: CriticResult
    repair_rounds: int = 0
    all_traces: List[ExecutionTrace] = Field(default_factory=list)
    model_name: str = "mock"
    status: str = "unknown"

    @property
    def passed(self) -> bool:
        return bool(self.critic.passed)
