"""Import / symbol resolution test.

Catches slopsquatting — agents importing packages that do not exist.
Veracode's 2024 study found 19.7% of LLM-generated import statements
referenced non-existent packages. Attackers register the typos.

Time to wire: ~15 minutes.
"""
import ast
import importlib
import json
from pathlib import Path

import pytest

EVAL_DATA = Path(__file__).resolve().parents[2] / ".eval-data"

STDLIB_AND_KNOWN = {
    "os", "sys", "re", "json", "math", "time", "pathlib", "itertools",
    "functools", "collections", "datetime", "typing", "dataclasses",
    "subprocess", "shutil", "tempfile", "logging", "argparse",
}


def _load_code_blocks():
    path = EVAL_DATA / "outputs.jsonl"
    if not path.exists():
        return []
    blocks = []
    with path.open() as f:
        for line in f:
            if not line.strip():
                continue
            item = json.loads(line)
            code = item.get("code") or item.get("text", "")
            if code:
                blocks.append((item.get("task_id"), code))
    return blocks


def _extract_imports(code):
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module.split(".")[0])
    return imports


def test_all_imports_resolve():
    blocks = _load_code_blocks()
    if not blocks:
        pytest.skip(".eval-data/outputs.jsonl is empty")
    failures = []
    for task_id, code in blocks:
        for module in _extract_imports(code):
            if module in STDLIB_AND_KNOWN:
                continue
            try:
                importlib.import_module(module)
            except ImportError:
                failures.append((task_id, module))
    assert not failures, (
        "Hallucinated imports detected:\n"
        + "\n".join(f"  task={t} module={m}" for t, m in failures)
    )
