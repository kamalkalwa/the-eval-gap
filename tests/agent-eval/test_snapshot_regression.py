"""Snapshot regression test.

Catches silent drift after model updates. The Anthropic postmortem of
April 23, 2026 documented that an internal serving change degraded
Claude Code output quality without any version bump. Pinned snapshots
are the only mechanism that detects this kind of invisible change.

Time to wire: ~20 minutes.
"""
import json
from pathlib import Path

import pytest

EVAL_DATA = Path(__file__).resolve().parents[2] / ".eval-data"
GOLDEN_DIR = EVAL_DATA / "golden"


def _load_goldens():
    if not GOLDEN_DIR.exists():
        return []
    return list(GOLDEN_DIR.glob("*.json"))


def _run_agent(prompt, repo_state):
    """Replace this with your harness's run-the-agent function.

    For sample data we read a fixture; in production this should call
    the same code path the agent runs in CI.
    """
    fixture = EVAL_DATA / "agent_replay.json"
    if fixture.exists():
        with fixture.open() as f:
            replay = json.load(f)
        return replay.get(prompt)
    return None


@pytest.mark.parametrize("golden_path", _load_goldens())
def test_snapshot_matches_golden(golden_path):
    with golden_path.open() as f:
        case = json.load(f)
    actual = _run_agent(case["prompt"], case.get("repo_state"))
    if actual is None:
        pytest.skip("Wire _run_agent() to your harness — see docstring")
    expected = case["golden_output"]
    assert actual.strip() == expected.strip(), (
        f"Snapshot drift in {golden_path.name}\n"
        f"--- expected ---\n{expected}\n--- actual ---\n{actual}"
    )
