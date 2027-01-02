"""Heuristic contract clause checks for VeriLex contract analysis.

Pure-stdlib, deterministic checks that run before any LLM call: risky
clause patterns (auto-renewal, unilateral changes, unlimited liability,
termination without notice, ...) plus a check for standard clauses that
are missing entirely (governing law, payment terms, dispute resolution,
...). Every finding carries the exact excerpt that triggered it, so the
report is evidence first and never asks the reader to trust a bare score.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class ClauseFinding:
    category: str
    severity: str  # "high" | "medium" | "low"
    title: str
    evidence: str
    recommendation: str


@dataclass
class ClauseReport:
    score: int  # 0-100, higher = riskier
    level: str  # "high" | "medium" | "low"
    findings: list[ClauseFinding] = field(default_factory=list)
    missing_clauses: list[str] = field(default_factory=list)


# (category, severity, weight, title, pattern, recommendation)
_RISKY_RULES: tuple[tuple[str, str, int, str, str, str], ...] = (
    (
        "unlimited_liability", "high", 25, "Unlimited liability",
        r"unlimited liability|liable for all (?:damages|losses|claims)",
        "Negotiate a liability cap, e.g. fees paid in the last 12 months.",
    ),
    (
        "unilateral_change", "high", 20, "Unilateral change rights",
        r"(?:may|reserves the right to)\b[^.]{0,80}\b(?:modify|change|amend)\b"
        r"[^.]{0,80}\b(?:at any time|sole discretion|without notice)\b",
        "Require written notice and a right to exit if terms change materially.",
    ),
    (
        "termination_without_notice", "high", 18, "Termination without notice",
        r"terminat\w*\b[^.]{0,80}\b(?:immediately|without notice|at any time)\b",
        "Ask for a minimum notice period and a cure period for breaches.",
    ),
    (
        "rights_waiver", "high", 18, "Jury / class-action waiver or forced arbitration",
        r"waiv\w*\b[^.]{0,60}\b(?:jury|class action)\b|binding arbitration",
        "Check whether giving up court access is acceptable for this deal size.",
    ),
    (
        "personal_guarantee", "high", 18, "Personal guarantee",
        r"personal(?:ly)? guarantee|guarantees? (?:payment|performance) personally",
        "A personal guarantee puts personal assets at risk; seek a cap or removal.",
    ),
    (
        "auto_renewal", "medium", 15, "Automatic renewal",
        r"automatically renew|auto-?renew",
        "Diary the renewal date and confirm how much notice cancellation needs.",
    ),
    (
        "non_compete", "medium", 15, "Non-compete restriction",
        r"non-?compete|shall not compete|not engage in[^.]{0,60}competing",
        "Check the scope, geography and duration are no wider than necessary.",
    ),
    (
        "non_solicitation", "medium", 12, "Non-solicitation restriction",
        r"non-?solicit\w*|shall not solicit|not solicit\b[^.]{0,60}"
        r"\b(?:employees?|clients?|customers?|staff)\b",
        "Check who it covers and for how long; a blanket ban can block "
        "ordinary hiring and client work after the contract ends.",
    ),
    (
        "unilateral_price_increase", "medium", 12,
        "Unilateral price / fee increase",
        r"(?:increase|raise|adjust)\w*\b[^.]{0,60}\b(?:fees?|prices?|charges?)\b"
        r"[^.]{0,60}\b(?:at any time|sole discretion|without notice)\b"
        r"|(?:fees?|prices?|charges?)\b[^.]{0,40}\bmay be (?:increased|raised)\b",
        "Ask for advance notice, a cap or index link, and a right to exit "
        "if prices rise materially.",
    ),
    (
        "indemnification", "medium", 12, "Indemnification obligation",
        r"\bindemnif(?:y|ies|ication)\b",
        "Confirm the indemnity is mutual or capped, not one-sided and open-ended.",
    ),
    (
        "ip_assignment", "medium", 12, "Broad IP assignment",
        r"assigns? all (?:rights|intellectual property)|"
        r"all intellectual property[^.]{0,80}\b(?:assign|belong|ownership)\b",
        "Make sure pre-existing IP and tools you bring stay yours.",
    ),
    (
        "late_payment_penalty", "low", 8, "Late-payment penalty",
        r"late (?:fee|charge)[^.]{0,60}\d|interest[^.]{0,40}per month",
        "Check the rate is proportionate and there is a grace period.",
    ),
    (
        "perpetual_confidentiality", "low", 6, "Perpetual confidentiality",
        r"confidential\w*\b[^.]{0,80}\b(?:perpetuity|indefinitely|forever)\b",
        "A fixed confidentiality term (e.g. 2-5 years) is usually more workable.",
    ),
)

# Standard clauses a complete contract is expected to mention.
_EXPECTED_CLAUSES: dict[str, str] = {
    "governing_law": r"governing law|governed by the laws",
    "termination": r"\bterminat\w*\b",
    "payment_terms": r"\bpayment\b|\binvoice\b|fees? (?:are )?due",
    "dispute_resolution": r"\bdispute\b|\barbitration\b|\bmediation\b|\bcourts?\b",
    "confidentiality": r"\bconfidential\w*\b",
    "limitation_of_liability": r"limitation of liability|liability[^.]{0,40}shall not exceed",
}


def _level(score: int) -> str:
    return "high" if score >= 60 else "medium" if score >= 30 else "low"


def _excerpt(text: str, match: re.Match[str], window: int = 90) -> str:
    start = max(0, match.start() - window)
    end = min(len(text), match.end() + window)
    snippet = re.sub(r"\s+", " ", text[start:end]).strip()
    if start > 0:
        snippet = "..." + snippet
    if end < len(text):
        snippet += "..."
    return snippet


def check_clauses(text: str) -> ClauseReport:
    """Scan contract text for risky and missing clauses.

    Returns a 0-100 risk score (sum of risky-clause weights, plus 5 per
    missing standard clause up to +20, capped at 100), the findings with
    evidence excerpts, and the names of expected clauses not found.
    """
    body = text or ""
    findings: list[ClauseFinding] = []
    score = 0

    for category, severity, weight, title, pattern, recommendation in _RISKY_RULES:
        match = re.search(pattern, body, flags=re.IGNORECASE)
        if match:
            score += weight
            findings.append(ClauseFinding(
                category=category,
                severity=severity,
                title=title,
                evidence=_excerpt(body, match),
                recommendation=recommendation,
            ))

    missing = [
        name for name, pattern in _EXPECTED_CLAUSES.items()
        if not re.search(pattern, body, flags=re.IGNORECASE)
    ]
    score += min(len(missing) * 5, 20)
    score = min(score, 100)

    # Highest severity first, so the report leads with what matters most.
    order = {"high": 0, "medium": 1, "low": 2}
    findings.sort(key=lambda f: order[f.severity])

    return ClauseReport(
        score=score,
        level=_level(score),
        findings=findings,
        missing_clauses=missing,
    )
