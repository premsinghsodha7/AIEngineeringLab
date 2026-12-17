"""Prompt execution and transparent, deterministic evaluation metrics."""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from typing import Any


class ProviderError(RuntimeError):
    pass


def _simulated_reply(prompt: str, case: dict[str, Any]) -> str:
    """Small fixture provider for a useful demo without network access or keys."""
    text = str(case.get("input", ""))
    lowered = text.lower()
    if "summar" in prompt.lower() or "summar" in lowered:
        result = "Refund the duplicate charge and notify the customer."
    elif "sentiment" in prompt.lower() or "sentiment" in lowered:
        result = "negative" if any(w in lowered for w in ("angry", "late", "wrong", "failed", "charged")) else "positive"
    elif "json" in prompt.lower() or case.get("format") == "json":
        result = json.dumps({"intent": "billing_support", "priority": "high" if "charged" in lowered else "normal"})
    else:
        result = "I can help with that request."
    # Deliberately weak prompt variants can be tested by editing the prompt.
    if "return only the word: broken" in prompt.lower():
        result = "broken"
    return result


def generate(prompt: str, case: dict[str, Any], config: dict[str, Any]) -> tuple[str, float]:
    started = time.perf_counter()
    provider = config.get("provider", "demo")
    if provider == "demo":
        output = _simulated_reply(prompt, case)
    elif provider == "openai-compatible":
        base = str(config.get("base_url", "")).rstrip("/")
        model = str(config.get("model", ""))
        if not base or not model:
            raise ProviderError("Base URL and model are required for the OpenAI-compatible provider.")
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": str(case.get("input", ""))},
        ]
        payload = json.dumps({"model": model, "messages": messages, "temperature": 0}).encode()
        headers = {"Content-Type": "application/json"}
        api_key = os.environ.get("OPENAI_COMPATIBLE_API_KEY")
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        request = urllib.request.Request(base + "/chat/completions", data=payload, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                data = json.loads(response.read())
            output = data["choices"][0]["message"]["content"]
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as error:
            raise ProviderError(f"Provider request failed: {error}") from error
    else:
        raise ProviderError(f"Unknown provider: {provider}")
    return str(output), round((time.perf_counter() - started) * 1000, 2)


def score(output: str, case: dict[str, Any]) -> dict[str, Any]:
    expected = str(case.get("expected", ""))
    normalized = re.sub(r"\s+", " ", output.strip().lower())
    wanted = re.sub(r"\s+", " ", expected.strip().lower())
    checks = case.get("checks", {})
    exact = normalized == wanted if expected else None
    contains = all(str(term).lower() in normalized for term in checks.get("contains", []))
    json_valid = True
    if checks.get("valid_json"):
        try:
            json.loads(output)
        except json.JSONDecodeError:
            json_valid = False
    passed = (exact is not False) and contains and json_valid
    return {"passed": passed, "exact_match": exact, "contains": contains, "valid_json": json_valid}


def run_case(prompt: str, case: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    try:
        output, latency = generate(prompt, case, config)
        metrics = score(output, case)
        return {"id": case["id"], "name": case["name"], "input": case["input"], "expected": case.get("expected", ""), "output": output, "latency_ms": latency, "metrics": metrics, "error": None}
    except ProviderError as error:
        return {"id": case["id"], "name": case["name"], "input": case["input"], "expected": case.get("expected", ""), "output": "", "latency_ms": None, "metrics": {"passed": False}, "error": str(error)}


def evaluate(prompt: str, cases: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, Any]:
    results = [run_case(prompt, case, config) for case in cases]
    passed = sum(row["metrics"]["passed"] for row in results)
    latencies = [row["latency_ms"] for row in results if row["latency_ms"] is not None]
    return {"total": len(results), "passed": passed, "failed": len(results) - passed, "pass_rate": round(passed / len(results), 3) if results else 0, "avg_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else None, "results": results}
