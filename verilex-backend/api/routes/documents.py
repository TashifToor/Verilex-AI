"""Document management API routes."""

import logging
import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form

from api.dependencies import get_current_user
from core.config import settings
from core.exceptions import FileUploadException
from core.file_parser import extract_text
from db import get_db
from schemas.document import (
    DocumentResponse,
    DocumentDetailResponse,
    DocumentListResponse,
    DocumentUploadResponse,
)
from schemas.responses import SuccessResponse, PaginatedResponse, MessageResponse
from services.document_service import DocumentService, DocumentNotFoundException

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=SuccessResponse[DocumentUploadResponse])
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(None),
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Upload a document, save it to disk, and extract its text content.

    Args:
        file: The uploaded file (pdf, docx, txt, or image)
        document_type: Document type (contract, business_info, etc.)
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with upload details
    """
    try:
        original_filename = file.filename or "upload"
        file_ext = original_filename.rsplit(".", 1)[-1].lower() if "." in original_filename else ""

        if settings.ALLOWED_EXTENSIONS and file_ext not in settings.ALLOWED_EXTENSIONS:
            raise FileUploadException(
                message=f"File type '.{file_ext}' isn't supported. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )

        file_bytes = await file.read()

        if len(file_bytes) > settings.MAX_FILE_SIZE:
            raise FileUploadException(
                message=f"File is too large. Max size is {settings.MAX_FILE_SIZE // (1024 * 1024)}MB."
            )

        # Save to disk under a per-user folder, with a random prefix so
        # same-named files from the same user don't collide.
        user_dir = os.path.join(settings.UPLOAD_DIR, str(current_user.id))
        os.makedirs(user_dir, exist_ok=True)
        stored_filename = f"{uuid.uuid4().hex}_{original_filename}"
        file_path = os.path.join(user_dir, stored_filename)
        with open(file_path, "wb") as f:
            f.write(file_bytes)

        # Best-effort text extraction — a failure here shouldn't block the
        # upload itself, just leave content empty.
        content = ""
        try:
            content = extract_text(file_bytes, file_ext)
        except FileUploadException as e:
            logger.warning(f"Text extraction failed for {original_filename}: {e.message}")

        document_service = DocumentService(session)
        document = await document_service.create_document(
            user_id=str(current_user.id),
            filename=original_filename,
            file_path=file_path,
            file_type=file_ext,
            file_size=len(file_bytes),
            document_type=document_type,
            content=content,
        )

        return SuccessResponse(
            message="Document uploaded successfully",
            data=DocumentUploadResponse(
                id=str(document.id),
                filename=document.filename,
                file_size=document.file_size or 0,
                file_type=document.file_type or "unknown",
                upload_status="success",
                message="Document uploaded and ready for analysis"
                if content
                else "Document uploaded — text extraction wasn't available for this file type",
            ),
        )

    except FileUploadException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Document upload error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document upload failed",
        )


@router.get("", response_model=SuccessResponse[PaginatedResponse])
async def list_documents(
    skip: int = 0,
    limit: int = 20,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    List user's documents with pagination.

    Args:
        skip: Skip count
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with paginated documents
    """
    try:
        document_service = DocumentService(session)
        documents, total = await document_service.get_user_documents(str(current_user.id), skip, limit)

        total_pages = (total + limit - 1) // limit

        return SuccessResponse(
            message="Documents retrieved",
            data=PaginatedResponse(
                total=total,
                page=skip // limit + 1,
                page_size=limit,
                total_pages=total_pages,
                items=[DocumentResponse(**d.to_dict()) for d in documents],
            ),
        )

    except Exception as e:
        logger.error(f"List documents error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve documents",
        )


@router.get("/recent", response_model=SuccessResponse)
async def get_recent_documents(
    limit: int = 10,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get recent documents for current user.

    Args:
        limit: Limit count
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with recent documents
    """
    try:
        document_service = DocumentService(session)
        documents = await document_service.get_recent_documents(str(current_user.id), limit)

        return SuccessResponse(
            message="Recent documents retrieved",
            data={
                "total": len(documents),
                "documents": [d.to_dict() for d in documents],
            },
        )

    except Exception as e:
        logger.error(f"Get recent documents error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve recent documents",
        )


@router.delete("/{document_id}", response_model=SuccessResponse[MessageResponse])
async def delete_document(
    document_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Delete document.

    Args:
        document_id: Document ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response
    """
    try:
        document_service = DocumentService(session)
        await document_service.delete_document(str(current_user.id), document_id)

        return SuccessResponse(
            message="Document deleted",
            data=MessageResponse(
                message="Document has been deleted",
                status="success",
            ),
        )

    except DocumentNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    except Exception as e:
        logger.error(f"Delete document error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete document",
        )
@router.get("/{document_id}", response_model=SuccessResponse[DocumentDetailResponse])
async def get_document(
    document_id: str,
    session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get document by ID.

    Args:
        document_id: Document ID
        session: Database session
        current_user: Current authenticated user

    Returns:
        Success response with document details
    """
    try:
        document_service = DocumentService(session)
        document = await document_service.get_document(str(current_user.id), document_id)

        return SuccessResponse(
            message="Document retrieved",
            data=DocumentDetailResponse(**document.to_dict()),
        )

    except DocumentNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documents not found",
        )
    except Exception as e:
        logger.error(f"Get document error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve document",
        ) 