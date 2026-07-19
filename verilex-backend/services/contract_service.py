"""Contract analysis service."""

import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from core.exceptions import UserNotFoundException, DocumentNotFoundException
from models.contract import Contract
from models.document import Document
from repositories.contract_repository import ContractRepository
from repositories.document_repository import DocumentRepository
from repositories.user_repository import UserRepository
from schemas.contract import ContractAnalysisRequest
from graphs.analysis_graph import AnalysisGraph
from services.report_service import ReportService

logger = logging.getLogger(__name__)


class ContractNotFoundException(Exception):
    """Contract not found exception."""
    pass


class ContractService:
    """Contract analysis service."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.contract_repo = ContractRepository(session)
        self.document_repo = DocumentRepository(session)
        self.user_repo = UserRepository(session)

    async def analyze_contract(
        self,
        user_id: str,
        request: ContractAnalysisRequest,
    ) -> Contract:
        """
        Analyze a contract document.

        Args:
            user_id: User ID
            request: Contract analysis request

        Returns:
            Analyzed contract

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
            document = await self.document_repo.get_by_id(request.document_id)
            if not document or str(document.user_id) != user_id:
                raise DocumentNotFoundException(
                    message="Document not found",
                    details={"document_id": request.document_id}
                )

            logger.info(f"Starting contract analysis for user {user_id}, document {request.document_id}")

            # Run multi-agent analysis
            analysis_state = await AnalysisGraph.execute_analysis(
                user_id=user_id,
                document_id=request.document_id,
                document_content=document.content or "",
                analysis_type="contract",
                user_query=None,
            )

            # Extract contract analysis results
            contract_analysis = analysis_state.contract_analysis or {}
            risk_scores = analysis_state.risk_scores or {}

            # Create contract record
            contract_data = {
                "user_id": user_id,
                "document_id": request.document_id,
                "contract_type": contract_analysis.get("contract_type", request.contract_type),
                "title": contract_analysis.get("title"),
                "summary": contract_analysis.get("summary"),
                "hidden_clauses": "\n".join(contract_analysis.get("hidden_clauses", [])),
                "missing_clauses": "\n".join(contract_analysis.get("missing_clauses", [])),
                "risk_score": contract_analysis.get("risk_score", risk_scores.get("contract", 50.0)),
                "risk_level": contract_analysis.get("risk_level", "medium"),
                "suggestions": "\n".join(contract_analysis.get("suggestions", [])),
                "analysis_result": analysis_state.to_dict(),
                "extra_metadata": {
                    "analysis_type": "contract",
                    "overall_risk_score": analysis_state.overall_risk_score,
                    "confidence_score": analysis_state.confidence_score,
                    "processing_time_ms": analysis_state.get_processing_time_ms(),
                },
            }

            contract = await self.contract_repo.create(contract_data)
            await self.session.commit()

            # Also record this as a Report so it shows up on the Reports
            # page, counts toward plan quota, and feeds dashboard stats.
            report_service = ReportService(self.session)
            await report_service.create_report(
                user_id=user_id,
                report_type="contract_analysis",
                risk_level=contract.risk_level,
                overall_risk_score=contract.risk_score or 50.0,
                executive_summary=contract.summary or contract.title,
                document_id=request.document_id,
                findings={
                    "hidden_clauses": contract_analysis.get("hidden_clauses", []),
                    "missing_clauses": contract_analysis.get("missing_clauses", []),
                },
                recommendations=contract.suggestions,
                confidence_score=analysis_state.confidence_score or 0.7,
                report_data={"contract_id": str(contract.id)},
            )

            logger.info(f"Contract analysis completed: {contract.id}")

            return contract

        except (UserNotFoundException, DocumentNotFoundException):
            raise
        except Exception as e:
            logger.error(f"Contract analysis error: {str(e)}")
            await self.session.rollback()
            raise

    async def get_contract(self, user_id: str, contract_id: str) -> Contract:
        """
        Get contract by ID.

        Args:
            user_id: User ID
            contract_id: Contract ID

        Returns:
            Contract

        Raises:
            ContractNotFoundException: If contract not found
        """
        contract = await self.contract_repo.get_by_id(contract_id)
        if not contract or str(contract.user_id) != user_id:
            raise ContractNotFoundException(
                f"Contract not found: {contract_id}"
            )
        return contract

    async def get_user_contracts(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Contract], int]:
        """
        Get user's contracts with pagination.

        Args:
            user_id: User ID
            skip: Skip count
            limit: Limit count

        Returns:
            Tuple of (contracts, total count)
        """
        contracts = await self.contract_repo.get_by_user_id(user_id, skip, limit)
        total = await self.contract_repo.count_by_user_id(user_id)
        return contracts, total

    async def get_high_risk_contracts(self, user_id: str) -> list[Contract]:
        """
        Get high-risk contracts for user.

        Args:
            user_id: User ID

        Returns:
            List of high-risk contracts
        """
        return await self.contract_repo.get_high_risk_contracts(user_id)

    async def delete_contract(self, user_id: str, contract_id: str) -> bool:
        """
        Delete contract.

        Args:
            user_id: User ID
            contract_id: Contract ID

        Returns:
            True if deleted

        Raises:
            ContractNotFoundException: If contract not found
        """
        contract = await self.get_contract(user_id, contract_id)
        result = await self.contract_repo.delete(contract_id)
        await self.session.commit()
        return result


class DocumentNotFoundException(Exception):
    """Document not found exception."""
    pass