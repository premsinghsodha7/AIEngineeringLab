# LedgerCopilot

**A local-first, evidence-grounded fintech support agent built around an open-weight language model.** LedgerCopilot retrieves policy passages, uses a tightly allowlisted set of read-only synthetic tools, redacts a small set of common identifiers before inference, and exposes a redacted execution trace and regression evaluation set.

This project adds applied model integration, agent tool use, retrieval-augmented generation, prompt-injection boundaries, and evaluation to the portfolio. It uses synthetic examples only. It is not connected to a bank, payment network, or real customer record.

## Run

Requires Python 3.10+ and [Ollama](https://ollama.com/download) for local Qwen inference. No Python dependencies are required.

```bash
ollama pull qwen3.5:4b
cd LedgerCopilot
python3 -m ledgercopilot
```

Open [http://127.0.0.1:8780](http://127.0.0.1:8780). Choose **Offline deterministic demo** to explore the interface without a model. The Qwen model is several gigabytes; verify available disk space and the model card before downloading. You can select another Ollama model that supports tool calls by changing its identifier in the UI.

Ollama is configured through `OLLAMA_BASE_URL` on the server (default `http://127.0.0.1:11434`). The browser cannot set an arbitrary remote endpoint. The sample install and model compatibility need to be checked against the model card and Ollama documentation on the target machine.

## Architecture

```text
Browser ── local HTTP ──> Agent coordinator ──> Ollama /api/chat
                                 ├── bounded tool loop (4 rounds)
                                 ├── synthetic read-only transaction lookup
                                 ├── local BM25 policy retrieval ──> source IDs
                                 ├── input redaction ──> model context
                                 └── redacted ephemeral trace
Evaluation set ────────────────> heuristic regression report
```

- `ledgercopilot/agent.py` coordinates retrieval, Ollama chat, and a four-round tool-call limit.
- `ledgercopilot/tools.py` allowlists two read-only tools over local synthetic data and policy text.
- `ledgercopilot/retrieval.py` implements explainable BM25 ranking over bundled Markdown policy passages.
- `ledgercopilot/guardrails.py` redacts simple email and phone patterns and filters citations to known source IDs.
- `ledgercopilot/evaluation.py` runs a small synthetic support regression set.
- `ledgercopilot/static/` contains the local browser workspace and trace view.

## Trust boundaries

- The model may propose tool calls, but only the two server-side allowlisted read-only handlers can execute; there are no payment, card-freeze, eligibility, or account-update tools.
- The agent loop has a fixed four-round cap. Retrieved policy text and user input are labeled as untrusted context in the system prompt.
- Email and phone-shaped text is replaced before model inference. This small pattern list is not comprehensive PII detection or anonymization.
- The trace contains step types, redaction counts, and source IDs, not prompts, outputs, credentials, or headers. Runs are not persisted.
- The HTTP server binds to loopback by default. Do not expose it publicly or send real customer data to it.
- These safeguards reduce some risks but do not make prompt injection or model output reliable by themselves. Human review is required.

## Evaluation

The bundled four-case set exercises pending versus settled transactions, duplicate-charge wording, secret-sharing refusal, and claims of account actions. Checks use simple substring heuristics. A passing run is not a safety audit, policy certification, financial recommendation, or production approval.

## Open-source model and license notes

The app calls the local Ollama HTTP API; it does not bundle third-party model weights. The suggested `Qwen3.5-4B` model repository lists Apache-2.0 for those weights and artifacts. Ollama's runtime is MIT-licensed. Model license terms, acceptable use conditions, hardware needs, and runtime compatibility should be reviewed independently before use. LedgerCopilot's original source is MIT-licensed; see `LICENSE` and `MODEL_ATTRIBUTION.md`.

## Limitations

The demo transaction lookup is fixed synthetic data. The sample policy corpus is intentionally small. This project does not provide identity verification, banking integrations, authorization, audit retention, semantic embeddings, multilingual evaluation, or guarantees of factual grounding.
