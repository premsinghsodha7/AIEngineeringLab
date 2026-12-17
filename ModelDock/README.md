# ModelDock

**A command-line readiness and latency probe for OpenAI-compatible inference servers.** Check a model inventory, issue a controlled chat-completion request, and inspect HTTP status, observed latency, response text, and provider-reported token usage.

## Run

Requires Python 3.10+. No third-party packages.

```bash
cd ModelDock
python3 -m modeldock --base-url http://localhost:11434/v1 --model llama3.2
```

For a hosted endpoint, export `OPENAI_COMPATIBLE_API_KEY` in the environment before running. The key is sent only to the endpoint provided with `--base-url` and is never printed. Use endpoints you trust and avoid including sensitive content in `--prompt`.

## What the report means

- `model_list_contains_requested` is an inventory hint; some providers hide or alias model IDs.
- `latency_ms` measures one request from this client, not throughput or service-level latency.
- `usage` is included only when the provider reports it.
- `ready` means the one chat request returned successfully; it does not certify model quality, safety, capacity, or production readiness.
