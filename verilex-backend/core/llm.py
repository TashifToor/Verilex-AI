"""
Shared LLM client factory.

This module reads its own environment variables directly (via
python-dotenv + os.getenv) instead of going through core.config.settings.
That's a deliberate choice: it means this file works correctly even if
core/config.py on disk is out of date or missing a field — one less
thing that has to stay in sync across files.

Everywhere else in the app should still use core.config.settings as the
single source of truth; this file is the one exception, kept
self-contained because it's the piece most likely to be hand-edited
while switching LLM providers during a hackathon.
"""

import logging
import os

from dotenv import load_dotenv

from core.exceptions import LLMException

load_dotenv()

logger = logging.getLogger(__name__)

_llm_instance = None


def get_llm():
    """
    Return a cached LangChain chat model based on the LLM_PROVIDER env var.

    Raises:
        LLMException: if the configured provider has no API key set,
            or if LLM_PROVIDER itself is unset/unrecognized.
    """
    global _llm_instance
    if _llm_instance is not None:
        return _llm_instance

    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    temperature = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    max_tokens = int(os.getenv("LLM_MAX_TOKENS", "2000"))

    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY", "")
        model = os.getenv("OPENAI_MODEL", "gpt-4")
        if not api_key:
            raise LLMException(
                message=(
                    "OPENAI_API_KEY is not set in .env. Set it, or set "
                    "LLM_PROVIDER to 'google' or 'groq' with the matching key."
                )
            )
        from langchain_openai import ChatOpenAI

        _llm_instance = ChatOpenAI(
            api_key=api_key, model=model, temperature=temperature, max_tokens=max_tokens
        )

    elif provider == "google":
        api_key = os.getenv("GOOGLE_API_KEY", "")
        model = os.getenv("GOOGLE_MODEL", "gemini-pro")
        if not api_key:
            raise LLMException(
                message=(
                    "GOOGLE_API_KEY is not set in .env. Set it, or set "
                    "LLM_PROVIDER to 'openai' or 'groq' with the matching key."
                )
            )
        from langchain_google_genai import ChatGoogleGenerativeAI

        _llm_instance = ChatGoogleGenerativeAI(
            google_api_key=api_key,
            model=model,
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

    elif provider == "groq":
        api_key = os.getenv("GROQ_API_KEY", "")
        model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        if not api_key:
            raise LLMException(
                message=(
                    "GROQ_API_KEY is not set in .env. Set it, or set "
                    "LLM_PROVIDER to 'openai' or 'google' with the matching key."
                )
            )
        from langchain_groq import ChatGroq

        _llm_instance = ChatGroq(
            api_key=api_key, model=model, temperature=temperature, max_tokens=max_tokens
        )

    else:
        raise LLMException(
            message=f"Unknown LLM_PROVIDER '{provider}'. Use 'openai', 'google', or 'groq'."
        )

    logger.info(f"LLM client initialized: provider={provider}, model={model}")
    return _llm_instance