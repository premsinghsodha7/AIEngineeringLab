from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.request


def request_json(url: str, key: str | None):
    headers = {"Accept": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.loads(response.read()), response.status


def chat(base: str, model: str, prompt: str, key: str | None):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0}).encode()
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=body, headers=headers)
    started = time.perf_counter()
    with urllib.request.urlopen(req, timeout=60) as response:
        data = json.loads(response.read())
        status = response.status
    return data, status, round((time.perf_counter() - started) * 1000, 1)


def main():
    parser = argparse.ArgumentParser(description="Probe an OpenAI-compatible model endpoint.")
    parser.add_argument("--base-url", required=True, help="Base URL, e.g. http://localhost:11434/v1")
    parser.add_argument("--model", required=True, help="Exact model identifier exposed by the endpoint")
    parser.add_argument("--prompt", default="Reply with exactly: ready", help="Small health-check prompt")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")
    key = os.environ.get("OPENAI_COMPATIBLE_API_KEY")
    report = {"endpoint": base, "model_requested": args.model, "credential_present": bool(key)}
    try:
        models, code = request_json(base + "/models", key)
        names = [str(row.get("id")) for row in models.get("data", []) if isinstance(row, dict)]
        report["model_list_http"] = code
        report["available_models"] = names
        report["model_list_contains_requested"] = args.model in names
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        report["model_list_error"] = str(error)
    try:
        data, code, latency = chat(base, args.model, args.prompt, key)
        report["inference_http"] = code
        report["latency_ms"] = latency
        report["response"] = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = data.get("usage", {})
        report["usage"] = {key: usage[key] for key in ("prompt_tokens", "completion_tokens", "total_tokens") if key in usage}
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as error:
        report["inference_error"] = str(error)
    report["ready"] = "inference_http" in report and "inference_error" not in report
    print(json.dumps(report, indent=2, ensure_ascii=False))
