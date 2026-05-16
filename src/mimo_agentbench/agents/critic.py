from __future__ import annotations

import json
from typing import Dict

from mimo_agentbench.llm import BaseLLM, extract_json_object
from mimo_agentbench.models import BenchmarkTask, CriticResult, ExecutionTrace
from mimo_agentbench.prompts import CRITIC_SYSTEM_PROMPT
from mimo_agentbench.benchmark.scorer import heuristic_score


class CriticAgent:
    def __init__(self, llm: BaseLLM, use_llm: bool = True):
        self.llm = llm
        self.use_llm = use_llm

    def judge(self, task: BenchmarkTask, trace: ExecutionTrace) -> tuple[CriticResult, Dict[str, int]]:
        # Deterministic heuristic first. If it passes, no need to spend LLM tokens.
        heuristic = heuristic_score(task, trace)
        if heuristic.passed:
            return heuristic, {"prompt_tokens": 0, "completion_tokens": 0}

        if not self.use_llm:
            return heuristic, {"prompt_tokens": 0, "completion_tokens": 0}

        user = (
            f"任务目标: {task.goal}\n"
            f"预期结果: {json.dumps(task.expected, ensure_ascii=False)}\n"
            f"执行日志: {trace.model_dump_json()}\n"
            f"启发式初评: {heuristic.model_dump_json()}\n"
        )
        resp = self.llm.chat([
            {"role": "system", "content": CRITIC_SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ])
        raw = extract_json_object(resp.content)
        result = CriticResult.model_validate(raw)
        usage = {"prompt_tokens": resp.prompt_tokens, "completion_tokens": resp.completion_tokens}
        return result, usage
