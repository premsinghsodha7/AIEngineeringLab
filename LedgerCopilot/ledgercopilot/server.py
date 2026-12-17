from __future__ import annotations

import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .agent import ModelError, answer
from .evaluation import run_evaluation
from .retrieval import PolicyIndex

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
DATASET = ROOT / "data" / "evaluation.json"
POLICY = PolicyIndex(Path(__file__).resolve().parent / "knowledge")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def log_message(self, fmt, *args):
        # Never log request bodies, prompts, response text, or headers.
        print(f"[{self.log_date_time_string()}] {self.command} {self.path.split('?')[0]}")

    def json_response(self, code: int, data: dict):
        payload = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def get_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > 64_000:
            raise ValueError("Request exceeds the 64 KB limit.")
        return json.loads(self.rfile.read(length))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            self.json_response(200, {"status": "ok", "version": "1.0.0", "policy_passages": len(POLICY.passages)})
            return
        if path == "/api/evaluation-set":
            self.json_response(200, json.loads(DATASET.read_text()))
            return
        if path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path not in {"/api/chat", "/api/evaluate"}:
            self.json_response(404, {"error": "Not found"})
            return
        try:
            body = self.get_body()
            mode = "demo" if body.get("mode") == "demo" else "ollama"
            # Endpoint is server-configured to avoid browser-controlled outbound requests.
            base = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
            model = str(body.get("model", "qwen3.5:4b"))[:100]
            if urlparse(self.path).path == "/api/chat":
                question = str(body.get("question", ""))[:8_000]
                if not question.strip():
                    self.json_response(400, {"error": "Question is required."})
                    return
                self.json_response(200, answer(question, base, model, POLICY, mode))
            else:
                self.json_response(200, run_evaluation(DATASET, POLICY, base, model, mode))
        except (ValueError, TypeError, json.JSONDecodeError) as error:
            self.json_response(400, {"error": str(error)})
        except ModelError as error:
            self.json_response(502, {"error": str(error)})


def main():
    host = os.environ.get("LEDGERCOPILOT_HOST", "127.0.0.1")
    port = int(os.environ.get("LEDGERCOPILOT_PORT", "8780"))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"LedgerCopilot ready at http://{host}:{port}; synthetic data only. Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping LedgerCopilot")
    finally:
        server.server_close()
