#!/usr/bin/env python3
"""
WikiBase Phone Server — runs on your Mac, iPhone connects to it.
Calls Claude CLI (your Max subscription). Zero cost.

Usage:
    python3 server.py                    # start on port 8888
    python3 server.py --port 9000        # custom port
    python3 server.py --tunnel           # also starts cloudflare tunnel for remote access
"""

import argparse
import json
import os
import re
import subprocess
import sys
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import base64
import mimetypes
import tempfile

BASE_DIR = Path.home() / "Documents" / "WikiBase"
WIKI_DIR = BASE_DIR / "wiki"
RAW_DIR = BASE_DIR / "raw"

# Create directories
for d in [WIKI_DIR / "sources", WIKI_DIR / "entities", WIKI_DIR / "concepts", WIKI_DIR / "analyses", RAW_DIR]:
    d.mkdir(parents=True, exist_ok=True)


def parse_file(filepath):
    """Extract text from any file type."""
    ext = filepath.suffix.lower()
    try:
        # Plain text types
        if ext in ('.txt', '.md', '.markdown', '.rst', '.csv', '.tsv', '.json', '.xml',
                   '.yaml', '.yml', '.log', '.py', '.js', '.ts', '.html', '.css', '.sh',
                   '.swift', '.java', '.go', '.rs', '.c', '.cpp', '.h', '.rb', '.php',
                   '.sql', '.r', '.m', '.env', '.ini', '.toml', '.cfg'):
            return filepath.read_text(encoding='utf-8', errors='replace')

        # PDF
        if ext == '.pdf':
            try:
                import pymupdf4llm
                return pymupdf4llm.to_markdown(str(filepath))
            except ImportError:
                try:
                    import fitz  # PyMuPDF
                    doc = fitz.open(str(filepath))
                    return "\n\n".join(page.get_text() for page in doc)
                except ImportError:
                    # Fall back to pdftotext CLI
                    result = subprocess.run(['pdftotext', str(filepath), '-'], capture_output=True, text=True, timeout=30)
                    if result.returncode == 0:
                        return result.stdout
                    return f"[PDF file: {filepath.name} — install pymupdf to extract text]"

        # Word documents
        if ext in ('.docx', '.doc'):
            try:
                from docx import Document
                doc = Document(str(filepath))
                return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
            except ImportError:
                # Try textutil on macOS
                result = subprocess.run(['textutil', '-convert', 'txt', '-stdout', str(filepath)],
                                       capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    return result.stdout
                return f"[Word file: {filepath.name} — install python-docx to extract text]"

        # Excel
        if ext in ('.xlsx', '.xls'):
            try:
                import openpyxl
                wb = openpyxl.load_workbook(str(filepath), read_only=True, data_only=True)
                text_parts = []
                for sheet in wb.sheetnames:
                    ws = wb[sheet]
                    text_parts.append(f"## Sheet: {sheet}\n")
                    for row in ws.iter_rows(max_row=1000, values_only=True):
                        text_parts.append(" | ".join(str(c) if c else "" for c in row))
                return "\n".join(text_parts)
            except ImportError:
                return f"[Excel file: {filepath.name} — install openpyxl to extract data]"

        # Images — describe via filename/metadata
        if ext in ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.tiff', '.svg'):
            return f"[Image file: {filepath.name}, size: {filepath.stat().st_size} bytes]"

        # HTML
        if ext in ('.html', '.htm'):
            try:
                import html2text
                return html2text.html2text(filepath.read_text(encoding='utf-8', errors='replace'))
            except ImportError:
                # Strip tags manually
                text = filepath.read_text(encoding='utf-8', errors='replace')
                return re.sub(r'<[^>]+>', '', text)

        # Email
        if ext == '.eml':
            import email
            from email import policy
            msg = email.message_from_bytes(filepath.read_bytes(), policy=policy.default)
            parts = [f"From: {msg['from']}", f"To: {msg['to']}", f"Subject: {msg['subject']}", ""]
            body = msg.get_body(preferencelist=('plain', 'html'))
            if body:
                parts.append(body.get_content())
            return "\n".join(parts)

        # Fallback — try as text
        return filepath.read_text(encoding='utf-8', errors='replace')

    except Exception as e:
        return f"[Error parsing {filepath.name}: {e}]"


def call_claude(prompt, model="sonnet"):
    """Call Claude CLI. Uses your Max subscription."""
    try:
        result = subprocess.run(
            ["claude", "-p", prompt, "--output-format", "text", "--model", model, "--max-turns", "1", "--no-input"],
            capture_output=True, text=True, timeout=300,
        )
        if result.returncode != 0:
            return f"Error: {result.stderr[:500]}"
        return result.stdout.strip()
    except FileNotFoundError:
        return "Error: claude CLI not found. Install Claude Code first."
    except subprocess.TimeoutExpired:
        return "Error: Claude timed out after 5 minutes."


def get_wiki_pages():
    """List all wiki pages."""
    pages = []
    for fp in sorted(WIKI_DIR.rglob("*.md")):
        if fp.name.startswith(".") or fp.name.startswith("._"):
            continue
        try:
            content = fp.read_text(encoding="utf-8")
        except:
            continue
        title = fp.stem.replace("-", " ").title()
        for line in content.split("\n"):
            if line.strip().startswith("title:"):
                t = line.split(":", 1)[1].strip().strip('"').strip("'")
                if t:
                    title = t
                break
        pages.append({
            "title": title,
            "type": fp.parent.name,
            "path": str(fp.relative_to(WIKI_DIR)),
            "content": content,
        })
    return pages


class WikiHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json_response(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/health":
            self._json_response({"status": "ok", "backend": "claude-cli-max"})

        elif path == "/pages":
            self._json_response({"pages": get_wiki_pages()})

        elif path == "/stats":
            pages = get_wiki_pages()
            types = {}
            for p in pages:
                types[p["type"]] = types.get(p["type"], 0) + 1
            self._json_response({
                "total_pages": len(pages),
                "types": types,
                "total_words": sum(len(p["content"].split()) for p in pages),
            })

        elif path.startswith("/page/"):
            rel = path[6:]  # strip /page/
            fp = WIKI_DIR / rel
            if fp.exists() and fp.suffix == ".md":
                content = fp.read_text(encoding="utf-8")
                self._json_response({"content": content, "path": rel})
            else:
                self._json_response({"error": "not found"}, 404)

        elif path == "/search":
            q = parse_qs(urlparse(self.path).query).get("q", [""])[0].lower()
            pages = get_wiki_pages()
            results = [p for p in pages if q in p["title"].lower() or q in p["content"].lower()]
            self._json_response({"results": results[:20]})

        else:
            self._json_response({"error": "not found"}, 404)

    def do_POST(self):
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len)
        path = urlparse(self.path).path

        if path == "/query":
            data = json.loads(body)
            question = data.get("question", "")

            pages = get_wiki_pages()
            context = "\n\n".join(
                f"--- {p['title']} ---\n{p['content']}"
                for p in pages[:15]
            )

            system = (
                "You are a knowledge base assistant. Answer using the wiki pages below. "
                "Cite sources with [[Page Title]]. If the wiki doesn't have relevant info, "
                "answer from general knowledge but say so.\n\nWIKI PAGES:\n" + context
            )

            answer = call_claude(f"{system}\n\nUSER QUESTION: {question}")
            self._json_response({
                "answer": answer,
                "pages_consulted": min(len(pages), 15),
                "cost": 0.0,
            })

        elif path == "/ingest-file":
            # Accept base64-encoded file of any type
            data = json.loads(body)
            filename = data.get("filename", "document.bin")
            file_b64 = data.get("data", "")

            file_bytes = base64.b64decode(file_b64)
            save_path = RAW_DIR / filename
            save_path.write_bytes(file_bytes)

            # Parse the file
            text = parse_file(save_path)

            existing = [p["title"] for p in get_wiki_pages()]
            prompt = (
                "Read this document and create wiki pages. Respond with ONLY a JSON array:\n"
                '[{"filename": "sources/doc-name.md", "content": "---\\ntitle: \\"Title\\"\\n'
                'type: source\\ntags: [tag1]\\n---\\n# Title\\n\\nContent with [[wikilinks]]..."}]\n\n'
                f"Existing pages: {', '.join(existing)}\n\n"
                f"DOCUMENT ({filename}):\n{text[:50000]}"
            )

            response = call_claude(prompt)
            cleaned = response.strip()
            if cleaned.startswith("```"):
                lines = cleaned.split("\n")
                cleaned = "\n".join(l for l in lines if not l.strip().startswith("```"))

            pages_created = 0
            try:
                pages_data = json.loads(cleaned)
                for page in pages_data:
                    fn = page.get("filename", "")
                    content = page.get("content", "")
                    if fn and content:
                        fp = WIKI_DIR / fn
                        fp.parent.mkdir(parents=True, exist_ok=True)
                        fp.write_text(content, encoding="utf-8")
                        pages_created += 1
            except json.JSONDecodeError:
                pass

            self._json_response({"filename": filename, "pages_created": pages_created})

        elif path == "/ingest":
            data = json.loads(body)
            text = data.get("text", "")
            filename = data.get("filename", "document.txt")

            # Save raw
            (RAW_DIR / filename).write_text(text, encoding="utf-8")

            existing = [p["title"] for p in get_wiki_pages()]
            prompt = (
                "Read this document and create wiki pages. Respond with ONLY a JSON array:\n"
                '[{"filename": "sources/doc-name.md", "content": "---\\ntitle: \\"Title\\"\\n'
                'type: source\\ntags: [tag1]\\n---\\n# Title\\n\\nContent with [[wikilinks]]..."}]\n\n'
                f"Existing pages: {', '.join(existing)}\n\n"
                f"DOCUMENT ({filename}):\n{text[:50000]}"
            )

            response = call_claude(prompt)

            # Parse
            cleaned = response.strip()
            if cleaned.startswith("```"):
                lines = cleaned.split("\n")
                cleaned = "\n".join(l for l in lines if not l.strip().startswith("```"))

            pages_created = 0
            try:
                pages_data = json.loads(cleaned)
                for page in pages_data:
                    fn = page.get("filename", "")
                    content = page.get("content", "")
                    if fn and content:
                        fp = WIKI_DIR / fn
                        fp.parent.mkdir(parents=True, exist_ok=True)
                        fp.write_text(content, encoding="utf-8")
                        pages_created += 1
            except json.JSONDecodeError:
                pass

            self._json_response({
                "filename": filename,
                "pages_created": pages_created,
            })

        else:
            self._json_response({"error": "not found"}, 404)


def start_tunnel(port):
    """Start cloudflare tunnel for remote access."""
    try:
        proc = subprocess.Popen(
            ["cloudflared", "tunnel", "--url", f"http://localhost:{port}"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        # Read stderr to find the tunnel URL
        for line in proc.stderr:
            if ".trycloudflare.com" in line:
                url = re.search(r'https://\S+\.trycloudflare\.com', line)
                if url:
                    print(f"  Tunnel: {url.group()}")
                    print(f"  Use this URL in your iPhone app Settings")
                    break
        return proc
    except FileNotFoundError:
        print("  cloudflared not found. Install: brew install cloudflared")
        print("  Or use your local IP instead (same WiFi only)")
        return None


def main():
    parser = argparse.ArgumentParser(description="WikiBase Phone Server")
    parser.add_argument("--port", type=int, default=8888)
    parser.add_argument("--tunnel", action="store_true", help="Start Cloudflare tunnel for remote access")
    args = parser.parse_args()

    # Get local IP
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
    except:
        local_ip = "127.0.0.1"
    finally:
        s.close()

    server = HTTPServer(("0.0.0.0", args.port), WikiHandler)

    print(f"  WikiBase Server")
    print(f"  Local:  http://{local_ip}:{args.port}")
    print(f"  Wiki:   {WIKI_DIR}")
    print(f"  Backend: Claude CLI (Max subscription, $0)")

    tunnel_proc = None
    if args.tunnel:
        print(f"  Starting tunnel...")
        tunnel_proc = start_tunnel(args.port)

    print(f"  Press Ctrl+C to stop\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping.")
        if tunnel_proc:
            tunnel_proc.terminate()
        server.shutdown()


if __name__ == "__main__":
    main()
