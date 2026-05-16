# MiMo AgentBench Phone/Home

A runnable MVP for **Chinese cross-device long-task Agent benchmarking and auto-repair**.

This project is designed for MiMo token grant applications and practical demos. It includes:

- Chinese long-task benchmark data format
- Multi-agent pipeline: Planner → Executor → Critic → Repair
- Tool calling framework
- Mock Android, browser, calendar, smart-home and code-sandbox tools
- OpenAI-compatible LLM client for MiMo or other models
- Offline deterministic mock LLM mode, so the demo runs without an API key
- JSONL run logs, scoring, and Markdown/HTML reports
- Optional FastAPI server
- Unit tests

## Quick start

```bash
cd mimo_agentbench_phone_home
python -m venv .venv
source .venv/bin/activate
pip install -e ".[server,test]"
python -m mimo_agentbench.cli run --tasks data/tasks/sample_cn_tasks.jsonl --output runs/demo.jsonl --mock
python -m mimo_agentbench.cli report --runs runs/demo.jsonl --output reports/demo_report.md
```

On Windows PowerShell:

```powershell
cd mimo_agentbench_phone_home
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[server,test]"
python -m mimo_agentbench.cli run --tasks data/tasks/sample_cn_tasks.jsonl --output runs/demo.jsonl --mock
python -m mimo_agentbench.cli report --runs runs/demo.jsonl --output reports/demo_report.md
```

## Use a real MiMo-compatible API

This code uses an OpenAI-compatible chat-completions interface.

```bash
export MIMO_API_KEY="your_key"
export MIMO_BASE_URL="https://your-mimo-compatible-endpoint/v1"
export MIMO_MODEL="mimo-your-model"
python -m mimo_agentbench.cli run --tasks data/tasks/sample_cn_tasks.jsonl --output runs/mimo.jsonl
```

If your MiMo endpoint uses a different route or schema, edit `src/mimo_agentbench/llm.py`.

## Run the optional web server

```bash
uvicorn mimo_agentbench.server:app --reload --port 8000
```

Then open:

```text
http://127.0.0.1:8000/docs
```

## Project structure

```text
mimo_agentbench_phone_home/
├── configs/default.yaml
├── data/tasks/sample_cn_tasks.jsonl
├── scripts/run_demo.py
├── src/mimo_agentbench/
│   ├── agents/
│   ├── benchmark/
│   ├── tools/
│   ├── cli.py
│   ├── config.py
│   ├── llm.py
│   ├── models.py
│   ├── prompts.py
│   └── server.py
└── tests/
```

## Task JSONL format

Each line is one task:

```json
{
  "id": "phone_calendar_001",
  "domain": "phone",
  "goal": "帮我把明天下午3点的牙医复诊加入日历，并提醒我提前30分钟出发。",
  "initial_state": {},
  "expected": {
    "calendar_event": {
      "title_contains": "牙医",
      "reminder_minutes": 30
    }
  },
  "max_steps": 8,
  "tags": ["calendar", "phone"]
}
```

## Tool call format expected from the model

The Planner should output JSON:

```json
{
  "thought": "简短说明",
  "steps": [
    {
      "tool": "calendar.create_event",
      "args": {
        "title": "牙医复诊",
        "start_time": "tomorrow 15:00",
        "duration_minutes": 60,
        "reminder_minutes": 30
      }
    }
  ]
}
```

The Critic should output JSON:

```json
{
  "passed": true,
  "score": 1.0,
  "issues": [],
  "repair_hint": ""
}
```

The Repair agent should output a corrected plan using the same Planner schema.

## Scaling to a 1.6B-token application

A credible 1.6B-token plan can be based on:

- 40,000 tasks
- 5 runs per task: first pass, critic pass, repair pass, adversarial pass, regression pass
- Average 8,000 tokens per run
- Total ≈ 1.6B tokens

This repository gives you the MVP skeleton for that story: task generation, tool schema, execution logs, scoring, and reproducible reports.

## License

MIT
