from __future__ import annotations

from typing import Any, Dict, Protocol

from pydantic import BaseModel

from mimo_agentbench.models import ToolResult


class Tool(Protocol):
    name: str
    description: str

    def run(self, args: Dict[str, Any], state: Dict[str, Any]) -> ToolResult:
        ...


class SimpleTool(BaseModel):
    name: str
    description: str

    def ok(self, output: Dict[str, Any]) -> ToolResult:
        return ToolResult(tool=self.name, ok=True, output=output)

    def fail(self, error: str, output: Dict[str, Any] | None = None) -> ToolResult:
        return ToolResult(tool=self.name, ok=False, output=output or {}, error=error)
