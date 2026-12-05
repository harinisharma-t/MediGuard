
import sqlite3

from backend.services import collect_rxnorm_data as rxnorm


def test_extract_brand_name():
    assert (
        rxnorm.extract_brand_name(
            "Dexamethasone Injection [Dexycu]"
        )
        == "Dexycu"
    )


def test_extract_brand_name_without_brand():
    assert (
        rxnorm.extract_brand_name(
            "Dexamethasone Injection"
        )
        is None
    )


def test_get_ingredients(monkeypatch):
    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "relatedGroup": {
                    "conceptGroup": [
                        {
                            "conceptProperties": [
                                {
                                    "name": "dexamethasone",
                                    "rxcui": "3264",
                                    "tty": "IN",
                                }
                            ]
                        }
                    ]
                }
            }

    def mock_get(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(rxnorm.requests, "get", mock_get)

    assert rxnorm.get_ingredients("2045409") == [
        "dexamethasone"
    ]


def test_save_to_database(tmp_path, monkeypatch):
    database_file = tmp_path / "test.db"

    connection = sqlite3.connect(database_file)
    connection.execute(
        """
        CREATE TABLE drugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            generic_name TEXT NOT NULL,
            brand_name TEXT,
            active_ingredient TEXT,
            rxcui TEXT UNIQUE,
            product_name TEXT,
            product_type TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()
    connection.close()

    monkeypatch.setattr(
        rxnorm,
        "DATABASE_FILE",
        database_file,
    )

    records = [
        {
            "generic_name": "dexamethasone",
            "brand_name": "Dexycu",
            "active_ingredient": "dexamethasone",
            "rxcui": "2045409",
            "product_name": "Dexamethasone Injection [Dexycu]",
            "tty": "SBD",
        }
    ]

    inserted = rxnorm.save_to_database(records)

    assert inserted == 1

    # Importing the same RxCUI again should not create a duplicate.
    inserted_again = rxnorm.save_to_database(records)

    assert inserted_again == 0

    connection = sqlite3.connect(database_file)
    count = connection.execute(
        "SELECT COUNT(*) FROM drugs"
    ).fetchone()[0]
    connection.close()

    assert count == 1

def test_validate_rxnorm_records():
    records = [
        {
            "generic_name": "dexamethasone",
            "brand_name": "Dexycu",
            "active_ingredient": "dexamethasone",
            "rxcui": "2045409",
            "product_name": "Dexamethasone Injection [Dexycu]",
            "tty": "SBD",
        },
        {
            "generic_name": "",
            "brand_name": None,
            "active_ingredient": "",
            "rxcui": "123",
            "product_name": "Invalid medicine",
            "tty": "SCD",
        },
    ]

    valid_records = rxnorm.validate_rxnorm_records(records)

    assert len(valid_records) == 1
    assert valid_records[0]["rxcui"] == "2045409"


def test_validate_rxnorm_records_removes_duplicate_rxcui():
    record = {
        "generic_name": "dexamethasone",
        "brand_name": None,
        "active_ingredient": "dexamethasone",
        "rxcui": "2045404",
        "product_name": "Dexamethasone Injection",
        "tty": "SCD",
    }

    records = [record, record.copy()]

    valid_records = rxnorm.validate_rxnorm_records(records)

    assert len(valid_records) == 1


def test_validate_rxnorm_records_rejects_branded_product_without_brand():
    record = {
        "generic_name": "dexamethasone",
        "brand_name": None,
        "active_ingredient": "dexamethasone",
        "rxcui": "2045409",
        "product_name": "Dexamethasone Injection",
        "tty": "SBD",
    }

    valid_records = rxnorm.validate_rxnorm_records([record])

    assert valid_records == []
