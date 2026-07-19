"""Legal assistant service."""

import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from core.exceptions import UserNotFoundException, LLMException
from core.llm import get_llm
from core.vectorstore import retrieve_context
from langchain_core.messages import SystemMessage, HumanMessage
from models.chat import Chat
from repositories.chat_repository import ChatRepository
from repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


class LegalService:
    """Legal assistant service."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.chat_repo = ChatRepository(session)
        self.user_repo = UserRepository(session)

    async def create_chat_session(
        self,
        user_id: str,
        topic: str = "general",
    ) -> Chat:
        """
        Create a new legal chat session.

        Args:
            user_id: User ID
            topic: Chat topic

        Returns:
            Created chat session

        Raises:
            UserNotFoundException: If user not found
        """
        try:
            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(
                    message="User not found",
                    details={"user_id": user_id}
                )

            chat_data = {
                "user_id": user_id,
                "topic": topic,
                "messages": [],
                "extra_metadata": {
                    "created_at": datetime.utcnow().isoformat(),
                    "topic": topic,
                },
            }

            chat = await self.chat_repo.create(chat_data)
            await self.session.commit()

            logger.info(f"Chat session created: {chat.id} for user {user_id}")

            return chat

        except UserNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Chat session creation error: {str(e)}")
            await self.session.rollback()
            raise

    async def add_message(
        self,
        user_id: str,
        chat_id: str,
        message: str,
        role: str = "user",
    ) -> Chat:
        """
        Add message to chat session.

        Args:
            user_id: User ID
            chat_id: Chat ID
            message: Message content
            role: Message role (user, assistant)

        Returns:
            Updated chat session

        Raises:
            Exception: If chat not found
        """
        try:
            chat = await self.chat_repo.get_by_id(chat_id)
            if not chat or str(chat.user_id) != user_id:
                raise Exception(f"Chat not found: {chat_id}")

            # Add message to messages list
            messages = chat.messages or []
            messages.append({
                "role": role,
                "content": message,
                "timestamp": datetime.utcnow().isoformat(),
            })

            # Update chat
            update_data = {
                "messages": messages,
                "last_message_at": datetime.utcnow(),
            }

            updated_chat = await self.chat_repo.update(chat_id, update_data)
            await self.session.commit()

            logger.info(f"Message added to chat: {chat_id}")

            return updated_chat

        except Exception as e:
            logger.error(f"Add message error: {str(e)}")
            await self.session.rollback()
            raise

    async def get_chat_session(self, user_id: str, chat_id: str) -> Chat:
        """Get chat session by ID."""
        chat = await self.chat_repo.get_by_id(chat_id)
        if not chat or str(chat.user_id) != user_id:
            raise Exception(f"Chat not found: {chat_id}")
        return chat

    async def get_user_chats(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Chat], int]:
        """Get user's chat sessions."""
        chats = await self.chat_repo.get_by_user_id(user_id, skip, limit)
        total = await self.chat_repo.count_by_user_id(user_id)
        return chats, total

    async def get_recent_chats(self, user_id: str, limit: int = 10) -> list[Chat]:
        """Get recent chat sessions for user."""
        return await self.chat_repo.get_recent_chats(user_id, limit)

    async def delete_chat(self, user_id: str, chat_id: str) -> bool:
        """Delete chat session."""
        chat = await self.get_chat_session(user_id, chat_id)
        result = await self.chat_repo.delete(chat_id)
        await self.session.commit()
        return result

    async def get_legal_guidance(
        self,
        question: str,
    ) -> dict:
        """
        Get legal guidance for a question using an LLM.

        Args:
            question: Legal question

        Returns:
            Guidance dictionary

        Note:
            This gives general informational guidance only — it is not a
            substitute for advice from a qualified, licensed attorney.
        """
        system_prompt = (
            "You are a legal information assistant for VeriLex AI, a contract "
            "and business-risk analysis platform. Use the reference material "
            "provided below to ground your answer — prefer it over your own "
            "general knowledge when it's relevant, and don't contradict it. "
            "If the reference material doesn't cover the question, answer "
            "from general knowledge but say so. Answer in plain, accessible "
            "language aimed at a non-lawyer. Keep answers focused and under "
            "250 words. You are not a substitute for a licensed attorney — "
            "do not claim to give a definitive legal opinion, and note when "
            "something depends on jurisdiction or specific facts you don't "
            "have."
        )

        retrieved = retrieve_context(question, k=4)
        if retrieved:
            context_block = "\n\n".join(
                f"[{c['source']}]\n{c['text']}" for c in retrieved
            )
            user_prompt = (
                f"Reference material:\n{context_block}\n\n"
                f"Question: {question}"
            )
        else:
            user_prompt = question

        try:
            llm = get_llm()
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
            result = await llm.ainvoke(messages)
            response_text = result.content

            return {
                "question": question,
                "response": response_text,
                "confidence": 0.85 if retrieved else 0.6,
                "sources": [c["source"] for c in retrieved],
                "disclaimer": "This is general legal information, not legal advice. Always consult with a qualified attorney for guidance specific to your situation.",
            }

        except LLMException as e:
            logger.warning(f"Legal guidance LLM call skipped: {e.message}")
            return {
                "question": question,
                "response": (
                    "The Legal Assistant isn't fully configured yet — an LLM "
                    "API key is missing on the server. Please consult with a "
                    "qualified attorney in the meantime."
                ),
                "confidence": 0.0,
                "sources": [],
                "disclaimer": "This is not legal advice. Always consult with a qualified attorney.",
            }
        except Exception as e:
            logger.error(f"Legal guidance LLM call failed: {str(e)}")
            return {
                "question": question,
                "response": (
                    "Something went wrong generating a response. Please try "
                    "again, or consult with a qualified attorney."
                ),
                "confidence": 0.0,
                "sources": [],
                "disclaimer": "This is not legal advice. Always consult with a qualified attorney.",
            }