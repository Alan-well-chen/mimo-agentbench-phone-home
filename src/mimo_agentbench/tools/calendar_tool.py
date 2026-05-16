from __future__ import annotations

from typing import Any, Dict
from .base import SimpleTool
from mimo_agentbench.models import ToolResult


class CalendarCreateEventTool(SimpleTool):
    def __init__(self) -> None:
        super().__init__(
            name="calendar.create_event",
            description="Create a calendar event. Args: title, start_time, duration_minutes, reminder_minutes."
        )

    def run(self, args: Dict[str, Any], state: Dict[str, Any]) -> ToolResult:
        title = str(args.get("title", "")).strip()
        if not title:
            return self.fail("Missing title")
        event = {
            "title": title,
            "start_time": str(args.get("start_time", "")),
            "duration_minutes": int(args.get("duration_minutes", 60) or 60),
            "reminder_minutes": int(args.get("reminder_minutes", 0) or 0),
        }
        state.setdefault("calendar", {}).setdefault("events", []).append(event)
        return self.ok({"calendar_event": event})
