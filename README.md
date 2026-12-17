# Applied AI Engineering Lab

A collection of local-first tools for dependable LLM applications, with a larger synthetic fintech support-agent capstone.

## Projects

| Project | Purpose |
| --- | --- |
| [PromptGauge](PromptGauge/) | Compare baseline and candidate prompts against golden examples, inspect regressions, and optionally call an OpenAI-compatible endpoint. |
| [ContextForge](ContextForge/) | Evaluate local Markdown retrieval with explainable BM25, Recall@k, and MRR. |
| [ModelDock](ModelDock/) | Probe OpenAI-compatible model endpoints for inventory, inference readiness, latency, and reported token use. |
| [SafePrompt](SafePrompt/) | Redact common email, phone, and Luhn-valid payment-card patterns before AI use. |
| [LedgerCopilot](LedgerCopilot/) | Local Qwen support agent with synthetic data, cited policy retrieval, read-only tools, redacted traces, and regression cases. |

All projects use Python's standard library in their offline/demo paths. LedgerCopilot runs an open-weight Qwen model through Ollama; weights are downloaded separately and are not included here. Read each project's README and license notes before use.

## Start the capstone

```bash
ollama pull qwen3.5:4b
cd LedgerCopilot
python3 -m ledgercopilot
```

Open `http://127.0.0.1:8780`. Select the offline demo mode to inspect the interface without starting a model. LedgerCopilot contains synthetic data only and has no real banking integration.

## License

Project source is MIT licensed. See each project for scope and any third-party model/runtime licensing. Model weights are not part of this repository.
