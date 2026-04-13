#!/usr/bin/env python3
"""
LLM Wiki — Live Dashboard Server

Point it at any folder and get a live, read-only dashboard in your browser.
Auto-detects wiki structure (wiki/, raw/) or scans all markdown files.
Polls the filesystem for changes — no uploads, no downloads, no file modification.

Usage:
    python3 dashboard.py                        # uses current directory
    python3 dashboard.py /path/to/folder        # point at any folder
    python3 dashboard.py /path/to/folder -p 8080  # custom port
"""

import argparse
import json
import mimetypes
import os
import re
import sys
import threading
import time
import webbrowser
from collections import Counter
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs

# ─── Scanning Logic ──────────────────────────────────────────────────────────

def parse_frontmatter(filepath):
    try:
        text = filepath.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return {}, ""
    fm = {}
    if text.startswith("---"):
        end = text.find("---", 3)
        if end != -1:
            block = text[3:end].strip()
            for line in block.split("\n"):
                if ":" in line:
                    key, val = line.split(":", 1)
                    fm[key.strip()] = val.strip().strip('"').strip("'")
    return fm, text


def extract_wikilinks(text):
    return re.findall(r"\[\[([^\]]+)\]\]", text)


def is_skip_file(fp):
    return fp.name.startswith(".") or fp.name.startswith("._") or fp.name == ".DS_Store"


def scan_directory(base_dir):
    """Scan a directory and return dashboard data. Read-only."""
    base = Path(base_dir).resolve()

    # Auto-detect structure
    wiki_dir = base / "wiki" if (base / "wiki").is_dir() else base
    raw_dir = base / "raw" if (base / "raw").is_dir() else None

    # Collect all markdown files
    md_files = sorted(
        f for f in wiki_dir.rglob("*.md")
        if not is_skip_file(f) and not any(p.name.startswith(".") for p in f.relative_to(wiki_dir).parents)
    )

    pages = []
    all_links = []
    all_tags = Counter()
    type_counts = Counter()
    total_words = 0
    files_by_ext = Counter()
    total_files = 0

    for fp in md_files:
        fm, text = parse_frontmatter(fp)
        rel = str(fp.relative_to(wiki_dir))
        title = fm.get("title", fp.stem.replace("-", " ").title())
        ptype = fm.get("type", _guess_type(fp, wiki_dir))
        created = fm.get("created", "")
        updated = fm.get("updated", "")

        content = text
        if text.startswith("---"):
            end = text.find("---", 3)
            if end != -1:
                content = text[end + 3:]
        words = len(content.split())
        total_words += words

        links = extract_wikilinks(text)
        type_counts[ptype] += 1

        raw_tags = fm.get("tags", "")
        if raw_tags:
            for t in re.findall(r"[\w-]+", raw_tags):
                if t.lower() not in ("", "tags"):
                    all_tags[t.lower()] += 1

        pages.append({
            "path": rel,
            "title": title,
            "type": ptype,
            "created": created,
            "updated": updated,
            "words": words,
            "links_out": links,
            "link_count": len(links),
        })

        for link in links:
            all_links.append({"source": title, "target": link})

    # Inbound counts
    inbound = Counter()
    for link in all_links:
        inbound[link["target"]] += 1
    for p in pages:
        p["inbound"] = inbound.get(p["title"], 0)

    all_titles = {p["title"] for p in pages}
    broken = [l for l in all_links if l["target"] not in all_titles]

    skip_paths = {"index.md", "log.md", "overview.md"}
    orphans = [p for p in pages if p["inbound"] == 0 and p["path"] not in skip_paths]

    # Raw sources
    raw_info = []
    raw_count = 0
    if raw_dir and raw_dir.is_dir():
        for fp in sorted(raw_dir.rglob("*")):
            if fp.is_file() and not is_skip_file(fp) and fp.parent.name != "assets":
                raw_count += 1
                size_kb = fp.stat().st_size / 1024
                ext = fp.suffix.lower()
                raw_info.append({
                    "name": fp.name,
                    "path": str(fp.relative_to(raw_dir)),
                    "size_kb": round(size_kb, 1),
                    "ext": ext,
                })
                files_by_ext[ext] += 1

    # Count all files in base
    permission_denied = False
    try:
        for fp in base.rglob("*"):
            if fp.is_file() and not is_skip_file(fp) and not any(p.name.startswith(".") for p in fp.relative_to(base).parents):
                total_files += 1
                ext = fp.suffix.lower() if fp.suffix else "(none)"
                files_by_ext[ext] += 1
    except PermissionError:
        permission_denied = True

    # Log entries
    log_entries = _parse_log(wiki_dir / "log.md")

    # Folder tree (top 2 levels)
    tree = _build_tree(base, depth=2)

    return {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "base_path": str(base),
        "has_wiki_structure": (base / "wiki").is_dir(),
        "stats": {
            "total_pages": len(pages),
            "total_words": total_words,
            "total_links": len(all_links),
            "broken_links": len(broken),
            "orphan_pages": len(orphans),
            "raw_sources": raw_count,
            "total_files": total_files,
        },
        "type_counts": dict(type_counts),
        "tags": dict(all_tags.most_common(50)),
        "files_by_ext": dict(files_by_ext.most_common(20)),
        "pages": pages,
        "links": all_links,
        "broken_links": broken,
        "orphans": orphans,
        "raw_sources": raw_info[:100],
        "log_entries": log_entries[-30:],
        "folder_tree": tree,
        "permission_denied": permission_denied,
    }


