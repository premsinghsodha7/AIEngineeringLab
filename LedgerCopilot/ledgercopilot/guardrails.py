from __future__ import annotations

import re

# Lightweight demonstration patterns, not comprehensive PII detection.
PATTERNS = (
    re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    re.compile(r"(?<!\w)\+?\d[\d ()-]{7,}\d(?!\w)"),
)


def redact(text: str) -> tuple[str, int]:
    count = 0
    for index, pattern in enumerate(PATTERNS):
        text, replaced = pattern.subn("[CUSTOMER_DETAIL_REDACTED]", text)
        count += replaced
    return text, count


def safe_citations(ids: list[str], known: set[str]) -> list[str]:
    return list(dict.fromkeys(item for item in ids if item in known))
