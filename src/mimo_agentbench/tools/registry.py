from __future__ import annotations

from typing import Any, Dict

from mimo_agentbench.models import ToolResult

from .base import Tool
from .calendar_tool import CalendarCreateEventTool
from .browser_tool import BrowserSearchTool, NotesSaveTool
from .android_tool import AndroidFocusModeTool
from .iot_tool import IoTCreateRuleTool
from .code_tool import CodeRunPythonTool


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def list_tools(self) -> Dict[str, str]:
        return {name: tool.description for name, tool in sorted(self._tools.items())}

    def run(self, name: str, args: Dict[str, Any], state: Dict[str, Any]) -> ToolResult:
        tool = self._tools.get(name)
        if not tool:
            return ToolResult(tool=name, ok=False, error=f"Unknown tool: {name}", output={"available_tools": self.list_tools()})
        try:
            return tool.run(args, state)
        except Exception as exc:
            return ToolResult(tool=name, ok=False, error=f"{type(exc).__name__}: {exc}", output={})


def build_default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(CalendarCreateEventTool())
    registry.register(BrowserSearchTool())
    registry.register(NotesSaveTool())
    registry.register(AndroidFocusModeTool())
    registry.register(IoTCreateRuleTool())
    registry.register(CodeRunPythonTool())
    return registry