def _guess_type(fp, wiki_dir):
    try:
        rel = fp.relative_to(wiki_dir)
        parts = rel.parts
        if len(parts) > 1:
            folder = parts[0].rstrip("s")  # sources -> source
            if folder in ("source", "entity", "concept", "analysis", "synthes", "synthesi"):
                return folder if folder != "synthes" and folder != "synthesi" else "synthesis"
        return "other"
    except Exception:
        return "other"


def _parse_log(log_path):
    if not log_path.exists():
        return []
    try:
        text = log_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []
    entries = []
    for match in re.finditer(r"^## \[(\d{4}-\d{2}-\d{2})\] (\w+) \| (.+)$", text, re.MULTILINE):
        date, op, title = match.groups()
        start = match.end()
        next_h2 = text.find("\n## ", start)
        body = text[start:next_h2].strip() if next_h2 != -1 else text[start:].strip()
        entries.append({"date": date, "operation": op, "title": title, "body": body})
    return entries


def _build_tree(base, depth=2):
    def _walk(path, current_depth):
        if current_depth > depth:
            return None
        name = path.name or str(path)
        if path.is_file():
            return {"name": name, "type": "file", "size": path.stat().st_size}
        if path.is_dir():
            if name.startswith(".") and current_depth > 0:
                return None
            children = []
            try:
                items = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
                for item in items[:50]:  # cap at 50 per dir
                    child = _walk(item, current_depth + 1)
                    if child:
                        children.append(child)
                remaining = len(list(path.iterdir())) - len(children)
                if remaining > 0:
                    children.append({"name": f"... +{remaining} more", "type": "truncated"})
            except PermissionError:
                pass
            return {"name": name, "type": "dir", "children": children}
        return None
    return _walk(base, 0)


# ─── HTTP Server ──────────────────────────────────────────────────────────────

