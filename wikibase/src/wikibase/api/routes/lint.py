"""Lint / health-check routes."""

from fastapi import APIRouter, Depends, HTTPException

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import Envelope, LintIssue, LintReportResponse
from wikibase.db.session import get_session
from wikibase.db.tables import TenantRow, WikiLinkRow, WikiPageRow

router = APIRouter(prefix="/api/lint", tags=["lint"])


def _run_lint(tenant_id) -> LintReportResponse:
    """Execute a synchronous lint pass and return the report."""
    issues: list[LintIssue] = []

    with get_session() as session:
        pages = (
            session.query(WikiPageRow)
            .filter_by(tenant_id=tenant_id)
            .all()
        )
        page_slugs = {p.slug for p in pages}
        page_ids = {p.id for p in pages}
        page_titles = {p.title for p in pages}

        # --- Orphan pages (no inbound links) --------------------------------
        linked_target_ids = set(
            row[0]
            for row in session.query(WikiLinkRow.target_page_id)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.target_page_id.isnot(None),
            )
            .all()
        )
        for p in pages:
            if p.id not in linked_target_ids and p.type != "source":
                issues.append(
                    LintIssue(
                        severity="warning",
                        category="orphan",
                        description=f"Page '{p.title}' has no inbound links",
                        pages=[p.slug],
                    )
                )

        # --- Missing pages (link targets that don't exist) ------------------
        broken_links = (
            session.query(WikiLinkRow)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.target_page_id.is_(None),
            )
            .all()
        )
        seen_missing: set[str] = set()
        for link in broken_links:
            if link.target_title not in seen_missing:
                seen_missing.add(link.target_title)
                issues.append(
                    LintIssue(
                        severity="error",
                        category="missing_page",
                        description=f"Wikilink target '{link.target_title}' has no page",
                        pages=[],
                    )
                )

        # --- Pages with no outbound links -----------------------------------
        pages_with_outbound = set(
            row[0]
            for row in session.query(WikiLinkRow.source_page_id)
            .filter_by(tenant_id=tenant_id)
            .distinct()
            .all()
        )
        for p in pages:
            if p.id not in pages_with_outbound:
                issues.append(
                    LintIssue(
                        severity="info",
                        category="weak_xref",
                        description=f"Page '{p.title}' has no outbound links",
                        pages=[p.slug],
                    )
                )

    auto_fixable = sum(1 for i in issues if i.category == "missing_page")

    return LintReportResponse(
        issues=issues,
        total_issues=len(issues),
        auto_fixable=auto_fixable,
    )


@router.post("", response_model=Envelope[LintReportResponse])
def run_lint(tenant: TenantRow = Depends(get_tenant)):
    """Run a wiki health check and return the report."""
    report = _run_lint(tenant.id)
    return Envelope(data=report)


@router.get("/latest", response_model=Envelope[LintReportResponse])
def get_latest_lint(tenant: TenantRow = Depends(get_tenant)):
    """Return the most recently computed lint report.

    For now this runs a fresh lint.  A future version will cache results.
    """
    report = _run_lint(tenant.id)
    return Envelope(data=report)
