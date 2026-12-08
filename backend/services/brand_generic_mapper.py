
import sqlite3
from pathlib import Path


DATABASE_FILE = (
    Path(__file__).resolve().parents[2]
    / "database"
    / "mediguard.db"
)


def get_generic_ingredients(brand_name):
    """
    Find generic ingredients associated with an exact brand name.

    Returns unique ingredients from verified database records.
    """

    if not isinstance(brand_name, str) or not brand_name.strip():
        return []

    with sqlite3.connect(DATABASE_FILE) as connection:
        rows = connection.execute(
            """
            SELECT DISTINCT generic_name
            FROM drugs
            WHERE LOWER(TRIM(brand_name)) = LOWER(TRIM(?))
              AND generic_name IS NOT NULL
              AND TRIM(generic_name) != ''
            """,
            (brand_name.strip(),),
        ).fetchall()

    return [row[0] for row in rows]


if __name__ == "__main__":
    for brand in ["Dexycu", "Eylea", "Pavblu"]:
        print(f"{brand} -> {get_generic_ingredients(brand)}")
