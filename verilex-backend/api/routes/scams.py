"""Scam detection API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import get_current_user
from core.quota import enforce_monthly_quota
from db import get_db
from schemas.responses import SuccessResponse, PaginatedResponse, MessageResponse
from services.scam_service import ScamDetectionService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/scams", tags=["scam-detection"])


@router.post("/detect", response_model=SuccessResponse)
async def detect_scam(
    document_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Detect scam in a document.

    Args:
        document_id: Document ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with scam detection results
    """
    try:
        await enforce_monthly_quota(current_user, session)

        scam_service = ScamDetectionService(session)
        report = await scam_service.detect_scam(str(current_user.id), document_id)

        findings = report.findings or {}

        return SuccessResponse(
            message="Scam detection completed",
            data={
                "id": str(report.id),
                "status": "completed",
                "scam_probability": report.overall_risk_score,
                "risk_level": report.risk_level,
                "phishing_indicators": findings.get("phishing_indicators", []),
                "suspicious_urls": findings.get("suspicious_urls", []),
                "language_patterns": findings.get("language_patterns", []),
                "recommendations": report.recommendations,
                "analysis_time_ms": report.extra_metadata.get("processing_time_ms", 0) if report.extra_metadata else 0,
            },
        )

    except Exception as e:
        logger.error(f"Scam detection error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Scam detection failed",
        )


@router.get("", response_model=SuccessResponse[PaginatedResponse])
async def list_scam_reports(
    skip: int = 0,
    limit: int = 20,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    List user's scam detection reports.

    Args:
        skip: Skip count
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with paginated reports
    """
    try:
        scam_service = ScamDetectionService(session)
        reports, total = await scam_service.get_user_scam_reports(str(current_user.id), skip, limit)

        total_pages = (total + limit - 1) // limit

        return SuccessResponse(
            message="Scam reports retrieved",
            data=PaginatedResponse(
                total=total,
                page=skip // limit + 1,
                page_size=limit,
                total_pages=total_pages,
                items=[r.to_dict() for r in reports],
            ),
        )

    except Exception as e:
        logger.error(f"List scam reports error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve scam reports",
        )


@router.delete("/{report_id}", response_model=SuccessResponse[MessageResponse])
async def delete_scam_report(
    report_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Delete scam detection report.

    Args:
        report_id: Report ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        scam_service = ScamDetectionService(session)
        await scam_service.delete_report(str(current_user.id), report_id)

        return SuccessResponse(
            message="Scam report deleted",
            data=MessageResponse(
                message="Report has been deleted",
                status="success",
            ),
        )

    except Exception as e:
        logger.error(f"Delete scam report error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete report",
        )
@router.get("/{report_id}", response_model=SuccessResponse)
async def get_scam_report(
    report_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get scam detection report by ID.

    Args:
        report_id: Report ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with report details
    """
    try:
        scam_service = ScamDetectionService(session)
        report = await scam_service.get_report(str(current_user.id), report_id)

        return SuccessResponse(
            message="Scam report retrieved",
            data=report.to_dict(),
        )

    except Exception as e:
        logger.error(f"Get scam report error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )