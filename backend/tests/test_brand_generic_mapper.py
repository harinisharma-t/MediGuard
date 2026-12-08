
from unittest.mock import patch

from backend.services.brand_generic_mapper import get_generic_ingredients


@patch(
    "backend.services.brand_generic_mapper.sqlite3.connect"
)
def test_dexycu_maps_to_dexamethasone(mock_connect):
    mock_connection = mock_connect.return_value.__enter__.return_value
    mock_connection.execute.return_value.fetchall.return_value = [
        ("dexamethasone",)
    ]

    result = get_generic_ingredients("Dexycu")

    assert result == ["dexamethasone"]


@patch(
    "backend.services.brand_generic_mapper.sqlite3.connect"
)
def test_eylea_returns_unique_ingredient(mock_connect):
    mock_connection = mock_connect.return_value.__enter__.return_value
    mock_connection.execute.return_value.fetchall.return_value = [
        ("aflibercept",)
    ]

    result = get_generic_ingredients("Eylea")

    assert result == ["aflibercept"]


@patch(
    "backend.services.brand_generic_mapper.sqlite3.connect"
)
def test_brand_lookup_is_case_insensitive(mock_connect):
    mock_connection = mock_connect.return_value.__enter__.return_value
    mock_connection.execute.return_value.fetchall.return_value = [
        ("aflibercept",)
    ]

    result = get_generic_ingredients("EYLEA")

    assert result == ["aflibercept"]


def test_empty_brand_name_returns_empty_list():
    assert get_generic_ingredients("") == []


def test_invalid_brand_name_returns_empty_list():
    assert get_generic_ingredients(None) == []
    assert get_generic_ingredients(123) == []


@patch(
    "backend.services.brand_generic_mapper.sqlite3.connect"
)
def test_unknown_brand_returns_empty_list(mock_connect):
    mock_connection = mock_connect.return_value.__enter__.return_value
    mock_connection.execute.return_value.fetchall.return_value = []

    result = get_generic_ingredients("UnknownBrand")

    assert result == []
