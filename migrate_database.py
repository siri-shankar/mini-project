import sqlite3
import sys
import os

REQUIRED_TABLES = [
    "Patients",
    "Medical_History",
    "Medical_Documents",
    "AI_Summaries",
    "Consent_Records",
    "Triage_Alerts",
    "Doctor_Reviews",
]


def migrate_database(db_path):
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database not found: {db_path}")

    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = OFF")

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        patient_columns = {
            row[1] for row in cursor.execute("PRAGMA table_info(Patients)")
        }

        additions = {
            "dob": "TEXT",
            "email": "TEXT",
            "language": "TEXT",
            "address": "TEXT",
            "consent": "INTEGER NOT NULL DEFAULT 0",
        }

        for column, definition in additions.items():
            if column not in patient_columns:
                cursor.execute(
                    f"ALTER TABLE Patients ADD COLUMN {column} {definition}"
                )

        cursor.execute("""
            UPDATE Patients
            SET consent = CASE
                WHEN EXISTS (
                    SELECT 1
                    FROM Consent_Records cr
                    WHERE cr.patient_id = Patients.patient_id
                      AND LOWER(cr.consent_status) = 'granted'
                      AND cr.consent_timestamp = (
                          SELECT MAX(cr2.consent_timestamp)
                          FROM Consent_Records cr2
                          WHERE cr2.patient_id = Patients.patient_id
                      )
                )
                THEN 1
                ELSE 0
            END
        """)

        history_columns = {
            row[1] for row in cursor.execute(
                "PRAGMA table_info(Medical_History)"
            )
        }

        if "history_text" not in history_columns:
            cursor.execute(
                "ALTER TABLE Medical_History ADD COLUMN history_text TEXT"
            )

        orphan_count = cursor.execute("""
            SELECT COUNT(*)
            FROM Doctor_Reviews dr
            LEFT JOIN AI_Summaries s ON dr.summary_id = s.summary_id
            WHERE s.summary_id IS NULL
        """).fetchone()[0]

        if orphan_count:
            raise ValueError(
                f"Found {orphan_count} reviews without a valid AI summary."
            )

        cursor.execute("DROP TABLE IF EXISTS Doctor_Reviews_new")

        cursor.execute("""
            CREATE TABLE Doctor_Reviews_new (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                summary_id INTEGER NOT NULL,
                review_status TEXT DEFAULT 'Pending',
                doctor_comments TEXT,
                reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
                FOREIGN KEY (summary_id) REFERENCES AI_Summaries(summary_id)
            )
        """)

        cursor.execute("""
            INSERT INTO Doctor_Reviews_new (
                review_id, patient_id, summary_id,
                review_status, doctor_comments, reviewed_at
            )
            SELECT
                dr.review_id,
                s.patient_id,
                dr.summary_id,
                dr.review_status,
                dr.doctor_comments,
                dr.reviewed_at
            FROM Doctor_Reviews dr
            JOIN AI_Summaries s ON dr.summary_id = s.summary_id
        """)

        cursor.execute("DROP TABLE Doctor_Reviews")
        cursor.execute(
            "ALTER TABLE Doctor_Reviews_new RENAME TO Doctor_Reviews"
        )

        cursor.execute("DROP TABLE IF EXISTS Doctors")

        existing_tables = {
            row[0] for row in cursor.execute("""
                SELECT name FROM sqlite_master WHERE type = 'table'
            """)
        }

        missing = set(REQUIRED_TABLES) - existing_tables

        if missing:
            raise ValueError(f"Missing tables: {sorted(missing)}")

        if "Doctors" in existing_tables:
            raise ValueError("Doctors table still exists.")

        violations = cursor.execute("PRAGMA foreign_key_check").fetchall()

        if violations:
            raise ValueError(f"Foreign-key violations: {violations}")

        connection.commit()

        print("Migration completed successfully!")
        print("Seven required tables verified.")
        print("Doctors table removed.")
        print("Foreign-key check passed.")

        for table in REQUIRED_TABLES:
            count = cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            print(f"{table}: {count} records")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 migrate_database.py PATH_TO_DATABASE")
        sys.exit(1)

    migrate_database(sys.argv[1])