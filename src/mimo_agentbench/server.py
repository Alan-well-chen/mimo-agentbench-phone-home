from __future__ import annotations

from typing import List

try:
    from fastapi import FastAPI
except ImportError as exc:
    raise RuntimeError("Install server dependencies: pip install -e '.[server]'") from exc

from mimo_agentbench.benchmark.runner import BenchmarkRunner
from mimo_agentbench.config import load_config
from mimo_agentbench.llm import MockLLM
from mimo_agentbench.models import BenchmarkTask, RunRecord
from mimo_agentbench.tools import build_default_registry

app = FastAPI(title="MiMo AgentBench Phone/Home", version="0.1.0")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/run_one", response_model=RunRecord)
def run_one(task: BenchmarkTask):
    cfg = load_config()
    runner = BenchmarkRunner(cfg, MockLLM(), build_default_registry())
    return runner.run_task(task)


@app.post("/run_many", response_model=List[RunRecord])
def run_many(tasks: List[BenchmarkTask]):
    cfg = load_config()
    runner = BenchmarkRunner(cfg, MockLLM(), build_default_registry())
    return [runner.run_task(t) for t in tasks]
