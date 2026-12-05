
import sqlite3
from pathlib import Path


DATABASE_FILE = (
    Path(__file__).resolve().parent / "mediguard.db"
)


def migrate_database():
    connection = sqlite3.connect(DATABASE_FILE)

    try:
        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(drugs)"
            ).fetchall()
        }

        new_columns = {
            "rxcui": "TEXT",
            "product_name": "TEXT",
            "product_type": "TEXT",
        }

        for column_name, column_type in new_columns.items():
            if column_name not in columns:
                connection.execute(
                    f"ALTER TABLE drugs ADD COLUMN "
                    f"{column_name} {column_type}"
                )

        connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_drugs_rxcui
            ON drugs(rxcui)
            WHERE rxcui IS NOT NULL
            """
        )

        connection.commit()

        print("Database migration successful.")
        print("Updated drugs table columns:")

        for column in connection.execute(
            "PRAGMA table_info(drugs)"
        ).fetchall():
            print(column[1])

        print(
            "Existing medicine count:",
            connection.execute(
                "SELECT COUNT(*) FROM drugs"
            ).fetchone()[0],
        )

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_database()
