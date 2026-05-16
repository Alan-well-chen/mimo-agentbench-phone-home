from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from mimo_agentbench.benchmark.report import load_run_records, write_report
from mimo_agentbench.benchmark.runner import BenchmarkRunner
from mimo_agentbench.benchmark.tasks import load_tasks
from mimo_agentbench.config import load_config
from mimo_agentbench.llm import MockLLM, OpenAICompatibleLLM
from mimo_agentbench.tools import build_default_registry

app = typer.Typer(help="MiMo AgentBench Phone/Home CLI")
console = Console()


@app.command()
def run(
    tasks: Path = typer.Option(..., "--tasks", "-t", help="Input task JSONL path"),
    output: Path = typer.Option(Path("runs/run.jsonl"), "--output", "-o", help="Output run JSONL path"),
    config: Optional[Path] = typer.Option(None, "--config", "-c", help="Config YAML path"),
    mock: bool = typer.Option(False, "--mock", help="Use deterministic local mock LLM"),
):
    """Run benchmark tasks."""
    cfg = load_config(config)
    llm = MockLLM() if mock else OpenAICompatibleLLM(cfg.llm)
    registry = build_default_registry()
    task_list = load_tasks(tasks)
    runner = BenchmarkRunner(cfg, llm, registry)
    records = runner.run_many(task_list, output)

    table = Table(title="Benchmark Results")
    table.add_column("Task")
    table.add_column("Status")
    table.add_column("Score")
    table.add_column("Repair Rounds")
    for r in records:
        table.add_row(r.task.id, r.status, str(r.critic.score), str(r.repair_rounds))
    console.print(table)
    console.print(f"[green]Saved run log to {output}[/green]")


@app.command()
def report(
    runs: Path = typer.Option(..., "--runs", "-r", help="Run JSONL path"),
    output: Path = typer.Option(Path("reports/report.md"), "--output", "-o", help="Output Markdown report path"),
):
    """Generate Markdown report from run JSONL."""
    records = load_run_records(runs)
    write_report(records, output)
    console.print(f"[green]Saved report to {output}[/green]")


@app.command()
def inspect_tasks(
    tasks: Path = typer.Option(..., "--tasks", "-t", help="Task JSONL path"),
):
    """Print task summary."""
    task_list = load_tasks(tasks)
    table = Table(title=f"Tasks: {tasks}")
    table.add_column("ID")
    table.add_column("Domain")
    table.add_column("Goal")
    table.add_column("Tags")
    for task in task_list:
        table.add_row(task.id, task.domain, task.goal, ", ".join(task.tags))
    console.print(table)


if __name__ == "__main__":
    app()
