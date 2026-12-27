"""Deterministic quick checks exposed over the API.

Thin, pure-stdlib wrappers around the heuristic services VeriLex
already ships (URL safety, document entity extraction, scam-message
checks) so the API can
offer instant, explainable checks with no LLM call, no database write
and no monthly-quota spend. Each function returns a JSON-ready dict
whose findings carry their evidence (reasons for a URL, character
spans for entities), matching the evidence-first style of the
underlying services.

Input limits live here rather than only in the route schemas, so any
future caller (CLI, agent tool, batch job) gets the same guard rails.
"""
from __future__ import annotations

try:  # package import inside the FastAPI app
    from services.document_entities import extract_entities
    from services.message_scam import assess_message
    from services.url_safety import assess_url
except ImportError:  # direct import when services/ is on sys.path (tests)
    from document_entities import extract_entities
    from message_scam import assess_message
    from url_safety import assess_url

MAX_URL_LENGTH = 2048
MAX_TEXT_LENGTH = 20_000


def _clean(value: str, *, field: str, max_length: int) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{field} must be a string")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field} must not be empty")
    if len(cleaned) > max_length:
        raise ValueError(
            f"{field} must be at most {max_length} characters "
            f"(got {len(cleaned)})"
        )
    return cleaned


def check_url(url: str) -> dict:
    """Heuristic URL safety verdict: score, level and evidence reasons."""
    risk = assess_url(_clean(url, field="url", max_length=MAX_URL_LENGTH))
    return {
        "url": risk.url,
        "score": risk.score,
        "level": risk.level,
        "reasons": list(risk.reasons),
    }


def extract_document_entities(text: str) -> dict:
    """Entities in document text, each with its exact evidence span."""
    report = extract_entities(
        _clean(text, field="text", max_length=MAX_TEXT_LENGTH)
    )
    return {
        "counts": report.counts,
        "entities": [
            {
                "kind": entity.kind,
                "value": entity.value,
                "normalized": entity.normalized,
                "start": entity.start,
                "end": entity.end,
            }
            for entity in report.entities
        ],
    }


def check_message(text: str) -> dict:
    """Scam-message verdict: score, level, findings and links found.

    Each finding carries the exact excerpt and character span that
    triggered it, plus what to do instead, so the caller can show the
    evidence rather than a bare score.
    """
    report = assess_message(
        _clean(text, field="text", max_length=MAX_TEXT_LENGTH)
    )
    return {
        "score": report.score,
        "level": report.level,
        "urls": list(report.urls),
        "findings": [
            {
                "category": finding.category,
                "severity": finding.severity,
                "title": finding.title,
                "evidence": finding.evidence,
                "start": finding.start,
                "end": finding.end,
                "recommendation": finding.recommendation,
            }
            for finding in report.findings
        ],
    }
