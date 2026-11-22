import sqlite3
import os

# ======================================
# DATABASE CONFIGURATION
# ======================================

DB_FOLDER = "database"
DB_PATH = os.path.join(DB_FOLDER, "patients.db")


# ======================================
# DATABASE CONNECTION
# ======================================

def get_connection():

    os.makedirs(DB_FOLDER, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ======================================
# CREATE AND UPDATE TABLES
# ======================================

def create_table():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT,
            phone TEXT
        )
    """)

    # Add new columns to existing databases
    existing_columns = [
        column["name"]
        for column in connection.execute(
            "PRAGMA table_info(patients)"
        ).fetchall()
    ]

    new_columns = {
        "dob": "TEXT",
        "email": "TEXT",
        "language": "TEXT",
        "address": "TEXT",
        "consent": "INTEGER NOT NULL DEFAULT 0"
    }

    for column_name, column_type in new_columns.items():

        if column_name not in existing_columns:

            connection.execute(
                f"ALTER TABLE patients ADD COLUMN "
                f"{column_name} {column_type}"
            )

    # Medical history table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS histories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            history_text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id)
            REFERENCES patients(id)
        )
    """)

    # Doctor Reviews table
    connection.execute("""
    CREATE TABLE IF NOT EXISTS doctor_reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL UNIQUE,
        doctor_notes TEXT,
        review_status TEXT NOT NULL DEFAULT 'Pending Review',
        reviewed_at TIMESTAMP,
        FOREIGN KEY (patient_id)
        REFERENCES patients(id)
        ON DELETE CASCADE
    )
    """)

    connection.commit()
    connection.close()

    print("Patient database created/updated successfully!")


# ======================================
# INSERT PATIENT DETAILS
# ======================================

def add_patient(
    name, dob, age, gender, phone,
    email, language, address, consent
):

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO patients (
            name, dob, age, gender, phone,
            email, language, address, consent
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        dob,
        age,
        gender,
        phone,
        email,
        language,
        address,
        int(consent)
    ))

    patient_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return patient_id


# ======================================
# GET ALL PATIENTS
# ======================================

def get_patients():

    connection = get_connection()

    patients = connection.execute("""
        SELECT * FROM patients
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return [dict(patient) for patient in patients]


# ======================================
# GET SINGLE PATIENT
# ======================================

def get_patient(patient_id):

    connection = get_connection()

    patient = connection.execute("""
        SELECT * FROM patients
        WHERE id = ?
    """, (patient_id,)).fetchone()

    connection.close()

    return dict(patient) if patient else None


# ======================================
# SAVE MEDICAL HISTORY
# ======================================

def add_history(patient_id, history_text):

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO histories (patient_id, history_text)
        VALUES (?, ?)
    """, (patient_id, history_text))

    history_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return history_id


# ======================================
# RETRIEVE MEDICAL HISTORY
# ======================================

def get_history(patient_id):

    connection = get_connection()

    histories = connection.execute("""
        SELECT * FROM histories
        WHERE patient_id = ?
        ORDER BY id DESC
    """, (patient_id,)).fetchall()

    connection.close()

    return [dict(history) for history in histories]

# ======================================
# SAVE DOCTOR REVIEW
# ======================================

def save_doctor_review(patient_id, doctor_notes):

    connection = get_connection()

    try:

        # Check whether a review already exists
        existing = connection.execute("""
            SELECT id FROM doctor_reviews
            WHERE patient_id = ?
        """, (patient_id,)).fetchone()

        if existing:

            # Update existing review
            connection.execute("""
                UPDATE doctor_reviews
                SET doctor_notes = ?,
                    review_status = 'Reviewed',
                    reviewed_at = CURRENT_TIMESTAMP
                WHERE patient_id = ?
            """, (doctor_notes, patient_id))

        else:

            # Insert a new review
            connection.execute("""
                INSERT INTO doctor_reviews (
                    patient_id,
                    doctor_notes,
                    review_status,
                    reviewed_at
                )
                VALUES (?, ?, 'Reviewed', CURRENT_TIMESTAMP)
            """, (patient_id, doctor_notes))

        connection.commit()

    finally:
        connection.close()

    return True

# ======================================
# GET DOCTOR REVIEW
# ======================================

def get_doctor_review(patient_id):

    connection = get_connection()

    review = connection.execute("""
        SELECT * FROM doctor_reviews
        WHERE patient_id = ?
    """, (patient_id,)).fetchone()

    connection.close()

    return dict(review) if review else None