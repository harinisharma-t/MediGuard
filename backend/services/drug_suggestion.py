
import sqlite3
from pathlib import Path

from backend.services.drug_name_matcher import find_best_drug_match


DATABASE_FILE = (
    Path(__file__).resolve().parents[2]
    / "database"
    / "mediguard.db"
)


def get_known_drug_names():
    """Retrieve unique generic and brand names from the database."""

    with sqlite3.connect(DATABASE_FILE) as connection:
        rows = connection.execute(
            """
            SELECT generic_name FROM drugs
            WHERE generic_name IS NOT NULL

            UNION

            SELECT brand_name FROM drugs
            WHERE brand_name IS NOT NULL;
            """
        ).fetchall()

    return [
        row[0]
        for row in rows
        if row[0] and row[0].strip()
    ]


def suggest_drug_name(drug_name, score_cutoff=85):
    """
    Suggest a possible medicine-name correction.

    This function never confirms or substitutes a medicine.
    """

    if not isinstance(drug_name, str) or not drug_name.strip():
        return None

    known_drugs = get_known_drug_names()

    match = find_best_drug_match(
        drug_name,
        known_drugs,
        score_cutoff=score_cutoff,
    )

    if not match:
        return None

    return {
        "searched_name": drug_name.strip(),
        "suggested_name": match["matched_name"],
        "similarity_score": match["score"],
        "requires_confirmation": True,
    }
