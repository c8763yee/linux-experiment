#!/usr/bin/env python3
"""Serve docs/site/ over localhost and provide safe read-only /view?path=... rendering."""
from __future__ import annotations

import argparse
import html
import http.server
import socketserver
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse
import markdown

ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "docs" / "site"
ALLOWED_ROOTS = (
    Path("/home/c8763yee/dynamic-reclaim").resolve(),
    Path("/home/c8763yee/graduate-project").resolve(),
)


def is_allowed(path: Path) -> bool:
    try:
        resolved = path.resolve(strict=True)
    except OSError:
        return False
    return any(resolved == root or root in resolved.parents for root in ALLOWED_ROOTS)


def render_viewer_page(title: str, body_html: str) -> bytes:
    doc = f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%233b5bdb'/%3E%3Ctext x='16' y='21' text-anchor='middle' font-size='15' font-family='monospace' fill='white'%3EM%3C/text%3E%3C/svg%3E">
  <title>{html.escape(title)}</title>
  <style>
    body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Noto Sans TC", sans-serif; background: #f6f8fb; color: #1b2230; line-height: 1.7; }}
    header {{ background: #fff; border-bottom: 1px solid #dfe4ec; padding: 0.75rem 1.25rem; display: flex; justify-content: space-between; align-items: center; gap: 1rem; }}
    header code {{ font-size: 0.85rem; color: #596579; word-break: break-all; }}
    main {{ max-width: 960px; margin: 1.2rem auto; background: #fff; border: 1px solid #dfe4ec; border-radius: 12px; padding: 1.4rem 1.6rem; }}
    pre {{ background: #eef2f7; padding: 0.9rem 1rem; border-radius: 8px; overflow-x: auto; font-size: 0.85rem; line-height: 1.5; }}
    code {{ font-family: ui-monospace, Menlo, Consolas, monospace; background: #eef2f7; padding: 0.1em 0.35em; border-radius: 4px; }}
    pre code {{ background: transparent; padding: 0; }}
    table {{ width: 100%; border-collapse: collapse; margin: 0.8rem 0; font-size: 0.88rem; }}
    th, td {{ border: 1px solid #dfe4ec; padding: 0.5rem 0.7rem; text-align: left; }}
    th {{ background: #f1f4f9; }}
    a {{ color: #3b5bdb; }}
  </style>
</head>
<body>
  <header>
    <code>{html.escape(title)}</code>
    <a href="/">← 返回文件主頁</a>
  </header>
  <main>{body_html}</main>
</body>
</html>"""
    return doc.encode("utf-8")


class DocsHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE_DIR), **kwargs)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/view":
            self.handle_view(parsed)
            return
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        super().do_GET()

    def handle_view(self, parsed) -> None:
        raw_paths = parse_qs(parsed.query).get("path", [])
        if not raw_paths:
            self.send_error(400, "Missing path parameter")
            return
        req_path = Path(raw_paths[0])
        if not req_path.is_absolute() or not any(
            req_path.resolve() == r or r in req_path.resolve().parents for r in ALLOWED_ROOTS
        ):
            self.send_error(403, "Path outside allowed read-only project roots")
            return
        if not req_path.exists():
            self.send_error(404, "File not found")
            return
        resolved = req_path.resolve()
        if resolved.is_dir():
            items = []
            for child in sorted(resolved.iterdir(), key=lambda p: (not p.is_dir(), p.name)):
                suffix = "/" if child.is_dir() else ""
                items.append(f'<li><a href="/view?path={quote(str(child), safe="/")}">{html.escape(child.name + suffix)}</a></li>')
            payload = render_viewer_page(str(resolved), f"<h2>目錄內容</h2><ul>{''.join(items)}</ul>")
            self.send_bytes(200, "text/html; charset=utf-8", payload)
            return
        if resolved.suffix.lower() == ".md":
            text = resolved.read_text(encoding="utf-8", errors="replace")
            body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
            payload = render_viewer_page(str(resolved), body)
            self.send_bytes(200, "text/html; charset=utf-8", payload)
            return
        text = resolved.read_text(encoding="utf-8", errors="replace")
        if len(text) > 512_000:
            text = text[:512_000] + "\n... [truncated after 512 KB]\n"
        payload = render_viewer_page(str(resolved), f"<pre><code>{html.escape(text)}</code></pre>")
        self.send_bytes(200, "text/html; charset=utf-8", payload)

    def send_bytes(self, code: int, content_type: str, data: bytes) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class ReusableTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    args = p.parse_args()
    with ReusableTCPServer((args.host, args.port), DocsHandler) as httpd:
        print(f"Serving {SITE_DIR} and /view at http://{args.host}:{args.port}/", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
