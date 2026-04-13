#!/usr/bin/env python3
"""
Ingest Helper
Scans the raw/ directory and reports which sources have been ingested
and which are pending. Helps the LLM agent know what needs processing.
"""

import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw"
WIKI_SOURCES_DIR = BASE_DIR / "wiki" / "sources"


def get_raw_sources():
    """List all files in raw/ (excluding assets/ subdirectory)."""
    sources = []
    for fp in sorted(RAW_DIR.iterdir()):
        if fp.is_file() and not fp.name.startswith("."):
            sources.append(fp)
        elif fp.is_dir() and fp.name != "assets":
            for child in sorted(fp.rglob("*")):
                if child.is_file() and not child.name.startswith("."):
                    sources.append(child)
    return sources


def get_ingested_sources():
    """List source filenames mentioned in wiki/sources/ pages."""
    ingested = set()
    if not WIKI_SOURCES_DIR.exists():
        return ingested
    for fp in WIKI_SOURCES_DIR.glob("*.md"):
        text = fp.read_text(encoding="utf-8")
        # Look for source references in frontmatter or body
        refs = re.findall(r"raw/([^\s\]\"']+)", text)
        ingested.update(refs)
        # Also match by the source page filename pattern
        ingested.add(fp.stem)
    return ingested


def slugify(name):
    """Convert a filename to a wiki-slug."""
    name = Path(name).stem.lower()
    name = re.sub(r"[^a-z0-9]+", "-", name)
    return name.strip("-")


def main():
    raw_sources = get_raw_sources()
    ingested = get_ingested_sources()

    if not raw_sources:
        print("No source files found in raw/")
        print("Drop articles, papers, or notes into raw/ to get started.")
        return

    pending = []
    done = []

    for fp in raw_sources:
        rel = str(fp.relative_to(RAW_DIR))
        slug = slugify(fp.name)
        if rel in ingested or slug in ingested or fp.name in ingested:
            done.append(rel)
        else:
            pending.append(rel)

    print(f"=== Ingest Status ===")
    print(f"Total raw sources: {len(raw_sources)}")
    print(f"Ingested: {len(done)}")
    print(f"Pending: {len(pending)}")

    if pending:
        print(f"\n--- Pending Sources ---")
        for src in pending:
            size_kb = (RAW_DIR / src).stat().st_size / 1024
            print(f"  [ ] {src} ({size_kb:.1f} KB)")

    if done:
        print(f"\n--- Ingested Sources ---")
        for src in done:
            print(f"  [x] {src}")

    if pending:
        print(f"\nTo ingest, tell the LLM: \"Ingest raw/{pending[0]}\"")


if __name__ == "__main__":
    main()
