from __future__ import annotations

from pathlib import Path
from typing import Iterable, List

from rich.progress import Progress

from mimo_agentbench.agents import PlannerAgent, ExecutorAgent, CriticAgent, RepairAgent
from mimo_agentbench.config import AppConfig
from mimo_agentbench.llm import BaseLLM
from mimo_agentbench.models import BenchmarkTask, RunRecord
from mimo_agentbench.tools.registry import ToolRegistry


class BenchmarkRunner:
    def __init__(self, config: AppConfig, llm: BaseLLM, registry: ToolRegistry):
        self.config = config
        self.llm = llm
        self.planner = PlannerAgent(llm)
        self.executor = ExecutorAgent(registry)
        self.critic = CriticAgent(llm, use_llm=True)
        self.repairer = RepairAgent(llm)

    def run_task(self, task: BenchmarkTask) -> RunRecord:
        plan, usage = self.planner.plan(task)
        trace = self.executor.execute(task, plan, usage)
        critic, critic_usage = self.critic.judge(task, trace)
        trace.tokens_prompt += critic_usage.get("prompt_tokens", 0)
        trace.tokens_completion += critic_usage.get("completion_tokens", 0)
        all_traces = [trace]

        repair_rounds = 0
        while (
            not critic.passed
            and repair_rounds < self.config.benchmark.max_repair_rounds
        ):
            repair_rounds += 1
            plan, repair_usage = self.repairer.repair(task, trace, critic)
            trace = self.executor.execute(task, plan, repair_usage)
            critic, critic_usage = self.critic.judge(task, trace)
            trace.tokens_prompt += critic_usage.get("prompt_tokens", 0)
            trace.tokens_completion += critic_usage.get("completion_tokens", 0)
            all_traces.append(trace)
            if critic.passed and self.config.benchmark.stop_on_pass:
                break

        status = "passed" if critic.passed else "failed"
        return RunRecord(
            task=task,
            final_trace=trace,
            critic=critic,
            repair_rounds=repair_rounds,
            all_traces=all_traces,
            model_name=getattr(self.llm, "model_name", "unknown"),
            status=status,
        )

    def run_many(self, tasks: Iterable[BenchmarkTask], output_path: str | Path | None = None) -> List[RunRecord]:
        records: list[RunRecord] = []
        tasks = list(tasks)

        out = Path(output_path) if output_path else None
        if out:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("", encoding="utf-8")

        with Progress() as progress:
            job = progress.add_task("Running benchmark", total=len(tasks))
            for task in tasks:
                record = self.run_task(task)
                records.append(record)
                if out:
                    with out.open("a", encoding="utf-8") as f:
                        f.write(record.model_dump_json() + "\n")
                progress.update(job, advance=1)

        return records
