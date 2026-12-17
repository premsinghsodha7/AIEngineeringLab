from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path


def terms(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


@dataclass(frozen=True)
class Passage:
    id: str
    title: str
    text: str
    words: tuple[str, ...]


class PolicyIndex:
    """Small, explainable BM25 policy index with stable source labels."""

    def __init__(self, folder: Path):
        self.passages: list[Passage] = []
        for path in sorted(folder.glob("*.md")):
            content = path.read_text(encoding="utf-8")
            title = next((line.lstrip("# ") for line in content.splitlines() if line.startswith("# ")), path.stem)
            for index, paragraph in enumerate((p.strip() for p in re.split(r"\n\s*\n", content) if p.strip()), 1):
                if paragraph.startswith("# "):
                    continue
                self.passages.append(Passage(f"{path.stem}-{index}", title, paragraph, tuple(terms(paragraph))))
        self.average = sum(len(p.words) for p in self.passages) / max(1, len(self.passages))
        self.df: dict[str, int] = {}
        for passage in self.passages:
            for word in set(passage.words):
                self.df[word] = self.df.get(word, 0) + 1

    def search(self, query: str, limit: int = 3) -> list[tuple[Passage, float]]:
        query_words = terms(query)
        scored = []
        count = len(self.passages)
        for passage in self.passages:
            length = len(passage.words)
            score = 0.0
            for word in query_words:
                freq = passage.words.count(word)
                if freq:
                    idf = math.log(1 + (count - self.df[word] + 0.5) / (self.df[word] + 0.5))
                    score += idf * freq * 2.5 / (freq + 1.5 * (0.25 + 0.75 * length / max(self.average, 1)))
            if score:
                scored.append((passage, score))
        return sorted(scored, key=lambda row: (-row[1], row[0].id))[:limit]
