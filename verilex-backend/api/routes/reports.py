"""Reports API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import get_current_user
from db import get_db
from schemas.responses import SuccessResponse, PaginatedResponse, MessageResponse
from services.report_service import ReportService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{report_id}", response_model=SuccessResponse)
async def get_report(
    report_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get report by ID.

    Args:
        report_id: Report ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with report details
    """
    try:
        report_service = ReportService(session)
        report = await report_service.get_report(str(current_user.id), report_id)

        return SuccessResponse(
            message="Report retrieved",
            data=report.to_dict(),
        )

    except Exception as e:
        logger.error(f"Get report error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )


@router.get("", response_model=SuccessResponse[PaginatedResponse])
async def list_reports(
    report_type: str = None,
    skip: int = 0,
    limit: int = 20,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    List user's reports with optional filtering.

    Args:
        report_type: Report type filter (contract, scam, business, document, legal)
        skip: Skip count
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with paginated reports
    """
    try:
        report_service = ReportService(session)
        reports, total = await report_service.get_user_reports(
            str(current_user.id),
            report_type,
            skip,
            limit,
        )

        total_pages = (total + limit - 1) // limit

        return SuccessResponse(
            message="Reports retrieved",
            data=PaginatedResponse(
                total=total,
                page=skip // limit + 1,
                page_size=limit,
                total_pages=total_pages,
                items=[r.to_dict() for r in reports],
            ),
        )

    except Exception as e:
        logger.error(f"List reports error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve reports",
        )


@router.get("/recent", response_model=SuccessResponse)
async def get_recent_reports(
    limit: int = 10,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get recent reports for current user.

    Args:
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with recent reports
    """
    try:
        report_service = ReportService(session)
        reports = await report_service.get_recent_reports(str(current_user.id), limit)

        return SuccessResponse(
            message="Recent reports retrieved",
            data={
                "total": len(reports),
                "reports": [r.to_dict() for r in reports],
            },
        )

    except Exception as e:
        logger.error(f"Get recent reports error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve recent reports",
        )


@router.post("/{report_id}/export", response_model=SuccessResponse)
async def export_report(
    report_id: str,
    export_format: str = "json",
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Export report in specified format.

    Args:
        report_id: Report ID
        export_format: Export format (json, pdf, docx)
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with export data
    """
    try:
        report_service = ReportService(session)
        export_data = await report_service.export_report(
            str(current_user.id),
            report_id,
            export_format,
        )

        return SuccessResponse(
            message=f"Report exported as {export_format}",
            data=export_data,
        )

    except Exception as e:
        logger.error(f"Export report error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Report export failed",
        )


@router.get("/stats/overview", response_model=SuccessResponse)
async def get_report_statistics(
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get report statistics for current user.

    Args:
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with statistics
    """
    try:
        report_service = ReportService(session)
        stats = await report_service.get_report_statistics(str(current_user.id))

        return SuccessResponse(
            message="Report statistics retrieved",
            data=stats,
        )

    except Exception as e:
        logger.error(f"Get report statistics error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics",
        )


@router.delete("/{report_id}", response_model=SuccessResponse[MessageResponse])
async def delete_report(
    report_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Delete report.

    Args:
        report_id: Report ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        report_service = ReportService(session)
        await report_service.delete_report(str(current_user.id), report_id)

        return SuccessResponse(
            message="Report deleted",
            data=MessageResponse(
                message="Report has been deleted",
                status="success",
            ),
        )

    except Exception as e:
        logger.error(f"Delete report error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete report",
        )
