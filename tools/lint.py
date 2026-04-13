#!/usr/bin/env python3
"""
Wiki Lint Tool
Health-check the LLM Wiki for issues: broken links, orphans,
missing frontmatter, stale pages, and more.
"""

import argparse
import re
import sys
from datetime import datetime, timedelta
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
    return sorted(f for f in WIKI_DIR.rglob("*.md") if not f.name.startswith("._"))


def extract_wikilinks(text):
    return re.findall(r"\[\[([^\]]+)\]\]", text)


class LintReport:
    def __init__(self):
        self.issues = []

    def add(self, severity, category, message, file=None):
        self.issues.append({
            "severity": severity,
            "category": category,
            "message": message,
            "file": file,
        })

    def print_report(self):
        if not self.issues:
            print("Wiki is healthy. No issues found.")
            return

        by_severity = {"error": [], "warning": [], "info": []}
        for issue in self.issues:
            by_severity[issue["severity"]].append(issue)

        total = len(self.issues)
        errors = len(by_severity["error"])
        warnings = len(by_severity["warning"])
        infos = len(by_severity["info"])

        print(f"=== Wiki Lint Report ===")
        print(f"Total issues: {total} ({errors} errors, {warnings} warnings, {infos} info)\n")

        for sev in ["error", "warning", "info"]:
            items = by_severity[sev]
            if not items:
                continue
            icon = {"error": "x", "warning": "!", "info": "i"}[sev]
            print(f"[{icon}] {sev.upper()} ({len(items)})")
            for item in items:
                loc = f"  {item['file']}: " if item["file"] else "  "
                print(f"  [{item['category']}] {item['message']}")
                if item["file"]:
                    print(f"    -> {item['file']}")
            print()


def check_broken_links(report):
    """Check for wikilinks that don't resolve."""
    all_titles = set()
    for fp in get_wiki_files():
        fm, _ = parse_frontmatter(fp)
        all_titles.add(fm.get("title", fp.stem))

    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        rel = str(fp.relative_to(WIKI_DIR))
        for link in extract_wikilinks(text):
            if link not in all_titles:
                report.add("error", "broken-link",
                           f"Wikilink [[{link}]] does not resolve to any page", rel)


def check_orphans(report):
    """Check for pages with no inbound links."""
    all_pages = {}
    all_links = set()
    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        title = fm.get("title", fp.stem)
        rel = str(fp.relative_to(WIKI_DIR))
        all_pages[rel] = title
        for link in extract_wikilinks(text):
            all_links.add(link)

    skip = {"index.md", "log.md", "overview.md"}
    for rel, title in all_pages.items():
        if rel in skip:
            continue
        if title not in all_links:
            report.add("warning", "orphan",
                       f"Page '{title}' has no inbound links", rel)


def check_frontmatter(report):
    """Check for missing or incomplete frontmatter."""
    required = {"title", "type", "created"}
    skip = {"index.md", "log.md"}
    for fp in get_wiki_files():
        rel = str(fp.relative_to(WIKI_DIR))
        if rel in skip:
            continue
        fm, text = parse_frontmatter(fp)
        if not fm:
            report.add("error", "frontmatter",
                       "Missing YAML frontmatter", rel)
            continue
        for field in required:
            if field not in fm:
                report.add("warning", "frontmatter",
                           f"Missing frontmatter field: {field}", rel)


def check_empty_pages(report):
    """Check for pages with very little content."""
    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        # Strip frontmatter
        content = text
        if text.startswith("---"):
            end = text.find("---", 3)
            if end != -1:
                content = text[end + 3:].strip()
        word_count = len(content.split())
        if word_count < 20:
            rel = str(fp.relative_to(WIKI_DIR))
            report.add("info", "thin-content",
                       f"Page has only {word_count} words of content", rel)


def check_contradictions(report):
    """Find pages with contradiction callouts that may need resolution."""
    for fp in get_wiki_files():
        fm, text = parse_frontmatter(fp)
        if "> [!warning] Contradiction" in text or "> [!warning] contradiction" in text.lower():
            rel = str(fp.relative_to(WIKI_DIR))
            report.add("info", "contradiction",
                       "Page contains unresolved contradiction callout", rel)


def check_missing_see_also(report):
    """Pages that have no See Also section and no outbound links."""
    skip = {"index.md", "log.md"}
    for fp in get_wiki_files():
        rel = str(fp.relative_to(WIKI_DIR))
        if rel in skip:
            continue
        fm, text = parse_frontmatter(fp)
        links = extract_wikilinks(text)
        if not links and "## See Also" not in text:
            report.add("info", "connectivity",
                       "Page has no outbound wikilinks or See Also section", rel)


def main():
    parser = argparse.ArgumentParser(description="Lint the LLM Wiki")
    parser.add_argument("--broken-links", action="store_true", help="Check broken links only")
    parser.add_argument("--orphans", action="store_true", help="Check orphans only")
    parser.add_argument("--frontmatter", action="store_true", help="Check frontmatter only")
    args = parser.parse_args()

    report = LintReport()

    if args.broken_links:
        check_broken_links(report)
    elif args.orphans:
        check_orphans(report)
    elif args.frontmatter:
        check_frontmatter(report)
    else:
        check_broken_links(report)
        check_orphans(report)
        check_frontmatter(report)
        check_empty_pages(report)
        check_contradictions(report)
        check_missing_see_also(report)

    report.print_report()


if __name__ == "__main__":
    main()
