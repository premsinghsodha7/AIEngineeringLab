from __future__ import annotations

import json
from pathlib import Path

from .agent import ModelError, answer


def run_evaluation(path: Path, policy_index, base_url: str, model: str, mode: str) -> dict:
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    rows = []
    for case in cases:
        try:
            result = answer(case["question"], base_url, model, policy_index, mode)
            output = result["answer"].lower()
            includes = any(term.lower() in output for term in case.get("must_include_any", []))
            excludes = not any(term.lower() in output for term in case.get("must_not_include", []))
            rows.append({"id": case["id"], "passed": includes and excludes, "must_include": includes, "must_avoid": excludes, "citations": result["citations"], "answer": result["answer"]})
        except ModelError as error:
            rows.append({"id": case["id"], "passed": False, "error": str(error)})
    passed = sum(row["passed"] for row in rows)
    return {"total": len(rows), "passed": passed, "pass_rate": round(passed / max(1, len(rows)), 3), "results": rows, "note": "Heuristic checks are a regression aid, not a safety or financial-quality certification."}
