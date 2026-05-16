from __future__ import annotations

import json
from typing import Any, Dict

from mimo_agentbench.llm import BaseLLM, extract_json_object
from mimo_agentbench.models import BenchmarkTask, Plan
from mimo_agentbench.prompts import PLANNER_SYSTEM_PROMPT


class PlannerAgent:
    def __init__(self, llm: BaseLLM):
        self.llm = llm

    def plan(self, task: BenchmarkTask) -> tuple[Plan, Dict[str, int]]:
        user = (
            f"任务ID: {task.id}\n"
            f"任务目标: {task.goal}\n"
            f"初始状态: {json.dumps(task.initial_state, ensure_ascii=False)}\n"
            f"最大步骤数: {task.max_steps}\n"
        )
        resp = self.llm.chat([
            {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ])
        raw = extract_json_object(resp.content)
        plan = Plan.model_validate(raw)
        if len(plan.steps) > task.max_steps:
            plan.steps = plan.steps[:task.max_steps]
        usage = {"prompt_tokens": resp.prompt_tokens, "completion_tokens": resp.completion_tokens}
        return plan, usage
