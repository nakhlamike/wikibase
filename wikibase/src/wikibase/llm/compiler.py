"""WikiCompiler — turns parsed documents into wiki pages via multi-step LLM calls.

This is the core intelligence layer. It orchestrates the LLM calls needed to
analyze a document, generate wiki pages, and find cross-references.
"""

from __future__ import annotations

import logging
from typing import Any

from wikibase.config import WikiBaseConfig
from wikibase.llm.client import LLMClient, LLMUsage
from wikibase.llm.prompts import (
    ANALYZE_DOCUMENT_PROMPT,
    CROSS_REFERENCE_PROMPT,
    GENERATE_PAGES_PROMPT,
)
from wikibase.llm.schemas import (
    DocumentAnalysis,
    GeneratedPage,
    IngestPlan,
    LinkSuggestion,
)
from wikibase.models.page import WikiLink

logger = logging.getLogger(__name__)


class WikiCompiler:
    """Transforms raw documents into structured wiki pages through LLM analysis.

    The compilation pipeline has three phases:
    1. analyze_document — extract entities, concepts, claims from raw text
    2. generate_pages — produce source summary + entity + concept pages
    3. find_cross_references — discover links between new and existing pages

    Each phase makes one or more LLM calls and tracks token usage.
    """

    def __init__(self, llm_client: LLMClient, config: WikiBaseConfig):
        self._llm = llm_client
        self._config = config

    async def analyze_document(
        self,
        parsed_text: str,
        metadata: dict[str, Any] | None = None,
    ) -> tuple[DocumentAnalysis, LLMUsage]:
        """Phase 1: Analyze a parsed document to extract structured information.

        Args:
            parsed_text: Full text of the parsed document.
            metadata: Optional metadata from the parser (filename, content_type, etc.).

        Returns:
            Tuple of (DocumentAnalysis, LLMUsage).
        """
        metadata = metadata or {}
        context_parts = []
        if metadata.get("filename"):
            context_parts.append(f"Filename: {metadata['filename']}")
        if metadata.get("content_type"):
            context_parts.append(f"Content type: {metadata['content_type']}")
        if metadata.get("word_count"):
            context_parts.append(f"Word count: {metadata['word_count']}")

        context_header = "\n".join(context_parts)
        user_content = f"{context_header}\n\n---\n\n{parsed_text}" if context_parts else parsed_text

        # Truncate very long documents to fit context window
        max_chars = 180_000  # ~45k tokens, leaving room for system + response
        if len(user_content) > max_chars:
            user_content = user_content[:max_chars] + "\n\n[... document truncated for analysis ...]"

        analysis, usage = self._llm.complete_structured(
            system=ANALYZE_DOCUMENT_PROMPT,
            messages=[{"role": "user", "content": user_content}],
            schema=DocumentAnalysis,
            model=self._config.ingest_model,
            max_tokens=4096,
        )

        logger.info(
            "Document analysis complete: %d claims, %d entities, %d concepts, %d tags",
            len(analysis.key_claims),
            len(analysis.entities),
            len(analysis.concepts),
            len(analysis.tags),
        )
        return analysis, usage

    async def generate_pages(
        self,
        analysis: DocumentAnalysis,
        existing_pages: list[dict[str, Any]],
        source_filename: str,
    ) -> tuple[list[GeneratedPage], LLMUsage]:
        """Phase 2: Generate wiki pages from a document analysis.

        Args:
            analysis: Output from analyze_document.
            existing_pages: List of dicts with at least 'title', 'type', 'slug'
                for every page currently in the tenant's wiki.
            source_filename: Filename of the source document (for source references).

        Returns:
            Tuple of (list of GeneratedPage, LLMUsage).
        """
        # Format existing pages for the prompt
        existing_pages_text = self._format_existing_pages(existing_pages)

        prompt = GENERATE_PAGES_PROMPT.format(existing_pages=existing_pages_text)

        # Build the analysis summary as user input
        analysis_text = self._format_analysis(analysis, source_filename)

        plan, usage = self._llm.complete_structured(
            system=prompt,
            messages=[{"role": "user", "content": analysis_text}],
            schema=IngestPlan,
            model=self._config.ingest_model,
            max_tokens=8192,
        )

        # Collect all pages from the plan
        pages: list[GeneratedPage] = [plan.source_page]
        pages.extend(plan.entity_pages)
        pages.extend(plan.concept_pages)

        # Ensure source filename is in all pages' sources
        for page in pages:
            if source_filename not in page.sources:
                page.sources.append(source_filename)

        logger.info(
            "Generated %d pages: 1 source, %d entity, %d concept",
            len(pages),
            len(plan.entity_pages),
            len(plan.concept_pages),
        )
        return pages, usage

    async def find_cross_references(
        self,
        new_pages: list[GeneratedPage],
        existing_pages: list[dict[str, Any]],
    ) -> tuple[list[LinkSuggestion], LLMUsage]:
        """Phase 3: Discover cross-reference links between new and existing pages.

        Args:
            new_pages: Pages just generated in Phase 2.
            existing_pages: All existing pages in the tenant's wiki.

        Returns:
            Tuple of (list of LinkSuggestion, LLMUsage).
        """
        # Format new pages for the prompt
        new_pages_text = "\n\n".join(
            f"### {p.title} ({p.page_type.value})\n{p.content[:500]}..."
            if len(p.content) > 500 else f"### {p.title} ({p.page_type.value})\n{p.content}"
            for p in new_pages
        )

        existing_pages_text = self._format_existing_pages(existing_pages)

        prompt = CROSS_REFERENCE_PROMPT.format(
            new_pages=new_pages_text,
            existing_pages=existing_pages_text,
        )

        # Use a lighter model for cross-referencing when there are few pages
        model = self._config.ingest_model

        # Ask for a list of link suggestions
        from wikibase.llm.schemas import LinkSuggestion as LinkSuggestionSchema

        class LinkSuggestionList(LinkSuggestionSchema.__class__.__bases__[0]):
            """Wrapper to get a list of link suggestions."""
            suggestions: list[LinkSuggestionSchema] = []

        # Actually, we need a proper wrapper
        from pydantic import BaseModel, Field

        class CrossRefResult(BaseModel):
            suggestions: list[LinkSuggestion] = Field(
                default_factory=list,
                description="List of suggested cross-reference links",
            )

        result, usage = self._llm.complete_structured(
            system=prompt,
            messages=[{
                "role": "user",
                "content": "Analyze the new and existing pages and suggest cross-reference links.",
            }],
            schema=CrossRefResult,
            model=model,
            max_tokens=4096,
        )

        logger.info("Found %d cross-reference suggestions", len(result.suggestions))
        return result.suggestions, usage

    def _format_existing_pages(self, pages: list[dict[str, Any]]) -> str:
        """Format existing pages into a readable list for LLM context."""
        if not pages:
            return "(No existing pages in the wiki yet.)"

        lines = []
        for p in pages:
            tags = ", ".join(p.get("tags", []))
            line = f"- **{p['title']}** ({p.get('type', 'unknown')})"
            if tags:
                line += f" [tags: {tags}]"
            lines.append(line)

        return "\n".join(lines)

    def _format_analysis(self, analysis: DocumentAnalysis, source_filename: str) -> str:
        """Format a DocumentAnalysis into readable text for the page generation prompt."""
        parts = [
            f"# Document Analysis: {analysis.title}",
            f"Source filename: {source_filename}",
        ]

        if analysis.authors:
            parts.append(f"Authors: {', '.join(analysis.authors)}")
        if analysis.publication_date:
            parts.append(f"Date: {analysis.publication_date}")
        if analysis.url:
            parts.append(f"URL: {analysis.url}")

        parts.append(f"\n## Summary\n{analysis.summary}")

        if analysis.key_claims:
            parts.append("\n## Key Claims")
            for i, claim in enumerate(analysis.key_claims, 1):
                parts.append(f"{i}. **{claim.claim}** [{claim.confidence}]")
                parts.append(f"   Evidence: {claim.evidence}")

        if analysis.entities:
            parts.append("\n## Entities")
            for ent in analysis.entities:
                aliases = f" (aka: {', '.join(ent.aliases)})" if ent.aliases else ""
                parts.append(f"- **{ent.name}** ({ent.entity_type}){aliases}: {ent.description}")

        if analysis.concepts:
            parts.append("\n## Concepts")
            for concept in analysis.concepts:
                related = f" (related: {', '.join(concept.related_concepts)})" if concept.related_concepts else ""
                parts.append(f"- **{concept.name}**{related}: {concept.description}")

        if analysis.tags:
            parts.append(f"\n## Tags\n{', '.join(analysis.tags)}")

        if analysis.notable_quotes:
            parts.append("\n## Notable Quotes")
            for q in analysis.notable_quotes:
                parts.append(f'> "{q}"')

        return "\n".join(parts)
