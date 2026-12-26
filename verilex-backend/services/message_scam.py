"""Heuristic scam-message checks for VeriLex scam detection.

Pure-stdlib, deterministic checks for pasted SMS / WhatsApp / email text
that run before any LLM call: credential and OTP requests, urgency
pressure, prize and guaranteed-return bait, unusual payment demands,
secrecy instructions, and links (scored by the existing URL safety
checker). Every finding carries the exact excerpt and character span
that triggered it, so the report is evidence first and never asks the
reader to trust a bare score.

This is a triage signal, not a verdict: a high score means "verify
through an official channel before acting", never "proven fraud".
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

try:  # package import inside the FastAPI app
    from services.url_safety import assess_url
except ImportError:  # direct import when services/ is on sys.path (tests)
    try:
        from url_safety import assess_url
    except ImportError:  # link scoring is optional; text rules still run
        assess_url = None  # type: ignore[assignment]


@dataclass
class ScamFinding:
    category: str
    severity: str  # "high" | "medium" | "low"
    title: str
    evidence: str
    start: int
    end: int
    recommendation: str


@dataclass
class ScamMessageReport:
    score: int  # 0-100, higher = riskier
    level: str  # "high" | "medium" | "low"
    findings: list[ScamFinding] = field(default_factory=list)
    urls: list[str] = field(default_factory=list)


# (category, severity, weight, title, pattern, recommendation)
_RULES: tuple[tuple[str, str, int, str, str, str], ...] = (
    (
        "credential_request", "high", 35, "Asks for a secret code or password",
        r"(?:share|send|tell|give|enter|provide|reply with)\b[^.\n]{0,40}"
        r"\b(?:otp|one[- ]time (?:code|password)|verification code|password|pin|cvv)\b"
        r"|\b(?:otp|verification code)\b[^.\n]{0,40}"
        r"\b(?:share|send|tell|give|enter|provide)\b",
        "Banks and platforms never ask for OTPs, PINs or passwords. "
        "Do not share it; contact the provider on its official number.",
    ),
    (
        "prize_bait", "high", 30, "Prize / lottery bait",
        r"\byou(?:'ve| have)? won\b|\blucky (?:draw|winner)\b"
        r"|\bclaim your (?:prize|reward|gift|winnings)\b|\blottery\b",
        "Unsolicited prizes are a classic lure. Verify with the named "
        "organisation directly; never pay a fee to 'release' a prize.",
    ),
    (
        "guaranteed_returns", "high", 25, "Guaranteed / doubled returns",
        r"\bdouble your (?:money|investment)\b"
        r"|\bguaranteed (?:profit|returns?|income)\b"
        r"|\brisk[- ]free (?:investment|profit|returns?)\b",
        "No legitimate investment guarantees returns. Treat guaranteed "
        "profit claims as a scam signal and check regulator registers.",
    ),
    (
        "unusual_payment", "high", 30, "Unusual payment demand",
        r"\bpay(?:ment)?\b[^.\n]{0,40}\b(?:gift cards?|wire transfer|crypto(?:currency)?|bitcoin)\b"
        r"|\b(?:processing|release|activation) fee\b[^.\n]{0,40}"
        r"\b(?:pay|send|transfer)\b"
        r"|\b(?:pay|send|transfer)\b[^.\n]{0,40}"
        r"\b(?:processing|release|activation) fee\b",
        "Gift-card, wire and crypto payments are hard to reverse. "
        "Pause and verify the request through an official channel.",
    ),
    (
        "identity_documents", "medium", 18, "Asks for identity / bank details",
        r"(?:send|share|upload|provide)\b[^.\n]{0,40}"
        r"\b(?:cnic|passport|id card|bank (?:details|statement)|account number|iban)\b",
        "Only share identity documents through a provider's official "
        "app or branch, never in reply to an unsolicited message.",
    ),
    (
        "urgency_pressure", "medium", 18, "Urgency / threat pressure",
        r"\bact now\b|\burgent(?:ly)?\b|\bimmediate action (?:is )?required\b"
        r"|\baccount (?:will be|is being) (?:blocked|suspended|closed|frozen)\b"
        r"|\bwithin (?:\d+ )?(?:hours?|minutes?)\b[^.\n]{0,40}"
        r"\b(?:blocked|suspended|closed|expire[sd]?|deactivated)\b"
        r"|\blast chance\b",
        "Pressure to act fast is meant to stop you checking. Slow down "
        "and verify through the official app or number.",
    ),
    (
        "secrecy_instruction", "medium", 15, "Tells you to keep it secret",
        r"\b(?:don'?t|do not|never)\b[^.\n]{0,30}"
        r"\b(?:tell anyone|contact (?:the )?(?:bank|police)|inform)\b"
        r"|\bkeep (?:this|it) (?:a )?secret\b",
        "Legitimate providers do not ask for secrecy. Tell someone you "
        "trust and verify independently before doing anything.",
    ),
    (
        "authority_claim", "low", 8, "Generic authority greeting",
        r"\bdear (?:customer|user|account holder|valued customer)\b"
        r"|\b(?:security department|official notice|tax authority)\b",
        "Generic greetings with an authority claim are common in "
        "impersonation messages; check the sender via official channels.",
    ),
)

_URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>()\[\]\"']+", re.IGNORECASE)


def _level(score: int) -> str:
    return "high" if score >= 60 else "medium" if score >= 30 else "low"


def assess_message(text: str) -> ScamMessageReport:
    """Score a pasted message for scam patterns, with evidence spans."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not text.strip():
        raise ValueError("text must not be empty")

    weighted: list[tuple[int, ScamFinding]] = []
    for category, severity, weight, title, pattern, recommendation in _RULES:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            weighted.append((weight, ScamFinding(
                category=category,
                severity=severity,
                title=title,
                evidence=match.group().strip(),
                start=match.start(),
                end=match.end(),
                recommendation=recommendation,
            )))

    urls: list[str] = []
    for match in _URL_RE.finditer(text):
        url = match.group().rstrip(".,;:!?")
        urls.append(url)
        if assess_url is None:
            continue
        risk = assess_url(url)
        if risk.score >= 30:
            weight = 25 if risk.score >= 60 else 12
            weighted.append((weight, ScamFinding(
                category="risky_link",
                severity="high" if risk.score >= 60 else "medium",
                title=f"Risky link (URL risk {risk.score}/100)",
                evidence=url,
                start=match.start(),
                end=match.start() + len(url),
                recommendation="; ".join(risk.reasons),
            )))

    weighted.sort(key=lambda item: -item[0])
    score = min(sum(weight for weight, _ in weighted), 100)
    return ScamMessageReport(
        score=score,
        level=_level(score),
        findings=[finding for _, finding in weighted],
        urls=urls,
    )
