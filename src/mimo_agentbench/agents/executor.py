from __future__ import annotations

import copy
from typing import Any, Dict

from mimo_agentbench.models import BenchmarkTask, ExecutionTrace, Plan
from mimo_agentbench.tools.registry import ToolRegistry


class ExecutorAgent:
    def __init__(self, registry: ToolRegistry):
        self.registry = registry

    def execute(self, task: BenchmarkTask, plan: Plan, usage: Dict[str, int] | None = None) -> ExecutionTrace:
        state = copy.deepcopy(task.initial_state)
        results = []
        for step in plan.steps[: task.max_steps]:
            result = self.registry.run(step.tool, step.args, state)
            results.append(result)

        return ExecutionTrace(
            task_id=task.id,
            goal=task.goal,
            plan=plan,
            tool_results=results,
            state=state,
            tokens_prompt=(usage or {}).get("prompt_tokens", 0),
            tokens_completion=(usage or {}).get("completion_tokens", 0),
        )
