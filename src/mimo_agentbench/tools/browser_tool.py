from __future__ import annotations

from typing import Any, Dict

from .base import SimpleTool
from mimo_agentbench.models import ToolResult


class BrowserSearchTool(SimpleTool):
    """Offline mock browser search.

    Replace this with a real search connector in production.
    """

    def __init__(self) -> None:
        super().__init__(
            name="browser.search",
            description="Search public web in offline mock mode. Args: query."
        )

    def run(self, args: Dict[str, Any], state: Dict[str, Any]) -> ToolResult:
        query = str(args.get("query", "")).strip()
        if not query:
            return self.fail("Missing query")
        results = [
            {
                "title": "MiMo public information mock result",
                "snippet": "MiMo is suitable for Chinese reasoning, coding and Agent workload evaluation.",
                "url": "mock://mimo-public-info"
            },
            {
                "title": "Agent benchmark design mock result",
                "snippet": "Long-task benchmarks should include planning, tool use, reflection, repair and scoring.",
                "url": "mock://agent-benchmark"
            }
        ]
        state.setdefault("browser", {}).setdefault("searches", []).append({"query": query, "results": results})
        return self.ok({"query": query, "results": results})


class NotesSaveTool(SimpleTool):
    def __init__(self) -> None:
        super().__init__(
            name="notes.save",
            description="Save a note. Args: title, content."
        )

    def run(self, args: Dict[str, Any], state: Dict[str, Any]) -> ToolResult:
        title = str(args.get("title", "")).strip() or "Untitled"
        content = str(args.get("content", "")).strip()
        if not content:
            return self.fail("Missing content")
        note = {"title": title, "content": content}
        state.setdefault("notes", []).append(note)
        return self.ok({"note": note})
