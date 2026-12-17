from __future__ import annotations

import argparse
import json
import sys

from .redact import inspect_and_redact


def main():
    parser = argparse.ArgumentParser(description="Redact common identifiers from text before sending it to an AI service.")
    parser.add_argument("text", nargs="?", help="Text to inspect; otherwise read stdin.")
    parser.add_argument("--json", action="store_true", help="Emit JSON with sanitized text and finding counts.")
    args = parser.parse_args()
    original = args.text if args.text is not None else sys.stdin.read()
    result = inspect_and_redact(original)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result["text"])
        if result["findings"]:
            summary = ", ".join(f"{count} {kind.lower()}" for kind, count in result["types"].items())
            print(f"\nReview required: {result['findings']} potential identifier(s) found ({summary}).", file=sys.stderr)
        else:
            print("No supported patterns found. Manual review is still required.", file=sys.stderr)