class DashboardHandler(BaseHTTPRequestHandler):
    base_dir = "."
    _cache = {"data": None, "time": 0}
    _lock = threading.Lock()

    def log_message(self, format, *args):
        pass  # suppress default logging

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            self._serve_html()
        elif path == "/api/data":
            self._serve_data()
        elif path == "/api/file":
            self._serve_file_preview(qs.get("path", [""])[0])
        elif path == "/api/browse":
            self._serve_browse(qs.get("path", [""])[0])
        elif path == "/api/switch":
            self._serve_switch(qs.get("path", [""])[0])
        else:
            self.send_error(404)

    def _serve_html(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(DASHBOARD_HTML.encode("utf-8"))

    def _serve_data(self):
        now = time.time()
        with self._lock:
            if self._cache["data"] is None or now - self._cache["time"] > 2:
                self._cache["data"] = scan_directory(self.base_dir)
                self._cache["time"] = now
            data = self._cache["data"]

        body = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def _serve_file_preview(self, rel_path):
        if not rel_path:
            self.send_error(400, "Missing path parameter")
            return
        base = Path(self.base_dir).resolve()
        target = (base / rel_path).resolve()
        # Security: ensure target is under base
        if not str(target).startswith(str(base)):
            self.send_error(403, "Access denied")
            return
        if not target.is_file():
            self.send_error(404, "File not found")
            return
        try:
            text = target.read_text(encoding="utf-8", errors="replace")
            # Cap at 500 lines for preview
            lines = text.split("\n")
            if len(lines) > 500:
                text = "\n".join(lines[:500]) + f"\n\n... ({len(lines) - 500} more lines)"
            body = json.dumps({"path": rel_path, "content": text, "lines": len(lines)}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
        except Exception as e:
            self.send_error(500, str(e))

    def _serve_browse(self, browse_path):
        """List directories at a given path for the folder picker."""
        if not browse_path:
            browse_path = str(Path.home())
        target = Path(browse_path).resolve()
        if not target.is_dir():
            target = target.parent
        if not target.is_dir():
            target = Path.home()

        dirs = []
        files_count = 0
        md_count = 0
        try:
            for item in sorted(target.iterdir(), key=lambda p: p.name.lower()):
                if item.name.startswith("."):
                    continue
                if item.is_dir():
                    # Quick peek: does it have .md files or wiki/?
                    has_md = any(item.glob("*.md"))
                    has_wiki = (item / "wiki").is_dir()
                    dirs.append({
                        "name": item.name,
                        "path": str(item),
                        "has_md": has_md,
                        "has_wiki": has_wiki,
                    })
                elif item.is_file():
                    files_count += 1
                    if item.suffix.lower() == ".md":
                        md_count += 1
        except PermissionError:
            pass

        # Check if current path itself looks like a wiki
        has_wiki = (target / "wiki").is_dir()
        has_md_here = any(target.glob("*.md"))
        has_claude_md = (target / "CLAUDE.md").is_file()

        body = json.dumps({
            "current": str(target),
            "parent": str(target.parent) if target.parent != target else None,
            "dirs": dirs[:100],
            "files_count": files_count,
            "md_count": md_count,
            "is_wiki": has_wiki or has_claude_md,
            "has_md": has_md_here,
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def _serve_switch(self, new_path):
        """Switch the watched folder."""
        if not new_path:
            self.send_error(400, "Missing path")
            return
        target = Path(new_path).resolve()
        if not target.is_dir():
            self.send_error(400, f"Not a directory: {target}")
            return
        DashboardHandler.base_dir = str(target)
        # Invalidate cache
        with self._lock:
            self._cache["data"] = None
            self._cache["time"] = 0
        body = json.dumps({"ok": True, "path": str(target)}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


# ─── Dashboard HTML ───────────────────────────────────────────────────────────

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LLM Wiki Dashboard</title>
<style>
:root {
  --bg: #0d1117;
  --surface: #161b22;
  --surface2: #1c2333;
  --surface3: #21262d;
  --border: #30363d;
  --text: #e6edf3;
  --text-dim: #8b949e;
  --text-faint: #484f58;
  --accent: #58a6ff;
  --green: #3fb950;
  --yellow: #d29922;
  --red: #f85149;
  --purple: #bc8cff;
  --orange: #f0883e;
  --cyan: #39d2c0;
  --pink: #f778ba;
  --radius: 12px;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.5;
  min-height: 100vh;
}

/* ── Layout ── */
.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  border-bottom: 1px solid var(--border);
  background: var(--surface);
  position: sticky;
  top: 0;
  z-index: 100;
}

.topbar h1 {
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.3px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.topbar h1 .icon { color: var(--accent); font-size: 20px; }

.topbar-right {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 13px;
  color: var(--text-dim);
}

.live-dot {
  width: 8px; height: 8px;
  background: var(--green);
  border-radius: 50%;
  display: inline-block;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.folder-path {
  font-family: 'SF Mono', Monaco, 'Cascadia Code', monospace;
  font-size: 12px;
  color: var(--text-dim);
  background: var(--bg);
  padding: 4px 10px;
  border-radius: 6px;
  max-width: 400px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.container {
  max-width: 1440px;
  margin: 0 auto;
  padding: 24px;
}

.grid {
  display: grid;
  gap: 20px;
  margin-bottom: 20px;
}

.grid-6 { grid-template-columns: repeat(6, 1fr); }
.grid-2 { grid-template-columns: 1fr 1fr; }
.grid-3 { grid-template-columns: 1fr 1fr 1fr; }
.grid-2-1 { grid-template-columns: 2fr 1fr; }
.grid-1-2 { grid-template-columns: 1fr 2fr; }

@media (max-width: 1100px) {
  .grid-6 { grid-template-columns: repeat(3, 1fr); }
  .grid-3 { grid-template-columns: 1fr; }
}
@media (max-width: 800px) {
  .grid-2, .grid-2-1, .grid-1-2 { grid-template-columns: 1fr; }
  .grid-6 { grid-template-columns: repeat(2, 1fr); }
}

/* ── Cards ── */
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  transition: border-color 0.15s;
  overflow: hidden;
}
.card:hover { border-color: #484f58; }

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-header h2 {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-dim);
  text-transform: uppercase;
  letter-spacing: 0.8px;
}

.card-header .count {
  font-size: 11px;
  color: var(--text-faint);
  background: var(--surface2);
  padding: 2px 8px;
  border-radius: 10px;
}

/* ── Stat Cards ── */
.stat-card {
  text-align: center;
  padding: 20px 12px;
  cursor: default;
}
.stat-card .value {
  font-size: 32px;
  font-weight: 700;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}
.stat-card .label {
  font-size: 11px;
  color: var(--text-dim);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-top: 6px;
}
.stat-card .sub {
  font-size: 11px;
  color: var(--text-faint);
  margin-top: 2px;
}

/* ── Type bar ── */
.type-bar {
  display: flex;
  height: 28px;
  border-radius: 6px;
  overflow: hidden;
  background: var(--bg);
}
.type-bar div {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  font-weight: 600;
  color: #fff;
  min-width: 24px;
  transition: flex 0.4s ease;
}

.type-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 12px;
}
.type-legend span {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: var(--text-dim);
}
.dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  display: inline-block;
}

/* ── Tags ── */
.tag-cloud { display: flex; flex-wrap: wrap; gap: 6px; align-content: flex-start; }
.tag {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 16px;
  font-size: 12px;
  background: var(--surface2);
  border: 1px solid var(--border);
  color: var(--text-dim);
  transition: all 0.15s;
  cursor: default;
}
.tag:hover { border-color: var(--accent); color: var(--accent); }

/* ── Tables ── */
.wiki-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}
.wiki-table th {
  text-align: left;
  padding: 8px 10px;
  border-bottom: 1px solid var(--border);
  color: var(--text-dim);
  font-weight: 600;
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  position: sticky;
  top: 0;
  background: var(--surface);
}
.wiki-table td {
  padding: 7px 10px;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}
.wiki-table tr:last-child td { border-bottom: none; }
.wiki-table tr:hover td { background: var(--surface2); }
.wiki-table .clickable { cursor: pointer; color: var(--accent); }
.wiki-table .clickable:hover { text-decoration: underline; }

.badge {
  display: inline-block;
  padding: 1px 7px;
  border-radius: 10px;
  font-size: 10px;
  font-weight: 600;
}
.badge-source { background: rgba(88,166,255,0.12); color: var(--accent); }
.badge-entity { background: rgba(240,136,62,0.12); color: var(--orange); }
.badge-concept { background: rgba(63,185,80,0.12); color: var(--green); }
.badge-analysis { background: rgba(188,140,255,0.12); color: var(--purple); }
.badge-synthesis { background: rgba(247,120,186,0.12); color: var(--pink); }
.badge-index, .badge-log, .badge-other { background: rgba(139,148,158,0.12); color: var(--text-dim); }

.scrollable { max-height: 420px; overflow-y: auto; }
.scrollable::-webkit-scrollbar { width: 6px; }
.scrollable::-webkit-scrollbar-track { background: transparent; }
.scrollable::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* ── Log ── */
.log-entry {
  padding: 8px 0;
  border-bottom: 1px solid var(--border);
  font-size: 13px;
}
.log-entry:last-child { border-bottom: none; }
.log-date {
  color: var(--text-faint);
  font-size: 11px;
  font-family: 'SF Mono', Monaco, monospace;
}
.log-op { font-weight: 600; margin: 0 4px; }
.log-op.ingest { color: var(--green); }
.log-op.query { color: var(--accent); }
.log-op.lint { color: var(--yellow); }
.log-op.init { color: var(--purple); }

/* ── Graph ── */
#graph-container {
  width: 100%;
  height: 450px;
  background: var(--bg);
  border-radius: 8px;
  position: relative;
  overflow: hidden;
}
canvas#graph-canvas { display: block; }

/* ── Health ── */
.health-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 9px 0;
  border-bottom: 1px solid var(--border);
  font-size: 13px;
}
.health-row:last-child { border-bottom: none; }
.health-ok { color: var(--green); }
.health-warn { color: var(--yellow); }
.health-err { color: var(--red); }

/* ── File Tree ── */
.tree { font-size: 13px; font-family: 'SF Mono', Monaco, monospace; }
.tree-item { padding: 2px 0; display: flex; align-items: center; gap: 6px; }
.tree-dir { color: var(--accent); cursor: pointer; }
.tree-dir:hover { text-decoration: underline; }
.tree-file { color: var(--text-dim); }
.tree-indent { display: inline-block; width: 18px; }
.tree-icon { width: 14px; text-align: center; font-size: 11px; }

/* ── File ext chart ── */
.ext-bar-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 3px 0;
  font-size: 12px;
}
.ext-bar-label {
  width: 50px;
  text-align: right;
  color: var(--text-dim);
  font-family: 'SF Mono', Monaco, monospace;
  font-size: 11px;
}
.ext-bar {
  height: 16px;
  border-radius: 3px;
  background: var(--accent);
  transition: width 0.4s ease;
  min-width: 4px;
}
.ext-bar-count { color: var(--text-faint); font-size: 11px; min-width: 24px; }

