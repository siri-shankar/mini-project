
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
# CREATE ALL SEVEN DATABASE TABLES
# ======================================

def create_table():
    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS Patients (
                patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                dob TEXT,
                age INTEGER,
                gender TEXT,
                contact TEXT,
                email TEXT,
                language TEXT,
                address TEXT,
                consent INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS Medical_History (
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
                FOREIGN KEY (patient_id) REFERENCES Patients(patient_id)
            );

            CREATE TABLE IF NOT EXISTS Medical_Documents (
                document_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                file_name TEXT,
                document_type TEXT,
                file_path TEXT,
                extracted_text TEXT,
                document_date TEXT,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES Patients(patient_id)
            );

            CREATE TABLE IF NOT EXISTS AI_Summaries (
                summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                history_id INTEGER,
                summary_text TEXT,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                review_status TEXT DEFAULT 'Pending',
                FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
                FOREIGN KEY (history_id) REFERENCES Medical_History(history_id)
            );

            CREATE TABLE IF NOT EXISTS Consent_Records (
                consent_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                consent_type TEXT,
                consent_status TEXT,
                consent_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES Patients(patient_id)
            );

            CREATE TABLE IF NOT EXISTS Triage_Alerts (
                alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                history_id INTEGER,
                alert_description TEXT,
                priority TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
                FOREIGN KEY (history_id) REFERENCES Medical_History(history_id)
            );

            CREATE TABLE IF NOT EXISTS Doctor_Reviews (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                summary_id INTEGER NOT NULL,
                review_status TEXT DEFAULT 'Pending',
                doctor_comments TEXT,
                reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
                FOREIGN KEY (summary_id) REFERENCES AI_Summaries(summary_id)
            );
        """)

        connection.commit()
        print("All seven database tables created or verified successfully!")

    finally:
        connection.close()


# ======================================
# INSERT PATIENT DETAILS
# ======================================

def add_patient(name, dob, age, gender, phone, email, language, address, consent):
    connection = get_connection()

    try:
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

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


# ======================================
# GET ALL PATIENTS
# ======================================

def get_patients():
    connection = get_connection()

    try:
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

        return [dict(patient) for patient in patients]

    finally:
        connection.close()


# ======================================
# GET SINGLE PATIENT
# ======================================

def get_patient(patient_id):
    connection = get_connection()

    try:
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

        return dict(patient) if patient else None

    finally:
        connection.close()


# ======================================
# SAVE MEDICAL HISTORY
# ======================================

def add_history(patient_id, history_text):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO Medical_History (patient_id, history_text)
            VALUES (?, ?)
        """, (patient_id, history_text))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


# ======================================
# RETRIEVE MEDICAL HISTORY
# ======================================

def get_history(patient_id):
    connection = get_connection()

    try:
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

        return [dict(history) for history in histories]

    finally:
        connection.close()


# ======================================
# SAVE DOCTOR REVIEW
# ======================================

def save_doctor_review(patient_id, summary_id, doctor_notes):
    connection = get_connection()

    try:
        summary = connection.execute("""
            SELECT summary_id
            FROM AI_Summaries
            WHERE summary_id = ? AND patient_id = ?
        """, (summary_id, patient_id)).fetchone()

        if not summary:
            return False

        existing_review = connection.execute("""
            SELECT review_id
            FROM Doctor_Reviews
            WHERE patient_id = ? AND summary_id = ?
            ORDER BY review_id DESC
            LIMIT 1
        """, (patient_id, summary_id)).fetchone()

        if existing_review:
            connection.execute("""
                UPDATE Doctor_Reviews
                SET review_status = 'Reviewed',
                    doctor_comments = ?,
                    reviewed_at = CURRENT_TIMESTAMP
                WHERE review_id = ?
            """, (doctor_notes, existing_review["review_id"]))

        else:
            connection.execute("""
                INSERT INTO Doctor_Reviews (
                    patient_id, summary_id, review_status, doctor_comments,
                    reviewed_at
                )
                VALUES (?, ?, 'Reviewed', ?, CURRENT_TIMESTAMP)
            """, (patient_id, summary_id, doctor_notes))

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

    try:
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

        return dict(review) if review else None

    finally:
        connection.close()


# ======================================
# SAVE AI SUMMARY
# ======================================

def save_ai_summary(patient_id, history_id, summary_text):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO AI_Summaries (
                patient_id, history_id, summary_text,
                generated_at, review_status
            )
            VALUES (?, ?, ?, CURRENT_TIMESTAMP, 'Pending')
        """, (patient_id, history_id, summary_text))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


# ======================================
# GET AI SUMMARIES
# ======================================

def get_ai_summaries(patient_id):
    connection = get_connection()

    try:
        summaries = connection.execute("""
            SELECT
                summary_id, patient_id, history_id,
                summary_text, generated_at, review_status
            FROM AI_Summaries
            WHERE patient_id = ?
            ORDER BY summary_id DESC
        """, (patient_id,)).fetchall()

        return [dict(summary) for summary in summaries]

    finally:
        connection.close()


# ======================================
# SAVE MEDICAL DOCUMENT
# ======================================

def add_medical_document(
    patient_id, file_name, document_type,
    file_path, extracted_text=None, document_date=None
):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO Medical_Documents (
                patient_id, file_name, document_type, file_path,
                extracted_text, document_date, uploaded_at
            )
            VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            patient_id, file_name, document_type,
            file_path, extracted_text, document_date
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


# ======================================
# GET MEDICAL DOCUMENTS
# ======================================

def get_medical_documents(patient_id):
    connection = get_connection()

    try:
        documents = connection.execute("""
            SELECT
                document_id, patient_id, file_name,
                document_type, file_path, extracted_text,
                document_date, uploaded_at
            FROM Medical_Documents
            WHERE patient_id = ?
            ORDER BY document_id DESC
        """, (patient_id,)).fetchall()

        return [dict(document) for document in documents]

    finally:
        connection.close()


# ======================================
# SAVE CONSENT RECORD
# ======================================

def add_consent_record(patient_id, consent_type, consent_status):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO Consent_Records (
                patient_id, consent_type, consent_status
            )
            VALUES (?, ?, ?)
        """, (patient_id, consent_type, consent_status))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


# ======================================
# GET CONSENT RECORDS
# ======================================

def get_consent_records(patient_id):
    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT
                consent_id, patient_id, consent_type,
                consent_status, consent_timestamp
            FROM Consent_Records
            WHERE patient_id = ?
            ORDER BY consent_id DESC
        """, (patient_id,)).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()


# ======================================
# SAVE TRIAGE ALERT
# ======================================

def add_triage_alert(patient_id, history_id, alert_description, priority):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO Triage_Alerts (
                patient_id, history_id, alert_description, priority
            )
            VALUES (?, ?, ?, ?)
        """, (patient_id, history_id, alert_description, priority))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


# ======================================
# GET TRIAGE ALERTS
# ======================================

def get_triage_alerts(patient_id):
    connection = get_connection()

    try:
        alerts = connection.execute("""
            SELECT
                alert_id, patient_id, history_id,
                alert_description, priority, created_at
            FROM Triage_Alerts
            WHERE patient_id = ?
            ORDER BY alert_id DESC
        """, (patient_id,)).fetchall()

        return [dict(alert) for alert in alerts]

    finally:
        connection.close()


# ======================================
# RUN DATABASE INITIALIZATION
# ======================================

if __name__ == "__main__":
    create_table()
