from backend.services.drug_name_normalizer import (
    normalize_drug_name,
    build_drug_name_mapping,
)


def test_normalize_drug_name():
    assert normalize_drug_name("  Naproxen  ") == "naproxen"


def test_normalize_drug_name_removes_extra_spaces():
    assert normalize_drug_name("Povidone   Iodine") == "povidone iodine"


def test_normalize_empty_drug_name():
    assert normalize_drug_name("") == ""


def test_build_mapping_from_openfda_lists():
    records = [
        {
            "brand_name": ["Tylenol"],
            "generic_name": ["Acetaminophen"],
        }
    ]

    mapping = build_drug_name_mapping(records)

    assert mapping == {"tylenol": "acetaminophen"}


def test_build_mapping_from_database_strings():
    records = [
        {
            "brand_name": "Betadine",
            "generic_name": "Povidone-Iodine",
        }
    ]

    mapping = build_drug_name_mapping(records)

    assert mapping == {"betadine": "povidone iodine"}


def test_build_mapping_handles_missing_names():
    records = [
        {"brand_name": None, "generic_name": None},
        {"brand_name": "UnknownBrand", "generic_name": None},
    ]

    assert build_drug_name_mapping(records) == {}


def test_build_mapping_handles_multiple_brands():
    records = [
        {
            "brand_name": ["BrandA", "BrandB"],
            "generic_name": ["MedicineA"],
        }
    ]

    mapping = build_drug_name_mapping(records)

    assert mapping == {
        "branda": "medicinea",
        "brandb": "medicinea",
    }

def test_normalize_drug_name_replaces_hyphens_with_spaces():
    assert normalize_drug_name("Povidone-Iodine") == "povidone iodine"
    
def test_normalize_drug_name_replaces_en_dash():
    assert normalize_drug_name("Povidone–Iodine") == "povidone iodine"


def test_normalize_drug_name_replaces_em_dash():
    assert normalize_drug_name("Povidone—Iodine") == "povidone iodine"