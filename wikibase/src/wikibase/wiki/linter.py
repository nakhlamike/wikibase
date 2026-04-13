"""WikiLinter — health checks for the wiki knowledge base.

Runs a series of checks against a tenant's wiki and returns a structured
report with issues grouped by severity.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from wikibase.db.tables import WikiPageRow
from wikibase.wiki.graph import WikiGraph
from wikibase.wiki.linker import AutoLinker

logger = logging.getLogger(__name__)


class IssueSeverity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class LintIssue:
    """A single issue found during linting."""
    check: str
    severity: IssueSeverity
    message: str
    page_title: Optional[str] = None
    page_id: Optional[str] = None
    details: dict[str, Any] = field(default_factory=dict)
    auto_fixable: bool = False


@dataclass
class LintReport:
    """Full lint report for a tenant's wiki."""
    tenant_id: str
    issues: list[LintIssue] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.WARNING)

    @property
    def info_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.INFO)

    @property
    def fixable_count(self) -> int:
        return sum(1 for i in self.issues if i.auto_fixable)

    def to_dict(self) -> dict[str, Any]:
        return {
            "tenant_id": self.tenant_id,
            "total_issues": len(self.issues),
            "errors": self.error_count,
            "warnings": self.warning_count,
            "info": self.info_count,
            "auto_fixable": self.fixable_count,
            "issues": [
                {
                    "check": i.check,
                    "severity": i.severity.value,
                    "message": i.message,
                    "page_title": i.page_title,
                    "auto_fixable": i.auto_fixable,
                    "details": i.details,
                }
                for i in self.issues
            ],
            "stats": self.stats,
        }


# Minimum content length (in characters) for a page to not be flagged as thin
THIN_PAGE_THRESHOLD = 200


