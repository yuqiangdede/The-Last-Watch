"""Local helper server for DSH -> ChatGPT project chapter submissions.

Serves the review prompt template per chapter and records submission evidence.
Binds 127.0.0.1 only; adds CORS/PNA headers so the ChatGPT page can fetch it.
"""
import json
import os
import sys
import threading
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(BASE, "模板-正文审查.md")
LEDGER_JSONL = os.path.join(BASE, "提交台账.jsonl")
LEDGER_MD = os.path.join(BASE, "提交台账.md")
SERVER_LOG = os.path.join(BASE, "server.log")
TZ = timezone(timedelta(hours=8))
LOCK = threading.Lock()


def ts():
    return datetime.now(TZ).isoformat(timespec="seconds")


def log(msg):
    with open(SERVER_LOG, "a", encoding="utf-8") as f:
        f.write(f"{ts()} {msg}\n")


def read_records():
    if not os.path.exists(LEDGER_JSONL):
        return []
    out = []
    with open(LEDGER_JSONL, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


def write_ledger_md(records):
    lines = [
        "# ChatGPT 项目「小说开发」逐章提交台账",
        "",
        f"> 最后更新：{ts()}",
        "",
        "| # | 目标章节 | 提交时间(+08:00) | 对话标题 | 对话链接 | 发送校验 | 备注 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in sorted(records, key=lambda x: x.get("chapter", 0)):
        lines.append(
            "| {i} | 第{c}章 | {t} | {title} | {url} | {verdict} | {note} |".format(
                i=r.get("chapter", ""),
                c=r.get("chapter", ""),
                t=r.get("submitted_at", ""),
                title=(r.get("chat_title") or "").replace("|", "/"),
                url=r.get("chat_url") or "",
                verdict=r.get("verdict", ""),
                note=(r.get("note") or "").replace("|", "/"),
            )
        )
    lines.append("")
    with open(LEDGER_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Cache-Control", "no-store")

    def _send(self, code, body: bytes, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/health":
            self._send(200, b'{"ok":true}')
            return
        if u.path == "/prompt":
            n = int((q.get("n") or ["0"])[0])
            with open(TEMPLATE, "r", encoding="utf-8") as f:
                tpl = f.read()
            text = tpl.replace("{{N}}", str(n))
            log(f"GET /prompt n={n} chars={len(text)}")
            self._send(200, text.encode("utf-8"), "text/plain; charset=utf-8")
            return
        if u.path == "/ledger":
            self._send(200, json.dumps(read_records(), ensure_ascii=False).encode("utf-8"))
            return
        self._send(404, b'{"error":"not found"}')

    def do_POST(self):
        u = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {"error": "bad json"}
        if u.path == "/record":
            with LOCK:
                rec = dict(payload)
                rec.setdefault("submitted_at", ts())
                rec.setdefault("recorded_at", ts())
                with open(LEDGER_JSONL, "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                write_ledger_md(read_records())
                log(f"POST /record chapter={rec.get('chapter')} verdict={rec.get('verdict')}")
            self._send(200, b'{"ok":true}')
            return
        self._send(404, b'{"error":"not found"}')

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    log(f"server start port={port}")
    print(f"listening on http://127.0.0.1:{port}", flush=True)
    srv.serve_forever()
