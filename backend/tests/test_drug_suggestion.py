
from unittest.mock import patch

from backend.services.drug_suggestion import suggest_drug_name


KNOWN_DRUGS = [
    "naproxen",
    "povidone-iodine",
    "silicea",
    "benzalkonium chloride",
]


@patch(
    "backend.services.drug_suggestion.get_known_drug_names",
    return_value=KNOWN_DRUGS,
)
def test_suggests_correct_medicine_spelling(mock_drugs):
    result = suggest_drug_name("naproxin")

    assert result is not None
    assert result["suggested_name"] == "naproxen"
    assert result["searched_name"] == "naproxin"


@patch(
    "backend.services.drug_suggestion.get_known_drug_names",
    return_value=KNOWN_DRUGS,
)
def test_suggestion_requires_confirmation(mock_drugs):
    result = suggest_drug_name("naproxin")

    assert result["requires_confirmation"] is True


@patch(
    "backend.services.drug_suggestion.get_known_drug_names",
    return_value=KNOWN_DRUGS,
)
def test_unknown_medicine_returns_no_suggestion(mock_drugs):
    result = suggest_drug_name("completelyunknown")

    assert result is None


def test_empty_medicine_name_returns_no_suggestion():
    assert suggest_drug_name("") is None


def test_invalid_medicine_input_returns_no_suggestion():
    assert suggest_drug_name(None) is None
    assert suggest_drug_name(123) is None
