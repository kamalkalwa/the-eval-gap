# the-eval-gap

The 5 hand-written tests from *The eval gap* — a Product Engineer field guide by Kamal Kalwa.

**[Field guide PDF →](https://productengineer.beehiiv.com/the-eval-gap)**

---

## What this is

Five plain pytest tests that catch the failure modes coding agents produce in production. No framework. No SDK. No vendor lock-in. The longest test takes twenty minutes to wire up. Together they cover:

- Destructive tool calls (the PocketOS pattern)
- Hallucinated package imports (slopsquatting)
- Malformed tool-call arguments (Bedrock Claude / Hermes / oh-my-openagent infinite-retry loops)
- Silent drift after model updates (Anthropic's April 23 Claude Code postmortem)
- Retry storms and runaway token loops

Plus a bonus meta-test that catches the "AI deleted my tests to make CI green" pattern.

The full field guide explains the failure modes behind each test, the public incidents that motivated them, and when to graduate to a framework like Promptfoo, DeepEval, or Braintrust. **[Get the PDF →](https://productengineer.beehiiv.com/the-eval-gap)**

---

## Quick start

```bash
git clone https://github.com/kamalkalwa/the-eval-gap
cd the-eval-gap
pip install -r requirements.txt
pytest tests/agent-eval/
```

The tests skip if `.eval-data/` is empty. Drop your harness's run logs into `.eval-data/` (formats below) and the tests light up.

---

## What you need to wire

The tests read from a `.eval-data/` directory at the project root:

- `.eval-data/outputs.jsonl` — agent text outputs (one JSON per line: `{task_id, text, code}`)
- `.eval-data/tool_calls.jsonl` — agent tool calls (`{name, arguments}`)
- `.eval-data/runs.jsonl` — agent run telemetry (`{task_id, total_tokens, latency_ms, retry_count}`)
- `.eval-data/golden/*.json` — pinned cases for snapshot regression (`{prompt, repo_state, golden_output}`)

If your harness doesn't expose this data, write a one-time logger that captures the last N runs to disk. The logger is the foundation everything else rests on.

Sample data is checked into `.eval-data/` so `pytest` runs successfully on a fresh clone. Replace it with your real run logs.

---

## The 5 tests

| File | Test | Time | Catches |
|---|---|---|---|
| `test_forbidden_substrings.py` | Forbidden-substring boundary | 5 min | Destructive shell calls, secret leaks |
| `test_imports_resolve.py` | Import / symbol resolution | 15 min | Hallucinated packages ("slopsquatting") |
| `test_tool_call_schema.py` | JSON schema contract | 10 min | Malformed tool-call arguments |
| `test_snapshot_regression.py` | Snapshot regression | 20 min | Silent drift after model updates |
| `test_budget.py` | Cost / latency budget | 10 min | Retry storms, runaway loops |
| `test_suite_integrity.py` | Test-suite integrity meta-test (bonus) | 10 min | "AI deleted my tests" pattern |

Total time to ship: 60 minutes for the five, 70 with the bonus. Plus 20 minutes for CI wiring. Ninety minutes total.

---

## What this is NOT

This repo is the *opinionated content layer* for agent evals — the answer to "what should I assert?" rather than "what infrastructure should I run on?"

If you need:
- A managed eval platform with a UI → [Braintrust](https://braintrust.dev)
- LangChain-native tracing → [LangSmith](https://smith.langchain.com)
- Declarative YAML evals + CI → [Promptfoo](https://promptfoo.dev) (acquired by OpenAI March 2026)
- Forty pre-built metrics in pytest → [DeepEval](https://github.com/confident-ai/deepeval)
- Frontier-lab capability benchmarks → [Inspect AI](https://inspect.aisi.org.uk)

The field guide's closing chapter names what each adds beyond these 5 tests. Use this repo as the layer *before* you reach for one of those.

---

## License

MIT. Use the tests in any project, commercial or otherwise. Attribution appreciated but not required.

---

## Contribute

Found a failure mode the 5 tests miss? Open an issue or PR. The tests get sharper through use, and the project's reason to exist is to compound the public eval-discipline corpus, not to be a static artifact.

The companion newsletter goes deeper on each test and adds new patterns weekly: **[productengineer.beehiiv.com](https://productengineer.beehiiv.com)**.
