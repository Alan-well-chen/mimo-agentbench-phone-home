from __future__ import annotations

import json
from typing import Any, Dict, List

from mimo_agentbench.models import BenchmarkTask, CriticResult, ExecutionTrace


def _state_text(trace: ExecutionTrace) -> str:
    return json.dumps({
        "state": trace.state,
        "tool_results": [r.model_dump() for r in trace.tool_results],
        "plan": trace.plan.model_dump(),
    }, ensure_ascii=False)


def _contains_all(text: str, items: list[str]) -> bool:
    return all(str(item) in text for item in items)


def heuristic_score(task: BenchmarkTask, trace: ExecutionTrace) -> CriticResult:
    expected = task.expected or {}
    text = _state_text(trace)
    issues: List[str] = []
    checks = 0
    passed_checks = 0

    if "calendar_event" in expected:
        checks += 1
        spec = expected["calendar_event"]
        title_contains = str(spec.get("title_contains", ""))
        reminder = spec.get("reminder_minutes")
        ok = True
        if title_contains and title_contains not in text:
            ok = False
            issues.append(f"Calendar event title does not contain {title_contains}.")
        if reminder is not None and f'"reminder_minutes":{reminder}' not in text.replace(" ", ""):
            ok = False
            issues.append(f"Calendar reminder_minutes is not {reminder}.")
        passed_checks += int(ok)

    if "iot_rule" in expected:
        checks += 1
        spec = expected["iot_rule"]
        ok = True
        if spec.get("room") and str(spec["room"]) not in text:
            ok = False
            issues.append(f"IoT rule room is not {spec['room']}.")
        for item in spec.get("condition_contains", []):
            if str(item) not in text:
                ok = False
                issues.append(f"IoT rule condition missing {item}.")
        for item in spec.get("action_contains", []):
            if str(item) not in text:
                ok = False
                issues.append(f"IoT rule action missing {item}.")
        passed_checks += int(ok)

    if "note" in expected:
        checks += 1
        spec = expected["note"]
        ok = True
        for item in spec.get("contains", []):
            if str(item) not in text:
                ok = False
                issues.append(f"Note missing {item}.")
        passed_checks += int(ok)

    if "android_setting" in expected:
        checks += 1
        spec = expected["android_setting"]
        setting = trace.state.get("android", {}).get("focus_mode", {})
        ok = True
        for k, v in spec.items():
            if setting.get(k) != v:
                ok = False
                issues.append(f"Android setting {k} expected {v}, got {setting.get(k)}.")
        passed_checks += int(ok)

    if "code" in expected:
        checks += 1
        spec = expected["code"]
        ok = True
        for item in spec.get("contains", []):
            if str(item) not in text:
                ok = False
                issues.append(f"Code output missing {item}.")
        if spec.get("test_passed") is True and '"test_passed":true' not in text.replace(" ", "").lower():
            ok = False
            issues.append("Code test did not pass.")
        passed_checks += int(ok)

    if checks == 0:
        # fallback: succeed if all tools ran successfully
        checks = 1
        ok = bool(trace.tool_results) and all(r.ok for r in trace.tool_results)
        passed_checks = int(ok)
        if not ok:
            issues.append("No explicit expected checks and some tools failed.")

    score = passed_checks / checks
    return CriticResult(
        passed=score >= 0.999,
        score=round(score, 4),
        issues=issues,
        repair_hint="; ".join(issues[:3])
    )
