"""Deterministic entity extraction for VeriLex document intelligence.

Pure-stdlib extraction that runs on the text ``DocumentService`` already
stores, before (or instead of) any LLM pass: emails, URLs, phone
numbers, dates, monetary amounts and percentages. Every entity carries
its exact character span in the source text, so a finding can always
point back at the evidence it came from, and a normalized form (ISO
dates, lower-cased emails, digit-only phones, ``PKR 100000``-style
amounts) so equal entities compare equal however they were written.

Ambiguous numeric dates are read day-first (``23/12/2026``), matching
Pakistani convention, and impossible dates (``2026-02-30``) are skipped
rather than reported. Overlapping matches resolve by kind priority --
email and URL first, then date, money and percentage, phone last -- so
the digits inside a date or an amount are never also reported as a
phone number.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_URL_RE = re.compile(r"\b(?:https?://|www\.)[^\s<>()\[\]\"']+", re.IGNORECASE)
_ISO_DATE_RE = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
_SLASH_DATE_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b")
_MONTHS = {
    name: number
    for number, name in enumerate(
        ["january", "february", "march", "april", "may", "june", "july",
         "august", "september", "october", "november", "december"],
        start=1,
    )
}
_MONTH_NAMES = "|".join(name.capitalize() for name in _MONTHS)
_LONG_DATE_RE = re.compile(
    rf"\b(?:(\d{{1,2}})\s+({_MONTH_NAMES})\s+(\d{{4}})"
    rf"|({_MONTH_NAMES})\s+(\d{{1,2}}),?\s+(\d{{4}}))\b",
    re.IGNORECASE,
)
_CURRENCY = {"rs": "PKR", "pkr": "PKR", "$": "USD", "usd": "USD",
             "€": "EUR", "eur": "EUR", "£": "GBP", "gbp": "GBP"}
_MONEY_RE = re.compile(
    r"(?P<cur>Rs\.?|PKR|USD|EUR|GBP|\$|€|£)\s*"
    r"(?P<amount>\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)"
    r"|\b(?P<amount2>\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)"
    r"\s*(?P<cur2>PKR|USD|EUR|GBP)\b",
    re.IGNORECASE,
)
_PERCENT_RE = re.compile(r"\b(\d+(?:\.\d+)?)\s*(?:%|percent\b)", re.IGNORECASE)
_PHONE_RE = re.compile(r"\+?\d[\d\s().-]{5,}\d")


@dataclass
class ExtractedEntity:
    kind: str  # "email" | "url" | "phone" | "date" | "money" | "percentage"
    value: str  # exactly as written in the document
    normalized: str  # canonical form for comparison/deduplication
    start: int  # character offset into the source text
    end: int


@dataclass
class EntityReport:
    entities: list[ExtractedEntity] = field(default_factory=list)

    @property
    def counts(self) -> dict[str, int]:
        result: dict[str, int] = {}
        for entity in self.entities:
            result[entity.kind] = result.get(entity.kind, 0) + 1
        return result

    def by_kind(self, kind: str) -> list[ExtractedEntity]:
        return [entity for entity in self.entities if entity.kind == kind]

    def unique_values(self, kind: str) -> list[str]:
        """Normalized values of one kind, deduplicated, in document order."""
        seen: list[str] = []
        for entity in self.by_kind(kind):
            if entity.normalized not in seen:
                seen.append(entity.normalized)
        return seen


def _iso(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def _candidates(text: str) -> list[tuple[int, ExtractedEntity]]:
    """All matches as (priority, entity); lower priority wins overlaps."""
    found: list[tuple[int, ExtractedEntity]] = []

    def add(priority: int, kind: str, match: re.Match,
            normalized: str, value: str | None = None) -> None:
        value = match.group() if value is None else value
        found.append((priority, ExtractedEntity(
            kind, value, normalized,
            match.start(), match.start() + len(value),
        )))

    for match in _EMAIL_RE.finditer(text):
        add(0, "email", match, match.group().lower())
    for match in _URL_RE.finditer(text):
        value = match.group().rstrip(".,;:!?")
        add(1, "url", match, value, value=value)
    for match in _ISO_DATE_RE.finditer(text):
        normalized = _iso(*(int(part) for part in match.groups()))
        if normalized:
            add(2, "date", match, normalized)
    for match in _SLASH_DATE_RE.finditer(text):
        day, month, year = (int(part) for part in match.groups())
        normalized = _iso(year, month, day)
        if normalized:
            add(2, "date", match, normalized)
    for match in _LONG_DATE_RE.finditer(text):
        if match.group(1):  # 23 December 2026
            day, month_name, year = match.group(1, 2, 3)
        else:  # December 23, 2026
            month_name, day, year = match.group(4, 5, 6)
        normalized = _iso(int(year), _MONTHS[month_name.lower()], int(day))
        if normalized:
            add(2, "date", match, normalized)
    for match in _MONEY_RE.finditer(text):
        currency = match.group("cur") or match.group("cur2")
        amount = (match.group("amount") or match.group("amount2"))
        code = _CURRENCY[currency.lower().rstrip(".")]
        add(3, "money", match, f"{code} {amount.replace(',', '')}")
    for match in _PERCENT_RE.finditer(text):
        add(4, "percentage", match, f"{match.group(1)}%")
    for match in _PHONE_RE.finditer(text):
        digits = re.sub(r"\D", "", match.group())
        if not 7 <= len(digits) <= 15:
            continue
        normalized = ("+" if match.group().startswith("+") else "") + digits
        add(5, "phone", match, normalized)
    return found


def extract_entities(text: str) -> EntityReport:
    """Extract entities from document text, in document order.

    Each entity's ``text[start:end]`` is its ``value``. Repeated
    entities are reported per occurrence; use
    ``EntityReport.unique_values`` for the deduplicated view.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    accepted: list[ExtractedEntity] = []
    for _priority, entity in sorted(
        _candidates(text), key=lambda item: (item[0], item[1].start)
    ):
        if any(entity.start < other.end and other.start < entity.end
               for other in accepted):
            continue
        accepted.append(entity)
    accepted.sort(key=lambda entity: entity.start)
    return EntityReport(entities=accepted)
