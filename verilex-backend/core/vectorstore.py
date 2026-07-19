"""
Retrieval-Augmented Generation (RAG) support for the Legal Assistant.

Embeds the documents under knowledge_base/ into a local ChromaDB
collection, and retrieves the most relevant chunks for a given question
so the LLM answers are grounded in that content instead of relying
purely on the model's own (possibly hallucinated) knowledge.
"""

import logging
import os
import re
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions

from core.config import settings

logger = logging.getLogger(__name__)

KNOWLEDGE_BASE_DIR = Path(__file__).resolve().parent.parent / "knowledge_base"
COLLECTION_NAME = "legal_knowledge_base"

# Roughly split documents into ~120-word chunks with a little overlap so
# a single retrieved chunk stays focused on one idea.
CHUNK_WORDS = 120
CHUNK_OVERLAP_WORDS = 20

_client = None
_collection = None


def _get_client():
    global _client
    if _client is None:
        os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
        _client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    return _client


def _get_collection():
    global _collection
    if _collection is not None:
        return _collection

    embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=settings.EMBEDDING_MODEL
    )
    _collection = _get_client().get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn,
    )
    return _collection


def _chunk_text(text: str, source: str) -> list[dict]:
    """Split a document's text into overlapping word-count chunks."""
    words = re.sub(r"\s+", " ", text).strip().split(" ")
    chunks = []
    start = 0
    idx = 0
    while start < len(words):
        end = min(start + CHUNK_WORDS, len(words))
        chunk_text = " ".join(words[start:end])
        chunks.append({"id": f"{source}::{idx}", "text": chunk_text, "source": source})
        if end == len(words):
            break
        start = end - CHUNK_OVERLAP_WORDS
        idx += 1
    return chunks


def ingest_knowledge_base(force: bool = False) -> int:
    """
    Embed every .txt file under knowledge_base/ into the ChromaDB collection.

    Safe to call on every startup — skips ingestion if the collection
    already has documents, unless force=True (e.g. after adding new files).

    Returns:
        Number of chunks ingested (0 if skipped because already populated).
    """
    collection = _get_collection()

    if not force and collection.count() > 0:
        logger.info(
            f"Knowledge base already has {collection.count()} chunks — skipping ingestion. "
            "Call ingest_knowledge_base(force=True) to re-ingest."
        )
        return 0

    if not KNOWLEDGE_BASE_DIR.exists():
        logger.warning(f"Knowledge base directory not found: {KNOWLEDGE_BASE_DIR}")
        return 0

    all_chunks: list[dict] = []
    files = sorted(KNOWLEDGE_BASE_DIR.glob("*.txt")) + sorted(KNOWLEDGE_BASE_DIR.glob("*.pdf"))

    if not files:
        logger.warning(f"No .txt or .pdf files found in {KNOWLEDGE_BASE_DIR}")
        return 0

    for file_path in files:
        try:
            if file_path.suffix.lower() == ".pdf":
                from core.file_parser import extract_text
                text = extract_text(file_path.read_bytes(), "pdf")
            else:
                text = file_path.read_text(encoding="utf-8")

            if not text.strip():
                logger.warning(f"No extractable text in {file_path.name} — skipping.")
                continue

            all_chunks.extend(_chunk_text(text, source=file_path.stem))
        except Exception as e:
            logger.error(f"Failed to ingest {file_path.name}: {e}")

    if not all_chunks:
        logger.warning("No documents found to ingest into the knowledge base.")
        return 0

    if force and collection.count() > 0:
        # Clear existing chunks before re-ingesting.
        existing_ids = collection.get()["ids"]
        if existing_ids:
            collection.delete(ids=existing_ids)

    collection.add(
        ids=[c["id"] for c in all_chunks],
        documents=[c["text"] for c in all_chunks],
        metadatas=[{"source": c["source"]} for c in all_chunks],
    )

    logger.info(f"Ingested {len(all_chunks)} chunks from {KNOWLEDGE_BASE_DIR} into ChromaDB.")
    return len(all_chunks)


def retrieve_context(query: str, k: int = 4) -> list[dict]:
    """
    Retrieve the top-k most relevant knowledge base chunks for a query.

    Returns:
        List of {"text": ..., "source": ..., "distance": ...} dicts,
        ordered from most to least relevant. Empty list if the knowledge
        base hasn't been ingested yet.
    """
    collection = _get_collection()
    if collection.count() == 0:
        logger.warning("Knowledge base is empty — call ingest_knowledge_base() first.")
        return []

    results = collection.query(query_texts=[query], n_results=min(k, collection.count()))

    chunks = []
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for doc, meta, dist in zip(documents, metadatas, distances):
        chunks.append({"text": doc, "source": meta.get("source", "unknown"), "distance": dist})

    return chunks