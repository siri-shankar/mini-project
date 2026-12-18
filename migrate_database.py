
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
    "Doctor_Reviews"
]


def migrate_database(db_path):

    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database not found: {db_path}")

    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = OFF")

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        # ======================================
        # UPDATE PATIENTS TABLE
        # ======================================

        patient_columns = {
            row[1] for row in cursor.execute(
                "PRAGMA table_info(Patients)"
            )
        }

        additions = {
            "dob": "TEXT",
            "email": "TEXT",
            "language": "TEXT",
            "address": "TEXT",
            "consent": "INTEGER NOT NULL DEFAULT 0"
        }

        for column, definition in additions.items():
            if column not in patient_columns:
                cursor.execute(
                    f"ALTER TABLE Patients ADD COLUMN "
                    f"{column} {definition}"
                )

        # Update patient consent using latest consent record
                # Update patient consent only when a consent record exists
        cursor.execute("""
            UPDATE Patients
            SET consent = CASE
                WHEN (
                    SELECT LOWER(consent_status)
                    FROM Consent_Records
                    WHERE Consent_Records.patient_id = Patients.patient_id
                    ORDER BY consent_id DESC
                    LIMIT 1
                ) IN ('granted', 'yes', 'true', '1')
                THEN 1
                ELSE 0
            END
            WHERE EXISTS (
                SELECT 1
                FROM Consent_Records
                WHERE Consent_Records.patient_id = Patients.patient_id
            )
        """)

        # ======================================
        # UPDATE MEDICAL HISTORY TABLE
        # ======================================

        history_columns = {
            row[1] for row in cursor.execute(
                "PRAGMA table_info(Medical_History)"
            )
        }

        if "history_text" not in history_columns:
            cursor.execute("""
                ALTER TABLE Medical_History
                ADD COLUMN history_text TEXT
            """)

        # ======================================
        # CHECK DOCTOR REVIEWS SCHEMA
        # ======================================

        review_columns = {
            row[1] for row in cursor.execute(
                "PRAGMA table_info(Doctor_Reviews)"
            )
        }

        has_patient_id = "patient_id" in review_columns

        # ======================================
        # VALIDATE EXISTING REVIEWS
        # ======================================

        if has_patient_id:
            orphan_count = cursor.execute("""
                SELECT COUNT(*)
                FROM Doctor_Reviews dr
                LEFT JOIN AI_Summaries s
                    ON dr.summary_id = s.summary_id
                WHERE dr.summary_id IS NOT NULL
                AND (
                    s.summary_id IS NULL
                    OR s.patient_id != dr.patient_id
                )
            """).fetchone()[0]

        else:
            orphan_count = cursor.execute("""
                SELECT COUNT(*)
                FROM Doctor_Reviews dr
                LEFT JOIN AI_Summaries s
                    ON dr.summary_id = s.summary_id
                WHERE dr.summary_id IS NOT NULL
                AND s.summary_id IS NULL
            """).fetchone()[0]

        if orphan_count:
            raise ValueError(
                f"Found {orphan_count} reviews with invalid "
                "AI summary references."
            )

        # ======================================
        # REBUILD DOCTOR REVIEWS TABLE
        # summary_id IS NOW NULLABLE
        # ======================================

        cursor.execute(
            "DROP TABLE IF EXISTS Doctor_Reviews_new"
        )

        cursor.execute("""
            CREATE TABLE Doctor_Reviews_new (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                summary_id INTEGER,
                review_status TEXT DEFAULT 'Pending',
                doctor_comments TEXT,
                reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id)
                    REFERENCES Patients(patient_id),
                FOREIGN KEY (summary_id)
                    REFERENCES AI_Summaries(summary_id)
            )
        """)

        # Old schema gets patient_id from AI_Summaries.
        # New schema keeps the original patient_id.
        if has_patient_id:
            patient_expression = "dr.patient_id"
        else:
            patient_expression = "s.patient_id"

        # Preserve every review, including NULL summaries
        cursor.execute(f"""
            INSERT INTO Doctor_Reviews_new (
                review_id,
                patient_id,
                summary_id,
                review_status,
                doctor_comments,
                reviewed_at
            )
            SELECT
                dr.review_id,
                {patient_expression},
                dr.summary_id,
                dr.review_status,
                dr.doctor_comments,
                dr.reviewed_at
            FROM Doctor_Reviews dr
            LEFT JOIN AI_Summaries s
                ON dr.summary_id = s.summary_id
        """)

        # Ensure no review was copied without a patient
        missing_patient = cursor.execute("""
            SELECT COUNT(*)
            FROM Doctor_Reviews_new
            WHERE patient_id IS NULL
        """).fetchone()[0]

        if missing_patient:
            raise ValueError(
                "Some historical reviews have no patient ID. "
                "Migration stopped to protect the records."
            )

        cursor.execute("DROP TABLE Doctor_Reviews")

        cursor.execute("""
            ALTER TABLE Doctor_Reviews_new
            RENAME TO Doctor_Reviews
        """)

        # ======================================
        # REMOVE OLD DOCTORS TABLE
        # ======================================

        cursor.execute("DROP TABLE IF EXISTS Doctors")

        # ======================================
        # VERIFY REQUIRED TABLES
        # ======================================

        existing_tables = {
            row[0] for row in cursor.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
            """)
        }

        missing = set(REQUIRED_TABLES) - existing_tables

        if missing:
            raise ValueError(
                f"Missing tables: {sorted(missing)}"
            )

        if "Doctors" in existing_tables:
            raise ValueError("Doctors table still exists.")

        # ======================================
        # VERIFY FOREIGN KEYS
        # ======================================

        violations = cursor.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:
            raise ValueError(
                f"Foreign-key violations: {violations}"
            )

        connection.commit()

        print("\nMigration completed successfully!")
        print("Seven required tables verified.")
        print("Doctors table removed.")
        print("Foreign-key check passed.")

        print("\nDatabase record counts:")

        for table in REQUIRED_TABLES:
            count = cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} records")

        # Verify historical NULL-summary reviews
        historical_reviews = cursor.execute("""
            SELECT review_id, patient_id, summary_id,
                   doctor_comments
            FROM Doctor_Reviews
            WHERE summary_id IS NULL
        """).fetchall()

        print(
            f"\nHistorical reviews with NULL summary_id: "
            f"{len(historical_reviews)}"
        )

        for review in historical_reviews:
            print(
                f"Review ID: {review[0]}, "
                f"Patient ID: {review[1]}, "
                f"Summary ID: {review[2]}"
            )

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print(
            "Usage: python3 migrate_database.py "
            "path/to/database.db"
        )
        sys.exit(1)

    migrate_database(sys.argv[1])
