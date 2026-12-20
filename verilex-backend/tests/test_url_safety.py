import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services"))
from url_safety import assess_url

def test_legit_url_low_risk():
    r = assess_url("https://www.google.com/search")
    assert r.level == "low" and r.score < 30

def test_brand_impersonation_high_risk():
    r = assess_url("http://paypal-secure-login.verify-account.xyz/claim")
    assert r.level == "high" and r.score >= 60
    assert any("paypal" in reason for reason in r.reasons)

def test_ip_host_flagged():
    r = assess_url("http://192.168.1.10/login")
    assert any("IP address" in reason for reason in r.reasons)

def test_reasons_always_present():
    assert assess_url("https://example.com").reasons
