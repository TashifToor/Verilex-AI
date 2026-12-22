import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services"))
from business_trust import score_business_trust  # noqa: E402

ESTABLISHED = dict(
    domain_age_days=5 * 365,
    ssl_valid=True,
    name_matches_domain=True,
    has_contact_email=True,
    has_phone=True,
    has_physical_address=True,
    has_privacy_policy=True,
    has_terms=True,
    has_refund_policy=True,
    has_registration_number=True,
    review_rating=4.6,
    review_count=120,
    social_link_count=3,
)


def test_established_business_scores_full_marks():
    report = score_business_trust(**ESTABLISHED)
    assert report.score == 100
    assert report.level == "high"
    assert report.missing_signals == []


def test_unknown_business_scores_zero_with_everything_missing():
    report = score_business_trust()
    assert report.score == 0
    assert report.level == "very_low"
    assert set(report.missing_signals) == {s.name for s in report.signals}


def test_every_signal_carries_evidence_and_bounded_points():
    report = score_business_trust(**ESTABLISHED)
    for signal in report.signals:
        assert signal.evidence
        assert 0 <= signal.points <= signal.max_points
    assert sum(s.max_points for s in report.signals) == 100
    assert sum(s.points for s in report.signals) == report.score


def test_new_domain_with_ssl_only_is_low_trust():
    report = score_business_trust(domain_age_days=10, ssl_valid=True)
    assert report.score == 15
    assert report.level == "very_low"
    assert "domain_age" in report.missing_signals
    assert "ssl" not in report.missing_signals


def test_domain_age_bands():
    def points(age):
        report = score_business_trust(domain_age_days=age)
        return next(s.points for s in report.signals if s.name == "domain_age")

    assert points(29) == 0
    assert points(30) == 5
    assert points(180) == 10
    assert points(365) == 15
    assert points(3 * 365) == 20


def test_poor_reviews_earn_no_points():
    report = score_business_trust(review_rating=1.8, review_count=40)
    assert "reviews" in report.missing_signals


def test_partial_presence_lands_in_medium_band():
    report = score_business_trust(
        domain_age_days=400, ssl_valid=True, has_contact_email=True,
        has_phone=True, has_terms=True, review_rating=3.8, review_count=8,
    )
    assert report.score == 15 + 15 + 8 + 5 + 5 + 6
    assert report.level == "medium"


@pytest.mark.parametrize("kwargs", [
    {"domain_age_days": -1},
    {"review_rating": 6.0, "review_count": 3},
    {"review_rating": 4.0, "review_count": -2},
    {"social_link_count": -1},
])
def test_invalid_inputs_raise(kwargs):
    with pytest.raises(ValueError):
        score_business_trust(**kwargs)
