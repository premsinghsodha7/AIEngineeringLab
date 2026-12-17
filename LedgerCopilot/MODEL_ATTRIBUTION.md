# Model and runtime attribution

- **Suggested model:** [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B). The Hugging Face repository lists the model artifacts under Apache License 2.0. LedgerCopilot does not package or redistribute its weights.
- **Local runtime:** [Ollama](https://github.com/ollama/ollama), MIT License. LedgerCopilot integrates with Ollama's documented HTTP API and does not copy Ollama source files.
- **Model delivery:** `ollama pull qwen3.5:4b` retrieves model data from Ollama's registry. Review the model card, applicable license, acceptable-use terms, and model/runtime requirements before downloading or deploying it.
- **Application:** Original LedgerCopilot code is licensed under MIT; see `LICENSE`.
