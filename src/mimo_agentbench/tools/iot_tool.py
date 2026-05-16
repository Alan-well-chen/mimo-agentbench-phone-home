from __future__ import annotations

from typing import Any, Dict

from .base import SimpleTool
from mimo_agentbench.models import ToolResult


class IoTCreateRuleTool(SimpleTool):
    def __init__(self) -> None:
        super().__init__(
            name="iot.create_rule",
            description="Create smart-home automation rule. Args: room, condition, action."
        )

    def run(self, args: Dict[str, Any], state: Dict[str, Any]) -> ToolResult:
        room = str(args.get("room", "")).strip()
        condition = str(args.get("condition", "")).strip()
        action = str(args.get("action", "")).strip()
        if not room or not condition or not action:
            return self.fail("Missing room, condition or action")
        rule = {"room": room, "condition": condition, "action": action}
        state.setdefault("iot", {}).setdefault("rules", []).append(rule)
        return self.ok({"iot_rule": rule})
