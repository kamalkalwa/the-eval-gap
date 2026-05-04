"""Cost / latency budget test.

Catches retry storms and runaway token loops. When an agent gets stuck
in a self-correction loop or a tool-call retry cycle, the symptom is
not a wrong answer — it's a $40 invoice. This test fails the run
before the invoice arrives.

Time to wire: ~10 minutes.
"""
import json
from pathlib import Path

import pytest

EVAL_DATA = Path(__file__).resolve().parents[2] / ".eval-data"

MAX_TOKENS_PER_TASK = 50_000
MAX_LATENCY_MS = 120_000
MAX_RETRIES = 3


def _load_runs():
    path = EVAL_DATA / "runs.jsonl"
    if not path.exists():
        return []
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def test_no_run_exceeds_budget():
    runs = _load_runs()
    if not runs:
        pytest.skip(".eval-data/runs.jsonl is empty")
    failures = []
    for run in runs:
        task = run.get("task_id")
        tokens = run.get("total_tokens", 0)
        latency = run.get("latency_ms", 0)
        retries = run.get("retry_count", 0)
        if tokens > MAX_TOKENS_PER_TASK:
            failures.append(f"  task={task} tokens={tokens} > {MAX_TOKENS_PER_TASK}")
        if latency > MAX_LATENCY_MS:
            failures.append(f"  task={task} latency_ms={latency} > {MAX_LATENCY_MS}")
        if retries > MAX_RETRIES:
            failures.append(f"  task={task} retries={retries} > {MAX_RETRIES}")
    assert not failures, "Budget breach:\n" + "\n".join(failures)
