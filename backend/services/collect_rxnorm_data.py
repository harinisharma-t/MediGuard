
import re
import sqlite3
import time
from pathlib import Path

import requests


RXNORM_BASE_URL = "https://rxnav.nlm.nih.gov/REST"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_FILE = PROJECT_ROOT / "database" / "mediguard.db"


def get_drug_concepts(tty, limit):
    """Retrieve drug concepts from RxNorm."""

    response = requests.get(
        f"{RXNORM_BASE_URL}/allconcepts.json",
        params={"tty": tty},
        timeout=30,
    )

    response.raise_for_status()

    data = response.json()

    concepts = (
        data.get("minConceptGroup", {})
        .get("minConcept", [])
    )

    return concepts[:limit]


def get_ingredients(rxcui):
    """Retrieve active ingredient concepts for a drug."""

    response = requests.get(
        f"{RXNORM_BASE_URL}/rxcui/{rxcui}/related.json",
        params={"tty": "IN"},
        timeout=15,
    )

    response.raise_for_status()

    data = response.json()

    groups = (
        data.get("relatedGroup", {})
        .get("conceptGroup", [])
    )

    ingredients = []

    for group in groups:
        for concept in group.get("conceptProperties", []):
            if concept.get("tty") == "IN":
                name = concept.get("name")

                if name and name not in ingredients:
                    ingredients.append(name)

    return ingredients


def extract_brand_name(product_name):
    """Extract the brand name inside square brackets."""

    match = re.search(r"\[([^\]]+)\]\s*$", product_name)

    if match:
        return match.group(1).strip()

    return None


def collect_rxnorm_records(limit_per_type=5):
    """Collect clinical and branded drug records."""

    records = []

    for tty in ["SCD", "SBD"]:
        print(f"\nCollecting {tty} concepts...")

        try:
            concepts = get_drug_concepts(
                tty,
                limit_per_type,
            )
        except (requests.RequestException, ValueError) as error:
            print(f"Unable to collect {tty} concepts: {error}")
            continue

        for concept in concepts:
            rxcui = concept.get("rxcui")
            product_name = concept.get("name", "")

            if not rxcui or not product_name:
                continue

            try:
                ingredients = get_ingredients(rxcui)
            except (requests.RequestException, ValueError) as error:
                print(f"Skipping {product_name}: {error}")
                continue

            time.sleep(0.1)

            if not ingredients:
                print(f"No ingredients found: {product_name}")
                continue

            generic_name = ", ".join(ingredients)

            brand_name = (
                extract_brand_name(product_name)
                if tty == "SBD"
                else None
            )

            if tty == "SBD" and not brand_name:
                print(f"No brand name found: {product_name}")
                continue

            records.append({
                "generic_name": generic_name,
                "brand_name": brand_name,
                "active_ingredient": generic_name,
                "rxcui": rxcui,
                "product_name": product_name,
                "tty": tty,
            })

    return records


def validate_rxnorm_records(records):
    """Validate RxNorm records before database insertion."""

    valid_records = []
    seen_rxcuis = set()
    rejected_count = 0

    for record in records:
        rxcui = record.get("rxcui")
        generic_name = record.get("generic_name")
        active_ingredient = record.get("active_ingredient")
        product_name = record.get("product_name")
        product_type = record.get("tty")
        brand_name = record.get("brand_name")

        if not all([
            isinstance(rxcui, str) and rxcui.strip(),
            isinstance(generic_name, str) and generic_name.strip(),
            isinstance(active_ingredient, str)
            and active_ingredient.strip(),
            isinstance(product_name, str) and product_name.strip(),
            product_type in ("SCD", "SBD"),
        ]):
            rejected_count += 1
            continue

        if rxcui in seen_rxcuis:
            rejected_count += 1
            continue

        if product_type == "SBD" and (
            not isinstance(brand_name, str) or not brand_name.strip()
        ):
            rejected_count += 1
            continue

        if product_type == "SCD" and brand_name is not None:
            rejected_count += 1
            continue

        seen_rxcuis.add(rxcui)
        valid_records.append(record)

    print("Valid records:", len(valid_records))
    print("Rejected records:", rejected_count)

    return valid_records


def save_to_database(records):
    """Insert RxNorm products without duplicating existing RxCUIs."""

    connection = sqlite3.connect(DATABASE_FILE)
    inserted_count = 0

    try:
        for record in records:
            existing = connection.execute(
                """
                SELECT id
                FROM drugs
                WHERE rxcui = ?
                """,
                (record["rxcui"],),
            ).fetchone()

            if existing:
                continue

            connection.execute(
                """
                INSERT INTO drugs (
                    generic_name,
                    brand_name,
                    active_ingredient,
                    rxcui,
                    product_name,
                    product_type
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    record["generic_name"],
                    record["brand_name"],
                    record["active_ingredient"],
                    record["rxcui"],
                    record["product_name"],
                    record["tty"],
                ),
            )

            inserted_count += 1

        connection.commit()

    finally:
        connection.close()

    return inserted_count

if __name__ == "__main__":
    print("Starting RxNorm collection...")

    records = collect_rxnorm_records(limit_per_type=5)
    records = validate_rxnorm_records(records)

    print("\nCollection completed.")
    print("Valid records collected:", len(records))

    inserted_count = save_to_database(records)

    print("\nDatabase import completed.")
    print("New records inserted:", inserted_count)

    connection = sqlite3.connect(DATABASE_FILE)

    total_count = connection.execute(
        "SELECT COUNT(*) FROM drugs"
    ).fetchone()[0]

    connection.close()

    print("Total medicines in database:", total_count)