"""Scam detection service."""

import logging
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import UserNotFoundException, DocumentNotFoundException
from models.report import Report
from repositories.report_repository import ReportRepository
from repositories.document_repository import DocumentRepository
from repositories.user_repository import UserRepository
from graphs.analysis_graph import AnalysisGraph

logger = logging.getLogger(__name__)


class ScamDetectionService:
    """Scam detection service."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.report_repo = ReportRepository(session)
        self.document_repo = DocumentRepository(session)
        self.user_repo = UserRepository(session)

    async def detect_scam(
        self,
        user_id: str,
        document_id: str,
    ) -> Report:
        """
        Detect scam in a document.

        Args:
            user_id: User ID
            document_id: Document ID

        Returns:
            Scam detection report

        Raises:
            UserNotFoundException: If user not found
            DocumentNotFoundException: If document not found
        """
        try:
            # Verify user exists
            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(
                    message="User not found",
                    details={"user_id": user_id}
                )

            # Get document
            document = await self.document_repo.get_by_id(document_id)
            if not document or str(document.user_id) != user_id:
                raise DocumentNotFoundException(
                    message="Document not found",
                    details={"document_id": document_id}
                )

            logger.info(f"Starting scam detection for user {user_id}, document {document_id}")

            # Run multi-agent analysis
            analysis_state = await AnalysisGraph.execute_analysis(
                user_id=user_id,
                document_id=document_id,
                document_content=document.content or "",
                analysis_type="scam",
                user_query=None,
            )

            # Extract scam detection results
            scam_detection = analysis_state.scam_detection or {}
            risk_scores = analysis_state.risk_scores or {}

            # Create report record
            report_data = {
                "user_id": user_id,
                "document_id": document_id,
                "report_type": "scam_detection",
                "status": "completed",
                "executive_summary": scam_detection.get("summary", "Scam detection analysis completed"),
                "findings": {
                    "phishing_indicators": scam_detection.get("phishing_indicators", []),
                    "suspicious_urls": scam_detection.get("suspicious_urls", []),
                    "language_patterns": scam_detection.get("language_patterns", []),
                },
                "evidence": scam_detection,
                "recommendations": self._generate_scam_recommendations(scam_detection),
                "risk_level": scam_detection.get("risk_level", "medium"),
                "overall_risk_score": scam_detection.get("scam_probability", risk_scores.get("scam", 50.0)),
                "confidence_score": analysis_state.confidence_score,
                "priority": analysis_state.priority,
                "report_data": analysis_state.to_dict(),
                "extra_metadata": {
                    "analysis_type": "scam_detection",
                    "processing_time_ms": analysis_state.get_processing_time_ms(),
                },
            }

            report = await self.report_repo.create(report_data)
            await self.session.commit()

            logger.info(f"Scam detection completed: {report.id}")

            return report

        except (UserNotFoundException, DocumentNotFoundException):
            raise
        except Exception as e:
            logger.error(f"Scam detection error: {str(e)}")
            await self.session.rollback()
            raise

    async def get_report(self, user_id: str, report_id: str) -> Report:
        """Get scam detection report."""
        report = await self.report_repo.get_by_id(report_id)
        if not report or str(report.user_id) != user_id:
            raise Exception(f"Report not found: {report_id}")
        return report

    async def get_user_scam_reports(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Report], int]:
        """Get user's scam detection reports."""
        reports = await self.report_repo.get_by_report_type(user_id, "scam_detection")
        total = len(reports)
        return reports[skip:skip+limit], total

    @staticmethod
    def _generate_scam_recommendations(scam_detection: dict) -> str:
        """Generate recommendations based on scam detection results."""
        recommendations = []

        probability = scam_detection.get("scam_probability", 0)

        if probability > 75:
            recommendations.append("HIGH RISK: This appears to be a scam. Do not engage.")
            recommendations.append("Report to relevant authorities immediately.")
        elif probability > 50:
            recommendations.append("MEDIUM RISK: Exercise extreme caution.")
            recommendations.append("Verify sender identity through independent channels.")
        elif probability > 25:
            recommendations.append("LOW-MEDIUM RISK: Review carefully before responding.")
            recommendations.append("Do not click links or download attachments from unknown sources.")
        else:
            recommendations.append("LOW RISK: Appears to be legitimate.")
            recommendations.append("Standard security practices recommended.")

        phishing = scam_detection.get("phishing_indicators", [])
        if phishing:
            recommendations.append(f"Phishing indicators detected: {len(phishing)} found")

        urls = scam_detection.get("suspicious_urls", [])
        if urls:
            recommendations.append(f"Suspicious URLs detected: {len(urls)} found - Do not click")

        return "\n".join(recommendations)