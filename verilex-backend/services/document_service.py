"""Document management service."""

import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import UserNotFoundException
from models.document import Document
from repositories.document_repository import DocumentRepository
from repositories.user_repository import UserRepository
from schemas.document import DocumentCreate

logger = logging.getLogger(__name__)


class DocumentNotFoundException(Exception):
    """Document not found exception."""
    pass


class DocumentService:
    """Document management service."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.document_repo = DocumentRepository(session)
        self.user_repo = UserRepository(session)

    async def create_document(
        self,
        user_id: str,
        filename: str,
        file_path: str,
        file_type: Optional[str] = None,
        file_size: Optional[int] = None,
        document_type: Optional[str] = None,
        content: Optional[str] = None,
    ) -> Document:
        """
        Create a new document record.

        Args:
            user_id: User ID
            filename: File name
            file_path: File path
            file_type: File type (pdf, docx, etc.)
            file_size: File size in bytes
            document_type: Document type (contract, business_info, etc.)
            content: Extracted text content

        Returns:
            Created document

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

            document_data = {
                "user_id": user_id,
                "filename": filename,
                "file_path": file_path,
                "file_type": file_type,
                "file_size": file_size,
                "document_type": document_type,
                "content": content,
                "extra_metadata": {
                    "uploaded_at": None,  # Set by database
                    "file_type": file_type,
                    "document_type": document_type,
                },
            }

            document = await self.document_repo.create(document_data)
            await self.session.commit()

            logger.info(f"Document created: {document.id} for user {user_id}")

            return document

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Document creation error: {str(e)}")
            await self.session.rollback()
            raise

    async def get_document(self, user_id: str, document_id: str) -> Document:
        """
        Get document by ID.

        Args:
            user_id: User ID
            document_id: Document ID

        Returns:
            Document

        Raises:
            DocumentNotFoundException: If document not found
        """
        document = await self.document_repo.get_by_id(document_id)
        if not document or str(document.user_id) != user_id:
            raise DocumentNotFoundException(
                f"Document not found: {document_id}"
            )
        return document

    async def get_user_documents(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Document], int]:
        """
        Get user's documents with pagination.

        Args:
            user_id: User ID
            skip: Skip count
            limit: Limit count

        Returns:
            Tuple of (documents, total count)
        """
        documents = await self.document_repo.get_by_user_id(user_id, skip, limit)
        total = await self.document_repo.count_by_user_id(user_id)
        return documents, total

    async def get_recent_documents(self, user_id: str, limit: int = 10) -> list[Document]:
        """
        Get recent documents for user.

        Args:
            user_id: User ID
            limit: Limit count

        Returns:
            List of recent documents
        """
        return await self.document_repo.get_recent_documents(user_id, limit)

    async def get_documents_by_type(
        self,
        user_id: str,
        document_type: str,
    ) -> list[Document]:
        """
        Get documents by type for user.

        Args:
            user_id: User ID
            document_type: Document type

        Returns:
            List of documents
        """
        return await self.document_repo.get_by_document_type(user_id, document_type)

    async def update_document(
        self,
        user_id: str,
        document_id: str,
        content: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> Document:
        """
        Update document.

        Args:
            user_id: User ID
            document_id: Document ID
            content: Updated content
            metadata: Updated metadata

        Returns:
            Updated document

        Raises:
            DocumentNotFoundException: If document not found
        """
        try:
            document = await self.get_document(user_id, document_id)

            update_data = {}
            if content is not None:
                update_data["content"] = content
            if metadata is not None:
                update_data["extra_metadata"] = metadata

            updated_document = await self.document_repo.update(document_id, update_data)
            await self.session.commit()

            logger.info(f"Document updated: {document_id}")

            return updated_document

        except DocumentNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Document update error: {str(e)}")
            await self.session.rollback()
            raise

    async def delete_document(self, user_id: str, document_id: str) -> bool:
        """
        Delete document.

        Args:
            user_id: User ID
            document_id: Document ID

        Returns:
            True if deleted

        Raises:
            DocumentNotFoundException: If document not found
        """
        try:
            document = await self.get_document(user_id, document_id)
            result = await self.document_repo.delete(document_id)
            await self.session.commit()

            logger.info(f"Document deleted: {document_id}")

            return result

        except DocumentNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Document deletion error: {str(e)}")
            await self.session.rollback()
            raise