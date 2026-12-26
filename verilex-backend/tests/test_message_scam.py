import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services"))
from message_scam import assess_message


def test_ordinary_message_low_risk():
    r = assess_message("Hi, our meeting moves to 3pm tomorrow. See you there!")
    assert r.level == "low" and r.score < 30
    assert r.findings == [] and r.urls == []


def test_otp_phishing_message_high_risk():
    text = ("URGENT: Dear customer, your account will be blocked within "
            "24 hours. Share the OTP sent to you to verify now.")
    r = assess_message(text)
    assert r.level == "high" and r.score >= 60
    categories = {f.category for f in r.findings}
    assert "credential_request" in categories
    assert "urgency_pressure" in categories


def test_prize_and_fee_bait_flagged():
    r = assess_message(
        "Congratulations, you have won the lottery! "
        "Pay the processing fee by gift card to claim your prize."
    )
    categories = {f.category for f in r.findings}
    assert "prize_bait" in categories
    assert "unusual_payment" in categories
    assert r.level == "high"


def test_risky_link_scored_via_url_checker():
    r = assess_message(
        "Verify here: http://paypal-secure-login.verify-account.xyz/claim"
    )
    assert r.urls == ["http://paypal-secure-login.verify-account.xyz/claim"]
    assert any(f.category == "risky_link" for f in r.findings)


def test_legit_link_not_flagged_as_risky():
    r = assess_message("Details are at https://www.google.com/search for you.")
    assert r.urls and not any(f.category == "risky_link" for f in r.findings)
    assert r.level == "low"


def test_evidence_spans_match_text():
    text = "Please do not tell anyone, just send your password to confirm."
    r = assess_message(text)
    assert r.findings
    for f in r.findings:
        assert text[f.start:f.end].strip() == f.evidence


def test_guaranteed_returns_flagged():
    r = assess_message("Invest now and double your money with guaranteed profit!")
    assert any(f.category == "guaranteed_returns" for f in r.findings)


def test_empty_and_non_string_rejected():
    for bad, error in [("   ", ValueError), (None, TypeError)]:
        try:
            assess_message(bad)
        except error:
            pass
        else:
            raise AssertionError(f"expected {error.__name__} for {bad!r}")
