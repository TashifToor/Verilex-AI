import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services"))
from document_entities import extract_entities  # noqa: E402

CONTRACT = (
    "This agreement is made on 23 December 2026 between Acme (Pvt) Ltd "
    "(contact: Legal@Acme.example, +92-336-2715232, www.acme.example) "
    "and the client. The fee is PKR 100,000, payable by 2027-01-15, "
    "with a late charge of 2.5 percent. A deposit of $1,500.50 is due "
    "on 05/01/2027. Questions: legal@acme.example."
)


def test_extracts_every_kind_with_evidence_spans():
    report = extract_entities(CONTRACT)
    assert report.counts == {
        "date": 3, "email": 2, "phone": 1, "url": 1,
        "money": 2, "percentage": 1,
    }
    for entity in report.entities:
        assert CONTRACT[entity.start:entity.end] == entity.value
    starts = [entity.start for entity in report.entities]
    assert starts == sorted(starts)


def test_normalized_forms_compare_equal_across_spellings():
    report = extract_entities(CONTRACT)
    assert report.unique_values("email") == ["legal@acme.example"]
    assert report.unique_values("phone") == ["+923362715232"]
    assert report.unique_values("date") == [
        "2026-12-23", "2027-01-15", "2027-01-05",
    ]
    assert report.unique_values("money") == ["PKR 100000", "USD 1500.50"]
    assert report.unique_values("percentage") == ["2.5%"]


def test_long_date_both_orders_and_currency_suffix():
    report = extract_entities("Signed December 23, 2026; rent 5000 PKR.")
    assert report.unique_values("date") == ["2026-12-23"]
    assert report.unique_values("money") == ["PKR 5000"]


def test_impossible_dates_are_skipped_not_reported():
    report = extract_entities("Due 2026-02-30, moved to 2026-03-01.")
    assert report.unique_values("date") == ["2026-03-01"]


def test_date_and_amount_digits_are_not_also_phones():
    report = extract_entities("On 2026-12-23 pay PKR 100,000 (10%).")
    assert report.by_kind("phone") == []
    assert report.counts == {"date": 1, "money": 1, "percentage": 1}


def test_url_trailing_punctuation_is_not_part_of_the_url():
    report = extract_entities("See https://acme.example/terms.")
    assert report.unique_values("url") == ["https://acme.example/terms"]


def test_empty_and_plain_text_yield_no_entities():
    assert extract_entities("").entities == []
    assert extract_entities("No entities in this sentence.").counts == {}


def test_non_string_input_raises():
    with pytest.raises(TypeError):
        extract_entities(None)
