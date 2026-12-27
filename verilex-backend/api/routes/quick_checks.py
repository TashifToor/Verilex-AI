"""Quick-check API routes.

Instant deterministic checks (URL safety, document entity extraction,
scam-message checks)
backed by ``services.quick_checks``: no LLM call, no database write
and no monthly-quota spend, unlike the full scam/contract analyses.
Authenticated like every other VeriLex route so the endpoints cannot
be used as a free public oracle.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from api.dependencies import get_current_user
from schemas.responses import SuccessResponse
from services.quick_checks import (
    MAX_TEXT_LENGTH,
    MAX_URL_LENGTH,
    check_message,
    check_url,
    extract_document_entities,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/quick-checks", tags=["quick-checks"])


class UrlCheckRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=MAX_URL_LENGTH)


class EntityExtractionRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=MAX_TEXT_LENGTH)


@router.post("/url", response_model=SuccessResponse)
async def quick_check_url(
    payload: UrlCheckRequest,
    current_user=Depends(get_current_user),
):
    """Heuristic URL safety verdict with evidence reasons."""
    try:
        result = check_url(payload.url)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    return SuccessResponse(message="URL check completed", data=result)


@router.post("/entities", response_model=SuccessResponse)
async def quick_extract_entities(
    payload: EntityExtractionRequest,
    current_user=Depends(get_current_user),
):
    """Extract emails, dates, amounts and more, with evidence spans."""
    try:
        result = extract_document_entities(payload.text)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    return SuccessResponse(message="Entity extraction completed", data=result)


class MessageCheckRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=MAX_TEXT_LENGTH)


@router.post("/message", response_model=SuccessResponse)
async def quick_check_message(
    payload: MessageCheckRequest,
    current_user=Depends(get_current_user),
):
    """Heuristic scam-message verdict with evidence spans per finding."""
    try:
        result = check_message(payload.text)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    return SuccessResponse(message="Message check completed", data=result)
