import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services"))
from clause_checks import check_clauses

BALANCED_CONTRACT = """
This agreement is governed by the laws of Pakistan. Payment is due within
30 days of invoice. Either party may end this agreement by giving 30 days
written notice of termination. Confidential information must be kept
confidential for two years. Any dispute will first go to mediation.
Limitation of liability: total liability shall not exceed fees paid.
"""

RISKY_CONTRACT = """
This agreement shall automatically renew each year. The Company may modify
these terms at any time in its sole discretion. The Contractor accepts
unlimited liability and shall indemnify the Company against all claims.
The Company may terminate this agreement immediately without notice.
The Contractor waives any right to a jury trial and agrees to binding
arbitration. The Contractor shall not compete with the Company.
"""


def test_balanced_contract_is_low_risk():
    report = check_clauses(BALANCED_CONTRACT)
    assert report.level == "low"
    assert report.findings == []
    assert report.missing_clauses == []


def test_risky_contract_is_high_risk():
    report = check_clauses(RISKY_CONTRACT)
    assert report.level == "high" and report.score >= 60
    categories = {f.category for f in report.findings}
    assert {"auto_renewal", "unilateral_change", "unlimited_liability",
            "termination_without_notice", "non_compete"} <= categories


def test_findings_carry_evidence_and_recommendation():
    report = check_clauses(RISKY_CONTRACT)
    for finding in report.findings:
        assert finding.evidence
        assert finding.recommendation
        assert finding.severity in {"high", "medium", "low"}


def test_high_severity_findings_come_first():
    severities = [f.severity for f in check_clauses(RISKY_CONTRACT).findings]
    assert severities == sorted(severities, key={"high": 0, "medium": 1, "low": 2}.get)


def test_missing_standard_clauses_are_reported():
    report = check_clauses("The parties agree to work together in good faith.")
    assert "governing_law" in report.missing_clauses
    assert "payment_terms" in report.missing_clauses
    assert report.score > 0


def test_empty_text_reports_everything_missing():
    report = check_clauses("")
    assert report.findings == []
    assert len(report.missing_clauses) == 6
    assert report.score == 20  # missing-clause contribution is capped


def test_score_is_capped_at_100():
    report = check_clauses(RISKY_CONTRACT * 3)
    assert report.score <= 100


def test_non_solicitation_is_flagged():
    report = check_clauses(
        "For 24 months after termination the Contractor shall not solicit "
        "any employees or clients of the Company."
    )
    assert "non_solicitation" in {f.category for f in report.findings}


def test_unilateral_price_increase_is_flagged():
    report = check_clauses(
        "The Company may increase its fees at any time in its sole discretion."
    )
    assert "unilateral_price_increase" in {f.category for f in report.findings}


def test_noticed_price_review_is_not_flagged():
    # A price change tied to notice / agreement is ordinary, not unilateral.
    report = check_clauses(
        "Fees may be reviewed annually by mutual agreement, with 30 days "
        "written notice before any change takes effect."
    )
    assert "unilateral_price_increase" not in {f.category for f in report.findings}
