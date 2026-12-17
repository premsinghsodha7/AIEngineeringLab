# PromptGauge

**A local-first LLM evaluation workbench for prompt iteration.** Compare baseline and candidate prompts against the same golden dataset, inspect every case, and surface regressions before release.

PromptGauge is a Python and browser project in the portfolio, complementing the Android and Kotlin Multiplatform apps with applied LLM tooling. It runs with the Python standard library and includes an offline simulator, so the first evaluation needs no account, API key, package install, or network call.

## What it does

- Runs repeatable example-based evaluations with exact-match, required-phrase, and JSON-validity checks.
- Runs the baseline and candidate prompt against identical examples and marks newly failing cases as regressions.
- Shows aggregate pass rate, average latency, and per-case outputs and failures.
- Includes an editable sample customer-support golden set.
- Can call an OpenAI-compatible `/chat/completions` endpoint when configured.
- Keeps the API key in the server process environment; the browser never stores or displays it.
- Runs on loopback by default and does not persist prompts, outputs, or evaluation history.

## Run locally

Requires Python 3.10 or later. No third-party packages are needed.

```bash
cd PromptGauge
python3 -m promptgauge
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765). Stop the server with `Ctrl+C`.

To use an OpenAI-compatible service, set the endpoint and model in the UI. Set the optional key in the environment before starting the server:

```bash
export OPENAI_COMPATIBLE_API_KEY="your-key"
python3 -m promptgauge
```

The server sends only the current prompt and selected evaluation inputs to the configured endpoint. Check the provider's retention and privacy terms before sending real or sensitive data. Do not expose this development server on a public interface.

## Architecture

```text
Browser UI ── JSON ──> Python HTTP API ──> evaluator
                             │                  ├── Demo provider (offline)
                             │                  └── OpenAI-compatible endpoint
                             └── Golden dataset (local JSON)
```

- `promptgauge/evaluator.py` runs a provider call and computes transparent deterministic checks.
- `promptgauge/server.py` serves the static UI and validates evaluation requests.
- `data/support_eval.json` is the editable sample dataset.
- `promptgauge/static/` contains the responsive browser interface.

## Evaluation semantics and limits

These are regression checks, not a universal measure of model quality. Exact match is intentionally strict; phrase matching is lexical; JSON validity checks syntax only. A pass does not establish factual correctness, safety, fairness, or production readiness. Human review and task-specific evaluation remain necessary. The built-in simulator is predictable scaffolding, not a language model.

The application currently evaluates one prompt at a time. It does not yet store named prompt versions, calculate embedding similarity, estimate token cost, provide team access, or retain historical runs. Provider latency is observed wall-clock request time and can vary.

## Privacy and security

- Local mode binds to `127.0.0.1` and uses only bundled sample text.
- No database, analytics, cookies, or third-party browser scripts are required for function.
- Provider credentials are read from `OPENAI_COMPATIBLE_API_KEY` by the server and never returned to the UI.
- The app intentionally avoids persisting user prompts and provider responses.
- Treat a configured third-party endpoint as a data recipient; do not use confidential examples without approval.

## Source

Python standard library only. No external service is used in demo mode.
