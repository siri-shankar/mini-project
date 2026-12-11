import sqlite3

DB_PATH = "database/patients.db"

def migrate_database():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        # Temporarily disable foreign-key checks for table migration
        cursor.execute("PRAGMA foreign_keys = OFF")
        cursor.execute("BEGIN IMMEDIATE")

        # Stop if migration tables already exist
        existing = [
            row[0] for row in cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        ]

        if any(name.endswith("_new") for name in existing):
            raise Exception("Migration tables already exist. Stop and check first.")

        # 1. Create Patients table
        cursor.execute("""
            CREATE TABLE Patients_new (
                patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                contact TEXT,
                dob TEXT,
                email TEXT,
                language TEXT,
                address TEXT,
                consent INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 2. Create Medical History table
        cursor.execute("""
            CREATE TABLE Medical_History_new (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                chief_complaint TEXT,
                symptoms TEXT,
                previous_illnesses TEXT,
                medications TEXT,
                allergies TEXT,
                family_history TEXT,
                personal_history TEXT,
                history_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id)
                    REFERENCES Patients(patient_id)
            )
        """)

        # 3. Create Medical Documents table
        cursor.execute("""
            CREATE TABLE Medical_Documents_new (
                document_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                document_type TEXT,
                file_path TEXT,
                extracted_text TEXT,
                document_date DATE,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id)
                    REFERENCES Patients(patient_id)
            )
        """)

        # 4. Create AI Summaries table
        cursor.execute("""
            CREATE TABLE AI_Summaries_new (
                summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                history_id INTEGER,
                summary_text TEXT NOT NULL,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                review_status TEXT DEFAULT 'Pending',
                FOREIGN KEY (patient_id)
                    REFERENCES Patients(patient_id),
                FOREIGN KEY (history_id)
                    REFERENCES Medical_History(history_id)
            )
        """)

        # 5. Create Consent Records table
        cursor.execute("""
            CREATE TABLE Consent_Records_new (
                consent_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                consent_type TEXT,
                consent_status TEXT NOT NULL,
                consent_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id)
                    REFERENCES Patients(patient_id)
            )
        """)

        # 6. Create Triage Alerts table
        cursor.execute("""
            CREATE TABLE Triage_Alerts_new (
                alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                history_id INTEGER,
                alert_description TEXT,
                priority TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id)
                    REFERENCES Patients(patient_id),
                FOREIGN KEY (history_id)
                    REFERENCES Medical_History(history_id)
            )
        """)

        # 7. Create Doctor Reviews table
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

        # Copy all existing patients
        cursor.execute("""
            INSERT INTO Patients_new (
                patient_id, name, age, gender, contact,
                dob, email, language, address, consent
            )
            SELECT
                id, name, age, gender, phone,
                dob, email, language, address, consent
            FROM patients
        """)

        # Copy all existing medical histories
        cursor.execute("""
            INSERT INTO Medical_History_new (
                history_id, patient_id, history_text, created_at
            )
            SELECT id, patient_id, history_text, created_at
            FROM histories
        """)

        # Preserve existing doctor reviews.
        # summary_id is NULL because old reviews were not linked to summaries.
        cursor.execute("""
            INSERT INTO Doctor_Reviews_new (
                review_id, patient_id, summary_id,
                review_status, doctor_comments, reviewed_at
            )
            SELECT
                id, patient_id, NULL,
                review_status, doctor_notes, reviewed_at
            FROM doctor_reviews
        """)

        # Remove old tables, starting with child tables
        cursor.execute("DROP TABLE doctor_reviews")
        cursor.execute("DROP TABLE histories")
        cursor.execute("DROP TABLE patients")

        # Rename the new tables to the agreed names
        table_names = [
            "Patients",
            "Medical_History",
            "Medical_Documents",
            "AI_Summaries",
            "Consent_Records",
            "Triage_Alerts",
            "Doctor_Reviews"
        ]

        for name in table_names:
            cursor.execute(
                f"ALTER TABLE {name}_new RENAME TO {name}"
            )

        # Check that all foreign keys are valid
        problems = cursor.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if problems:
            raise Exception(f"Foreign-key errors found: {problems}")

        connection.commit()
        print("Database migration completed successfully!")

    except Exception as error:
        connection.rollback()
        print("Migration failed:", error)
        print("Changes rolled back. Your original database is preserved.")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_database()