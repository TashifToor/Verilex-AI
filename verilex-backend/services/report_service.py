"""Report generation and management service."""

import logging
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import UserNotFoundException
from models.report import Report
from repositories.report_repository import ReportRepository
from repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


class ReportService:
    """Report generation and management service."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.report_repo = ReportRepository(session)
        self.user_repo = UserRepository(session)

    async def create_report(
        self,
        user_id: str,
        report_type: str,
        risk_level: str,
        overall_risk_score: float,
        executive_summary: str = None,
        document_id: str = None,
        findings: dict = None,
        recommendations: str = None,
        confidence_score: float = 0.7,
        report_data: dict = None,
    ) -> Report:
        """
        Create a report record from a completed analysis (contract, scam,
        or business verification). This is what makes an analysis show up
        on the Reports page and count toward plan quota / dashboard stats.

        Args:
            user_id: User ID
            report_type: "contract_analysis", "scam_detection", or "business_verification"
            risk_level: low / medium / high / critical
            overall_risk_score: 0-100
            executive_summary: Short human-readable summary
            document_id: Related document, if any
            findings: Structured findings dict
            recommendations: Free-text recommendations
            confidence_score: 0-1
            report_data: Full structured result, for later export

        Returns:
            Created report
        """
        from core.constants import ReportStatus

        report = await self.report_repo.create({
            "user_id": user_id,
            "document_id": document_id,
            "report_type": report_type,
            "status": ReportStatus.COMPLETED.value,
            "executive_summary": executive_summary,
            "findings": findings,
            "recommendations": recommendations,
            "risk_level": risk_level,
            "overall_risk_score": overall_risk_score,
            "confidence_score": confidence_score,
            "report_data": report_data,
        })
        await self.session.commit()
        return report

    async def get_report(self, user_id: str, report_id: str) -> Report:
        """
        Get report by ID.

        Args:
            user_id: User ID
            report_id: Report ID

        Returns:
            Report

        Raises:
            Exception: If report not found
        """
        report = await self.report_repo.get_by_id(report_id)
        if not report or str(report.user_id) != user_id:
            raise Exception(f"Report not found: {report_id}")
        return report

    async def get_user_reports(
        self,
        user_id: str,
        report_type: str = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Report], int]:
        """
        Get user's reports with optional filtering by type.

        Args:
            user_id: User ID
            report_type: Report type filter (contract, scam, business, document, legal)
            skip: Skip count
            limit: Limit count

        Returns:
            Tuple of (reports, total count)
        """
        if report_type:
            reports = await self.report_repo.get_by_report_type(user_id, report_type)
            total = len(reports)
            return reports[skip:skip+limit], total
        else:
            reports = await self.report_repo.get_by_user_id(user_id, skip, limit)
            total = await self.report_repo.count_by_user_id(user_id)
            return reports, total

    async def get_recent_reports(self, user_id: str, limit: int = 10) -> list[Report]:
        """Get recent reports for user."""
        reports = await self.report_repo.get_by_user_id(user_id, 0, limit)
        return reports

    async def export_report(
        self,
        user_id: str,
        report_id: str,
        export_format: str = "json",
    ) -> dict:
        """
        Export report in specified format.

        Args:
            user_id: User ID
            report_id: Report ID
            export_format: Export format (json, pdf, docx)

        Returns:
            Export data

        Raises:
            Exception: If report not found or format invalid
        """
        report = await self.get_report(user_id, report_id)

        if export_format == "json":
            return self._export_json(report)
        elif export_format == "pdf":
            return self._export_pdf(report)
        elif export_format == "docx":
            return self._export_docx(report)
        else:
            raise ValueError(f"Unsupported export format: {export_format}")

    async def get_report_statistics(self, user_id: str) -> dict:
        """
        Get report statistics for user.

        Args:
            user_id: User ID

        Returns:
            Statistics dictionary

        Raises:
            UserNotFoundException: If user not found
        """
        try:
            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(
                    message="User not found",
                    details={"user_id": user_id}
                )

            # Get all reports
            all_reports = await self.report_repo.get_by_user_id(user_id, 0, 1000)

            # Count by type
            type_counts = {}
            for report in all_reports:
                report_type = report.report_type or "unknown"
                type_counts[report_type] = type_counts.get(report_type, 0) + 1

            # Count by status
            status_counts = {}
            for report in all_reports:
                status = report.status or "unknown"
                status_counts[status] = status_counts.get(status, 0) + 1

            # Calculate average risk scores
            total_risk = sum(float(r.overall_risk_score or 0) for r in all_reports)
            avg_risk = total_risk / len(all_reports) if all_reports else 0

            stats = {
                "total_reports": len(all_reports),
                "by_type": type_counts,
                "by_status": status_counts,
                "average_risk_score": round(avg_risk, 2),
                "high_risk_count": sum(1 for r in all_reports if (r.overall_risk_score or 0) > 75),
                "medium_risk_count": sum(1 for r in all_reports if 50 <= (r.overall_risk_score or 0) <= 75),
                "low_risk_count": sum(1 for r in all_reports if (r.overall_risk_score or 0) < 50),
            }

            return stats

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Report statistics error: {str(e)}")
            raise

    async def delete_report(self, user_id: str, report_id: str) -> bool:
        """Delete report."""
        report = await self.get_report(user_id, report_id)
        result = await self.report_repo.delete(report_id)
        await self.session.commit()
        return result

    @staticmethod
    def _export_json(report: Report) -> dict:
        """Export report as JSON."""
        return {
            "id": str(report.id),
            "type": report.report_type,
            "status": report.status,
            "created_at": report.created_at.isoformat() if report.created_at else None,
            "summary": report.executive_summary,
            "findings": report.findings,
            "risk_level": report.risk_level,
            "risk_score": report.overall_risk_score,
            "recommendations": report.recommendations,
            "data": report.report_data,
        }

    @staticmethod
    def _export_pdf(report: Report) -> dict:
        """Export report as PDF (returns data for PDF generation)."""
        # TODO: Implement PDF generation with reportlab or weasyprint
        return {
            "format": "pdf",
            "filename": f"report_{report.id}.pdf",
            "status": "pending",
            "message": "PDF export feature coming soon",
        }

    @staticmethod
    def _export_docx(report: Report) -> dict:
        """Export report as DOCX (returns data for DOCX generation)."""
        # TODO: Implement DOCX generation with python-docx
        return {
            "format": "docx",
            "filename": f"report_{report.id}.docx",
            "status": "pending",
            "message": "DOCX export feature coming soon",
        }