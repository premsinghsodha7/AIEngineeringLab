from __future__ import annotations

import re

PATTERNS = [
    ("EMAIL", re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)),
    ("CARD", re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")),
    ("PHONE", re.compile(r"(?<!\w)(?:\+?\d[\d ()-]{7,}\d)(?!\w)")),
]


def luhn_valid(value: str) -> bool:
    digits = [int(c) for c in value if c.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    checksum = 0
    parity = len(digits) % 2
    for index, digit in enumerate(digits):
        if index % 2 == parity:
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit
    return checksum % 10 == 0


def inspect_and_redact(text: str) -> dict:
    spans: list[tuple[int, int, str]] = []
    for kind, pattern in PATTERNS:
        for match in pattern.finditer(text):
            if kind == "CARD" and not luhn_valid(match.group()):
                continue
            if kind == "PHONE":
                digits = sum(ch.isdigit() for ch in match.group())
                if digits < 9 or digits > 15:
                    continue
            spans.append((match.start(), match.end(), kind))
    # Prefer the longest match when recognizers overlap, then redact right-to-left.
    selected = []
    for start, end, kind in sorted(spans, key=lambda row: (row[0], -(row[1] - row[0]))):
        if selected and start < selected[-1][1]:
            continue
        selected.append((start, end, kind))
    redacted = text
    counts: dict[str, int] = {}
    for start, end, kind in reversed(selected):
        counts[kind] = counts.get(kind, 0) + 1
        redacted = redacted[:start] + f"[{kind}_REDACTED]" + redacted[end:]
    return {"text": redacted, "findings": len(selected), "types": dict(sorted(counts.items()))}
