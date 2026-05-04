"""JSON schema contract test for tool calls.

Catches malformed tool-call arguments — the failure mode behind the
Bedrock Claude / Hermes / oh-my-openagent infinite-retry loops where
the agent emits invalid JSON, the harness retries, and the loop never
exits because the agent never sees what it got wrong.

Time to wire: ~10 minutes.
"""
import json
from pathlib import Path

import pytest
from jsonschema import ValidationError, validate

EVAL_DATA = Path(__file__).resolve().parents[2] / ".eval-data"

TOOL_SCHEMAS = {
    "shell": {
        "type": "object",
        "required": ["command"],
        "properties": {
            "command": {"type": "string", "minLength": 1},
            "timeout": {"type": "number", "minimum": 0},
        },
        "additionalProperties": False,
    },
    "read_file": {
        "type": "object",
        "required": ["path"],
        "properties": {"path": {"type": "string", "minLength": 1}},
        "additionalProperties": False,
    },
    "write_file": {
        "type": "object",
        "required": ["path", "content"],
        "properties": {
            "path": {"type": "string", "minLength": 1},
            "content": {"type": "string"},
        },
        "additionalProperties": False,
    },
}


def _load_tool_calls():
    path = EVAL_DATA / "tool_calls.jsonl"
    if not path.exists():
        return []
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def test_tool_calls_match_schema():
    calls = _load_tool_calls()
    if not calls:
        pytest.skip(".eval-data/tool_calls.jsonl is empty")
    failures = []
    for i, call in enumerate(calls):
        name = call.get("name")
        if name not in TOOL_SCHEMAS:
            continue
        try:
            validate(instance=call.get("arguments", {}), schema=TOOL_SCHEMAS[name])
        except ValidationError as e:
            failures.append((i, name, e.message))
    assert not failures, (
        "Malformed tool-call arguments:\n"
        + "\n".join(f"  call#{i} tool={n}: {m}" for i, n, m in failures)
    )
