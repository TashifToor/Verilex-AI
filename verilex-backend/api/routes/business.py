"""Business verification API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import get_current_user
from core.quota import enforce_monthly_quota
from db import get_db
from schemas.responses import SuccessResponse, PaginatedResponse, MessageResponse
from services.business_service import BusinessService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/business", tags=["business-verification"])


@router.post("/verify", response_model=SuccessResponse)
async def verify_business(
    business_name: str,
    website_url: str = None,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Verify a business.

    Args:
        business_name: Business name
        website_url: Website URL (optional)
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with verification results
    """
    try:
        await enforce_monthly_quota(current_user, session)

        business_service = BusinessService(session)
        business = await business_service.verify_business(
            str(current_user.id),
            business_name,
            website_url,
        )

        return SuccessResponse(
            message="Business verification completed",
            data={
                "id": str(business.id),
                "business_name": business.business_name,
                "website_url": business.website_url,
                "trust_score": business.trust_score,
                "risk_level": business.risk_level,
                "verification_status": business.verification_status,
                "domain_info": business.domain_info,
                "ssl_info": business.ssl_info,
                "company_details": business.company_details,
                "business_presence": business.business_presence,
            },
        )

    except Exception as e:
        logger.error(f"Business verification error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Business verification failed",
        )


@router.get("/{business_id}", response_model=SuccessResponse)
async def get_business(
    business_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get business verification result by ID.

    Args:
        business_id: Business ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with business details
    """
    try:
        business_service = BusinessService(session)
        business = await business_service.get_business(str(current_user.id), business_id)

        return SuccessResponse(
            message="Business retrieved",
            data=business.to_dict(),
        )

    except Exception as e:
        logger.error(f"Get business error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )


@router.get("", response_model=SuccessResponse[PaginatedResponse])
async def list_businesses(
    skip: int = 0,
    limit: int = 20,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    List user's verified businesses.

    Args:
        skip: Skip count
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with paginated businesses
    """
    try:
        business_service = BusinessService(session)
        businesses, total = await business_service.get_user_businesses(str(current_user.id), skip, limit)

        total_pages = (total + limit - 1) // limit

        return SuccessResponse(
            message="Businesses retrieved",
            data=PaginatedResponse(
                total=total,
                page=skip // limit + 1,
                page_size=limit,
                total_pages=total_pages,
                items=[b.to_dict() for b in businesses],
            ),
        )

    except Exception as e:
        logger.error(f"List businesses error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve businesses",
        )


@router.get("/suspicious", response_model=SuccessResponse)
async def get_suspicious_businesses(
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get suspicious businesses for current user.

    Args:
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with suspicious businesses
    """
    try:
        business_service = BusinessService(session)
        businesses = await business_service.get_suspicious_businesses(str(current_user.id))

        return SuccessResponse(
            message="Suspicious businesses retrieved",
            data={
                "total": len(businesses),
                "businesses": [b.to_dict() for b in businesses],
            },
        )

    except Exception as e:
        logger.error(f"Get suspicious businesses error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve suspicious businesses",
        )


@router.get("/verified", response_model=SuccessResponse)
async def get_verified_businesses(
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get verified businesses for current user.

    Args:
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with verified businesses
    """
    try:
        business_service = BusinessService(session)
        businesses = await business_service.get_verified_businesses(str(current_user.id))

        return SuccessResponse(
            message="Verified businesses retrieved",
            data={
                "total": len(businesses),
                "businesses": [b.to_dict() for b in businesses],
            },
        )

    except Exception as e:
        logger.error(f"Get verified businesses error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve verified businesses",
        )


@router.delete("/{business_id}", response_model=SuccessResponse[MessageResponse])
async def delete_business(
    business_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Delete business verification record.

    Args:
        business_id: Business ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        business_service = BusinessService(session)
        await business_service.delete_business(str(current_user.id), business_id)

        return SuccessResponse(
            message="Business deleted",
            data=MessageResponse(
                message="Business record has been deleted",
                status="success",
            ),
        )

    except Exception as e:
        logger.error(f"Delete business error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete business",
        )
