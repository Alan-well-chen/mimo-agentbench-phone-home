from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List

from mimo_agentbench.models import BenchmarkTask


def load_tasks(path: str | Path) -> List[BenchmarkTask]:
    path = Path(path)
    tasks: list[BenchmarkTask] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            raw = json.loads(line)
            tasks.append(BenchmarkTask.model_validate(raw))
        except Exception as exc:
            raise ValueError(f"Invalid task JSONL at {path}:{lineno}: {exc}") from exc
    return tasks


def save_tasks(path: str | Path, tasks: Iterable[BenchmarkTask]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for task in tasks:
            f.write(task.model_dump_json() + "\n")
