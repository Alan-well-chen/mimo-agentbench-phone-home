from __future__ import annotations

import json
from typing import Dict

from mimo_agentbench.llm import BaseLLM, extract_json_object
from mimo_agentbench.models import BenchmarkTask, CriticResult, ExecutionTrace, Plan
from mimo_agentbench.prompts import REPAIR_SYSTEM_PROMPT


class RepairAgent:
    def __init__(self, llm: BaseLLM):
        self.llm = llm

    def repair(self, task: BenchmarkTask, trace: ExecutionTrace, critic: CriticResult) -> tuple[Plan, Dict[str, int]]:
        user = (
            f"任务目标: {task.goal}\n"
            f"初始状态: {json.dumps(task.initial_state, ensure_ascii=False)}\n"
            f"预期结果: {json.dumps(task.expected, ensure_ascii=False)}\n"
            f"失败执行日志: {trace.model_dump_json()}\n"
            f"Critic反馈: {critic.model_dump_json()}\n"
        )
        resp = self.llm.chat([
            {"role": "system", "content": REPAIR_SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ])
        raw = extract_json_object(resp.content)
        plan = Plan.model_validate(raw)
        if len(plan.steps) > task.max_steps:
            plan.steps = plan.steps[:task.max_steps]
        usage = {"prompt_tokens": resp.prompt_tokens, "completion_tokens": resp.completion_tokens}
        return plan, usage
