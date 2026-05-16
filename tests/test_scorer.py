from mimo_agentbench.benchmark.runner import BenchmarkRunner
from mimo_agentbench.benchmark.tasks import load_tasks
from mimo_agentbench.config import AppConfig
from mimo_agentbench.llm import MockLLM
from mimo_agentbench.tools import build_default_registry


def test_mock_runner_passes_sample_tasks():
    tasks = load_tasks("data/tasks/sample_cn_tasks.jsonl")
    runner = BenchmarkRunner(AppConfig(), MockLLM(), build_default_registry())
    records = [runner.run_task(t) for t in tasks]
    assert all(r.critic.passed for r in records)