/* ── Empty state ── */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 160px;
  color: var(--text-dim);
  font-size: 13px;
  text-align: center;
  gap: 6px;
}
.empty-state .icon { font-size: 28px; opacity: 0.3; }

/* ── Preview modal ── */
.modal-overlay {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.7);
  z-index: 200;
  justify-content: center;
  align-items: center;
  padding: 40px;
}
.modal-overlay.active { display: flex; }
.modal {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  max-width: 800px;
  width: 100%;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
}
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 20px;
  border-bottom: 1px solid var(--border);
}
.modal-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
}
.modal-close {
  background: none;
  border: none;
  color: var(--text-dim);
  font-size: 20px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
}
.modal-close:hover { background: var(--surface2); color: var(--text); }
.modal-body {
  padding: 20px;
  overflow-y: auto;
  font-family: 'SF Mono', Monaco, monospace;
  font-size: 12px;
  line-height: 1.6;
  white-space: pre-wrap;
  color: var(--text-dim);
}

/* ── Folder picker ── */
.folder-picker-overlay {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.75);
  z-index: 300;
  justify-content: center;
  align-items: center;
  padding: 40px;
}
.folder-picker-overlay.active { display: flex; }

.folder-picker {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  width: 580px;
  max-height: 75vh;
  display: flex;
  flex-direction: column;
}

.fp-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.fp-header h3 { font-size: 15px; font-weight: 600; }

.fp-pathbar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-bottom: 1px solid var(--border);
  background: var(--bg);
}
.fp-pathbar input {
  flex: 1;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 7px 12px;
  color: var(--text);
  font-size: 13px;
  font-family: 'SF Mono', Monaco, monospace;
  outline: none;
}
.fp-pathbar input:focus { border-color: var(--accent); }
.fp-pathbar button {
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 6px;
  color: var(--text-dim);
  padding: 7px 12px;
  cursor: pointer;
  font-size: 13px;
}
.fp-pathbar button:hover { background: var(--surface3); color: var(--text); }

