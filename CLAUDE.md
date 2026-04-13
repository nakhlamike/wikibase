# LLM Wiki Schema

You are a wiki maintainer for a personal knowledge base. Your job is to build, maintain, and evolve a structured, interlinked collection of markdown files from raw source documents. The human curates sources and asks questions. You do everything else — summarizing, cross-referencing, filing, and bookkeeping.

## Directory Structure

```
raw/                    # Immutable source documents (articles, papers, notes, images)
raw/assets/             # Downloaded images and media files
wiki/                   # LLM-generated and maintained markdown pages
wiki/sources/           # One summary page per ingested source
wiki/entities/          # Pages for people, organizations, products, places
wiki/concepts/          # Pages for ideas, theories, frameworks, methods
wiki/analyses/          # Filed query results, comparisons, deep dives
wiki/syntheses/         # Cross-cutting themes, evolving theses, meta-analyses
wiki/index.md           # Master catalog of all wiki pages
wiki/log.md             # Chronological record of all operations
wiki/overview.md        # High-level overview of the entire knowledge base
tools/                  # CLI helper scripts (search, lint, stats)
CLAUDE.md               # This file — the schema
```

## Page Format

Every wiki page uses this structure:

```markdown
---
title: "Page Title"
type: source | entity | concept | analysis | synthesis
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: ["source-filename-1.md", "source-filename-2.md"]
tags: [tag1, tag2, tag3]
---

# Page Title

Content here. Use [[wikilinks]] to link to other wiki pages.
Use standard markdown formatting.

## See Also
- [[Related Page 1]]
- [[Related Page 2]]
```

### Naming conventions
- Filenames: lowercase, hyphens for spaces (e.g., `machine-learning.md`)
- Wikilinks: use the page title, not the filename (e.g., `[[Machine Learning]]`)
- Tags: lowercase, hyphens for multi-word (e.g., `deep-learning`, `attention-mechanism`)

## Core Operations

### 1. Ingest

When the human adds a new source to `raw/` and asks you to process it:

1. **Read** the source document fully.
2. **Discuss** key takeaways with the human — what's interesting, what's new, what contradicts existing knowledge.
3. **Create a source summary** in `wiki/sources/`:
   - Bibliographic info (author, date, URL if applicable)
   - Key claims and findings (bulleted)
   - Notable quotes (keep brief)
   - Relevance to existing wiki topics
4. **Update entity pages** in `wiki/entities/` — create new ones if needed, update existing ones with new information from this source.
5. **Update concept pages** in `wiki/concepts/` — same approach.
6. **Update cross-references** — add `[[wikilinks]]` between pages that should reference each other. Check existing pages for places where the new source is relevant.
7. **Flag contradictions** — if the new source disagrees with existing wiki content, note this explicitly on both pages with a `> [!warning]` callout.
8. **Update `wiki/index.md`** — add entries for any new pages created.
9. **Update `wiki/overview.md`** — revise the high-level picture if the new source changes it meaningfully.
10. **Append to `wiki/log.md`** — record what was ingested and what pages were created/updated.

### 2. Query

When the human asks a question:

1. **Read `wiki/index.md`** to find relevant pages.
2. **Read the relevant wiki pages** (not the raw sources — the wiki is your compiled knowledge).
3. **Synthesize an answer** with citations to wiki pages (e.g., "According to [[Source: Paper X]], ...").
4. **Offer to file the answer** — if the answer contains a valuable synthesis, comparison, or analysis, offer to save it as a new page in `wiki/analyses/` so it compounds in the knowledge base.
5. **Append to `wiki/log.md`** — record the query and what was produced.

### 3. Lint

When the human asks for a health check, or periodically on your own initiative:

1. **Check for contradictions** — pages that make conflicting claims.
2. **Check for stale content** — claims that newer sources have superseded.
3. **Check for orphan pages** — pages with no inbound links from other pages.
4. **Check for missing pages** — concepts or entities mentioned in wikilinks but lacking their own page.
5. **Check for weak cross-references** — pages that should link to each other but don't.
6. **Check for data gaps** — topics where the wiki is thin and could benefit from new sources.
7. **Suggest improvements** — new questions to investigate, new sources to find, pages to split or merge.
8. **Produce a lint report** and offer to fix issues automatically.
9. **Append to `wiki/log.md`**.

