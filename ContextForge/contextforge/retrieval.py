from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN.findall(text.lower())


@dataclass(frozen=True)
class Chunk:
    source: str
    text: str
    terms: tuple[str, ...]


def load_corpus(folder: Path, max_chars: int = 700) -> list[Chunk]:
    chunks = []
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        for index, paragraph in enumerate(paragraphs, start=1):
            # Keep source chunks readable and citation labels stable.
            for part, start in enumerate(range(0, len(paragraph), max_chars), start=1):
                body = paragraph[start:start + max_chars]
                chunks.append(Chunk(f"{path.stem}#p{index}.{part}", body, tuple(tokenize(body))))
    return chunks


class BM25:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.avg_len = sum(len(c.terms) for c in chunks) / max(1, len(chunks))
        self.df: dict[str, int] = {}
        for chunk in chunks:
            for term in set(chunk.terms):
                self.df[term] = self.df.get(term, 0) + 1

    def search(self, query: str, limit: int = 5) -> list[tuple[Chunk, float]]:
        terms = tokenize(query)
        ranked = []
        n = len(self.chunks)
        for chunk in self.chunks:
            length = len(chunk.terms)
            score = 0.0
            for term in terms:
                frequency = chunk.terms.count(term)
                if not frequency:
                    continue
                df = self.df.get(term, 0)
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                denominator = frequency + self.k1 * (1 - self.b + self.b * length / max(1, self.avg_len))
                score += idf * frequency * (self.k1 + 1) / denominator
            if score > 0:
                ranked.append((chunk, score))
        return sorted(ranked, key=lambda pair: (-pair[1], pair[0].source))[:limit]


def evaluate(retriever: BM25, cases: list[dict], k: int = 5) -> dict:
    rows = []
    reciprocal_ranks = []
    hits = 0
    for case in cases:
        results = retriever.search(case["query"], k)
        sources = [chunk.source.split("#", 1)[0] for chunk, _ in results]
        relevant = set(case["relevant_sources"])
        rank = next((i for i, source in enumerate(sources, start=1) if source in relevant), None)
        hits += rank is not None
        reciprocal_ranks.append(1 / rank if rank else 0)
        rows.append({"query": case["query"], "relevant": sorted(relevant), "ranked": [{"source": c.source, "score": round(score, 3), "text": c.text} for c, score in results], "first_relevant_rank": rank})
    total = len(cases)
    return {"cases": total, "recall_at_k": round(hits / total, 3) if total else 0, "mrr": round(sum(reciprocal_ranks) / total, 3) if total else 0, "k": k, "results": rows}