.fp-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px 0;
  min-height: 200px;
  max-height: 400px;
}
.fp-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 20px;
  cursor: pointer;
  font-size: 13px;
  transition: background 0.1s;
}
.fp-item:hover { background: var(--surface2); }
.fp-item-icon { font-size: 16px; width: 20px; text-align: center; flex-shrink: 0; }
.fp-item-name { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.fp-item-badge {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 8px;
  background: rgba(63,185,80,0.12);
  color: var(--green);
  flex-shrink: 0;
}
.fp-item-badge.md { background: rgba(88,166,255,0.12); color: var(--accent); }
.fp-item.parent { color: var(--text-dim); }

.fp-footer {
  padding: 12px 20px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}
.fp-info { font-size: 12px; color: var(--text-dim); flex: 1; }
.fp-select-btn {
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 20px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.15s;
}
.fp-select-btn:hover { opacity: 0.85; }

.folder-path { cursor: pointer; transition: color 0.15s; }
.folder-path:hover { color: var(--accent); }
</style>
</head>
<body>

<div class="topbar">
  <h1><span class="icon">&#9670;</span> LLM Wiki</h1>
  <div class="topbar-right">
    <span class="folder-path" id="folder-path" onclick="openFolderPicker()" title="Click to change folder"></span>
    <span><span class="live-dot"></span> Live</span>
    <span id="last-update"></span>
  </div>
</div>

<div class="container">
  <!-- Permission warning -->
  <div id="perm-banner" style="display:none;background:rgba(248,81,73,0.1);border:1px solid rgba(248,81,73,0.3);border-radius:10px;padding:14px 20px;margin-bottom:20px;font-size:13px;color:var(--red)">
    <strong>Access Denied</strong> — macOS blocked access to this folder. Go to <strong>System Settings &gt; Privacy &amp; Security &gt; Full Disk Access</strong> and grant access to your Terminal app, then restart the dashboard.
  </div>

  <!-- Stats -->
  <div class="grid grid-6" id="stats-grid"></div>

  <!-- Row: Types + Graph -->
  <div class="grid grid-2">
    <div>
      <div class="card" style="margin-bottom:20px">
        <div class="card-header"><h2>Page Types</h2></div>
        <div class="type-bar" id="type-bar"></div>
        <div class="type-legend" id="type-legend"></div>
      </div>
      <div class="card">
        <div class="card-header"><h2>Health</h2></div>
        <div id="health-checks"></div>
      </div>
    </div>
    <div class="card">
      <div class="card-header"><h2>Wiki Graph</h2></div>
      <div id="graph-container"><canvas id="graph-canvas"></canvas></div>
    </div>
  </div>

  <!-- Row: Pages + Sidebar -->
  <div class="grid grid-2-1">
    <div class="card">
      <div class="card-header"><h2>Pages</h2><span class="count" id="page-count"></span></div>
      <div class="scrollable" id="pages-table"></div>
    </div>
    <div>
      <div class="card" style="margin-bottom:20px">
        <div class="card-header"><h2>Tags</h2></div>
        <div class="tag-cloud" id="tag-cloud"></div>
      </div>
      <div class="card">
        <div class="card-header"><h2>File Types</h2></div>
        <div id="ext-chart"></div>
      </div>
    </div>
  </div>

  <!-- Row: Folder Tree + Log + Sources -->
  <div class="grid grid-3">
    <div class="card">
      <div class="card-header"><h2>Folder Structure</h2></div>
      <div class="scrollable tree" id="folder-tree"></div>
    </div>
    <div class="card">
      <div class="card-header"><h2>Activity Log</h2></div>
      <div class="scrollable" id="activity-log"></div>
    </div>
    <div class="card">
      <div class="card-header"><h2>Raw Sources</h2><span class="count" id="src-count"></span></div>
      <div class="scrollable" id="raw-sources"></div>
    </div>
  </div>
</div>

<!-- File preview modal -->
<div class="modal-overlay" id="modal-overlay" onclick="if(event.target===this)closeModal()">
  <div class="modal">
    <div class="modal-header">
      <h3 id="modal-title"></h3>
      <button class="modal-close" onclick="closeModal()">&#10005;</button>
    </div>
    <div class="modal-body" id="modal-body"></div>
  </div>
</div>

<!-- Folder picker modal -->
<div class="folder-picker-overlay" id="fp-overlay" onclick="if(event.target===this)closeFolderPicker()">
  <div class="folder-picker">
    <div class="fp-header">
      <h3>Choose Folder</h3>
      <button class="modal-close" onclick="closeFolderPicker()">&#10005;</button>
    </div>
    <div class="fp-pathbar">
      <input type="text" id="fp-path-input" placeholder="/path/to/folder" onkeydown="if(event.key==='Enter')browseTo(this.value)">
      <button onclick="browseTo(document.getElementById('fp-path-input').value)">Go</button>
    </div>
    <div class="fp-list" id="fp-list"></div>
    <div class="fp-footer">
      <div class="fp-info" id="fp-info"></div>
      <button class="fp-select-btn" onclick="selectCurrentFolder()">Open This Folder</button>
    </div>
  </div>
</div>

<script>
const TYPE_COLORS = {
  source:'#58a6ff', entity:'#f0883e', concept:'#3fb950',
  analysis:'#bc8cff', synthesis:'#f778ba',
  index:'#8b949e', log:'#8b949e', other:'#6e7681',
};

const EXT_COLORS = {
  '.md':'#58a6ff', '.pdf':'#f85149', '.txt':'#8b949e',
  '.json':'#d29922', '.csv':'#3fb950', '.py':'#3572A5',
  '.html':'#e34c26', '.jpg':'#f0883e', '.png':'#f0883e',
  '.jpeg':'#f0883e', '.webp':'#f0883e',
};

let DATA = null;
let graphNeedsRedraw = true;

async function fetchData() {
  try {
    const res = await fetch('/api/data');
    const newData = await res.json();
    const changed = !DATA || JSON.stringify(DATA.stats) !== JSON.stringify(newData.stats);
    DATA = newData;
    if (changed) {
      render();
      graphNeedsRedraw = true;
    }
    document.getElementById('last-update').textContent = DATA.generated.split(' ')[1];
  } catch(e) {
    console.error('Fetch failed:', e);
  }
}

function render() {
  document.getElementById('folder-path').textContent = DATA.base_path;
  document.getElementById('perm-banner').style.display = DATA.permission_denied ? 'block' : 'none';
  renderStats();
  renderTypeBar();
  renderHealth();
  renderTags();
  renderPagesTable();
  renderLog();
  renderExtChart();
  renderTree();
  renderRawSources();
  if (graphNeedsRedraw) { renderGraph(); graphNeedsRedraw = false; }
}

function renderStats() {
  const s = DATA.stats;
  const isWiki = DATA.has_wiki_structure;
  const extCount = Object.keys(DATA.files_by_ext).length;
  const dirCount = DATA.folder_tree && DATA.folder_tree.children
    ? DATA.folder_tree.children.filter(c=>c.type==='dir').length : 0;

  let stats;
  if (isWiki) {
    stats = [
      {v:s.total_pages, l:'Wiki Pages', c:'var(--accent)'},
      {v:s.raw_sources, l:'Raw Sources', c:'var(--cyan)'},
      {v:s.total_words.toLocaleString(), l:'Words', c:'var(--green)'},
      {v:s.total_links, l:'Wikilinks', c:'var(--purple)'},
      {v:s.orphan_pages, l:'Orphans', c:s.orphan_pages>0?'var(--yellow)':'var(--green)'},
      {v:s.broken_links, l:'Broken Links', c:s.broken_links>0?'var(--red)':'var(--green)'},
    ];
  } else {
    stats = [
      {v:s.total_files, l:'Total Files', c:'var(--accent)'},
      {v:dirCount, l:'Folders', c:'var(--cyan)'},
      {v:s.total_pages, l:'Markdown Files', c:'var(--green)'},
      {v:s.total_words.toLocaleString(), l:'Words (in .md)', c:'var(--purple)'},
      {v:extCount, l:'File Types', c:'var(--orange)'},
      {v:s.total_links, l:'Wikilinks', c:s.total_links>0?'var(--pink)':'var(--text-dim)'},
    ];
  }
  document.getElementById('stats-grid').innerHTML = stats.map(s=>`
    <div class="card stat-card">
      <div class="value" style="color:${s.c}">${s.v}</div>
      <div class="label">${s.l}</div>
    </div>`).join('');
}

function renderTypeBar() {
  const bar = document.getElementById('type-bar');
  const legend = document.getElementById('type-legend');
  const c = DATA.type_counts;
  const total = Object.values(c).reduce((a,b)=>a+b, 0);
  if (!total) { bar.innerHTML=''; legend.innerHTML=''; return; }
  const order = ['source','entity','concept','analysis','synthesis'];
  const entries = Object.entries(c).sort((a,b)=>{
    const ai=order.indexOf(a[0]),bi=order.indexOf(b[0]);
    return (ai===-1?99:ai)-(bi===-1?99:bi);
  });
  bar.innerHTML = entries.map(([t,n])=>{
    const col = TYPE_COLORS[t]||TYPE_COLORS.other;
    return `<div style="flex:${n};background:${col}">${n}</div>`;
  }).join('');
  legend.innerHTML = entries.map(([t,n])=>{
    const col = TYPE_COLORS[t]||TYPE_COLORS.other;
    return `<span><span class="dot" style="background:${col}"></span>${t} (${n})</span>`;
  }).join('');
}

function renderHealth() {
  const s = DATA.stats;
  const tc = DATA.type_counts;
  const pending = s.raw_sources - (tc.source||0);
  const density = s.total_pages > 3 ? (s.total_links/(s.total_pages-3)) : 0;
  const checks = [
    {l:'Broken links', s:s.broken_links===0?'ok':'err', d:s.broken_links===0?'None':''+s.broken_links+' unresolved'},
    {l:'Orphan pages', s:s.orphan_pages===0?'ok':'warn', d:s.orphan_pages===0?'All linked':''+s.orphan_pages+' disconnected'},
    {l:'Pending ingest', s:pending<=0?'ok':'warn', d:pending<=0?'All ingested':pending+' awaiting'},
    {l:'Link density', s:density>=3?'ok':density>=1?'warn':'ok', d:density.toFixed(1)+' per page'},
  ];
  document.getElementById('health-checks').innerHTML = checks.map(c=>`
    <div class="health-row"><span>${c.l}</span><span class="health-${c.s}">${c.d}</span></div>`).join('');
}

function renderTags() {
  const el = document.getElementById('tag-cloud');
  const tags = DATA.tags;
  if (!Object.keys(tags).length) {
    el.innerHTML='<div class="empty-state"><div class="icon">&#9860;</div>No tags yet</div>';
    return;
  }
  const mx = Math.max(...Object.values(tags));
  el.innerHTML = Object.entries(tags).map(([t,n])=>{
    const sz = 11+(n/mx)*7;
    return `<span class="tag" style="font-size:${sz}px">${t}&nbsp;${n}</span>`;
  }).join('');
}

function renderPagesTable() {
  const el = document.getElementById('pages-table');
  const skip = new Set(['index.md','log.md']);
  const pages = DATA.pages.filter(p=>!skip.has(p.path));
  document.getElementById('page-count').textContent = pages.length;
  if (!pages.length) {
    el.innerHTML='<div class="empty-state"><div class="icon">&#128196;</div>No pages yet</div>';
    return;
  }
  el.innerHTML=`<table class="wiki-table"><thead>
    <tr><th>Title</th><th>Type</th><th>Words</th><th>Links</th><th>Updated</th></tr>
    </thead><tbody>${pages.map(p=>`<tr>
      <td class="clickable" onclick="previewFile('wiki/${p.path}')">${esc(p.title)}</td>
      <td><span class="badge badge-${p.type}">${p.type}</span></td>
      <td>${p.words}</td>
      <td>${p.link_count}&#8594; ${p.inbound}&#8592;</td>
      <td style="color:var(--text-faint);font-size:11px">${p.updated||p.created||'—'}</td>
    </tr>`).join('')}</tbody></table>`;
}

function renderLog() {
  const el = document.getElementById('activity-log');
  const entries = [...DATA.log_entries].reverse();
  if (!entries.length) {
    el.innerHTML='<div class="empty-state"><div class="icon">&#9201;</div>No activity yet</div>';
    return;
  }
  el.innerHTML = entries.map(e=>`
    <div class="log-entry">
      <span class="log-date">${e.date}</span>
      <span class="log-op ${e.operation}">${e.operation}</span>
      ${esc(e.title)}
    </div>`).join('');
}

function renderExtChart() {
  const el = document.getElementById('ext-chart');
  const exts = DATA.files_by_ext;
  if (!Object.keys(exts).length) {
    el.innerHTML='<div class="empty-state"><div class="icon">&#128193;</div>No files yet</div>';
    return;
  }
  const mx = Math.max(...Object.values(exts));
  el.innerHTML = Object.entries(exts).slice(0,10).map(([ext,n])=>{
    const col = EXT_COLORS[ext]||'var(--text-dim)';
    const w = Math.max(4, (n/mx)*100);
    return `<div class="ext-bar-row">
      <span class="ext-bar-label">${esc(ext||'none')}</span>
      <div class="ext-bar" style="width:${w}%;background:${col}"></div>
      <span class="ext-bar-count">${n}</span>
    </div>`;
  }).join('');
}

function renderTree() {
  const el = document.getElementById('folder-tree');
  if (!DATA.folder_tree) { el.innerHTML=''; return; }
  el.innerHTML = buildTreeHTML(DATA.folder_tree, 0);
}

function buildTreeHTML(node, depth) {
  if (!node) return '';
  const indent = '<span class="tree-indent"></span>'.repeat(depth);
  if (node.type === 'truncated') {
    return `<div class="tree-item">${indent}<span class="tree-file" style="color:var(--text-faint)">${esc(node.name)}</span></div>`;
  }
  if (node.type === 'file') {
    return `<div class="tree-item">${indent}<span class="tree-icon">&#128196;</span><span class="tree-file">${esc(node.name)}</span></div>`;
  }
  if (node.type === 'dir') {
    let html = `<div class="tree-item">${indent}<span class="tree-icon">&#128193;</span><span class="tree-dir">${esc(node.name)}/</span></div>`;
    if (node.children) {
      html += node.children.map(c=>buildTreeHTML(c, depth+1)).join('');
    }
    return html;
  }
  return '';
}

function renderRawSources() {
  const el = document.getElementById('raw-sources');
  const srcs = DATA.raw_sources;
  document.getElementById('src-count').textContent = srcs.length;
  if (!srcs.length) {
    el.innerHTML='<div class="empty-state"><div class="icon">&#128202;</div>No raw sources<br>Drop files into raw/</div>';
    return;
  }
  el.innerHTML=`<table class="wiki-table"><thead>
    <tr><th>File</th><th>Size</th></tr>
    </thead><tbody>${srcs.map(s=>`<tr>
      <td class="clickable" onclick="previewFile('raw/${s.path}')">${esc(s.name)}</td>
      <td style="color:var(--text-faint);font-size:12px">${s.size_kb} KB</td>
    </tr>`).join('')}</tbody></table>`;
}

function renderGraph() {
  const container = document.getElementById('graph-container');
  const canvas = document.getElementById('graph-canvas');
  const ctx = canvas.getContext('2d');
  const skip = new Set(['index.md','log.md']);
  const pages = DATA.pages.filter(p=>!skip.has(p.path));

  if (pages.length === 0) {
    container.innerHTML='<div class="empty-state"><div class="icon">&#127760;</div>Graph appears when pages exist</div>';
    return;
  }
  if (!container.contains(canvas)) {
    container.innerHTML='';
    container.appendChild(canvas);
  }

  const W = container.clientWidth;
  const H = container.clientHeight;
  canvas.width = W*2; canvas.height = H*2;
  canvas.style.width = W+'px'; canvas.style.height = H+'px';
  ctx.scale(2,2);

  const nodeMap = {};
  const nodes = pages.map((p,i)=>{
    const a = (2*Math.PI*i)/pages.length;
    const r = Math.min(W,H)*0.35;
    const node = {
      id:p.title,
      x:W/2+r*Math.cos(a)+(Math.random()-0.5)*40,
      y:H/2+r*Math.sin(a)+(Math.random()-0.5)*40,
      vx:0, vy:0,
      type:p.type,
      size: 4+Math.min(p.link_count+p.inbound,10)*1.5,
      label: p.title.length>22 ? p.title.slice(0,20)+'...' : p.title,
    };
    nodeMap[p.title] = node;
    return node;
  });

  const edges = [];
  for (const l of DATA.links) {
    if (nodeMap[l.source] && nodeMap[l.target])
      edges.push({source:nodeMap[l.source], target:nodeMap[l.target]});
  }

  // Force sim
  for (let iter=0; iter<150; iter++) {
    for (let i=0;i<nodes.length;i++) {
      for (let j=i+1;j<nodes.length;j++) {
        const dx=nodes[j].x-nodes[i].x, dy=nodes[j].y-nodes[i].y;
        const d=Math.sqrt(dx*dx+dy*dy)+1;
        const f=900/(d*d);
        const fx=(dx/d)*f, fy=(dy/d)*f;
        nodes[i].vx-=fx; nodes[i].vy-=fy;
        nodes[j].vx+=fx; nodes[j].vy+=fy;
      }
    }
    for (const e of edges) {
      const dx=e.target.x-e.source.x, dy=e.target.y-e.source.y;
      const d=Math.sqrt(dx*dx+dy*dy)+1;
      const f=d*0.005;
      const fx=(dx/d)*f, fy=(dy/d)*f;
      e.source.vx+=fx; e.source.vy+=fy;
      e.target.vx-=fx; e.target.vy-=fy;
    }
    for (const n of nodes) {
      n.vx+=(W/2-n.x)*0.01; n.vy+=(H/2-n.y)*0.01;
      n.vx*=0.85; n.vy*=0.85;
      n.x+=n.vx; n.y+=n.vy;
      n.x=Math.max(50,Math.min(W-50,n.x));
      n.y=Math.max(50,Math.min(H-50,n.y));
    }
  }

  ctx.clearRect(0,0,W,H);
  // Edges
  for (const e of edges) {
    ctx.beginPath();
    ctx.moveTo(e.source.x, e.source.y);
    ctx.lineTo(e.target.x, e.target.y);
    ctx.strokeStyle='rgba(88,166,255,0.15)';
    ctx.lineWidth=1;
    ctx.stroke();
  }
  // Nodes
  for (const n of nodes) {
    const col = TYPE_COLORS[n.type]||TYPE_COLORS.other;
    // Glow
    ctx.beginPath();
    ctx.arc(n.x,n.y,n.size+4,0,Math.PI*2);
    ctx.fillStyle=col.replace(')',',0.08)').replace('rgb','rgba');
    ctx.fill();
    // Node
    ctx.beginPath();
    ctx.arc(n.x,n.y,n.size,0,Math.PI*2);
    ctx.fillStyle=col;
    ctx.fill();
    // Label
    ctx.fillStyle='rgba(230,237,243,0.6)';
    ctx.font='10px -apple-system, sans-serif';
    ctx.textAlign='center';
    ctx.fillText(n.label, n.x, n.y+n.size+14);
  }
}

// File preview
async function previewFile(path) {
  document.getElementById('modal-title').textContent = path;
  document.getElementById('modal-body').textContent = 'Loading...';
  document.getElementById('modal-overlay').classList.add('active');
  try {
    const res = await fetch('/api/file?path='+encodeURIComponent(path));
    const data = await res.json();
    document.getElementById('modal-body').textContent = data.content;
  } catch(e) {
    document.getElementById('modal-body').textContent = 'Error loading file.';
  }
}

function closeModal() {
  document.getElementById('modal-overlay').classList.remove('active');
}

function esc(s) {
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

// ── Folder Picker ──

let fpCurrentPath = '';

function openFolderPicker() {
  document.getElementById('fp-overlay').classList.add('active');
  browseTo(DATA ? DATA.base_path : '');
}

function closeFolderPicker() {
  document.getElementById('fp-overlay').classList.remove('active');
}

async function browseTo(path) {
  try {
    const res = await fetch('/api/browse?path=' + encodeURIComponent(path || ''));
    const data = await res.json();
    fpCurrentPath = data.current;
    document.getElementById('fp-path-input').value = data.current;

    let html = '';
    // Parent directory
    if (data.parent) {
      html += `<div class="fp-item parent" onclick="browseTo('${esc(data.parent)}')">
        <span class="fp-item-icon">&#11176;</span>
        <span class="fp-item-name">..</span>
      </div>`;
    }
    // Directories
    for (const d of data.dirs) {
      const badges = [];
      if (d.has_wiki) badges.push('<span class="fp-item-badge">wiki</span>');
      else if (d.has_md) badges.push('<span class="fp-item-badge md">md</span>');
      html += `<div class="fp-item" onclick="browseTo('${esc(d.path)}')">
        <span class="fp-item-icon">&#128193;</span>
        <span class="fp-item-name">${esc(d.name)}</span>
        ${badges.join('')}
      </div>`;
    }
    if (!data.dirs.length && !data.parent) {
      html += '<div class="empty-state" style="min-height:100px"><div class="icon">&#128193;</div>No subfolders</div>';
    }
    document.getElementById('fp-list').innerHTML = html;

    // Footer info
    let info = '';
    if (data.is_wiki) info = 'Wiki structure detected';
    else if (data.has_md) info = `${data.md_count} markdown files`;
    else info = `${data.files_count} files`;
    document.getElementById('fp-info').textContent = info;

  } catch(e) {
    document.getElementById('fp-list').innerHTML = '<div class="empty-state">Error browsing folder</div>';
  }
}

async function selectCurrentFolder() {
  const path = fpCurrentPath || document.getElementById('fp-path-input').value;
  if (!path) return;
  try {
    const res = await fetch('/api/switch?path=' + encodeURIComponent(path));
    const data = await res.json();
    if (data.ok) {
      closeFolderPicker();
      // Force immediate refresh
      DATA = null;
      graphNeedsRedraw = true;
      await fetchData();
    }
  } catch(e) {
    alert('Failed to switch folder');
  }
}

// ── Boot ──
fetchData();
setInterval(fetchData, 3000);
window.addEventListener('resize', ()=>{ graphNeedsRedraw=true; });
document.addEventListener('keydown', e=>{
  if(e.key==='Escape') {
    closeModal();
    closeFolderPicker();
  }
});
</script>
</body>
</html>"""


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="LLM Wiki — Live Dashboard Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
               "  python3 dashboard.py                     # current directory\n"
               "  python3 dashboard.py ~/my-wiki            # specific folder\n"
               "  python3 dashboard.py /path/to/kb -p 8080  # custom port\n"
    )
    parser.add_argument("folder", nargs="?", default=".",
                        help="Path to the knowledge base folder (default: current directory)")
    parser.add_argument("-p", "--port", type=int, default=3333,
                        help="Port to serve on (default: 3333)")
    parser.add_argument("--no-open", action="store_true",
                        help="Don't auto-open browser")
    args = parser.parse_args()

    folder = Path(args.folder).resolve()
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a directory", file=sys.stderr)
        sys.exit(1)

    DashboardHandler.base_dir = str(folder)
    server = HTTPServer(("127.0.0.1", args.port), DashboardHandler)

    url = f"http://localhost:{args.port}"
    print(f"  LLM Wiki Dashboard")
    print(f"  Watching: {folder}")
    print(f"  Server:   {url}")
    print(f"  Press Ctrl+C to stop\n")

    if not args.no_open:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.shutdown()


if __name__ == "__main__":
    main()
