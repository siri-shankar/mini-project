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
# CHECK DATABASE TABLES
# ======================================

def create_table():
    connection = get_connection()

    required_tables = [
        "Patients",
        "Medical_History",
        "Medical_Documents",
        "AI_Summaries",
        "Consent_Records",
        "Triage_Alerts",
        "Doctor_Reviews"
    ]

    existing_tables = [
        row["name"] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    ]

    missing_tables = [
        table for table in required_tables
        if table not in existing_tables
    ]

    connection.close()

    if missing_tables:
        raise RuntimeError(
            f"Missing database tables: {missing_tables}"
        )

    print("Seven-table database connected successfully!")

# ======================================
# INSERT PATIENT DETAILS
# ======================================

def add_patient(
    name, dob, age, gender, phone,
    email, language, address, consent
):
    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO Patients (
            name, dob, age, gender, contact,
            email, language, address, consent
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name, dob, age, gender, phone,
        email, language, address, int(consent)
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
        SELECT
            patient_id,
            patient_id AS id,
            name, dob, age, gender,
            contact AS phone,
            email, language, address, consent,
            created_at
        FROM Patients
        ORDER BY patient_id DESC
    """).fetchall()

    connection.close()

    return [dict(patient) for patient in patients]


# ======================================
# GET SINGLE PATIENT
# ======================================

def get_patient(patient_id):
    connection = get_connection()

    patient = connection.execute("""
        SELECT
            patient_id,
            patient_id AS id,
            name, dob, age, gender,
            contact AS phone,
            email, language, address, consent,
            created_at
        FROM Patients
        WHERE patient_id = ?
    """, (patient_id,)).fetchone()

    connection.close()

    return dict(patient) if patient else None


# ======================================
# SAVE MEDICAL HISTORY
# ======================================

def add_history(patient_id, history_text):
    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO Medical_History (
            patient_id, history_text
        )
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
        SELECT
            history_id,
            history_id AS id,
            patient_id,
            chief_complaint,
            symptoms,
            previous_illnesses,
            medications,
            allergies,
            family_history,
            personal_history,
            history_text,
            created_at
        FROM Medical_History
        WHERE patient_id = ?
        ORDER BY history_id DESC
    """, (patient_id,)).fetchall()

    connection.close()

    return [dict(history) for history in histories]


# ======================================
# SAVE DOCTOR REVIEW
# ======================================


def save_doctor_review(patient_id, summary_id, doctor_notes):

    connection = get_connection()

    try:
        # Check whether the AI summary belongs to this patient
        summary = connection.execute("""
            SELECT summary_id
            FROM AI_Summaries
            WHERE summary_id = ? AND patient_id = ?
        """, (summary_id, patient_id)).fetchone()

        if not summary:
            return False

        # Check whether a review already exists
        existing_review = connection.execute("""
            SELECT review_id
            FROM Doctor_Reviews
            WHERE patient_id = ? AND summary_id = ?
            ORDER BY review_id DESC
            LIMIT 1
        """, (patient_id, summary_id)).fetchone()

        if existing_review:
            # Update existing review
            connection.execute("""
                UPDATE Doctor_Reviews
                SET
                    review_status = 'Reviewed',
                    doctor_comments = ?,
                    reviewed_at = CURRENT_TIMESTAMP
                WHERE review_id = ?
            """, (doctor_notes, existing_review["review_id"]))

        else:
            # Insert new review
            connection.execute("""
                INSERT INTO Doctor_Reviews (
                    patient_id,
                    summary_id,
                    review_status,
                    doctor_comments,
                    reviewed_at
                )
                VALUES (?, ?, 'Reviewed', ?, CURRENT_TIMESTAMP)
            """, (patient_id, summary_id, doctor_notes))

        # Update AI summary status
        connection.execute("""
            UPDATE AI_Summaries
            SET review_status = 'Reviewed'
            WHERE summary_id = ?
        """, (summary_id,))

        connection.commit()
        return True

    finally:
        connection.close()


# ======================================
# GET DOCTOR REVIEW
# ======================================

