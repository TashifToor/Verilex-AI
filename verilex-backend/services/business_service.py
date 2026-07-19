"""Business verification service."""

import logging
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import UserNotFoundException
from models.business import Business
from repositories.business_repository import BusinessRepository
from repositories.user_repository import UserRepository
from graphs.analysis_graph import AnalysisGraph
from services.report_service import ReportService

logger = logging.getLogger(__name__)


class BusinessService:
    """Business verification service."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.business_repo = BusinessRepository(session)
        self.user_repo = UserRepository(session)

    async def verify_business(
        self,
        user_id: str,
        business_name: str,
        website_url: str = None,
    ) -> Business:
        """
        Verify a business.

        Args:
            user_id: User ID
            business_name: Business name
            website_url: Website URL (optional)

        Returns:
            Business verification result

        Raises:
            UserNotFoundException: If user not found
        """
        try:
            # Verify user exists
            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(
                    message="User not found",
                    details={"user_id": user_id}
                )

            logger.info(f"Starting business verification for user {user_id}: {business_name}")

            # Create document content from business info
            content = f"Business Name: {business_name}\n"
            if website_url:
                content += f"Website: {website_url}\n"

            # Run multi-agent analysis
            analysis_state = await AnalysisGraph.execute_analysis(
                user_id=user_id,
                document_id="",
                document_content=content,
                analysis_type="business",
                user_query=None,
            )

            # Extract business verification results
            business_verification = analysis_state.business_verification or {}
            risk_scores = analysis_state.risk_scores or {}

            # Create business record
            business_data = {
                "user_id": user_id,
                "business_name": business_name,
                "website_url": website_url,
                "domain_info": business_verification.get("domain_info", {}),
                "ssl_info": business_verification.get("ssl_info", {}),
                "company_details": business_verification.get("business_info", {}),
                "business_presence": business_verification.get("business_presence", {}),
                "trust_score": business_verification.get("trust_score", 50.0),
                "risk_level": "low" if business_verification.get("trust_score", 50) >= 75 else "medium" if business_verification.get("trust_score", 50) >= 50 else "high",
                "verification_status": business_verification.get("verification_status", "unverified"),
                "verification_data": analysis_state.to_dict(),
                "extra_metadata": {
                    "analysis_type": "business_verification",
                    "overall_risk_score": analysis_state.overall_risk_score,
                    "confidence_score": analysis_state.confidence_score,
                    "processing_time_ms": analysis_state.get_processing_time_ms(),
                },
            }

            business = await self.business_repo.create(business_data)
            await self.session.commit()

            # Also record this as a Report so it shows up on the Reports
            # page, counts toward plan quota, and feeds dashboard stats.
            report_service = ReportService(self.session)
            await report_service.create_report(
                user_id=user_id,
                report_type="business_verification",
                risk_level=business.risk_level,
                overall_risk_score=100 - (business.trust_score or 50.0),
                executive_summary=f"Business verification for {business_name}",
                findings={
                    "domain_info": business.domain_info,
                    "ssl_info": business.ssl_info,
                },
                confidence_score=analysis_state.confidence_score or 0.7,
                report_data={"business_id": str(business.id)},
            )

            logger.info(f"Business verification completed: {business.id}")

            return business

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Business verification error: {str(e)}")
            await self.session.rollback()
            raise

    async def get_business(self, user_id: str, business_id: str) -> Business:
        """Get business verification result."""
        business = await self.business_repo.get_by_id(business_id)
        if not business or str(business.user_id) != user_id:
            raise Exception(f"Business not found: {business_id}")
        return business

    async def get_user_businesses(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Business], int]:
        """Get user's verified businesses."""
        businesses = await self.business_repo.get_by_user_id(user_id, skip, limit)
        total = await self.business_repo.count_by_user_id(user_id)
        return businesses, total

    async def get_suspicious_businesses(self, user_id: str) -> list[Business]:
        """Get suspicious businesses for user."""
        return await self.business_repo.get_suspicious_businesses(user_id)

    async def get_verified_businesses(self, user_id: str) -> list[Business]:
        """Get verified businesses for user."""
        return await self.business_repo.get_verified_businesses(user_id)

    async def delete_business(self, user_id: str, business_id: str) -> bool:
        """Delete business verification record."""
        business = await self.get_business(user_id, business_id)
        result = await self.business_repo.delete(business_id)
        await self.session.commit()
        return result