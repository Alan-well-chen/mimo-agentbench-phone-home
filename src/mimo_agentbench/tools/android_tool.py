from __future__ import annotations

from typing import Any, Dict

from .base import SimpleTool
from mimo_agentbench.models import ToolResult


class AndroidFocusModeTool(SimpleTool):
    def __init__(self) -> None:
        super().__init__(
            name="android.set_focus_mode",
            description="Set Android/HyperOS mock focus mode. Args: duration_minutes, allow_family_calls."
        )

    def run(self, args: Dict[str, Any], state: Dict[str, Any]) -> ToolResult:
        duration = int(args.get("duration_minutes", 25) or 25)
        setting = {
            "focus_mode": True,
            "duration_minutes": duration,
            "allow_family_calls": bool(args.get("allow_family_calls", False)),
        }
        state.setdefault("android", {})["focus_mode"] = setting
        return self.ok({"android_setting": setting})
