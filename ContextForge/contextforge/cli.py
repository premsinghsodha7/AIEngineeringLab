from __future__ import annotations

import argparse
import json
from pathlib import Path

from .retrieval import BM25, evaluate, load_corpus


def main():
    parser = argparse.ArgumentParser(description="Evaluate transparent local retrieval over Markdown documents.")
    parser.add_argument("--corpus", type=Path, default=Path("data/docs"))
    parser.add_argument("--dataset", type=Path, default=Path("data/queries.json"))
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--query", help="Run one retrieval query instead of the evaluation dataset.")
    args = parser.parse_args()
    chunks = load_corpus(args.corpus)
    if not chunks:
        parser.error(f"No Markdown chunks found in {args.corpus}")
    retriever = BM25(chunks)
    if args.query:
        print(json.dumps([{"source": c.source, "score": round(score, 3), "text": c.text} for c, score in retriever.search(args.query, args.top_k)], indent=2))
    else:
        data = json.loads(args.dataset.read_text(encoding="utf-8"))
        print(json.dumps(evaluate(retriever, data["cases"], args.top_k), indent=2))
