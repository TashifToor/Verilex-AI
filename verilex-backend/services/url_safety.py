"""Heuristic URL safety checks for VeriLex scam detection.

Pure-stdlib, deterministic checks that run before any LLM call:
suspicious TLDs, IP hosts, punycode, brand impersonation in subdomains,
excessive hyphens/subdomains, and credential-harvesting keywords.
Returns a 0-100 risk score with human-readable reasons (evidence first).
"""
from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

SUSPICIOUS_TLDS = {"zip", "mov", "top", "xyz", "click", "loan", "work", "gq", "tk", "ml", "cf"}
BRANDS = ("paypal", "google", "microsoft", "apple", "amazon", "facebook", "instagram", "whatsapp", "netflix", "binance")
BAIT_WORDS = ("verify", "login", "secure", "account", "update", "confirm", "wallet", "bonus", "free", "prize", "claim")


@dataclass
class UrlRisk:
    url: str
    score: int
    level: str
    reasons: list[str] = field(default_factory=list)


def _level(score: int) -> str:
    return "high" if score >= 60 else "medium" if score >= 30 else "low"


def assess_url(url: str) -> UrlRisk:
    raw = url.strip()
    parsed = urlparse(raw if "://" in raw else f"https://{raw}")
    host = (parsed.hostname or "").lower()
    reasons: list[str] = []
    score = 0
    if not host:
        return UrlRisk(raw, 100, "high", ["No valid host could be parsed"])
    if parsed.scheme != "https":
        score += 15; reasons.append("Not served over HTTPS")
    try:
        ipaddress.ip_address(host)
        score += 35; reasons.append("Host is a raw IP address, not a domain")
    except ValueError:
        pass
    if "xn--" in host:
        score += 30; reasons.append("Punycode host (possible look-alike domain)")
    labels = host.split(".")
    tld = labels[-1] if labels else ""
    if tld in SUSPICIOUS_TLDS:
        score += 20; reasons.append(f"High-abuse TLD: .{tld}")
    if len(labels) > 4:
        score += 15; reasons.append(f"Unusually many subdomains ({len(labels) - 2})")
    if host.count("-") >= 3:
        score += 10; reasons.append("Many hyphens in host name")
    registrable = ".".join(labels[-2:]) if len(labels) >= 2 else host
    for brand in BRANDS:
        if brand in host and not registrable.startswith(f"{brand}."):
            score += 35; reasons.append(f"Brand name '{brand}' used outside its real domain")
            break
    path_text = f"{host}{parsed.path}".lower()
    bait = [w for w in BAIT_WORDS if re.search(rf"(?<![a-z]){w}(?![a-z])", path_text.replace("-", " ").replace("/", " "))]
    if len(bait) >= 2:
        score += 15; reasons.append(f"Credential-bait keywords: {', '.join(sorted(set(bait)))}")
    if "@" in raw.split("/")[2] if "://" in raw and len(raw.split("/")) > 2 else False:
        score += 25; reasons.append("URL contains '@' userinfo trick")
    score = min(score, 100)
    if not reasons:
        reasons.append("No heuristic red flags found")
    return UrlRisk(raw, score, _level(score), reasons)
