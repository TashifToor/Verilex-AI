import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services"))
from quick_checks import (  # noqa: E402
    MAX_TEXT_LENGTH,
    MAX_URL_LENGTH,
    check_message,
    check_url,
    extract_document_entities,
)


def test_check_url_flags_brand_impersonation_with_reasons():
    result = check_url("http://paypal-secure-login.verify-account.xyz/claim")
    assert result["level"] == "high"
    assert result["score"] >= 60
    assert any("paypal" in reason for reason in result["reasons"])


def test_check_url_legit_url_is_low_risk_and_stripped():
    result = check_url("  https://www.google.com/search  ")
    assert result["url"] == "https://www.google.com/search"
    assert result["level"] == "low"
    assert result["reasons"]


def test_extract_entities_returns_counts_and_evidence_spans():
    text = "Pay PKR 100,000 by 2027-01-15; contact Legal@Acme.example."
    result = extract_document_entities(text)
    assert result["counts"] == {"money": 1, "date": 1, "email": 1}
    for entity in result["entities"]:
        assert text[entity["start"]:entity["end"]] == entity["value"]
    normalized = {e["kind"]: e["normalized"] for e in result["entities"]}
    assert normalized == {
        "money": "PKR 100000",
        "date": "2027-01-15",
        "email": "legal@acme.example",
    }


def test_extract_entities_plain_text_is_empty_not_an_error():
    assert extract_document_entities("Nothing to extract here.") == {
        "counts": {},
        "entities": [],
    }


@pytest.mark.parametrize("bad", ["", "   "])
def test_empty_input_is_rejected(bad):
    with pytest.raises(ValueError):
        check_url(bad)
    with pytest.raises(ValueError):
        extract_document_entities(bad)


def test_oversized_input_is_rejected_with_the_limit_named():
    with pytest.raises(ValueError, match=str(MAX_URL_LENGTH)):
        check_url("https://example.com/" + "a" * MAX_URL_LENGTH)
    with pytest.raises(ValueError, match=str(MAX_TEXT_LENGTH)):
        extract_document_entities("a" * (MAX_TEXT_LENGTH + 1))
    with pytest.raises(ValueError, match=str(MAX_TEXT_LENGTH)):
        check_message("a" * (MAX_TEXT_LENGTH + 1))


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        check_url(None)
    with pytest.raises(TypeError):
        extract_document_entities(42)
    with pytest.raises(TypeError):
        check_message(None)


def test_check_message_flags_otp_phishing_with_evidence_spans():
    text = (
        "URGENT: Dear customer, your account will be blocked within "
        "24 hours. Share the OTP sent to you to verify now."
    )
    result = check_message(text)
    assert result["level"] == "high"
    assert result["score"] >= 60
    categories = {f["category"] for f in result["findings"]}
    assert "credential_request" in categories
    assert "urgency_pressure" in categories
    for finding in result["findings"]:
        assert text[finding["start"]:finding["end"]].strip() == finding["evidence"]
        assert finding["recommendation"]


def test_check_message_ordinary_message_is_low_risk():
    result = check_message("Hi, our meeting moves to 3pm tomorrow. See you there!")
    assert result["level"] == "low"
    assert result["findings"] == []
    assert result["urls"] == []


def test_check_message_scores_risky_link_via_url_checker():
    result = check_message(
        "Verify here: http://paypal-secure-login.verify-account.xyz/claim"
    )
    assert result["urls"] == ["http://paypal-secure-login.verify-account.xyz/claim"]
    assert any(f["category"] == "risky_link" for f in result["findings"])
