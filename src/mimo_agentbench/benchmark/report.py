from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, List

from jinja2 import Template

from mimo_agentbench.models import RunRecord


REPORT_TEMPLATE = """
# MiMo AgentBench Phone/Home Report

## Summary

| Metric | Value |
|---|---:|
| Total tasks | {{ total }} |
| Passed | {{ passed }} |
| Failed | {{ failed }} |
| Pass rate | {{ pass_rate }}% |
| Average score | {{ avg_score }} |
| Total prompt tokens | {{ prompt_tokens }} |
| Total completion tokens | {{ completion_tokens }} |
| Total estimated tokens | {{ total_tokens }} |

## Results by domain

| Domain | Total | Passed | Pass rate |
|---|---:|---:|---:|
{% for row in by_domain -%}
| {{ row.domain }} | {{ row.total }} | {{ row.passed }} | {{ row.pass_rate }}% |
{% endfor %}

## Results by tag

| Tag | Total | Passed | Pass rate |
|---|---:|---:|---:|
{% for row in by_tag -%}
| {{ row.tag }} | {{ row.total }} | {{ row.passed }} | {{ row.pass_rate }}% |
{% endfor %}

## Failed cases

{% if failed_cases %}
{% for item in failed_cases %}
### {{ item.task.id }} - {{ item.task.goal }}

- Domain: `{{ item.task.domain }}`
- Score: `{{ item.critic.score }}`
- Issues: {{ item.critic.issues }}
- Repair rounds: `{{ item.repair_rounds }}`

{% endfor %}
{% else %}
No failed cases.
{% endif %}
"""


def load_run_records(path: str | Path) -> List[RunRecord]:
    path = Path(path)
    records = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(RunRecord.model_validate(json.loads(line)))
        except Exception as exc:
            raise ValueError(f"Invalid run JSONL at {path}:{lineno}: {exc}") from exc
    return records


def make_report(records: Iterable[RunRecord]) -> str:
    records = list(records)
    total = len(records)
    passed = sum(1 for r in records if r.critic.passed)
    failed = total - passed
    pass_rate = round(100 * passed / total, 2) if total else 0.0
    avg_score = round(sum(r.critic.score for r in records) / total, 4) if total else 0.0
    prompt_tokens = sum(t.tokens_prompt for r in records for t in r.all_traces)
    completion_tokens = sum(t.tokens_completion for r in records for t in r.all_traces)

    domain_total = Counter(r.task.domain for r in records)
    domain_pass = Counter(r.task.domain for r in records if r.critic.passed)
    by_domain = [
        {
            "domain": d,
            "total": domain_total[d],
            "passed": domain_pass[d],
            "pass_rate": round(100 * domain_pass[d] / domain_total[d], 2),
        }
        for d in sorted(domain_total)
    ]

    tag_total = Counter()
    tag_pass = Counter()
    for r in records:
        for tag in r.task.tags:
            tag_total[tag] += 1
            if r.critic.passed:
                tag_pass[tag] += 1
    by_tag = [
        {
            "tag": tag,
            "total": tag_total[tag],
            "passed": tag_pass[tag],
            "pass_rate": round(100 * tag_pass[tag] / tag_total[tag], 2),
        }
        for tag in sorted(tag_total)
    ]

    template = Template(REPORT_TEMPLATE)
    return template.render(
        total=total,
        passed=passed,
        failed=failed,
        pass_rate=pass_rate,
        avg_score=avg_score,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=prompt_tokens + completion_tokens,
        by_domain=by_domain,
        by_tag=by_tag,
        failed_cases=[r for r in records if not r.critic.passed][:20],
    )


def write_report(records: Iterable[RunRecord], output_path: str | Path) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(make_report(records), encoding="utf-8")
