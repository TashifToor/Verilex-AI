"""Explainable business trust scoring for VeriLex business verification.

Pure-stdlib, deterministic scoring that runs before (or instead of) any
LLM judgement: each observable signal -- domain age, SSL, contact
details, published policies, registration, reviews, social presence --
earns a fixed number of points, and every point is reported with the
evidence behind it. A missing signal earns zero and is named in
``missing_signals``, so a low score always says *why* it is low instead
of asking the reader to trust a bare number.

The 0-100 score uses the same bands as the business agent's
verification status: >= 75 high trust, >= 50 medium, >= 25 low,
below that very low.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TrustSignal:
    name: str
    points: int
    max_points: int
    evidence: str


@dataclass
class TrustReport:
    score: int  # 0-100, higher = more trustworthy
    level: str  # "high" | "medium" | "low" | "very_low"
    signals: list[TrustSignal] = field(default_factory=list)
    missing_signals: list[str] = field(default_factory=list)


def _level(score: int) -> str:
    if score >= 75:
        return "high"
    if score >= 50:
        return "medium"
    if score >= 25:
        return "low"
    return "very_low"


def _domain_age_signal(age_days: int | None) -> TrustSignal:
    if age_days is None:
        return TrustSignal("domain_age", 0, 20, "Domain age unknown.")
    if age_days < 0:
        raise ValueError("domain_age_days cannot be negative")
    if age_days >= 3 * 365:
        points = 20
    elif age_days >= 365:
        points = 15
    elif age_days >= 180:
        points = 10
    elif age_days >= 30:
        points = 5
    else:
        points = 0
    return TrustSignal(
        "domain_age", points, 20,
        f"Domain is {age_days} day(s) old.",
    )


def _bool_signal(name: str, present: bool, max_points: int,
                 present_evidence: str, absent_evidence: str) -> TrustSignal:
    return TrustSignal(
        name,
        max_points if present else 0,
        max_points,
        present_evidence if present else absent_evidence,
    )


def _review_signal(rating: float | None, count: int) -> TrustSignal:
    if count < 0:
        raise ValueError("review_count cannot be negative")
    if rating is not None and not 0 <= rating <= 5:
        raise ValueError("review_rating must be between 0 and 5")
    if rating is None or count == 0:
        return TrustSignal("reviews", 0, 10, "No customer reviews found.")
    if rating >= 4.0 and count >= 20:
        points = 10
    elif rating >= 3.5 and count >= 5:
        points = 6
    elif rating >= 3.0:
        points = 3
    else:
        points = 0
    return TrustSignal(
        "reviews", points, 10,
        f"Average rating {rating:.1f}/5 across {count} review(s).",
    )


def score_business_trust(
    *,
    domain_age_days: int | None = None,
    ssl_valid: bool = False,
    name_matches_domain: bool = False,
    has_contact_email: bool = False,
    has_phone: bool = False,
    has_physical_address: bool = False,
    has_privacy_policy: bool = False,
    has_terms: bool = False,
    has_refund_policy: bool = False,
    has_registration_number: bool = False,
    review_rating: float | None = None,
    review_count: int = 0,
    social_link_count: int = 0,
) -> TrustReport:
    """Score a business from observable trust signals.

    Weights (max 100): domain age 20, SSL 15, contact details 20
    (email 8, phone 5, physical address 7), published policies 15
    (privacy / terms / refund, 5 each), registration number 10,
    reviews 10, social presence 5, business name matching its
    domain 5.
    """
    if social_link_count < 0:
        raise ValueError("social_link_count cannot be negative")

    signals = [
        _domain_age_signal(domain_age_days),
        _bool_signal("ssl", ssl_valid, 15,
                     "Valid SSL certificate.", "No valid SSL certificate."),
        _bool_signal("name_matches_domain", name_matches_domain, 5,
                     "Business name matches its domain.",
                     "Business name does not match its domain."),
        _bool_signal("contact_email", has_contact_email, 8,
                     "Contact email published.", "No contact email found."),
        _bool_signal("phone", has_phone, 5,
                     "Phone number published.", "No phone number found."),
        _bool_signal("physical_address", has_physical_address, 7,
                     "Physical address published.",
                     "No physical address found."),
        _bool_signal("privacy_policy", has_privacy_policy, 5,
                     "Privacy policy published.", "No privacy policy found."),
        _bool_signal("terms", has_terms, 5,
                     "Terms of service published.",
                     "No terms of service found."),
        _bool_signal("refund_policy", has_refund_policy, 5,
                     "Refund policy published.", "No refund policy found."),
        _bool_signal("registration_number", has_registration_number, 10,
                     "Business registration number published.",
                     "No registration number found."),
        _review_signal(review_rating, review_count),
        TrustSignal(
            "social_presence",
            5 if social_link_count >= 2 else 3 if social_link_count == 1 else 0,
            5,
            f"{social_link_count} social profile link(s) found.",
        ),
    ]

    score = sum(signal.points for signal in signals)
    missing = [s.name for s in signals if s.points == 0]
    return TrustReport(
        score=score,
        level=_level(score),
        signals=signals,
        missing_signals=missing,
    )
