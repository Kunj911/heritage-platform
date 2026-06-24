"""
Report Export Service

Generates async CSV, XLSX, and PDF exports for all report types.
Exports are persisted as ReportExport rows with status tracking.

Format support:
  - CSV  : stdlib csv module (no deps)
  - XLSX : openpyxl (optional, degrades to CSV if not installed)
  - PDF  : reportlab (optional, degrades to CSV if not installed)

Files are stored as in-memory bytes returned to the caller for
streaming download. In production, upload to S3 and set file_url.
"""
import csv
import io
import uuid
import json
from datetime import datetime, timezone, timedelta
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.analytics import ReportExport
from app.models.auth import User
from app.models.registry import HeritageAsset
from app.models.contributions import Contribution
from app.models.media import MediaAsset


async def _build_user_rows(db: AsyncSession) -> list[dict[str, Any]]:
    result = await db.execute(
        select(User).where(User.deleted_at.is_(None)).order_by(User.created_at.desc()).limit(5000)
    )
    rows = []
    for u in result.scalars().all():
        roles = [r.name for r in u.roles] if u.roles else []
        rows.append({
            "id": str(u.id),
            "email": u.email,
            "display_name": u.display_name or "",
            "status": u.status,
            "roles": ", ".join(roles),
            "created_at": u.created_at.isoformat() if u.created_at else "",
        })
    return rows


async def _build_contribution_rows(db: AsyncSession) -> list[dict[str, Any]]:
    result = await db.execute(
        select(Contribution).where(Contribution.deleted_at.is_(None)).order_by(Contribution.created_at.desc()).limit(5000)
    )
    rows = []
    for c in result.scalars().all():
        rows.append({
            "id": str(c.id),
            "title": c.title,
            "status": c.status,
            "contributor_id": str(c.contributor_id),
            "submitted_at": c.submitted_at.isoformat() if c.submitted_at else "",
            "published_at": c.published_at.isoformat() if c.published_at else "",
            "created_at": c.created_at.isoformat(),
        })
    return rows


async def _build_asset_rows(db: AsyncSession) -> list[dict[str, Any]]:
    result = await db.execute(
        select(HeritageAsset).where(HeritageAsset.deleted_at.is_(None)).order_by(HeritageAsset.created_at.desc()).limit(5000)
    )
    rows = []
    for a in result.scalars().all():
        rows.append({
            "id": str(a.id),
            "title": a.title,
            "status": a.status,
            "description": (a.description or "")[:200],
            "created_at": a.created_at.isoformat(),
        })
    return rows


def _rows_to_csv(rows: list[dict[str, Any]]) -> bytes:
    if not rows:
        return b"\n"
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def _rows_to_xlsx(rows: list[dict[str, Any]]) -> bytes:
    try:
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        if not rows:
            buf = io.BytesIO()
            wb.save(buf)
            return buf.getvalue()
        headers = list(rows[0].keys())
        ws.append(headers)
        for row in rows:
            ws.append([str(row.get(h, "")) for h in headers])
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()
    except ImportError:
        # Fallback to CSV if openpyxl not installed
        return _rows_to_csv(rows)


def _rows_to_pdf(rows: list[dict[str, Any]], title: str = "Report") -> bytes:
    try:
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=landscape(A4))
        styles = getSampleStyleSheet()
        elements = [Paragraph(title, styles["Title"])]

        if rows:
            headers = list(rows[0].keys())
            data = [headers] + [[str(r.get(h, ""))[:50] for h in headers] for r in rows[:100]]
            t = Table(data)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F46E5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, 0), 8),
                ("FONTSIZE", (0, 1), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
            ]))
            elements.append(t)

        doc.build(elements)
        return buf.getvalue()
    except ImportError:
        return _rows_to_csv(rows)


# ---------------------------------------------------------------------------
# Export Entry Point
# ---------------------------------------------------------------------------

REPORT_TYPE_BUILDERS = {
    "user_activity": _build_user_rows,
    "contribution": _build_contribution_rows,
    "publication": _build_asset_rows,
    "moderation": _build_contribution_rows,
}


async def generate_report_export(
    db: AsyncSession,
    report_type: str,
    fmt: str,
    requested_by_id: uuid.UUID,
    report_id: Optional[uuid.UUID] = None,
    parameters: Optional[dict[str, Any]] = None,
) -> tuple[ReportExport, bytes]:
    """
    Create a ReportExport row, generate the file bytes, and return both.
    Sets status to 'completed' on success, 'failed' on error.
    """
    export = ReportExport(
        id=uuid.uuid4(),
        report_id=report_id,
        requested_by=requested_by_id,
        format=fmt,
        status="processing",
        parameters=parameters or {},
        started_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
    )
    db.add(export)
    await db.flush()

    try:
        builder = REPORT_TYPE_BUILDERS.get(report_type, _build_asset_rows)
        rows = await builder(db)

        if fmt == "csv":
            file_bytes = _rows_to_csv(rows)
            content_type = "text/csv"
        elif fmt == "xlsx":
            file_bytes = _rows_to_xlsx(rows)
            content_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif fmt == "pdf":
            file_bytes = _rows_to_pdf(rows, title=f"{report_type.replace('_', ' ').title()} Report")
            content_type = "application/pdf"
        else:
            raise ValueError(f"Unsupported format: {fmt}")

        export.status = "completed"
        export.row_count = len(rows)
        export.file_size_bytes = len(file_bytes)
        export.completed_at = datetime.now(timezone.utc)
        # In production: upload to S3 and set export.file_url

        await db.commit()
        return export, file_bytes

    except Exception as exc:
        export.status = "failed"
        export.error_message = str(exc)
        export.completed_at = datetime.now(timezone.utc)
        await db.commit()
        raise
