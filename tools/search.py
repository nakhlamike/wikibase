#!/usr/bin/env python3
"""
Wiki Search Tool
Full-text search, tag search, backlink detection, and orphan finding
for the LLM Wiki knowledge base.
"""

import argparse
import os
import re
import sys
from pathlib import Path

WIKI_DIR = Path(__file__).resolve().parent.parent / "wiki"


def parse_frontmatter(filepath):
    """Extract YAML frontmatter from a markdown file."""
    text = filepath.read_text(encoding="utf-8")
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


def get_wiki_files():
    """Get all markdown files in the wiki directory (skip macOS ._ files)."""
    return sorted(f for f in WIKI_DIR.rglob("*.md") if not f.name.startswith("._"))


def extract_wikilinks(text):
    """Extract all [[wikilinks]] from text."""
    return re.findall(r"\[\[([^\]]+)\]\]", text)


def search_fulltext(query, page_type=None):
    """Search wiki pages for a text query."""
    query_lower = query.lower()
    results = []
    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        if page_type and fm.get("type", "") != page_type:
            continue
        if query_lower in text.lower():
            lines = text.split("\n")
            matches = []
            for i, line in enumerate(lines, 1):
                if query_lower in line.lower():
                    matches.append((i, line.strip()))
            rel = fp.relative_to(WIKI_DIR)
            results.append((str(rel), fm.get("title", rel.stem), matches))
    return results


def search_tags(tags):
    """Search wiki pages by tags."""
    tag_set = {t.strip().lower() for t in tags.split(",")}
    results = []
    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        raw_tags = fm.get("tags", "")
        # Parse tags from frontmatter (handles [tag1, tag2] format)
        page_tags = {t.strip().lower().strip("[]") for t in raw_tags.split(",")} if raw_tags else set()
        if tag_set & page_tags:
            rel = fp.relative_to(WIKI_DIR)
            results.append((str(rel), fm.get("title", rel.stem), sorted(tag_set & page_tags)))
    return results


def find_orphans():
    """Find pages with no inbound wikilinks from other pages."""
    all_pages = {}
    all_links = set()
    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        title = fm.get("title", fp.stem)
        rel = str(fp.relative_to(WIKI_DIR))
        all_pages[rel] = title
        for link in extract_wikilinks(text):
            all_links.add(link)

    orphans = []
    skip = {"index.md", "log.md", "overview.md"}
    for rel, title in all_pages.items():
        if rel in skip:
            continue
        if title not in all_links:
            orphans.append((rel, title))
    return orphans


def find_backlinks(page_title):
    """Find all pages that link to a given page title."""
    results = []
    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        links = extract_wikilinks(text)
        if page_title in links:
            rel = str(fp.relative_to(WIKI_DIR))
            results.append((rel, fm.get("title", fp.stem)))
    return results


def find_broken_links():
    """Find wikilinks that don't resolve to any page."""
    all_titles = set()
    for fp in get_wiki_files():
        fm, _ = parse_frontmatter(fp)
        all_titles.add(fm.get("title", fp.stem))

    broken = []
    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        for link in extract_wikilinks(text):
            if link not in all_titles:
                rel = str(fp.relative_to(WIKI_DIR))
                broken.append((rel, link))
    return broken


def main():
    parser = argparse.ArgumentParser(description="Search the LLM Wiki")
    parser.add_argument("query", nargs="?", help="Full-text search query")
    parser.add_argument("--tags", help="Comma-separated tags to search for")
    parser.add_argument("--type", choices=["source", "entity", "concept", "analysis", "synthesis"],
                        help="Filter by page type")
    parser.add_argument("--orphans", action="store_true", help="Find orphan pages (no inbound links)")
    parser.add_argument("--backlinks", metavar="TITLE", help="Find pages linking to TITLE")
    parser.add_argument("--broken-links", action="store_true", help="Find broken wikilinks")
    parser.add_argument("--stats", action="store_true", help="Show wiki statistics")

    args = parser.parse_args()

    if args.stats:
        files = get_wiki_files()
        types = {}
        total_links = 0
        total_words = 0
        for fp in files:
            fm, text = parse_frontmatter(fp)
            t = fm.get("type", "other")
            types[t] = types.get(t, 0) + 1
            total_links += len(extract_wikilinks(text))
            total_words += len(text.split())
        print(f"=== Wiki Statistics ===")
        print(f"Total pages: {len(files)}")
        print(f"Total words: {total_words:,}")
        print(f"Total wikilinks: {total_links}")
        print(f"\nBy type:")
        for t, count in sorted(types.items()):
            print(f"  {t}: {count}")
        return

    if args.orphans:
        orphans = find_orphans()
        if orphans:
            print(f"=== Orphan Pages ({len(orphans)}) ===")
            for rel, title in orphans:
                print(f"  {rel} — {title}")
        else:
            print("No orphan pages found.")
        return

    if args.broken_links:
        broken = find_broken_links()
        if broken:
            print(f"=== Broken Wikilinks ({len(broken)}) ===")
            for rel, link in broken:
                print(f"  {rel} -> [[{link}]]")
        else:
            print("No broken wikilinks found.")
        return

    if args.backlinks:
        results = find_backlinks(args.backlinks)
        if results:
            print(f"=== Pages linking to '{args.backlinks}' ({len(results)}) ===")
            for rel, title in results:
                print(f"  {rel} — {title}")
        else:
            print(f"No pages link to '{args.backlinks}'.")
        return

    if args.tags:
        results = search_tags(args.tags)
        if results:
            print(f"=== Tag Search: {args.tags} ({len(results)} results) ===")
            for rel, title, matched in results:
                print(f"  {rel} — {title} (tags: {', '.join(matched)})")
        else:
            print(f"No pages with tags: {args.tags}")
        return

    if args.query:
        results = search_fulltext(args.query, page_type=args.type)
        if results:
            print(f"=== Search: '{args.query}' ({len(results)} results) ===")
            for rel, title, matches in results:
                print(f"\n  {rel} — {title}")
                for lineno, line in matches[:3]:
                    print(f"    L{lineno}: {line[:120]}")
                if len(matches) > 3:
                    print(f"    ... and {len(matches) - 3} more matches")
        else:
            type_msg = f" (type={args.type})" if args.type else ""
            print(f"No results for '{args.query}'{type_msg}.")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
