"""Contract analysis API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import get_current_user
from core.exceptions import UserNotFoundException
from core.quota import enforce_monthly_quota
from db import get_db
from schemas.contract import (
    ContractAnalysisRequest,
    ContractResponse,
    ContractDetailResponse,
    ContractListResponse,
    ContractAnalysisResponse,
)
from schemas.responses import SuccessResponse, PaginatedResponse, MessageResponse
from services.contract_service import ContractService, ContractNotFoundException, DocumentNotFoundException

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/contracts", tags=["contracts"])


@router.post("/analyze", response_model=SuccessResponse[ContractAnalysisResponse])
async def analyze_contract(
    request: ContractAnalysisRequest,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Analyze a contract document.

    Args:
        request: Contract analysis request
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with analysis results
    """
    try:
        await enforce_monthly_quota(current_user, session)

        contract_service = ContractService(session)
        contract = await contract_service.analyze_contract(str(current_user.id), request)

        analysis = contract.analysis_result or {}

        return SuccessResponse(
            message="Contract analyzed successfully",
            data=ContractAnalysisResponse(
                id=str(contract.id),
                status="completed",
                contract_type=contract.contract_type or "unknown",
                title=contract.title,
                summary=contract.summary or "",
                hidden_clauses=contract.hidden_clauses.split("\n") if contract.hidden_clauses else [],
                missing_clauses=contract.missing_clauses.split("\n") if contract.missing_clauses else [],
                risk_score=contract.risk_score,
                risk_level=contract.risk_level,
                suggestions=contract.suggestions.split("\n") if contract.suggestions else [],
                analysis_time_ms=contract.extra_metadata.get("processing_time_ms", 0) if contract.extra_metadata else 0,
            ),
        )

    except DocumentNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    except Exception as e:
        logger.error(f"Contract analysis error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Contract analysis failed",
        )


@router.get("", response_model=SuccessResponse[PaginatedResponse])
async def list_contracts(
    skip: int = 0,
    limit: int = 20,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    List user's contracts with pagination.

    Args:
        skip: Skip count
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with paginated contracts
    """
    try:
        contract_service = ContractService(session)
        contracts, total = await contract_service.get_user_contracts(str(current_user.id), skip, limit)

        total_pages = (total + limit - 1) // limit

        return SuccessResponse(
            message="Contracts retrieved",
            data=PaginatedResponse(
                total=total,
                page=skip // limit + 1,
                page_size=limit,
                total_pages=total_pages,
                items=[ContractResponse(**c.to_dict()) for c in contracts],
            ),
        )

    except Exception as e:
        logger.error(f"List contracts error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve contracts",
        )


@router.get("/high-risk", response_model=SuccessResponse)
async def get_high_risk_contracts(
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get high-risk contracts for current user.

    Args:
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with high-risk contracts
    """
    try:
        contract_service = ContractService(session)
        contracts = await contract_service.get_high_risk_contracts(str(current_user.id))

        return SuccessResponse(
            message="High-risk contracts retrieved",
            data={
                "total": len(contracts),
                "contracts": [c.to_dict() for c in contracts],
            },
        )

    except Exception as e:
        logger.error(f"Get high-risk contracts error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve high-risk contracts",
        )


@router.delete("/{contract_id}", response_model=SuccessResponse[MessageResponse])
async def delete_contract(
    contract_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Delete contract.

    Args:
        contract_id: Contract ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        contract_service = ContractService(session)
        await contract_service.delete_contract(str(current_user.id), contract_id)

        return SuccessResponse(
            message="Contract deleted",
            data=MessageResponse(
                message="Contract has been deleted",
                status="success",
            ),
        )

    except ContractNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found",
        )
    except Exception as e:
        logger.error(f"Delete contract error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete contract",
        )
@router.get("/{contract_id}", response_model=SuccessResponse[ContractDetailResponse])
async def get_contract(
    contract_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get contract by ID.

    Args:
        contract_id: Contract ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with contract details
    """
    try:
        contract_service = ContractService(session)
        contract = await contract_service.get_contract(str(current_user.id), contract_id)

        return SuccessResponse(
            message="Contract retrieved",
            data=ContractDetailResponse(**contract.to_dict()),
        )

    except ContractNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found",
        )
    except Exception as e:
        logger.error(f"Get contract error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve contract",
        )