class WikiLinter:
    """Runs health checks on a tenant's wiki.

    Checks performed:
    - broken_links: wikilinks that reference pages which don't exist
    - orphan_pages: non-source pages with no inbound links
    - thin_pages: pages with very little content
    - missing_fields: pages lacking tags or sources
    - missing_links: mentions of page titles that aren't wikilinked
    - duplicate_titles: pages with very similar titles (potential duplicates)
    """

    def lint(
        self,
        session: Session,
        tenant_id: UUID,
    ) -> LintReport:
        """Run all lint checks and return a comprehensive report.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.

        Returns:
            LintReport with all issues found.
        """
        report = LintReport(tenant_id=str(tenant_id))

        # Gather basic stats
        pages = (
            session.query(WikiPageRow)
            .filter(WikiPageRow.tenant_id == tenant_id)
            .all()
        )
        report.stats = {
            "total_pages": len(pages),
            "pages_by_type": self._count_by_type(pages),
        }

        if not pages:
            report.issues.append(LintIssue(
                check="empty_wiki",
                severity=IssueSeverity.INFO,
                message="The wiki has no pages yet. Ingest some documents to get started.",
            ))
            return report

        # Run checks
        self._check_broken_links(session, tenant_id, report)
        self._check_orphan_pages(session, tenant_id, report)
        self._check_thin_pages(pages, report)
        self._check_missing_fields(pages, report)
        self._check_missing_links(session, tenant_id, report)
        self._check_duplicate_titles(pages, report)

        logger.info(
            "Lint complete for tenant %s: %d issues (%d errors, %d warnings, %d info)",
            tenant_id, len(report.issues),
            report.error_count, report.warning_count, report.info_count,
        )
        return report

    def auto_fix(
        self,
        session: Session,
        tenant_id: UUID,
        report: LintReport,
    ) -> int:
        """Attempt to auto-fix issues marked as fixable.

        Currently auto-fixes:
        - missing_links: adds wikilinks for unlinked mentions

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.
            report: A LintReport from a previous lint() call.

        Returns:
            Number of issues fixed.
        """
        fixed = 0

        # Collect missing link titles to auto-link
        missing_link_titles = set()
        for issue in report.issues:
            if issue.check == "missing_link" and issue.auto_fixable:
                target = issue.details.get("target_title")
                if target:
                    missing_link_titles.add(target)

        if missing_link_titles:
            links_added = AutoLinker.link_new_pages(
                session, tenant_id, list(missing_link_titles),
            )
            fixed += min(links_added, len(missing_link_titles))

        return fixed

    def _check_broken_links(
        self,
        session: Session,
        tenant_id: UUID,
        report: LintReport,
    ) -> None:
        """Find wikilinks pointing to non-existent pages."""
        broken = WikiGraph.find_broken_links(session, tenant_id)
        for link in broken:
            report.issues.append(LintIssue(
                check="broken_link",
                severity=IssueSeverity.WARNING,
                message=f"Broken link: [[{link['target_title']}]] referenced from '{link['source_title']}'",
                page_title=link["source_title"],
                page_id=link["source_page_id"],
                details={
                    "target_title": link["target_title"],
                },
            ))

    def _check_orphan_pages(
        self,
        session: Session,
        tenant_id: UUID,
        report: LintReport,
    ) -> None:
        """Find non-source pages with no inbound links."""
        orphans = WikiGraph.find_orphan_pages(session, tenant_id)
        for orphan in orphans:
            report.issues.append(LintIssue(
                check="orphan_page",
                severity=IssueSeverity.WARNING,
                message=f"Orphan page: '{orphan['title']}' ({orphan['type']}) has no inbound links",
                page_title=orphan["title"],
                page_id=orphan["id"],
            ))

    def _check_thin_pages(
        self,
        pages: list[WikiPageRow],
        report: LintReport,
    ) -> None:
        """Find pages with very little content."""
        for page in pages:
            content_length = len(page.content.strip()) if page.content else 0
            if content_length < THIN_PAGE_THRESHOLD:
                report.issues.append(LintIssue(
                    check="thin_page",
                    severity=IssueSeverity.INFO,
                    message=f"Thin page: '{page.title}' has only {content_length} characters",
                    page_title=page.title,
                    page_id=str(page.id),
                    details={"content_length": content_length},
                ))

    def _check_missing_fields(
        self,
        pages: list[WikiPageRow],
        report: LintReport,
    ) -> None:
        """Find pages lacking important metadata fields."""
        for page in pages:
            if not page.tags:
                report.issues.append(LintIssue(
                    check="missing_tags",
                    severity=IssueSeverity.INFO,
                    message=f"Page '{page.title}' has no tags",
                    page_title=page.title,
                    page_id=str(page.id),
                ))
            if not page.sources and page.type != "synthesis":
                report.issues.append(LintIssue(
                    check="missing_sources",
                    severity=IssueSeverity.INFO,
                    message=f"Page '{page.title}' has no source references",
                    page_title=page.title,
                    page_id=str(page.id),
                ))

    def _check_missing_links(
        self,
        session: Session,
        tenant_id: UUID,
        report: LintReport,
    ) -> None:
        """Find unlinked mentions of existing page titles."""
        suggestions = AutoLinker.suggest_links(session, tenant_id)
        for suggestion in suggestions:
            report.issues.append(LintIssue(
                check="missing_link",
                severity=IssueSeverity.INFO,
                message=(
                    f"'{suggestion['source_title']}' mentions '{suggestion['target_title']}' "
                    f"but doesn't wikilink to it"
                ),
                page_title=suggestion["source_title"],
                details={
                    "target_title": suggestion["target_title"],
                    "snippet": suggestion["snippet"],
                },
                auto_fixable=True,
            ))

    def _check_duplicate_titles(
        self,
        pages: list[WikiPageRow],
        report: LintReport,
    ) -> None:
        """Find pages with suspiciously similar titles (potential duplicates)."""
        titles = [(p.id, p.title, p.type) for p in pages]

        checked: set[tuple[str, str]] = set()
        for i, (id1, title1, type1) in enumerate(titles):
            for j, (id2, title2, type2) in enumerate(titles):
                if i >= j:
                    continue
                pair_key = (str(id1), str(id2))
                if pair_key in checked:
                    continue
                checked.add(pair_key)

                if self._titles_are_similar(title1, title2):
                    report.issues.append(LintIssue(
                        check="duplicate_title",
                        severity=IssueSeverity.WARNING,
                        message=(
                            f"Possible duplicate: '{title1}' ({type1}) and "
                            f"'{title2}' ({type2}) have very similar titles"
                        ),
                        details={
                            "page_1": {"id": str(id1), "title": title1, "type": type1},
                            "page_2": {"id": str(id2), "title": title2, "type": type2},
                        },
                    ))

    @staticmethod
    def _titles_are_similar(title1: str, title2: str) -> bool:
        """Check if two titles are suspiciously similar.

        Uses a simple normalized comparison: strips prefixes like 'Source: ',
        lowercases, and checks if one is a substring of the other or if they
        differ by very few characters.
        """
        def normalize(t: str) -> str:
            # Strip common wiki prefixes
            for prefix in ("Source: ", "Entity: ", "Concept: "):
                if t.startswith(prefix):
                    t = t[len(prefix):]
            return t.lower().strip()

        n1 = normalize(title1)
        n2 = normalize(title2)

        if n1 == n2:
            return True

        # One is a substring of the other
        if len(n1) > 3 and len(n2) > 3:
            if n1 in n2 or n2 in n1:
                return True

        return False

    @staticmethod
    def _count_by_type(pages: list[WikiPageRow]) -> dict[str, int]:
        """Count pages by type."""
        counts: dict[str, int] = {}
        for p in pages:
            ptype = p.type or "unknown"
            counts[ptype] = counts.get(ptype, 0) + 1
        return counts
