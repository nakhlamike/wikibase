"""WikiQuerier — tiered query answering system.

Implements the three-tier query strategy:
  - lookup: Direct wiki search, no LLM call
  - medium: Search + Haiku formats the answer
  - complex: Search + Sonnet synthesizes across pages
"""

from __future__ import annotations

import logging
from typing import Any

from wikibase.config import LLMModel, WikiBaseConfig
from wikibase.llm.client import LLMClient, LLMUsage
from wikibase.llm.prompts import QUERY_ANSWER_PROMPT, QUERY_CLASSIFY_PROMPT
from wikibase.llm.schemas import FormattedAnswer, QueryAnalysis, QueryTierEnum
from wikibase.models.query import QueryResult, QueryTier

logger = logging.getLogger(__name__)


# Map schema tiers to model tiers
_TIER_TO_QUERY_TIER: dict[QueryTierEnum, QueryTier] = {
    QueryTierEnum.LOOKUP: QueryTier.LOOKUP,
    QueryTierEnum.MEDIUM: QueryTier.MEDIUM,
    QueryTierEnum.COMPLEX: QueryTier.COMPLEX,
}


class WikiQuerier:
    """Answers user questions using the wiki knowledge base.

    The query pipeline:
    1. classify_query — determine tier and identify relevant pages
    2. answer_query — generate a formatted answer (for medium/complex tiers)

    For lookup tier, the manager returns the matched page directly without
    an LLM call.
    """

    def __init__(self, llm_client: LLMClient, config: WikiBaseConfig):
        self._llm = llm_client
        self._config = config

    async def classify_query(
        self,
        question: str,
        page_titles: list[str],
    ) -> tuple[QueryAnalysis, LLMUsage]:
        """Classify a query and identify relevant pages.

        Uses Haiku for speed since classification is a lightweight task.

        Args:
            question: The user's question.
            page_titles: All wiki page titles for the tenant.

        Returns:
            Tuple of (QueryAnalysis, LLMUsage).
        """
        # Format page titles grouped by type for easier model comprehension
        titles_text = "\n".join(f"- {title}" for title in sorted(page_titles))

        prompt = QUERY_CLASSIFY_PROMPT.format(page_titles=titles_text)

        analysis, usage = self._llm.complete_structured(
            system=prompt,
            messages=[{"role": "user", "content": question}],
            schema=QueryAnalysis,
            model=LLMModel.HAIKU,
            max_tokens=1024,
        )

        logger.info(
            "Query classified: tier=%s, relevant_pages=%d, search_queries=%d",
            analysis.tier.value,
            len(analysis.relevant_pages),
            len(analysis.search_queries),
        )
        return analysis, usage

    async def answer_query(
        self,
        question: str,
        relevant_pages: list[dict[str, Any]],
        tier: QueryTier,
    ) -> tuple[QueryResult, LLMUsage]:
        """Generate an answer from relevant wiki pages.

        Model selection is based on tier:
        - MEDIUM: uses Haiku (fast, cheap)
        - COMPLEX: uses Sonnet (more capable)
        - LOOKUP: should not call this method (handled by manager)

        Args:
            question: The user's question.
            relevant_pages: List of page dicts with 'title', 'content', 'type', 'sources'.
            tier: The query tier from classification.

        Returns:
            Tuple of (QueryResult, LLMUsage).

        Raises:
            ValueError: If tier is LOOKUP (should be handled without LLM).
        """
        if tier == QueryTier.LOOKUP:
            raise ValueError(
                "LOOKUP tier queries should be answered by returning wiki pages "
                "directly, without an LLM call. Use the manager's search method."
            )

        # Select model based on tier
        model = (
            self._config.query_model_simple
            if tier == QueryTier.MEDIUM
            else self._config.query_model_complex
        )

        # Format wiki pages for the prompt
        wiki_pages_text = self._format_pages_for_context(relevant_pages)
        prompt = QUERY_ANSWER_PROMPT.format(wiki_pages=wiki_pages_text)

        # Determine max tokens based on tier
        max_tokens = 2048 if tier == QueryTier.MEDIUM else 4096

        formatted, usage = self._llm.complete_structured(
            system=prompt,
            messages=[{"role": "user", "content": question}],
            schema=FormattedAnswer,
            model=model,
            max_tokens=max_tokens,
        )

        # Build the QueryResult
        sources = [
            {
                "title": c.page_title,
                "slug": self._slugify(c.page_title),
                "excerpt": c.excerpt,
            }
            for c in formatted.citations
        ]

        result = QueryResult(
            answer=formatted.answer,
            tier=tier,
            sources=sources,
            pages_consulted=len(relevant_pages),
            model_used=usage.model,
            tokens_in=usage.tokens_in,
            tokens_out=usage.tokens_out,
            cost=usage.cost,
        )

        logger.info(
            "Query answered: tier=%s, model=%s, citations=%d, cost=$%.4f",
            tier.value, usage.model, len(formatted.citations), usage.cost,
        )
        return result, usage

    def build_lookup_result(
        self,
        page_title: str,
        page_content: str,
        page_slug: str,
    ) -> QueryResult:
        """Build a QueryResult for a lookup-tier query (no LLM call).

        Args:
            page_title: Title of the matched page.
            page_content: Content of the matched page.
            page_slug: URL slug of the matched page.

        Returns:
            QueryResult with the page content as the answer.
        """
        return QueryResult(
            answer=page_content,
            tier=QueryTier.LOOKUP,
            sources=[{
                "title": page_title,
                "slug": page_slug,
                "excerpt": page_content[:200] + "..." if len(page_content) > 200 else page_content,
            }],
            pages_consulted=1,
            model_used=None,
            tokens_in=0,
            tokens_out=0,
            cost=0.0,
        )

    def _format_pages_for_context(self, pages: list[dict[str, Any]]) -> str:
        """Format wiki pages into a text block for LLM context."""
        sections = []
        for page in pages:
            title = page.get("title", "Untitled")
            ptype = page.get("type", "unknown")
            content = page.get("content", "")
            sources = page.get("sources", [])

            header = f"## [[{title}]] ({ptype})"
            if sources:
                header += f"\nSources: {', '.join(sources)}"

            # Truncate very long pages to keep context manageable
            max_page_chars = 8000
            if len(content) > max_page_chars:
                content = content[:max_page_chars] + "\n\n[... page truncated ...]"

            sections.append(f"{header}\n\n{content}")

        return "\n\n---\n\n".join(sections)

    @staticmethod
    def _slugify(title: str) -> str:
        """Convert a page title to a URL-safe slug."""
        import re
        slug = title.lower().strip()
        slug = re.sub(r"[^a-z0-9\s-]", "", slug)
        slug = re.sub(r"[\s_]+", "-", slug)
        slug = re.sub(r"-+", "-", slug)
        return slug.strip("-")
