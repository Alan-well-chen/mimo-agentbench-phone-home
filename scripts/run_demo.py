from pathlib import Path

from mimo_agentbench.benchmark.report import write_report
from mimo_agentbench.benchmark.runner import BenchmarkRunner
from mimo_agentbench.benchmark.tasks import load_tasks
from mimo_agentbench.config import load_config
from mimo_agentbench.llm import MockLLM
from mimo_agentbench.tools import build_default_registry


def main() -> None:
    cfg = load_config("configs/default.yaml")
    tasks = load_tasks("data/tasks/sample_cn_tasks.jsonl")
    runner = BenchmarkRunner(cfg, MockLLM(), build_default_registry())
    records = runner.run_many(tasks, "runs/demo.jsonl")
    write_report(records, "reports/demo_report.md")
    print("Demo complete.")
    print("Run log: reports/demo_report.md")


if __name__ == "__main__":
    main()
