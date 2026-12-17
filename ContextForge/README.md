# ContextForge

**A transparent RAG retrieval evaluation lab.** Index Markdown knowledge locally, inspect sparse BM25 retrieval with source citations, and measure retrieval Recall@k and Mean Reciprocal Rank against a labeled query set.

## Run

Requires Python 3.10+. No dependencies, network, credentials, vector database, or model are needed.

```bash
cd ContextForge
python3 -m contextforge
```

The sample run prints per-query ranked chunks and aggregate metrics. To inspect one query, use `python3 -m contextforge --query "international transfer arrival estimate"`. Set `--corpus` or `--dataset` to work with your own Markdown docs and relevant source labels.

## Design

- Paragraph-based chunking with deterministic source identifiers.
- Standard BM25 term ranking with configurable `--top-k`.
- Recall@k and MRR computed against explicit relevant-document labels.
- Transparent output includes ranked chunk text and score for manual relevance review.
- Corpus and query data remain local.

## Scope

This project measures retrieval quality only. It does not generate answers, embed documents, call an LLM, establish factual grounding, or validate citations in generated text. BM25 is a lexical baseline; production retrieval may require hybrid or semantic search and a broader, representative evaluation set. The sample corpus is fictional and contains no customer data.
