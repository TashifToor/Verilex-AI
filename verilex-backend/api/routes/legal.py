"""Legal assistant API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import get_current_user
from db import get_db
from schemas.responses import SuccessResponse, PaginatedResponse, MessageResponse
from services.legal_service import LegalService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/legal", tags=["legal-assistant"])


@router.post("/session", response_model=SuccessResponse)
async def create_chat_session(
    topic: str = "general",
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Create a new legal chat session.

    Args:
        topic: Chat topic
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with chat session details
    """
    try:
        legal_service = LegalService(session)
        chat = await legal_service.create_chat_session(str(current_user.id), topic)

        return SuccessResponse(
            message="Chat session created",
            data={
                "id": str(chat.id),
                "topic": chat.topic,
                "created_at": chat.created_at.isoformat() if chat.created_at else None,
                "messages": chat.messages or [],
            },
        )

    except Exception as e:
        logger.error(f"Create chat session error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create chat session",
        )


@router.post("/{chat_id}/message", response_model=SuccessResponse)
async def add_message(
    chat_id: str,
    message: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Add message to chat session.

    Args:
        chat_id: Chat ID
        message: Message content
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with updated chat
    """
    try:
        legal_service = LegalService(session)
        chat = await legal_service.add_message(str(current_user.id), chat_id, message)

        return SuccessResponse(
            message="Message added",
            data={
                "id": str(chat.id),
                "messages": chat.messages or [],
                "last_message_at": chat.last_message_at.isoformat() if chat.last_message_at else None,
            },
        )

    except Exception as e:
        logger.error(f"Add message error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found",
        )


@router.get("/{chat_id}", response_model=SuccessResponse)
async def get_chat_session(
    chat_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get chat session by ID.

    Args:
        chat_id: Chat ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with chat details
    """
    try:
        legal_service = LegalService(session)
        chat = await legal_service.get_chat_session(str(current_user.id), chat_id)

        return SuccessResponse(
            message="Chat session retrieved",
            data=chat.to_dict(),
        )

    except Exception as e:
        logger.error(f"Get chat session error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found",
        )


@router.get("", response_model=SuccessResponse[PaginatedResponse])
async def list_chat_sessions(
    skip: int = 0,
    limit: int = 20,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    List user's chat sessions.

    Args:
        skip: Skip count
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with paginated chat sessions
    """
    try:
        legal_service = LegalService(session)
        chats, total = await legal_service.get_user_chats(str(current_user.id), skip, limit)

        total_pages = (total + limit - 1) // limit

        return SuccessResponse(
            message="Chat sessions retrieved",
            data=PaginatedResponse(
                total=total,
                page=skip // limit + 1,
                page_size=limit,
                total_pages=total_pages,
                items=[c.to_dict() for c in chats],
            ),
        )

    except Exception as e:
        logger.error(f"List chat sessions error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve chat sessions",
        )


@router.get("/recent", response_model=SuccessResponse)
async def get_recent_chats(
    limit: int = 10,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get recent chat sessions for current user.

    Args:
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with recent chats
    """
    try:
        legal_service = LegalService(session)
        chats = await legal_service.get_recent_chats(str(current_user.id), limit)

        return SuccessResponse(
            message="Recent chat sessions retrieved",
            data={
                "total": len(chats),
                "chats": [c.to_dict() for c in chats],
            },
        )

    except Exception as e:
        logger.error(f"Get recent chats error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve recent chats",
        )


@router.post("/ask", response_model=SuccessResponse)
async def ask_legal_question(
    question: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Ask a legal question.

    Args:
        question: Legal question
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with legal guidance
    """
    try:
        legal_service = LegalService(session)
        guidance = await legal_service.get_legal_guidance(question)

        return SuccessResponse(
            message="Legal guidance provided",
            data=guidance,
        )

    except Exception as e:
        logger.error(f"Ask legal question error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process legal question",
        )


@router.delete("/{chat_id}", response_model=SuccessResponse[MessageResponse])
async def delete_chat_session(
    chat_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Delete chat session.

    Args:
        chat_id: Chat ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        legal_service = LegalService(session)
        await legal_service.delete_chat(str(current_user.id), chat_id)

        return SuccessResponse(
            message="Chat session deleted",
            data=MessageResponse(
                message="Chat session has been deleted",
                status="success",
            ),
        )

    except Exception as e:
        logger.error(f"Delete chat session error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete chat session",
        )
