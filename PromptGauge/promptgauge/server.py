from __future__ import annotations

import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .evaluator import evaluate

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "data" / "support_eval.json"
STATIC = Path(__file__).resolve().parent / "static"
DEFAULT_PROMPT = "You are a helpful support assistant. Summarize the next action clearly. Return only the result."


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}")

    def _json(self, status: int, value):
        encoded = json.dumps(value, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/dataset":
            self._json(200, json.loads(DATASET.read_text()))
            return
        if path == "/api/health":
            self._json(200, {"status": "ok", "version": "1.0.0"})
            return
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path != "/api/evaluate":
            self._json(404, {"error": "Not found"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size > 1_000_000:
                self._json(413, {"error": "Request is too large."})
                return
            body = json.loads(self.rfile.read(size))
            prompt = str(body.get("prompt", ""))[:20_000]
            cases = body.get("cases", [])
            if not prompt.strip() or not isinstance(cases, list) or not 1 <= len(cases) <= 100:
                self._json(400, {"error": "Provide a prompt and between 1 and 100 cases."})
                return
            provider = body.get("provider", "demo")
            config = {"provider": provider, "base_url": str(body.get("base_url", ""))[:500], "model": str(body.get("model", ""))[:200]}
            self._json(200, evaluate(prompt, cases, config))
        except (ValueError, TypeError) as error:
            self._json(400, {"error": f"Invalid evaluation request: {error}"})


def main():
    host = os.environ.get("PROMPTGAUGE_HOST", "127.0.0.1")
    port = int(os.environ.get("PROMPTGAUGE_PORT", "8765"))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"PromptGauge running at http://{host}:{port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PromptGauge")
    finally:
        server.server_close()
