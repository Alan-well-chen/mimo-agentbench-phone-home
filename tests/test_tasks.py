from pathlib import Path

from mimo_agentbench.benchmark.tasks import load_tasks


def test_load_sample_tasks():
    tasks = load_tasks(Path("data/tasks/sample_cn_tasks.jsonl"))
    assert len(tasks) >= 5
    assert tasks[0].id == "phone_calendar_001"