def get_doctor_review(patient_id):

    connection = get_connection()

    review = connection.execute("""
        SELECT
            review_id AS id,
            patient_id,
            summary_id,
            review_status,
            doctor_comments AS doctor_notes,
            reviewed_at
        FROM Doctor_Reviews
        WHERE patient_id = ?
        ORDER BY review_id DESC
        LIMIT 1
    """, (patient_id,)).fetchone()

    connection.close()

    return dict(review) if review else None
def save_ai_summary(patient_id, history_id, summary_text):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO AI_Summaries (
                patient_id,
                history_id,
                summary_text,
                generated_at,
                review_status
            )
            VALUES (?, ?, ?, CURRENT_TIMESTAMP, 'Pending')
        """, (patient_id, history_id, summary_text))

        summary_id = cursor.lastrowid
        connection.commit()

        return summary_id

    finally:
        connection.close()
def get_ai_summaries(patient_id):
    connection = get_connection()

    try:
        summaries = connection.execute("""
            SELECT
                summary_id,
                patient_id,
                history_id,
                summary_text,
                generated_at,
                review_status
            FROM AI_Summaries
            WHERE patient_id = ?
            ORDER BY summary_id DESC
        """, (patient_id,)).fetchall()

        return [dict(summary) for summary in summaries]

    finally:
        connection.close()
# ======================================
# SAVE MEDICAL DOCUMENT DETAILS
# ======================================

def add_medical_document(
    patient_id, file_name, document_type,
    file_path, extracted_text=None, document_date=None
):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO Medical_Documents (
                patient_id,
                file_name,
                document_type,
                file_path,
                extracted_text,
                document_date,
                uploaded_at
            )
            VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            patient_id,
            file_name,
            document_type,
            file_path,
            extracted_text,
            document_date
        ))

        document_id = cursor.lastrowid
        connection.commit()

        return document_id

    finally:
        connection.close()


# ======================================
# GET MEDICAL DOCUMENTS FOR A PATIENT
# ======================================

def get_medical_documents(patient_id):
    connection = get_connection()

    try:
        documents = connection.execute("""
            SELECT
                document_id,
                patient_id,
                file_name,
                document_type,
                file_path,
                extracted_text,
                document_date,
                uploaded_at
            FROM Medical_Documents
            WHERE patient_id = ?
            ORDER BY document_id DESC
        """, (patient_id,)).fetchall()

        return [dict(document) for document in documents]

    finally:
        connection.close()
# ======================================
# SAVE PATIENT CONSENT RECORD
# ======================================

def add_consent_record(patient_id, consent_type, consent_status):

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO Consent_Records (
                patient_id,
                consent_type,
                consent_status
            )
            VALUES (?, ?, ?)
        """, (
            patient_id,
            consent_type,
            consent_status
        ))

        consent_id = cursor.lastrowid

        connection.commit()

        return consent_id

    finally:
        connection.close()


# ======================================
# GET PATIENT CONSENT RECORDS
# ======================================

def get_consent_records(patient_id):

    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT
                consent_id,
                patient_id,
                consent_type,
                consent_status,
                consent_timestamp
            FROM Consent_Records
            WHERE patient_id = ?
            ORDER BY consent_id DESC
        """, (patient_id,)).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()
# ======================================
# SAVE PATIENT TRIAGE ALERT
# ======================================

def add_triage_alert(patient_id, history_id, alert_description, priority):

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO Triage_Alerts (
                patient_id,
                history_id,
                alert_description,
                priority
            )
            VALUES (?, ?, ?, ?)
        """, (
            patient_id,
            history_id,
            alert_description,
            priority
        ))

        alert_id = cursor.lastrowid
        connection.commit()

        return alert_id

    finally:
        connection.close()


# ======================================
# GET PATIENT TRIAGE ALERTS
# ======================================

def get_triage_alerts(patient_id):

    connection = get_connection()

    try:
        alerts = connection.execute("""
            SELECT
                alert_id,
                patient_id,
                history_id,
                alert_description,
                priority,
                created_at
            FROM Triage_Alerts
            WHERE patient_id = ?
            ORDER BY alert_id DESC
        """, (patient_id,)).fetchall()

        return [dict(alert) for alert in alerts]

    finally:
        connection.close()