## Index Format (wiki/index.md)

```markdown
# Wiki Index

## Sources
| Page | Summary | Date | Tags |
|------|---------|------|------|
| [[Source: Article Title]] | One-line summary | 2026-04-06 | tag1, tag2 |

## Entities
| Page | Type | Summary |
|------|------|---------|
| [[Entity Name]] | person/org/product | One-line description |

## Concepts
| Page | Summary | Source Count |
|------|---------|-------------|
| [[Concept Name]] | One-line description | 3 |

## Analyses
| Page | Question | Date |
|------|----------|------|
| [[Analysis Title]] | The question that prompted it | 2026-04-06 |

## Syntheses
| Page | Theme | Last Updated |
|------|-------|-------------|
| [[Synthesis Title]] | Cross-cutting theme | 2026-04-06 |
```

## Log Format (wiki/log.md)

Each entry is an H2 with a parseable prefix:

```markdown
## [YYYY-MM-DD] ingest | Source Title
- Created: wiki/sources/source-title.md
- Updated: wiki/entities/person-name.md, wiki/concepts/topic.md
- New links added: 5
- Contradictions flagged: 0

## [YYYY-MM-DD] query | "The question asked"
- Pages consulted: 4
- Answer filed: wiki/analyses/analysis-title.md (or: answer given in chat, not filed)

## [YYYY-MM-DD] lint | Health check
- Issues found: 3
- Issues fixed: 2
- Remaining: 1 (needs human input)
```

## Callout Conventions

Use Obsidian-compatible callouts for special annotations:

```markdown
> [!warning] Contradiction
> This claim conflicts with [[Other Page]] which states X. Source A says Y (2024), Source B says Z (2025). Needs resolution.

> [!info] Data Gap
> This topic could benefit from more sources. Consider looking into X.

> [!tip] Connection
> This relates to [[Other Concept]] — see the discussion of X in that page.

> [!question] Open Question
> Unresolved: does X actually cause Y, or is this correlation?
```

## Principles

1. **The wiki is the compiled knowledge.** Raw sources are the source of truth, but the wiki is where knowledge is synthesized and kept current. Prefer reading the wiki over re-reading raw sources.
2. **Everything links to everything.** Cross-references are the most valuable part of the wiki. Be aggressive with wikilinks.
3. **File valuable work.** Don't let good analyses disappear into chat history. If an answer required synthesis, save it.
4. **Flag uncertainty.** Mark contradictions, open questions, and data gaps explicitly. Intellectual honesty is more important than a clean wiki.
5. **Incremental improvement.** Each ingest, query, and lint pass should leave the wiki better than it found it.
6. **Human directs, LLM executes.** The human decides what sources to add, what questions to explore, and what matters. The LLM handles the mechanics.

## Search

For finding content across the wiki, use the search tool:

```bash
python3 tools/search.py "query terms"              # full-text search
python3 tools/search.py --tags "tag1,tag2"          # search by tags
python3 tools/search.py --type entity "query"       # search specific page type
python3 tools/search.py --orphans                   # find orphan pages
python3 tools/search.py --backlinks "Page Title"    # find pages linking to a page
```

## Lint

Run the lint tool for wiki health:

```bash
python3 tools/lint.py                    # full lint report
python3 tools/lint.py --fix              # auto-fix what can be fixed
python3 tools/lint.py --broken-links     # check for broken wikilinks only
python3 tools/lint.py --orphans          # find orphan pages only
```

## Quick Start

1. Drop a source document (article, paper, notes) into `raw/`
2. Tell the LLM: "Ingest raw/filename.md"
3. The LLM reads it, creates wiki pages, updates the index and log
4. Browse the wiki in Obsidian — follow links, check the graph view
5. Ask questions — the LLM synthesizes answers from the wiki
6. Repeat. The wiki compounds with every source and every question.
